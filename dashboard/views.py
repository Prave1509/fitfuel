from django.shortcuts import render, redirect, get_object_or_404
from django.contrib import messages
from django.db.models import Sum
from django.utils import timezone
from datetime import timedelta
from accounts.decorators import owner_required
from orders.models import Order, OrderItem
from meals.models import Meal, Category, CookingOption
from meals.forms import MealForm
from .models import SubscriptionPlan


@owner_required
def owner_dashboard_view(request):
    today = timezone.now().date()
    yesterday = today - timedelta(days=1)

    today_orders = Order.objects.filter(created_at__date=today)
    pending_orders = Order.objects.filter(status='pending')
    active_orders = Order.objects.filter(status__in=['accepted', 'preparing', 'out_for_delivery'])

    today_earnings = Order.objects.filter(
        created_at__date=today, status='delivered'
    ).aggregate(t=Sum('total_price'))['t'] or 0

    yesterday_earnings = Order.objects.filter(
        created_at__date=yesterday, status='delivered'
    ).aggregate(t=Sum('total_price'))['t'] or 0

    total_meals = Meal.objects.filter(is_available=True).count()
    recent_orders = Order.objects.select_related('customer').prefetch_related('items').order_by('-created_at')[:8]

    return render(request, 'dashboard/owner_dashboard.html', {
        'today_orders_count': today_orders.count(),
        'pending_count': pending_orders.count(),
        'active_count': active_orders.count(),
        'today_earnings': today_earnings,
        'yesterday_earnings': yesterday_earnings,
        'total_meals': total_meals,
        'recent_orders': recent_orders,
    })


@owner_required
def manage_meals_view(request):
    meals = Meal.objects.select_related('category').order_by('-created_at')
    categories = Category.objects.all()
    return render(request, 'dashboard/manage_meals.html', {'meals': meals, 'categories': categories})


@owner_required
def add_meal_view(request):
    if request.method == 'POST':
        form = MealForm(request.POST, request.FILES)
        if form.is_valid():
            meal = form.save()
            options = request.POST.getlist('cooking_options[]')
            for opt in options:
                if opt.strip():
                    CookingOption.objects.create(meal=meal, name=opt.strip())
            messages.success(request, f'Meal "{meal.name}" added successfully!')
            return redirect('dashboard:manage_meals')
    else:
        form = MealForm()
    return render(request, 'dashboard/meal_form.html', {'form': form, 'action': 'Add New'})


@owner_required
def edit_meal_view(request, meal_id):
    meal = get_object_or_404(Meal, pk=meal_id)
    if request.method == 'POST':
        form = MealForm(request.POST, request.FILES, instance=meal)
        if form.is_valid():
            form.save()
            messages.success(request, f'Meal "{meal.name}" updated!')
            return redirect('dashboard:manage_meals')
    else:
        form = MealForm(instance=meal)
    return render(request, 'dashboard/meal_form.html', {
        'form': form, 'meal': meal,
        'cooking_options': meal.cooking_options.all(),
        'action': 'Edit',
    })


@owner_required
def delete_meal_view(request, meal_id):
    meal = get_object_or_404(Meal, pk=meal_id)
    if request.method == 'POST':
        name = meal.name
        meal.delete()
        messages.success(request, f'Meal "{name}" deleted.')
    return redirect('dashboard:manage_meals')


@owner_required
def toggle_meal_availability_view(request, meal_id):
    meal = get_object_or_404(Meal, pk=meal_id)
    meal.is_available = not meal.is_available
    meal.save()
    status = 'available' if meal.is_available else 'unavailable'
    messages.success(request, f'"{meal.name}" marked as {status}.')
    return redirect('dashboard:manage_meals')


@owner_required
def order_management_view(request):
    status_filter = request.GET.get('status', '')
    orders = Order.objects.select_related('customer').prefetch_related('items__meal').order_by('-created_at')
    if status_filter:
        orders = orders.filter(status=status_filter)
    return render(request, 'dashboard/order_management.html', {
        'orders': orders,
        'status_filter': status_filter,
        'status_choices': Order.STATUS_CHOICES,
    })


@owner_required
def update_order_status_view(request, order_id):
    order = get_object_or_404(Order, pk=order_id)
    if request.method == 'POST':
        new_status = request.POST.get('status')
        valid = dict(Order.STATUS_CHOICES)
        if new_status in valid:
            order.status = new_status
            order.save()
            messages.success(request, f'Order #{order.id} → {valid[new_status]}')
    return redirect('dashboard:order_management')


@owner_required
def earnings_view(request):
    today = timezone.now().date()

    daily = []
    for i in range(7):
        day = today - timedelta(days=i)
        amt = Order.objects.filter(
            created_at__date=day, status='delivered'
        ).aggregate(t=Sum('total_price'))['t'] or 0
        daily.append({'date': day.strftime('%d %b'), 'amount': float(amt)})
    daily.reverse()

    week_start = today - timedelta(days=today.weekday())
    weekly = Order.objects.filter(
        created_at__date__gte=week_start, status='delivered'
    ).aggregate(t=Sum('total_price'))['t'] or 0

    monthly = Order.objects.filter(
        created_at__year=today.year, created_at__month=today.month, status='delivered'
    ).aggregate(t=Sum('total_price'))['t'] or 0

    cash = Order.objects.filter(status='delivered', payment_method='cash').aggregate(t=Sum('total_price'))['t'] or 0
    upi = Order.objects.filter(status='delivered', payment_method='upi').aggregate(t=Sum('total_price'))['t'] or 0

    return render(request, 'dashboard/earnings.html', {
        'daily_earnings': daily,
        'weekly_earnings': weekly,
        'monthly_earnings': monthly,
        'cash_earnings': cash,
        'upi_earnings': upi,
    })


@owner_required
def subscription_plans_view(request):
    plans = SubscriptionPlan.objects.all()
    return render(request, 'dashboard/subscription_plans.html', {'plans': plans})
