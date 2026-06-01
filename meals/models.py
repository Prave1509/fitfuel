from django.db import models


class Category(models.Model):
    name = models.CharField(max_length=100)
    image = models.ImageField(upload_to='categories/', blank=True, null=True)
    description = models.TextField(blank=True)
    icon = models.CharField(max_length=50, blank=True, help_text='Font Awesome icon class e.g. fa-egg')

    def __str__(self):
        return self.name

    class Meta:
        verbose_name_plural = 'Categories'


class Meal(models.Model):
    category = models.ForeignKey(Category, on_delete=models.CASCADE, related_name='meals')
    name = models.CharField(max_length=200)
    description = models.TextField()
    image = models.ImageField(upload_to='meals/')
    price_per_100g = models.DecimalField(max_digits=8, decimal_places=2)
    protein_per_100g = models.FloatField()
    calories_per_100g = models.IntegerField()
    carbs_per_100g = models.FloatField()
    fat_per_100g = models.FloatField()
    is_customizable = models.BooleanField(default=True)
    is_available = models.BooleanField(default=True)
    min_quantity_grams = models.IntegerField(default=50)
    max_quantity_grams = models.IntegerField(default=500)
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return self.name

    def get_price_for_grams(self, grams):
        return round((float(self.price_per_100g) / 100) * grams, 2)

    def get_protein_for_grams(self, grams):
        return round((self.protein_per_100g / 100) * grams, 1)


class CookingOption(models.Model):
    meal = models.ForeignKey(Meal, on_delete=models.CASCADE, related_name='cooking_options')
    name = models.CharField(max_length=100)
    description = models.CharField(max_length=200, blank=True)

    def __str__(self):
        return f"{self.meal.name} — {self.name}"
