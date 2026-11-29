from django.shortcuts import get_object_or_404
from rest_framework import viewsets
from rest_framework.decorators import action
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response

from .models import Shop
from .serializers import ShopSerializer


class ShopViewSet(viewsets.ModelViewSet):
    queryset = Shop.objects.all()
    serializer_class = ShopSerializer
    permission_classes = (IsAuthenticated,)

    def get_queryset(self):
        return Shop.objects.filter(
            id=self.request.user.shop_id,
        )

    def get_object(self):
        return get_object_or_404(
            Shop,
            id=self.request.user.shop_id,
        )

    @action(detail=False, methods=["get"])
    def my_shop(self, request):
        serializer = self.get_serializer(
            request.user.shop,
        )

        return Response(
            serializer.data,
        )