"""
Django Mockup Service

Handles product mockup generation using Django patterns
"""

import logging
import hashlib
from typing import List, Dict, Any
from django.conf import settings
from django.utils import timezone
from users.models import User
from images.models import Image
from mockups.models import ProductMockup
from .tasks import generate_mockup_task

logger = logging.getLogger('ai_image_api')


class MockupService:
    """Service for product mockup generation"""
    
    def __init__(self):
        self.available_types = settings.AVAILABLE_PRODUCT_TYPES
        
    def generate_mockups(
        self, 
        user: User, 
        image: Image, 
        product_types: List[str]
    ) -> List[ProductMockup]:
        """
        Generate product mockups from an image
        
        Args:
            user: User requesting mockups
            image: Source image for mockups
            product_types: List of product types to generate
            
        Returns:
            List[ProductMockup]: Created mockup records
        """
        mockups = []
        
        for product_type in product_types:
            if product_type not in self.available_types:
                logger.warning(f"Invalid product type: {product_type}")
                continue
                
            # Create mockup hash
            hash_input = f"{image.image_hash}_{product_type}_{timezone.now().isoformat()}"
            mockup_hash = hashlib.sha256(hash_input.encode()).hexdigest()
            
            # Create mockup record
            mockup = ProductMockup.objects.create(
                original_image=image,
                user=user,
                product_type=product_type,
                mockup_prompt=f"{image.prompt} on {product_type}",
                mockup_image_hash=mockup_hash,
                generation_status='pending'
            )
            
            # Queue mockup generation task
            generate_mockup_task.delay(
                mockup_id=mockup.id,
                image_id=image.id,
                product_type=product_type
            )
            
            mockups.append(mockup)
            logger.info(f"Queued mockup generation: {mockup.id} ({product_type})")
            
        return mockups
    
    def get_user_mockups(self, user: User, limit: int = 20) -> list:
        """Get user's recent mockups"""
        return ProductMockup.objects.filter(
            user=user,
            generation_status='completed'
        ).order_by('-created_at')[:limit]
    
    def get_mockups_for_image(self, image: Image) -> list:
        """Get all mockups for a specific image"""
        return ProductMockup.objects.filter(
            original_image=image
        ).order_by('-created_at')
    
    def mark_mockup_completed(
        self, 
        mockup_id: int, 
        mockup_data: bytes, 
        metadata: Dict[str, Any] = None
    ):
        """Mark mockup as completed and store data"""
        mockup = ProductMockup.objects.get(id=mockup_id)
        mockup.mockup_image_data = mockup_data
        mockup.file_size = len(mockup_data)
        mockup.generation_status = 'completed'
        mockup.save()
        
        logger.info(f"Completed mockup generation: {mockup_id}")
    
    def mark_mockup_failed(self, mockup_id: int, error_message: str):
        """Mark mockup generation as failed"""
        mockup = ProductMockup.objects.get(id=mockup_id)
        mockup.error_message = error_message
        mockup.generation_status = 'failed'
        mockup.save()
        
        logger.error(f"Failed mockup generation: {mockup_id} - {error_message}")
    
    def get_available_product_types(self) -> List[str]:
        """Get list of available product types"""
        return self.available_types.copy()