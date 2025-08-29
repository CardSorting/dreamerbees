"""
Django admin configuration for Images app
"""

from django.contrib import admin
from .models import Image


@admin.register(Image)
class ImageAdmin(admin.ModelAdmin):
    """Admin configuration for Image model"""
    
    list_display = [
        'id', 'user', 'prompt_preview', 'aspect_ratio', 'is_processed',
        'woocommerce_sync_status', 'created_at'
    ]
    list_filter = ['is_processed', 'woocommerce_sync_status', 'aspect_ratio', 'created_at']
    search_fields = ['user__username', 'prompt', 'image_hash']
    readonly_fields = ['image_hash', 'created_at', 'file_size']
    
    def prompt_preview(self, obj):
        """Show truncated prompt"""
        return obj.prompt[:50] + "..." if len(obj.prompt) > 50 else obj.prompt
    prompt_preview.short_description = "Prompt"
