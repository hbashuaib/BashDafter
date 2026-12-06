from django.urls import path

from .views import (
    MySubscriptionView,
)

urlpatterns = [
    path("my-subscription/", MySubscriptionView.as_view(),),
]
