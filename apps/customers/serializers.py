# apps/customers/serializers.py

from rest_framework import serializers

from .models import Customer


class CustomerSerializer(serializers.ModelSerializer):

    balance = serializers.ReadOnlyField()

    class Meta:
        model = Customer
        fields = "__all__"
        read_only_fields = (
            "shop",
        )
    
    def validate_name(
        self,
        value,
    ):
        if len(value.strip()) < 3:
            raise serializers.ValidationError(
                "CUSTOMER_NAME_TOO_SHORT"
            )

        return value