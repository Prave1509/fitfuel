from django.urls import path
from . import views

app_name = 'dashboard'

urlpatterns = [
    path('', views.owner_dashboard_view, name='owner_dashboard'),
    path('meals/', views.manage_meals_view, name='manage_meals'),
    path('meals/add/', views.add_meal_view, name='add_meal'),
    path('meals/edit/<int:meal_id>/', views.edit_meal_view, name='edit_meal'),
    path('meals/delete/<int:meal_id>/', views.delete_meal_view, name='delete_meal'),
    path('meals/toggle/<int:meal_id>/', views.toggle_meal_availability_view, name='toggle_meal'),
    path('orders/', views.order_management_view, name='order_management'),
    path('orders/<int:order_id>/status/', views.update_order_status_view, name='update_order_status'),
    path('earnings/', views.earnings_view, name='earnings'),
    path('subscriptions/', views.subscription_plans_view, name='subscription_plans'),
]
