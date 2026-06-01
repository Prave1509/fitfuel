import hmac
import hashlib
import json
import razorpay

from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.conf import settings
from django.http import JsonResponse
from django.views.decorators.csrf import csrf_exempt

from .models import Cart, CartItem, Order, OrderItem
from .forms import AddToCartForm, CheckoutForm
from meals.models import Meal

# ── Razorpay client ────────────────────────────────────────────────────────────
def get_razorpay_client():
    return razorpay.Client(
        auth=(settings.RAZORPAY_KEY_ID, settings.RAZORPAY_KEY_SECRET)
    )


# ── Cart views ─────────────────────────────────────────────────────────────────
@login_required
def add_to_cart_view(request, meal_id):
    if not request.user.is_customer():
        messages.error(request, 'Only customers can add to cart.')
        return redirect('meals:meal_list')

    meal = get_object_or_404(Meal, pk=meal_id, is_available=True)

    if request.method == 'POST':
        form = AddToCartForm(meal=meal, data=request.POST)
        if form.is_valid():
            cart, _ = Cart.objects.get_or_create(customer=request.user)
            CartItem.objects.create(
                cart=cart,
                meal=meal,
                cooking_option=form.cleaned_data.get('cooking_option'),
                quantity_grams=form.cleaned_data['quantity_grams'],
                special_instructions=form.cleaned_data.get('special_instructions', ''),
            )
            messages.success(request, f'✅ {meal.name} added to cart!')
            return redirect('orders:cart')

    return redirect('meals:meal_detail', pk=meal_id)


@login_required
def cart_view(request):
    if not request.user.is_customer():
        return redirect('dashboard:owner_dashboard')
    cart, _ = Cart.objects.get_or_create(customer=request.user)
    items = cart.items.select_related('meal', 'cooking_option').all()
    return render(request, 'orders/cart.html', {'cart': cart, 'items': items})


@login_required
def remove_from_cart_view(request, item_id):
    item = get_object_or_404(CartItem, pk=item_id, cart__customer=request.user)
    item.delete()
    messages.success(request, 'Item removed from cart.')
    return redirect('orders:cart')


# ── Checkout + Payment ─────────────────────────────────────────────────────────
@login_required
def checkout_view(request):
    if not request.user.is_customer():
        return redirect('dashboard:owner_dashboard')

    cart = get_object_or_404(Cart, customer=request.user)
    items = cart.items.all()

    if not items.exists():
        messages.error(request, 'Your cart is empty.')
        return redirect('orders:cart')

    if request.method == 'POST':
        form = CheckoutForm(request.POST)
        if form.is_valid():
            order = form.save(commit=False)
            order.customer      = request.user
            order.total_price   = cart.get_total_price()
            order.total_protein = cart.get_total_protein()

            if form.cleaned_data['payment_method'] == 'cash':
                # ── Cash on Delivery ──────────────────────────────────────
                order.payment_status = 'cod'
                order.save()
                _save_order_items(order, items)
                cart.items.all().delete()
                messages.success(request, f'🎉 Order #{order.id} placed! Pay on delivery.')
                return redirect('orders:order_tracking', order_id=order.id)

            else:
                # ── Online Payment via Razorpay ───────────────────────────
                order.payment_status = 'pending'
                order.save()
                _save_order_items(order, items)
                cart.items.all().delete()

                try:
                    client = get_razorpay_client()
                    rzp_order = client.order.create({
                        'amount':   order.get_amount_in_paise(),
                        'currency': 'INR',
                        'receipt':  f'fitfuel_order_{order.id}',
                        'notes': {
                            'order_id':    str(order.id),
                            'customer':    request.user.username,
                        }
                    })
                    order.razorpay_order_id = rzp_order['id']
                    order.save()
                except Exception as e:
                    # If Razorpay fails (e.g. test keys not set), fall back gracefully
                    order.payment_status = 'pending'
                    order.save()
                    messages.warning(request,
                        'Payment gateway not configured yet. '
                        'Please set your Razorpay keys in .env file.')
                    return redirect('orders:order_tracking', order_id=order.id)

                return render(request, 'orders/payment.html', {
                    'order':            order,
                    'razorpay_key':     settings.RAZORPAY_KEY_ID,
                    'razorpay_order_id': rzp_order['id'],
                    'amount':           order.total_price,
                    'amount_paise':     order.get_amount_in_paise(),
                    'user':             request.user,
                })
    else:
        form = CheckoutForm(initial={
            'delivery_address': request.user.address or ''
        })

    return render(request, 'orders/checkout.html', {
        'form':  form,
        'cart':  cart,
        'items': items,
    })


