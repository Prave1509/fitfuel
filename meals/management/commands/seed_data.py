from django.core.management.base import BaseCommand
from accounts.models import User
from meals.models import Category, Meal, CookingOption
from dashboard.models import SubscriptionPlan


class Command(BaseCommand):
    help = 'Seeds the database with sample FitFuel data'

    def handle(self, *args, **options):
        # Create Owner
        owner, created = User.objects.get_or_create(
            username='fitfuel_owner',
            defaults={'email': 'owner@fitfuel.in', 'role': 'owner',
                      'phone': '9876543210', 'is_staff': True}
        )
        if created:
            owner.set_password('fitfuel123')
            owner.save()
            self.stdout.write('✅ Owner created: username=fitfuel_owner password=fitfuel123')

        # Create Customer
        customer, created = User.objects.get_or_create(
            username='gym_user',
            defaults={'email': 'user@fitfuel.in', 'role': 'customer',
                      'phone': '9876500000', 'address': 'Coimbatore, Tamil Nadu'}
        )
        if created:
            customer.set_password('fitfuel123')
            customer.save()
            self.stdout.write('✅ Customer created: username=gym_user password=fitfuel123')

        # Categories
        categories = [
            {'name': 'Eggs', 'icon': 'fa-egg', 'description': 'High protein egg dishes'},
            {'name': 'Chicken', 'icon': 'fa-drumstick-bite', 'description': 'Lean protein chicken meals'},
            {'name': 'Oats & Carbs', 'icon': 'fa-wheat-awn', 'description': 'Energy carb meals'},
            {'name': 'Protein Shakes', 'icon': 'fa-blender', 'description': 'Ready protein shakes'},
            {'name': 'Fish', 'icon': 'fa-fish', 'description': 'Omega-3 rich fish meals'},
        ]

        cat_objs = {}
        for c in categories:
            obj, _ = Category.objects.get_or_create(name=c['name'], defaults=c)
            cat_objs[c['name']] = obj

        # Meals
        meals_data = [
            {
                'name': 'Boiled Eggs', 'category': cat_objs['Eggs'],
                'description': 'Farm-fresh boiled eggs — the classic post-workout protein snack',
                'price_per_100g': 18, 'protein_per_100g': 13, 'calories_per_100g': 155,
                'carbs_per_100g': 1.1, 'fat_per_100g': 10.6, 'is_customizable': True,
                'cooking_options': ['Soft Boiled', 'Hard Boiled', 'Half Boiled'],
            },
            {
                'name': 'Grilled Chicken Breast', 'category': cat_objs['Chicken'],
                'description': 'Lean chicken breast grilled with Indian spices — gym people\'s best friend',
                'price_per_100g': 35, 'protein_per_100g': 31, 'calories_per_100g': 165,
                'carbs_per_100g': 0, 'fat_per_100g': 3.6, 'is_customizable': True,
                'cooking_options': ['Grilled', 'Steamed', 'Pepper Fry', 'Tandoori'],
            },
            {
                'name': 'Chicken Curry', 'category': cat_objs['Chicken'],
                'description': 'Homemade chicken curry with less oil — high protein South Indian style',
                'price_per_100g': 38, 'protein_per_100g': 27, 'calories_per_100g': 180,
                'carbs_per_100g': 5, 'fat_per_100g': 8, 'is_customizable': True,
                'cooking_options': ['Regular Spice', 'Less Spice', 'Extra Spice'],
            },
            {
                'name': 'Oatmeal Bowl', 'category': cat_objs['Oats & Carbs'],
                'description': 'Nutritious oats bowl with banana and nuts — perfect pre-workout fuel',
                'price_per_100g': 15, 'protein_per_100g': 12, 'calories_per_100g': 350,
                'carbs_per_100g': 60, 'fat_per_100g': 6, 'is_customizable': True,
                'cooking_options': ['With Banana', 'Plain', 'With Nuts', 'With Honey'],
            },
            {
                'name': 'Egg White Omelette', 'category': cat_objs['Eggs'],
                'description': 'Pure egg white omelette with vegetables — low fat, very high protein',
                'price_per_100g': 22, 'protein_per_100g': 17, 'calories_per_100g': 110,
                'carbs_per_100g': 2, 'fat_per_100g': 3, 'is_customizable': True,
                'cooking_options': ['Plain', 'With Veggies', 'With Cheese'],
            },
            {
                'name': 'Grilled Fish', 'category': cat_objs['Fish'],
                'description': 'Fresh fish grilled with minimal oil — high in omega-3 and protein',
                'price_per_100g': 45, 'protein_per_100g': 26, 'calories_per_100g': 150,
                'carbs_per_100g': 0, 'fat_per_100g': 6, 'is_customizable': True,
                'cooking_options': ['Grilled', 'Steamed', 'Pepper Fry'],
            },
        ]

        for m in meals_data:
            cooking_opts = m.pop('cooking_options', [])
            meal, created = Meal.objects.get_or_create(
                name=m['name'],
                defaults={**m, 'min_quantity_grams': 50, 'max_quantity_grams': 500}
            )
            if created:
                for opt in cooking_opts:
                    CookingOption.objects.get_or_create(meal=meal, name=opt)
                self.stdout.write(f'✅ Meal created: {meal.name}')

        # Subscription Plans
        plans = [
            {
                'name': 'Weight Loss Plan', 'plan_type': 'weight_loss',
                'description': 'Calorie-controlled, high protein meals for healthy fat loss',
                'price_per_week': 799, 'meals_per_day': 2,
                'protein_target': 120, 'calories_target': 1400,
            },
            {
                'name': 'Bulking Plan', 'plan_type': 'bulking',
                'description': 'High calorie, high protein meals for serious muscle gain',
                'price_per_week': 1299, 'meals_per_day': 3,
                'protein_target': 250, 'calories_target': 3000,
            },
            {
                'name': 'Cutting Plan', 'plan_type': 'cutting',
                'description': 'Preserve muscle while burning fat with clean protein meals',
                'price_per_week': 999, 'meals_per_day': 2,
                'protein_target': 180, 'calories_target': 1800,
            },
        ]

        for p in plans:
            obj, created = SubscriptionPlan.objects.get_or_create(name=p['name'], defaults=p)
            if created:
                self.stdout.write(f'✅ Plan created: {obj.name}')

        self.stdout.write(self.style.SUCCESS('\n🎉 FitFuel seed data loaded successfully!'))
        self.stdout.write('Owner login: fitfuel_owner / fitfuel123')
        self.stdout.write('Customer login: gym_user / fitfuel123')
