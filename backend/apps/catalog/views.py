import hashlib
import json

from django.shortcuts import get_object_or_404
from rest_framework import generics, permissions
from rest_framework.response import Response
from rest_framework.views import APIView
from django_filters.rest_framework import DjangoFilterBackend
from rest_framework.filters import OrderingFilter

from apps.shared.permissions import IsAdmin, IsSeller
from apps.shared.pagination import DefaultPagination
from apps.shared.exceptions import DomainError
from .models import Category, Product, ProductVariant
from .filters import ProductFilter
from .serializers import (
    CategoryDTO, CreateProductCategoryRequest,
    ProductListDTO, ProductDetailDTO, CreateProductRequest, UpdateProductRequest,
    ProductVariantDTO, CreateProductVariantRequest,
)
from .services import CategoryService, ProductService, CatalogCacheService


class CategoryListCreateView(generics.ListCreateAPIView):
    """List: public. Create: admin only (spec 4.1)."""
    serializer_class = CategoryDTO
    queryset = Category.objects.all().order_by("name")

    def get_permissions(self):
        if self.request.method == "POST":
            return [IsAdmin()]
        return [permissions.AllowAny()]

    def post(self, request, *args, **kwargs):
        serializer = CreateProductCategoryRequest(data=request.data)
        serializer.is_valid(raise_exception=True)
        category = CategoryService.create_category(serializer.validated_data)
        return Response(CategoryDTO(category).data, status=201)


class CategoryArchiveView(APIView):
    permission_classes = [IsAdmin]

    def post(self, request, category_id):
        category = get_object_or_404(Category, id=category_id)
        CategoryService.archive_category(category)
        return Response(status=204)

    def delete(self, request, category_id):
        return self.post(request, category_id)


class ProductListCreateView(generics.ListCreateAPIView):
    """
    List: public, cached in Redis (spec: Caching product listings).
    Create: admin or seller (creating seller becomes PRIMARY_SELLER).
    """
    filter_backends = [DjangoFilterBackend, OrderingFilter]
    filterset_class = ProductFilter
    ordering_fields = ["base_price", "created_at", "name"]
    pagination_class = DefaultPagination
    queryset = Product.objects.filter(status=Product.Status.ACTIVE).select_related("category").prefetch_related("images", "variants")

    def get_serializer_class(self):
        return ProductListDTO

    def get_permissions(self):
        if self.request.method == "POST":
            return [permissions.IsAuthenticated()]
        return [permissions.AllowAny()]

    def list(self, request, *args, **kwargs):
        params_hash = hashlib.md5(json.dumps(request.query_params.dict(), sort_keys=True).encode()).hexdigest()
        cached = CatalogCacheService.get_cached_list(params_hash)
        if cached is not None:
            return Response(cached)
        response = super().list(request, *args, **kwargs)
        CatalogCacheService.set_cached_list(params_hash, response.data)
        return response

    def post(self, request, *args, **kwargs):
        if request.user.role not in ("ADMIN", "SELLER"):
            return Response({"error": {"message": "Only admins or sellers can create products."}}, status=403)
        serializer = CreateProductRequest(data=request.data)
        serializer.is_valid(raise_exception=True)
        seller = getattr(request.user, "seller_profile", None) if request.user.role == "SELLER" else None
        product = ProductService.create_product(serializer.validated_data, seller=seller)
        return Response(ProductDetailDTO(product).data, status=201)


class ProductDetailView(generics.RetrieveUpdateDestroyAPIView):
    serializer_class = ProductDetailDTO
    queryset = Product.objects.all().select_related("category").prefetch_related("images", "variants", "seller_assignments")
    lookup_field = "id"

    def get_permissions(self):
        if self.request.method in permissions.SAFE_METHODS:
            return [permissions.AllowAny()]
        return [permissions.IsAuthenticated()]

    def _check_ownership(self, request, product):
        if request.user.role == "ADMIN":
            return True
        if request.user.role == "SELLER":
            seller = getattr(request.user, "seller_profile", None)
            return seller and product.seller_assignments.filter(seller=seller).exists()
        return False

    def patch(self, request, *args, **kwargs):
        product = self.get_object()
        if not self._check_ownership(request, product):
            return Response({"error": {"message": "You do not own this product."}}, status=403)
        serializer = UpdateProductRequest(data=request.data, partial=True)
        serializer.is_valid(raise_exception=True)
        data = dict(serializer.validated_data)
        if "category" in data:
            data["category"] = get_object_or_404(Category, id=data["category"])
        product = ProductService.update_product(product, data)
        return Response(ProductDetailDTO(product).data)

    def delete(self, request, *args, **kwargs):
        product = self.get_object()
        if not self._check_ownership(request, product):
            return Response({"error": {"message": "You do not own this product."}}, status=403)
        ProductService.archive_product(product)
        return Response(status=204)


class ProductVariantCreateView(APIView):
    permission_classes = [permissions.IsAuthenticated]

    def post(self, request, product_id):
        product = get_object_or_404(Product, id=product_id)
        if request.user.role == "SELLER":
            seller = getattr(request.user, "seller_profile", None)
            if not seller or not product.seller_assignments.filter(seller=seller).exists():
                return Response({"error": {"message": "You do not own this product."}}, status=403)
        elif request.user.role != "ADMIN":
            return Response({"error": {"message": "Not permitted."}}, status=403)
        serializer = CreateProductVariantRequest(data=request.data)
        serializer.is_valid(raise_exception=True)
        variant = ProductService.add_variant(product, serializer.validated_data)
        return Response(ProductVariantDTO(variant).data, status=201)
