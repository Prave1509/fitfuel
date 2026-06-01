from django.urls import path
from . import views

app_name = 'meals'

urlpatterns = [
    path('', views.home_view, name='home'),
    path('meals/', views.meal_list_view, name='meal_list'),
    path('meals/<int:pk>/', views.meal_detail_view, name='meal_detail'),
]
