from django.conf import settings
from django.conf.urls.static import static
from django.contrib import admin
from django.urls import include, path
from drf_spectacular.views import SpectacularAPIView, SpectacularSwaggerView

urlpatterns = [
    path("admin/", admin.site.urls),
    path("api/auth/", include("apps.auth_app.urls")),
    path("api/users/", include("apps.users.urls")),
    path("api/customers/", include("apps.customers.urls")),
    path("api/staff/", include("apps.staff.urls")),
    path("api/", include("apps.catalog.urls")),       # /api/genres/, /api/movies/
    path("api/", include("apps.inventory.urls")),      # /api/movie-copies/, /api/branches/
    path("api/reservations/", include("apps.reservations.urls")),
    path("api/rentals/", include("apps.rentals.urls")),
    path("api/payments/", include("apps.payments.urls")),
    path("api/returns/", include("apps.returns_app.urls")),
    path("api/reviews/", include("apps.reviews.urls")),
    path("api/wishlist/", include("apps.reviews.wishlist_urls")),
    path("api/", include("apps.promotions.urls")),
    # API documentation
    path("api/schema/", SpectacularAPIView.as_view(), name="schema"),
    path("api/docs/", SpectacularSwaggerView.as_view(url_name="schema"), name="swagger-ui"),
]

if settings.DEBUG:
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)
