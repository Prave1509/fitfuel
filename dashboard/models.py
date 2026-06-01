from django.db import models
from accounts.models import User


class SubscriptionPlan(models.Model):
    PLAN_CHOICES = (
        ('bulking', 'Bulking Plan'),
        ('cutting', 'Cutting Plan'),
        ('weight_loss', 'Weight Loss Plan'),
    )
    name = models.CharField(max_length=100)
    plan_type = models.CharField(max_length=20, choices=PLAN_CHOICES)
    description = models.TextField()
    price_per_week = models.DecimalField(max_digits=8, decimal_places=2)
    meals_per_day = models.IntegerField(default=3)
    protein_target = models.IntegerField(help_text='Daily protein target (g)')
    calories_target = models.IntegerField(help_text='Daily calories target')
    is_active = models.BooleanField(default=True)

    def __str__(self):
        return self.name


class UserSubscription(models.Model):
    customer = models.ForeignKey(User, on_delete=models.CASCADE, related_name='subscriptions')
    plan = models.ForeignKey(SubscriptionPlan, on_delete=models.CASCADE)
    start_date = models.DateField()
    end_date = models.DateField()
    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.customer.username} — {self.plan.name}"
