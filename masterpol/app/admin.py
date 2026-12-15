from django.contrib import admin
from .models import (
    Supplier, Material, Product, Partner, Order, OrderItem, LoginLog
)
from .permissions import is_admin


@admin.register(Supplier)
class SupplierAdmin(admin.ModelAdmin):
    list_display = ('name', 'type', 'inn')
    list_filter = ('type',)
    search_fields = ('name', 'inn')

    def has_add_permission(self, request):
        return is_admin(request.user)

    def has_change_permission(self, request, obj=None):
        return is_admin(request.user)

    def has_delete_permission(self, request, obj=None):
        return is_admin(request.user)


@admin.register(Material)
class MaterialAdmin(admin.ModelAdmin):
    list_display = ('name', 'type', 'stock_quantity', 'min_quantity', 'cost')
    list_filter = ('type',)
    search_fields = ('name',)

    def has_add_permission(self, request):
        return is_admin(request.user)

    def has_change_permission(self, request, obj=None):
        return is_admin(request.user)

    def has_delete_permission(self, request, obj=None):
        return is_admin(request.user)


@admin.register(Product)
class ProductAdmin(admin.ModelAdmin):
    list_display = ('article', 'name', 'type', 'min_price', 'manufacturing_time')
    list_filter = ('type',)
    search_fields = ('article', 'name')
    filter_horizontal = ('materials',)

    def has_add_permission(self, request):
        return is_admin(request.user)

    def has_change_permission(self, request, obj=None):
        return is_admin(request.user)

    def has_delete_permission(self, request, obj=None):
        return is_admin(request.user)


@admin.register(Partner)
class PartnerAdmin(admin.ModelAdmin):
    list_display = ('name', 'type', 'rating', 'email', 'total_sales_volume')
    list_filter = ('type', 'rating')
    search_fields = ('name', 'inn', 'email')

    def has_add_permission(self, request):
        return is_admin(request.user)

    def has_change_permission(self, request, obj=None):
        return is_admin(request.user)

    def has_delete_permission(self, request, obj=None):
        return is_admin(request.user)


@admin.register(Order)
class OrderAdmin(admin.ModelAdmin):
    list_display = ('id', 'partner', 'status', 'total_amount', 'created_at', 'is_prepaid')
    list_filter = ('status', 'is_prepaid')
    search_fields = ('partner__name',)

    def has_add_permission(self, request):
        return is_admin(request.user)

    def has_change_permission(self, request, obj=None):
        return is_admin(request.user)

    def has_delete_permission(self, request, obj=None):
        return is_admin(request.user)


@admin.register(OrderItem)
class OrderItemAdmin(admin.ModelAdmin):
    list_display = ('order', 'product', 'quantity', 'unit_price')

    def has_add_permission(self, request):
        return is_admin(request.user)

    def has_change_permission(self, request, obj=None):
        return is_admin(request.user)

    def has_delete_permission(self, request, obj=None):
        return is_admin(request.user)


@admin.register(LoginLog)
class LoginLogAdmin(admin.ModelAdmin):
    list_display = ('username', 'login_time', 'ip_address', 'success')
    list_filter = ('success', 'login_time')
    search_fields = ('username', 'ip_address')
    readonly_fields = ('username', 'login_time', 'ip_address', 'user_agent', 'success')

    def has_add_permission(self, request):
        return False

    def has_change_permission(self, request, obj=None):
        return False

    def has_delete_permission(self, request, obj=None):
        return is_admin(request.user)