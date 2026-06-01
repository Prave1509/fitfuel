from django.urls import path
from . import views

app_name = 'orders'

urlpatterns = [
    path('cart/',                          views.cart_view,             name='cart'),
    path('cart/add/<int:meal_id>/',        views.add_to_cart_view,      name='add_to_cart'),
    path('cart/remove/<int:item_id>/',     views.remove_from_cart_view, name='remove_from_cart'),
    path('checkout/',                      views.checkout_view,         name='checkout'),
    path('verify-payment/',                views.verify_payment_view,   name='verify_payment'),
    path('payment-success/<int:order_id>/',views.payment_success_view,  name='payment_success'),
    path('payment-failed/<int:order_id>/', views.payment_failed_view,   name='payment_failed'),
    path('track/<int:order_id>/',          views.order_tracking_view,   name='order_tracking'),
    path('history/',                       views.order_history_view,    name='order_history'),
]
