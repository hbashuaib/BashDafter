from rest_framework.permissions import (
    IsAuthenticated,
)
from rest_framework.response import (
    Response,
)
from rest_framework.views import (
    APIView,
)

from .models import Subscription
from .serializers import (
    SubscriptionSerializer,
)


class MySubscriptionView(APIView,):
    permission_classes = (IsAuthenticated,)

    def get(self, request,):
        subscription, _ = Subscription.objects.get_or_create(
            shop=request.user.shop,
            defaults={
                "plan": "FREE",
                "is_active": True,
            },
        )
        
        if (subscription.is_expired and subscription.is_active):
            subscription.is_active = False

            subscription.save(
                update_fields=[
                    "is_active",
                ],
            )
    
        serializer = SubscriptionSerializer(subscription,)

        return Response(serializer.data,)
