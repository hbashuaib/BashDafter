from django.db import models
from django.utils import timezone


class Subscription(models.Model):
    PLAN_CHOICES = (
        ("ADMIN", "Admin"),
        ("FREE", "Free Trial"),
        ("MONTHLY", "Monthly"),
        ("QUARTERLY", "Quarterly"),
        ("HALFYEAR", "Half Year"),
        ("YEARLY", "Yearly"),
    )

    shop = models.OneToOneField("shops.Shop", on_delete=models.CASCADE, related_name="subscription",)
    plan = models.CharField(max_length=20, choices=PLAN_CHOICES, default="FREE",)
    is_active = models.BooleanField(default=True,)    
    trial_days = models.PositiveIntegerField(default=14,)
    start_date = models.DateField(auto_now_add=True,)
    end_date = models.DateField(null=True, blank=True,)
    created_at = models.DateTimeField(auto_now_add=True,)
    updated_at = models.DateTimeField(auto_now=True,)
    
    @property
    def is_expired(self):
        if not self.end_date:
            return False

        return (
            timezone.now().date()
            > self.end_date
        )

    def __str__(self):
        return f"{self.shop.name} ({self.plan})"
