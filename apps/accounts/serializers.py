from datetime import timedelta

from django.utils import timezone
from rest_framework import serializers

from apps.shops.models import Shop
from apps.subscriptions.models import Subscription

from .models import User


class UserProfileSerializer(serializers.ModelSerializer):
    profile_image = serializers.SerializerMethodField()
    subscription_plan = serializers.SerializerMethodField()
    subscription_active = serializers.SerializerMethodField()

    class Meta:
        model = User

        fields = (
            "id",
            "username",
            "first_name",
            "last_name",
            "email",
            "phone_number",
            "role",
            "profile_image",
            "is_staff",
            "subscription_plan",
            "subscription_active",
        )

    def get_profile_image(self, obj):
        request = self.context.get("request")

        if obj.profile_image:
            return request.build_absolute_uri(obj.profile_image.url)

        return None
    
    def get_subscription_plan(self, obj,):
        if (
            obj.shop
            and hasattr(
                obj.shop,
                "subscription",
            )
        ):
            return obj.shop.subscription.plan

        return None


    def get_subscription_active(self, obj,):
        if (
            obj.shop
            and hasattr(
                obj.shop,
                "subscription",
            )
        ):
            return obj.shop.subscription.is_active

        return False


class UserSerializer(serializers.ModelSerializer):
    class Meta:
        model = User
        fields = (
            "id",
            "username",
            "first_name",
            "last_name",
            "email",
            "phone_number",
            "role",
            "shop",
            "is_active",
            "created_at",
        )


class UserCreateSerializer(serializers.ModelSerializer):
    password = serializers.CharField(
        write_only=True,
    )

    class Meta:
        model = User
        fields = (
            "username",
            "password",
            "first_name",
            "last_name",
            "email",
            "phone_number",
            "role",
            "shop",
        )

    def create(
        self,
        validated_data,
    ):
        password = validated_data.pop("password")
        user = User(**validated_data)
        user.set_password(password)
        user.save()

        return user


class ChangePasswordSerializer(serializers.Serializer,):
    old_password = serializers.CharField(
        required=True,
        write_only=True,
    )
    new_password = serializers.CharField(
        required=True,
        write_only=True,        
    )
    
    def validate_new_password(
        self,
        value,
    ):
        if len(value) < 6:
            raise serializers.ValidationError(
                "PASSWORD_TOO_SHORT"
            )

        return value


class ResetPasswordSerializer(serializers.Serializer,):
    new_password = serializers.CharField(
        required=True,
        write_only=True,        
    )
    
    def validate_new_password(
        self,
        value,
    ):
        if len(value) < 6:
            raise serializers.ValidationError(
                "PASSWORD_TOO_SHORT"
            )

        return value


class RegisterSerializer(serializers.Serializer):
    shop_name = serializers.CharField(
        max_length=200,
    )
    owner_name = serializers.CharField(
        max_length=150,
    )
    username = serializers.CharField(
        max_length=150,
    )
    email = serializers.EmailField()
    phone_number = serializers.CharField(
        max_length=20,
    )
    password = serializers.CharField(
        write_only=True,        
    )

    def validate_username(self, value):
        if User.objects.filter(
            username__iexact=value,
        ).exists():
            raise serializers.ValidationError("USERNAME_EXISTS")

        return value
    
    def validate_password(
        self,
        value,
    ):
        if len(value) < 6:
            raise serializers.ValidationError(
                "PASSWORD_TOO_SHORT"
            )

        return value

    def validate_shop_name(self, value):
        value = value.strip()

        if len(value) < 3:
            raise serializers.ValidationError("SHOP_NAME_TOO_SHORT")

        return value

    def validate_owner_name(self, value):
        value = value.strip()

        if len(value) < 3:
            raise serializers.ValidationError("OWNER_NAME_TOO_SHORT")

        return value

    def validate_email(self, value):
        if User.objects.filter(
            email__iexact=value,
        ).exists():
            raise serializers.ValidationError("EMAIL_EXISTS")

        return value

    def create(self, validated_data):
        owner_name = validated_data.pop("owner_name")
        shop_name = validated_data.pop("shop_name")
        password = validated_data.pop("password")
        parts = owner_name.split()

        first_name = parts[0]

        last_name = " ".join(parts[1:]) if len(parts) > 1 else ""

        user = User(
            username=validated_data["username"],
            email=validated_data["email"],
            phone_number=validated_data["phone_number"],
            role="OWNER",
            first_name=first_name,
            last_name=last_name,
        )

        user.set_password(password)

        user.save()

        shop = Shop.objects.create(
            owner=user,
            name=shop_name,
            phone=validated_data["phone_number"],
        )

        start_date = timezone.now().date()

        trial_days = 14

        Subscription.objects.create(
            shop=shop,
            plan="FREE",
            trial_days=trial_days,
            start_date=start_date,
            end_date=start_date + timedelta(
                days=trial_days,
            ),
        )

        return user
