from django.contrib import admin
from .models import Category,Supplier,Product
admin.site.site_header = 'Stockify Administration'
admin.site.site_title = 'Stockify Admin'
admin.site.index_title = 'Manajemen Inventory'
admin.site.register(Category)
admin.site.register(Supplier)
@admin.register(Product)
class ProductAdmin(admin.ModelAdmin):
    list_display = ('code','name','category','supplier','stock','price','status')
    readonly_fields = ('stock',)
    search_fields = ('code','name')
    list_filter = ('category','supplier')
