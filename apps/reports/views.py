from datetime import date, timedelta

from django.db.models.aggregates import Sum
from django.shortcuts import get_object_or_404
from rest_framework.response import Response
from rest_framework.views import APIView

from apps.accounts.permissions import (
    IsCashierOrAbove,
)
from apps.customers.models import Customer
from apps.payments.models import Payment
from apps.purchases.models import Purchase


class CustomerSummaryReportView(APIView):
    permission_classes = (IsCashierOrAbove,)

    def get(self, request):
        customers = Customer.objects.filter(
            shop=request.user.shop,
            is_active=True,
        )

        period = request.GET.get(
            "period",
            "all",
        )

        today = date.today()

        purchase_filters = {}

        payment_filters = {}

        if period == "today":
            purchase_filters["purchase_date"] = today
            payment_filters["payment_date"] = today

        elif period == "week":
            week_start = today - timedelta(
                days=today.weekday(),
            )

            purchase_filters["purchase_date__gte"] = week_start
            payment_filters["payment_date__gte"] = week_start

        elif period == "month":
            purchase_filters["purchase_date__year"] = today.year
            purchase_filters["purchase_date__month"] = today.month
            payment_filters["payment_date__year"] = today.year
            payment_filters["payment_date__month"] = today.month

        data = []

        for customer in customers:
            quick_count = Purchase.objects.filter(
                customer=customer,
                purchase_type="QUICK",
                **purchase_filters,
            ).count()

            detailed_count = Purchase.objects.filter(
                customer=customer,
                purchase_type="DETAILED",
                **purchase_filters,
            ).count()

            total_purchases = (
                Purchase.objects.filter(
                    customer=customer,
                    **purchase_filters,
                ).aggregate(total=Sum("total_amount"))["total"]
                or 0
            )

            total_payments = (
                Payment.objects.filter(
                    customer=customer,
                    **payment_filters,
                ).aggregate(total=Sum("amount"))["total"]
                or 0
            )

            balance = total_purchases - total_payments

            data.append(
                {
                    "id": customer.id,
                    "name": customer.name,
                    "phone": customer.phone,
                    "total_purchases": total_purchases,
                    "total_payments": total_payments,
                    "balance": balance,
                    "quick_purchases_count": quick_count,
                    "detailed_purchases_count": detailed_count,
                }
            )

        return Response(data)


class TopDebtorsReportView(APIView):
    permission_classes = (IsCashierOrAbove,)

    def get(self, request):
        customers = Customer.objects.filter(
            shop=request.user.shop,
            is_active=True,
        )
        
        period = request.GET.get(
            "period",
            "all",
        )

        today = date.today()

        purchase_filters = {}

        payment_filters = {}

        if period == "today":
            purchase_filters["purchase_date"] = today
            payment_filters["payment_date"] = today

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
                
        data = []

        for customer in customers:
            total_purchases = (
                Purchase.objects.filter(
                    customer=customer,
                    **purchase_filters,
                ).aggregate(
                    total=Sum("total_amount")
                )["total"]
                or 0
            )

            total_payments = (
                Payment.objects.filter(
                    customer=customer,
                    **payment_filters,
                ).aggregate(
                    total=Sum("amount")
                )["total"]
                or 0
            )

            balance = (
                total_purchases -
                total_payments
            )

            data.append(
                {
                    "id": customer.id,
                    "name": customer.name,
                    "balance": balance,
                }
            )

        data = sorted(
            data,
            key=lambda x: x["balance"],
            reverse=True,
        )

        for index, customer in enumerate(
            data,
            start=1,
        ):
            customer["rank"] = index

        return Response(data[:10])


class RecentTransactionsReportView(APIView):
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
            purchase_filters["purchase_date"] = today
            payment_filters["payment_date"] = today

        elif period == "week":
            week_start = today - timedelta(
                days=today.weekday(),
            )

            purchase_filters["purchase_date__gte"] = week_start
            payment_filters["payment_date__gte"] = week_start

        elif period == "month":
            purchase_filters["purchase_date__year"] = today.year
            purchase_filters["purchase_date__month"] = today.month

            payment_filters["payment_date__year"] = today.year
            payment_filters["payment_date__month"] = today.month

        purchases = Purchase.objects.filter(**purchase_filters).order_by("-created_at")[
            :10
        ]

        payments = Payment.objects.filter(**payment_filters).order_by("-created_at")[
            :10
        ]

        transactions = []

        for purchase in purchases:
            transactions.append(
                {
                    "type": "purchase",
                    "purchase_type": purchase.purchase_type,
                    "customer": purchase.customer.name,
                    "amount": purchase.total_amount,
                    "date": purchase.purchase_date,
                }
            )

        for payment in payments:
            transactions.append(
                {
                    "type": "payment",
                    "customer": payment.customer.name,
                    "amount": payment.amount,
                    "date": payment.payment_date,
                }
            )

        transactions = sorted(transactions, key=lambda x: x["date"], reverse=True)

        return Response(transactions[:20])


class CustomerStatementView(APIView):
    permission_classes = (IsCashierOrAbove,)

    def get(self, request, customer_id):
        customer = get_object_or_404(
            Customer,
            id=customer_id,
            shop=request.user.shop,
            is_active=True,
        )
        transactions = []
        purchases = Purchase.objects.filter(customer=customer)
        payments = Payment.objects.filter(customer=customer)

        for purchase in purchases:
            transactions.append(
                {
                    "id": purchase.id,
                    "type": "purchase",
                    "purchase_type": purchase.purchase_type,
                    "date": purchase.purchase_date,
                    "created_at": purchase.created_at.isoformat(),
                    "amount": float(purchase.total_amount),
                }
            )

        for payment in payments:
            transactions.append(
                {
                    "id": payment.id,
                    "type": "payment",
                    "date": payment.payment_date,
                    "created_at": payment.created_at.isoformat(),
                    "amount": float(payment.amount),
                }
            )

        transactions = sorted(
            transactions,
            key=lambda x: (
                x["created_at"],
                x["id"],
            ),
        )

        running_balance = 0

        for transaction in transactions:
            if transaction["type"] == "purchase":
                running_balance += transaction["amount"]
            else:
                running_balance -= transaction["amount"]

            transaction["running_balance"] = running_balance

        for transaction in transactions:
            transaction.pop("created_at", None)

        return Response(
            {
                "customer": customer.name,
                "phone": customer.phone,
                "shop_name": customer.shop.name,
                "balance": customer.balance,
                "transactions": transactions,
            }
        )
