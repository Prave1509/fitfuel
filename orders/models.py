from django.db import models
from accounts.models import User
from meals.models import Meal, CookingOption


class Cart(models.Model):
    customer = models.OneToOneField(User, on_delete=models.CASCADE, related_name='cart')
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    def get_total_price(self):
        return round(sum(item.get_item_price() for item in self.items.all()), 2)

    def get_total_protein(self):
        return round(sum(item.get_item_protein() for item in self.items.all()), 1)

    def get_total_calories(self):
        return round(sum(item.get_item_calories() for item in self.items.all()), 0)

    def get_item_count(self):
        return self.items.count()

    def __str__(self):
        return f"Cart — {self.customer.username}"


class CartItem(models.Model):
    cart = models.ForeignKey(Cart, on_delete=models.CASCADE, related_name='items')
    meal = models.ForeignKey(Meal, on_delete=models.CASCADE)
    cooking_option = models.ForeignKey(CookingOption, on_delete=models.SET_NULL, null=True, blank=True)
    quantity_grams = models.IntegerField(default=100)
    special_instructions = models.TextField(blank=True)

    def get_item_price(self):
        return round((float(self.meal.price_per_100g) / 100) * self.quantity_grams, 2)

    def get_item_protein(self):
        return round((self.meal.protein_per_100g / 100) * self.quantity_grams, 1)

    def get_item_calories(self):
        return round((self.meal.calories_per_100g / 100) * self.quantity_grams, 0)

    def __str__(self):
        return f"{self.meal.name} ({self.quantity_grams}g)"


class Order(models.Model):
    STATUS_CHOICES = (
        ('pending',          'Pending'),
        ('accepted',         'Accepted'),
        ('preparing',        'Preparing'),
        ('out_for_delivery', 'Out for Delivery'),
        ('delivered',        'Delivered'),
        ('cancelled',        'Cancelled'),
    )
    PAYMENT_CHOICES = (
        ('cash',    'Cash on Delivery'),
        ('online',  'Online Payment'),
    )
    PAYMENT_STATUS_CHOICES = (
        ('pending', 'Pending'),
        ('paid',    'Paid'),
        ('failed',  'Failed'),
        ('cod',     'Cash on Delivery'),
    )

    customer            = models.ForeignKey(User, on_delete=models.CASCADE, related_name='orders')
    status              = models.CharField(max_length=20, choices=STATUS_CHOICES, default='pending')
    payment_method      = models.CharField(max_length=20, choices=PAYMENT_CHOICES, default='cash')
    payment_status      = models.CharField(max_length=20, choices=PAYMENT_STATUS_CHOICES, default='pending')

    # Razorpay fields
    razorpay_order_id   = models.CharField(max_length=100, blank=True, null=True)
    razorpay_payment_id = models.CharField(max_length=100, blank=True, null=True)
    razorpay_signature  = models.CharField(max_length=200, blank=True, null=True)

    total_price         = models.DecimalField(max_digits=10, decimal_places=2)
    total_protein       = models.FloatField(default=0)
    delivery_address    = models.TextField()
    special_instructions= models.TextField(blank=True)
    created_at          = models.DateTimeField(auto_now_add=True)
    updated_at          = models.DateTimeField(auto_now=True)

    def __str__(self):
        return f"Order #{self.id} — {self.customer.username}"

    def get_amount_in_paise(self):
        """Razorpay needs amount in paise (1 INR = 100 paise)"""
        return int(float(self.total_price) * 100)

    def is_payment_verified(self):
        return self.payment_status == 'paid'

    def get_status_step(self):
        steps = ['pending', 'accepted', 'preparing', 'out_for_delivery', 'delivered']
        try:
            return steps.index(self.status) + 1
        except ValueError:
            return 0

    def get_status_percent(self):
        mapping = {
            'pending': 10, 'accepted': 30, 'preparing': 55,
            'out_for_delivery': 80, 'delivered': 100, 'cancelled': 0
        }
        return mapping.get(self.status, 0)

    def get_status_badge(self):
        mapping = {
            'pending': 'warning', 'accepted': 'info', 'preparing': 'primary',
            'out_for_delivery': 'orange', 'delivered': 'success', 'cancelled': 'danger'
        }
        return mapping.get(self.status, 'secondary')

    def get_payment_status_badge(self):
        mapping = {
            'pending': 'warning', 'paid': 'success',
            'failed': 'danger', 'cod': 'secondary'
        }
        return mapping.get(self.payment_status, 'secondary')


class OrderItem(models.Model):
    order               = models.ForeignKey(Order, on_delete=models.CASCADE, related_name='items')
    meal                = models.ForeignKey(Meal, on_delete=models.CASCADE)
    cooking_option      = models.ForeignKey(CookingOption, on_delete=models.SET_NULL, null=True, blank=True)
    quantity_grams      = models.IntegerField()
    special_instructions= models.TextField(blank=True)
    item_price          = models.DecimalField(max_digits=8, decimal_places=2)
    item_protein        = models.FloatField(default=0)

    def __str__(self):
        return f"{self.meal.name} — {self.quantity_grams}g"
