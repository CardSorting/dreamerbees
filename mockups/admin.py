"""
Django admin configuration for Mockups app
"""

from django.contrib import admin
from .models import ProductMockup


@admin.register(ProductMockup)
class ProductMockupAdmin(admin.ModelAdmin):
    """Admin configuration for ProductMockup model"""
    
    list_display = [
        'id', 'user', 'product_type', 'generation_status',
        'woocommerce_sync_status', 'created_at'
    ]
    list_filter = ['product_type', 'generation_status', 'woocommerce_sync_status', 'created_at']
    search_fields = ['user__username', 'product_type', 'mockup_prompt']
    readonly_fields = ['mockup_image_hash', 'created_at', 'file_size']
