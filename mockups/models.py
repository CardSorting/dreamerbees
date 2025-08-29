"""
Mockup models for AI Image Generation API

Migrated from Flask SQLAlchemy to Django ORM with complete feature parity
"""

from django.db import models
from django.utils import timezone
from users.models import User
from images.models import Image


class ProductMockup(models.Model):
    """Product mockup model for generated product variations"""
    
    GENERATION_STATUS_CHOICES = [
        ('pending', 'Pending'),
        ('completed', 'Completed'),
        ('failed', 'Failed'),
    ]
    
    SYNC_STATUS_CHOICES = [
        ('pending', 'Pending'),
        ('synced', 'Synced'),
        ('failed', 'Failed'),
    ]
    
    original_image = models.ForeignKey(Image, on_delete=models.CASCADE)
    user = models.ForeignKey(User, on_delete=models.CASCADE)
    
    # Product details
    product_type = models.CharField(max_length=50)
    mockup_prompt = models.TextField(blank=True)
    
    # Generated mockup data
    mockup_image_hash = models.CharField(max_length=64, unique=True, db_index=True)
    mockup_image_data = models.BinaryField(null=True, blank=True)
    file_size = models.IntegerField(null=True, blank=True)
    
    # Status and timing
    created_at = models.DateTimeField(auto_now_add=True)
    generation_status = models.CharField(
        max_length=20, 
        choices=GENERATION_STATUS_CHOICES, 
        default='pending'
    )
    error_message = models.TextField(blank=True)
    
    # WooCommerce integration
    woocommerce_product_id = models.IntegerField(null=True, blank=True)
    woocommerce_sync_status = models.CharField(
        max_length=20, 
        choices=SYNC_STATUS_CHOICES, 
        default='pending'
    )
    
    class Meta:
        db_table = 'product_mockups'
        
    def __str__(self):
        return f'ProductMockup {self.id}:{self.product_type}'