def _save_order_items(order, cart_items):
    for ci in cart_items:
        OrderItem.objects.create(
            order               = order,
            meal                = ci.meal,
            cooking_option      = ci.cooking_option,
            quantity_grams      = ci.quantity_grams,
            special_instructions= ci.special_instructions,
            item_price          = ci.get_item_price(),
            item_protein        = ci.get_item_protein(),
        )


# ── Razorpay payment verification ──────────────────────────────────────────────
@login_required
def verify_payment_view(request):
    if request.method != 'POST':
        return redirect('meals:home')

    razorpay_order_id   = request.POST.get('razorpay_order_id', '')
    razorpay_payment_id = request.POST.get('razorpay_payment_id', '')
    razorpay_signature  = request.POST.get('razorpay_signature', '')

    order = get_object_or_404(Order,
        razorpay_order_id=razorpay_order_id,
        customer=request.user
    )

    # ── Verify HMAC-SHA256 signature ──────────────────────────────────────────
    try:
        client = get_razorpay_client()
        params = {
            'razorpay_order_id':   razorpay_order_id,
            'razorpay_payment_id': razorpay_payment_id,
            'razorpay_signature':  razorpay_signature,
        }
        client.utility.verify_payment_signature(params)

        # ── Signature valid → mark as PAID ───────────────────────────────────
        order.razorpay_payment_id = razorpay_payment_id
        order.razorpay_signature  = razorpay_signature
        order.payment_status      = 'paid'
        order.save()

        messages.success(request,
            f'🎉 Payment successful! Order #{order.id} confirmed. '
            f'Payment ID: {razorpay_payment_id}')
        return redirect('orders:payment_success', order_id=order.id)

    except razorpay.errors.SignatureVerificationError:
        order.payment_status = 'failed'
        order.save()
        messages.error(request,
            '❌ Payment verification failed. Please contact support.')
        return redirect('orders:payment_failed', order_id=order.id)

    except Exception as e:
        order.payment_status = 'failed'
        order.save()
        messages.error(request, f'Payment error: {str(e)}')
        return redirect('orders:payment_failed', order_id=order.id)


# ── Payment success / failed pages ────────────────────────────────────────────
@login_required
def payment_success_view(request, order_id):
    order = get_object_or_404(Order, pk=order_id, customer=request.user)
    items = order.items.select_related('meal', 'cooking_option').all()
    return render(request, 'orders/payment_success.html', {
        'order': order, 'items': items
    })


@login_required
def payment_failed_view(request, order_id):
    order = get_object_or_404(Order, pk=order_id, customer=request.user)
    return render(request, 'orders/payment_failed.html', {'order': order})


# ── Order tracking & history ───────────────────────────────────────────────────
@login_required
def order_tracking_view(request, order_id):
    order = get_object_or_404(Order, pk=order_id, customer=request.user)
    items = order.items.select_related('meal', 'cooking_option').all()
    return render(request, 'orders/order_tracking.html', {'order': order, 'items': items})


@login_required
def order_history_view(request):
    orders = Order.objects.filter(customer=request.user).order_by('-created_at')
    return render(request, 'orders/order_history.html', {'orders': orders})
