from django.urls import path
from .views import (
    CategoryListCreateView, CategoryArchiveView,
    ProductListCreateView, ProductDetailView, ProductVariantCreateView,
)

app_name = "catalog"

urlpatterns = [
    path("categories/", CategoryListCreateView.as_view(), name="category-list"),
    path("categories/<uuid:category_id>/archive/", CategoryArchiveView.as_view(), name="category-archive"),
    path("products/", ProductListCreateView.as_view(), name="product-list"),
    path("products/<uuid:id>/", ProductDetailView.as_view(), name="product-detail"),
    path("products/<uuid:product_id>/variants/", ProductVariantCreateView.as_view(), name="variant-create"),
]
