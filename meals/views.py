from django.shortcuts import render, get_object_or_404
from .models import Category, Meal


def home_view(request):
    categories = Category.objects.all()
    featured_meals = Meal.objects.filter(is_available=True).select_related('category')[:6]
    return render(request, 'home.html', {'categories': categories, 'featured_meals': featured_meals})


def meal_list_view(request):
    categories = Category.objects.all()
    category_id = request.GET.get('category')
    search_query = request.GET.get('search', '')

    meals = Meal.objects.filter(is_available=True).select_related('category')

    if category_id:
        meals = meals.filter(category_id=category_id)

    if search_query:
        meals = meals.filter(name__icontains=search_query)

    selected_category = get_object_or_404(Category, id=category_id) if category_id else None

    return render(request, 'meals/meal_list.html', {
        'meals': meals,
        'categories': categories,
        'selected_category': selected_category,
        'search_query': search_query,
    })


def meal_detail_view(request, pk):
    meal = get_object_or_404(Meal, pk=pk, is_available=True)
    cooking_options = meal.cooking_options.all()
    return render(request, 'meals/meal_detail.html', {
        'meal': meal,
        'cooking_options': cooking_options,
    })
