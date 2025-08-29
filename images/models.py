"""
Image models for AI Image Generation API

Migrated from Flask SQLAlchemy to Django ORM with complete feature parity
"""

from django.db import models
from django.utils import timezone
from users.models import User, Session


class Image(models.Model):
    """Image model to store generated images and metadata"""
    
    SYNC_STATUS_CHOICES = [
        ('pending', 'Pending'),
        ('synced', 'Synced'),
        ('failed', 'Failed'),
    ]
    
    user = models.ForeignKey(User, on_delete=models.CASCADE)
    session = models.ForeignKey(Session, on_delete=models.SET_NULL, null=True, blank=True)
    
    # Image identification
    image_hash = models.CharField(max_length=64, unique=True, db_index=True)
    prompt = models.TextField()
    aspect_ratio = models.CharField(max_length=10, default='16:9')
    
    # Image data
    image_data = models.BinaryField(null=True, blank=True)
    file_size = models.IntegerField(null=True, blank=True)
    mime_type = models.CharField(max_length=50, default='image/png')
    
    # Metadata
    image_metadata = models.JSONField(null=True, blank=True)
    style = models.CharField(max_length=50, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    
    # Processing status
    is_processed = models.BooleanField(default=False)
    processing_error = models.TextField(blank=True)
    
    # WooCommerce integration
    woocommerce_product_id = models.IntegerField(null=True, blank=True)
    woocommerce_sync_status = models.CharField(
        max_length=20, 
        choices=SYNC_STATUS_CHOICES, 
        default='pending'
    )
    
    class Meta:
        db_table = 'images'
        
    def __str__(self):
        return f'Image {self.id}:{self.image_hash[:8]}'
