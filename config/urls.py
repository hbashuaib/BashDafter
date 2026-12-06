from django.conf import settings
from django.conf.urls.static import static
from django.contrib import admin
from django.urls import include, path
from drf_spectacular.views import (
    SpectacularAPIView,
    SpectacularSwaggerView,
)

urlpatterns = [
    path("admin/", admin.site.urls),

    path("api/", include("apps.accounts.urls")),
    path("api/", include("apps.customers.urls")),
    path("api/", include("apps.shops.urls")),
    path("api/", include("apps.purchases.urls")),
    path("api/", include("apps.payments.urls")),
    path("api/", include("apps.dashboard.urls")),
    path("api/", include("apps.reports.urls")),
    path('api/', include('apps.products.urls',)),
    path('api/', include('apps.inventory.urls',),),
    path('api/subscriptions/', include('apps.subscriptions.urls'),),

    path("api/schema/", SpectacularAPIView.as_view(), name="schema",),
    path("api/docs/", SpectacularSwaggerView.as_view(url_name="schema"), name="swagger-ui",),   

]

if settings.DEBUG:
    urlpatterns += static(
        settings.MEDIA_URL,
        document_root=settings.MEDIA_ROOT,
    )