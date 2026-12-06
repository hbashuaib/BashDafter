from datetime import timedelta

from django.contrib import admin

from .models import Subscription


@admin.action(description="Extend 7 Days",)
def extend_7_days(modeladmin, request, queryset,):
    for subscription in queryset:
        if subscription.end_date:
            subscription.end_date += timedelta(
                days=7,
            )

        subscription.save()


@admin.action(description="Extend 30 Days",)
def extend_30_days(modeladmin, request, queryset,):
    for subscription in queryset:
        if subscription.end_date:
            subscription.end_date += timedelta(
                days=30,
            )

        subscription.save()


@admin.action(description="Activate Subscription",)
def activate_subscription(modeladmin, request, queryset,):
    queryset.update(
        is_active=True,
    )


@admin.action(description="Deactivate Subscription",)
def deactivate_subscription(modeladmin, request, queryset,):
    queryset.update(
        is_active=False,
    )


@admin.register(Subscription,)
class SubscriptionAdmin(admin.ModelAdmin,):
    list_display = (
        "shop",
        "plan",
        "is_active",
        "trial_days",
        "start_date",
        "end_date",
    )

    list_filter = (
        "plan",
        "is_active",
    )

    search_fields = ("shop__name",)

    actions = (
        extend_7_days,
        extend_30_days,
        activate_subscription,
        deactivate_subscription,
    )
