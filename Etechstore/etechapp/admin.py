from django.contrib import admin

from .models import Category, DamageEntry, Product, Sale, StockEntry, Supplier


@admin.register(Category)
class CategoryAdmin(admin.ModelAdmin):
    list_display = ('name', 'product_count', 'created_at')
    search_fields = ('name',)


@admin.register(Product)
class ProductAdmin(admin.ModelAdmin):
    list_display = ('name', 'category', 'quantity', 'reorder_level', 'cost_price', 'sale_price', 'status')
    list_filter = ('category',)
    search_fields = ('name', 'description')


@admin.register(StockEntry)
class StockEntryAdmin(admin.ModelAdmin):
    list_display = ('product', 'quantity', 'note', 'created_at')
    list_filter = ('product',)
    search_fields = ('note',)


@admin.register(Sale)
class SaleAdmin(admin.ModelAdmin):
    list_display = ('product', 'quantity', 'sale_price', 'profit', 'created_at')
    list_filter = ('product',)
    search_fields = ('product__name',)


@admin.register(Supplier)
class SupplierAdmin(admin.ModelAdmin):
    list_display = ('name', 'contact_person', 'email', 'phone', 'created_at')
    search_fields = ('name', 'contact_person', 'email', 'phone')


@admin.register(DamageEntry)
class DamageEntryAdmin(admin.ModelAdmin):
    list_display = ('product', 'quantity', 'note', 'created_at')
    list_filter = ('product',)
    search_fields = ('product__name', 'note')
