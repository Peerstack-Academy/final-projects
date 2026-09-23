from decimal import Decimal
from rest_framework import serializers
from .models import Category, Product, ProductVariant, ProductImage, ProductSellerAssignment


class CategoryDTO(serializers.ModelSerializer):
    class Meta:
        model = Category
        fields = ["id", "name", "slug", "description", "parent", "created_at"]
        read_only_fields = ["id", "created_at"]


class CreateProductCategoryRequest(serializers.Serializer):
    name = serializers.CharField(max_length=150)
    slug = serializers.SlugField(max_length=170)
    description = serializers.CharField(required=False, allow_blank=True)
    parent = serializers.UUIDField(required=False, allow_null=True)

    def validate_name(self, value):
        if Category.objects.filter(name__iexact=value).exists():
            raise serializers.ValidationError("A category with this name already exists.")
        return value


class ProductVariantDTO(serializers.ModelSerializer):
    effective_price = serializers.DecimalField(max_digits=12, decimal_places=2, read_only=True)
    in_stock = serializers.BooleanField(read_only=True)

    class Meta:
        model = ProductVariant
        fields = ["id", "sku", "attributes", "price_override", "effective_price", "stock_quantity", "in_stock"]
        read_only_fields = ["id"]


class CreateProductVariantRequest(serializers.Serializer):
    sku = serializers.CharField(max_length=64)
    attributes = serializers.JSONField(required=False)
    price_override = serializers.DecimalField(max_digits=12, decimal_places=2, required=False, allow_null=True)
    stock_quantity = serializers.IntegerField(min_value=0, default=0)

    def validate_sku(self, value):
        if ProductVariant.objects.filter(sku=value).exists():
            raise serializers.ValidationError("A variant with this SKU already exists.")
        return value


class ProductImageDTO(serializers.ModelSerializer):
    class Meta:
        model = ProductImage
        fields = ["id", "image", "is_primary"]
        read_only_fields = ["id"]


class ProductSellerAssignmentDTO(serializers.ModelSerializer):
    seller_name = serializers.CharField(source="seller.business_name", read_only=True)

    class Meta:
        model = ProductSellerAssignment
        fields = ["id", "seller", "seller_name", "role", "price", "is_active"]
        read_only_fields = ["id", "seller_name"]


class ProductListDTO(serializers.ModelSerializer):
    category_name = serializers.CharField(source="category.name", read_only=True)
    min_price = serializers.SerializerMethodField()
    primary_image = serializers.SerializerMethodField()

    class Meta:
        model = Product
        fields = ["id", "name", "slug", "category", "category_name", "status", "base_price", "min_price", "primary_image"]

    def get_min_price(self, obj):
        variant = obj.variants.filter(is_deleted=False).order_by("price_override").first()
        return str(variant.effective_price) if variant else str(obj.base_price)

    def get_primary_image(self, obj):
        img = obj.images.filter(is_primary=True).first() or obj.images.first()
        return img.image.url if img and img.image else None


class ProductDetailDTO(serializers.ModelSerializer):
    variants = ProductVariantDTO(many=True, read_only=True)
    images = ProductImageDTO(many=True, read_only=True)
    seller_assignments = ProductSellerAssignmentDTO(many=True, read_only=True)
    category_name = serializers.CharField(source="category.name", read_only=True)

    class Meta:
        model = Product
        fields = [
            "id", "name", "slug", "description", "category", "category_name",
            "status", "base_price", "variants", "images", "seller_assignments", "created_at",
        ]


class CreateProductRequest(serializers.Serializer):
    """DTO used by Admin or the PRIMARY_SELLER to create a product listing."""
    name = serializers.CharField(max_length=200)
    slug = serializers.SlugField(max_length=220)
    description = serializers.CharField(required=False, allow_blank=True)
    category = serializers.UUIDField()
    base_price = serializers.DecimalField(max_digits=12, decimal_places=2, min_value=Decimal("0"))
    status = serializers.ChoiceField(choices=Product.Status.choices, default=Product.Status.DRAFT)

    def validate_category(self, value):
        if not Category.objects.filter(id=value, is_deleted=False).exists():
            raise serializers.ValidationError("Product must belong to an existing category.")
        return value

    def validate_slug(self, value):
        if Product.objects.filter(slug=value).exists():
            raise serializers.ValidationError("A product with this slug already exists.")
        return value


class UpdateProductRequest(serializers.Serializer):
    name = serializers.CharField(max_length=200, required=False)
    description = serializers.CharField(required=False, allow_blank=True)
    category = serializers.UUIDField(required=False)
    base_price = serializers.DecimalField(max_digits=12, decimal_places=2, min_value=Decimal("0"), required=False)
    status = serializers.ChoiceField(choices=Product.Status.choices, required=False)
