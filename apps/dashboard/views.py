from datetime import date, timedelta

from django.db.models import Sum
from rest_framework.response import Response
from rest_framework.views import APIView

from apps.accounts.permissions import (
    IsCashierOrAbove,
)
from apps.customers.models import Customer
from apps.payments.models import Payment
from apps.purchases.models import Purchase


class DashboardView(APIView):
    permission_classes = (IsCashierOrAbove,)

    def get(self, request):
        if not request.user.shop:
            return Response(
                {"detail": "No shop assigned."},
                status=400,
            )

        shop = request.user.shop
        
        period = request.GET.get(
            "period",
            "all",
        )

        today = date.today()

        purchase_filters = {
            "customer__shop": shop,
        }

        payment_filters = {
            "customer__shop": shop,
        }

        if period == "today":
            purchase_filters[
                "purchase_date"
            ] = today

            payment_filters[
                "payment_date"
            ] = today

        elif period == "week":
            week_start = (
                today -
                timedelta(
                    days=today.weekday(),
                )
            )

            purchase_filters[
                "purchase_date__gte"
            ] = week_start

            payment_filters[
                "payment_date__gte"
            ] = week_start

        elif period == "month":
            purchase_filters[
                "purchase_date__year"
            ] = today.year

            purchase_filters[
                "purchase_date__month"
            ] = today.month

            payment_filters[
                "payment_date__year"
            ] = today.year

            payment_filters[
                "payment_date__month"
            ] = today.month
        
        customer_count = Customer.objects.filter(
            shop=shop,
            is_active=True,
        ).count()
        
        total_purchases = (
            Purchase.objects.filter(**purchase_filters).aggregate(
                total=Sum("total_amount")
            )["total"]
            or 0
        )

        quick_purchases = Purchase.objects.filter(
            **purchase_filters,
            purchase_type="QUICK",
        )

        detailed_purchases = Purchase.objects.filter(
            **purchase_filters,
            purchase_type="DETAILED",
        )

        quick_purchases_count = quick_purchases.count()

        detailed_purchases_count = detailed_purchases.count()

        quick_purchases_total = (
            quick_purchases.aggregate(total=Sum("total_amount"))["total"] or 0
        )

        detailed_purchases_total = (
            detailed_purchases.aggregate(total=Sum("total_amount"))["total"] or 0
        )

        total_payments = (
            Payment.objects.filter(**payment_filters).aggregate(total=Sum("amount"))[
                "total"
            ]
            or 0
        )

        total_balance = total_purchases - total_payments
        customers = Customer.objects.filter(
            shop=shop,
            is_active=True,
        )

        top_debtors = []

        for customer in customers:
            top_debtors.append(
                {
                    "id": customer.id,
                    "name": customer.name,
                    "balance": customer.balance,
                }
            )

        top_debtors = sorted(top_debtors, key=lambda x: x["balance"], reverse=True)[:5]

        recent_purchases = Purchase.objects.filter(**purchase_filters).order_by(
            "-purchase_date"
        )[:5]

        recent_purchases_data = [
            {
                "customer": purchase.customer.name,
                "amount": purchase.total_amount,
                "date": purchase.purchase_date,
            }
            for purchase in recent_purchases
        ]

        recent_payments = Payment.objects.filter(**payment_filters).order_by(
            "-payment_date"
        )[:5]

        recent_payments_data = [
            {
                "customer": payment.customer.name,
                "amount": payment.amount,
                "date": payment.payment_date,
            }
            for payment in recent_payments
        ]

        return Response(
            {
                "customers": customer_count,
                "total_purchases": total_purchases,
                "quick_purchases_count": quick_purchases_count,
                "detailed_purchases_count": detailed_purchases_count,
                "quick_purchases_total": quick_purchases_total,
                "detailed_purchases_total": detailed_purchases_total,
                "total_payments": total_payments,
                "total_balance": total_balance,
                "top_debtors": top_debtors,
                "recent_purchases": recent_purchases_data,
                "recent_payments": recent_payments_data,
            }
        )
