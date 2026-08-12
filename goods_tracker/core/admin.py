from django.contrib import admin
from .models import Order, Complaint


@admin.register(Order)
class OrderAdmin(admin.ModelAdmin):
    list_display = ('tracking_number', 'item_name', 'category', 'customer', 'status', 'updated_at')
    list_filter = ('status', 'category')
    search_fields = ('tracking_number', 'item_name', 'customer__username')
    list_editable = ('status',)


@admin.register(Complaint)
class ComplaintAdmin(admin.ModelAdmin):
    list_display = ('reference', 'subject', 'customer', 'order', 'status', 'updated_at')
    list_filter = ('status',)
    search_fields = ('reference', 'subject', 'customer__username')
    list_editable = ('status',)
