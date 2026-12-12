from django.contrib import admin
from django.urls import include, path
from django.views.generic.base import RedirectView
from drf_spectacular.views import SpectacularAPIView, SpectacularSwaggerView

urlpatterns = [
    path("dashboard/", admin.site.urls),
    path("api/watch/", include("watchlist_app.api.urls")),
    path("api/accounts/", include("user_app.api.urls")),
    path("api/schema/", SpectacularAPIView.as_view(), name="schema"),
    path(
        "api/docs/",
        SpectacularSwaggerView.as_view(url_name="schema"),
        name="swagger-ui",
    ),
    path("", RedirectView.as_view(url="/api/docs/", permanent=False)),
]
