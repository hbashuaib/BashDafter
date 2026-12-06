from django.utils import timezone
from rest_framework import serializers

from .models import Subscription


class SubscriptionSerializer(serializers.ModelSerializer,):
    days_remaining = serializers.SerializerMethodField()
    is_expired = serializers.SerializerMethodField()
    
    class Meta:
        model = Subscription

        fields = (
            "plan",
            "is_active",
            "start_date",
            "end_date",
            "days_remaining",
            "is_expired",
        )
        
    def get_days_remaining(self, obj,):
        if not obj.end_date:
            return None

        return (
            obj.end_date
            - timezone.now().date()
        ).days


    def get_is_expired(self, obj,):
        return obj.is_expired
