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
        data = []

        for customer in customers:
            data.append(
                {
                    "id": customer.id,
                    "name": customer.name,
                    "phone": customer.phone,
                    "total_purchases": customer.total_purchases,
                    "total_payments": customer.total_payments,
                    "balance": customer.balance,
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
        data = []

        for customer in customers:
            data.append(
                {
                    "id": customer.id,
                    "name": customer.name,
                    "balance": customer.balance,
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

        purchases = Purchase.objects.filter(customer__shop=shop).order_by(
            "-created_at"
        )[:10]

        payments = Payment.objects.filter(customer__shop=shop).order_by("-created_at")[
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
