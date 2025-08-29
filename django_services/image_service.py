"""
Django Image Service

Handles image generation, editing, and processing using Django patterns
"""

import logging
import hashlib
import base64
from typing import Optional, Dict, Any
from django.conf import settings
from django.utils import timezone
from users.models import User
from images.models import Image
from .tasks import generate_image_task, edit_image_task

logger = logging.getLogger('ai_image_api')


class ImageService:
    """Service for image generation and processing"""
    
    def __init__(self):
        self.api_config = settings.API_CONFIG
        
    def generate_image(self, user: User, prompt: str, **kwargs) -> Image:
        """
        Generate a new image from prompt
        
        Args:
            user: User requesting the image
            prompt: Text prompt for image generation
            **kwargs: Additional generation parameters
            
        Returns:
            Image: Created image record
        """
        # Create image hash from prompt and timestamp
        hash_input = f"{prompt}_{timezone.now().isoformat()}_{user.id}"
        image_hash = hashlib.sha256(hash_input.encode()).hexdigest()
        
        # Create image record
        image = Image.objects.create(
            user=user,
            prompt=prompt,
            image_hash=image_hash,
            aspect_ratio=kwargs.get('aspect_ratio', '16:9'),
            style=kwargs.get('style', ''),
            is_processed=False
        )
        
        # Queue generation task
        generate_image_task.delay(
            image_id=image.id,
            prompt=prompt,
            aspect_ratio=image.aspect_ratio,
            style=image.style
        )
        
        logger.info(f"Queued image generation for user {user.id}, image {image.id}")
        return image
    
    def edit_image(self, user: User, image_id: int, edit_prompt: str, edit_type: str) -> Image:
        """
        Edit an existing image
        
        Args:
            user: User requesting the edit
            image_id: ID of image to edit
            edit_prompt: Instructions for the edit
            edit_type: Type of edit (enhance, style_transfer, etc.)
            
        Returns:
            Image: New image record for edited version
        """
        original_image = Image.objects.get(id=image_id)
        
        # Create hash for edited image
        hash_input = f"{original_image.prompt}_EDIT_{edit_prompt}_{timezone.now().isoformat()}"
        image_hash = hashlib.sha256(hash_input.encode()).hexdigest()
        
        # Create new image record for edited version
        edited_image = Image.objects.create(
            user=user,
            prompt=f"{original_image.prompt} | EDIT: {edit_prompt}",
            image_hash=image_hash,
            aspect_ratio=original_image.aspect_ratio,
            style=original_image.style,
            is_processed=False
        )
        
        # Queue editing task
        edit_image_task.delay(
            image_id=edited_image.id,
            original_image_id=original_image.id,
            edit_prompt=edit_prompt,
            edit_type=edit_type
        )
        
        logger.info(f"Queued image edit for user {user.id}, image {edited_image.id}")
        return edited_image
    
    def get_user_images(self, user: User, limit: int = 20) -> list:
        """Get user's recent images"""
        return Image.objects.filter(
            user=user,
            is_processed=True
        ).order_by('-created_at')[:limit]
    
    def get_image_by_hash(self, image_hash: str) -> Optional[Image]:
        """Get image by hash"""
        try:
            return Image.objects.get(image_hash=image_hash)
        except Image.DoesNotExist:
            return None
    
    def mark_image_processed(self, image_id: int, image_data: bytes, metadata: Dict[str, Any]):
        """Mark image as processed and store data"""
        image = Image.objects.get(id=image_id)
        image.image_data = image_data
        image.file_size = len(image_data)
        image.image_metadata = metadata
        image.is_processed = True
        image.save()
        
        logger.info(f"Marked image {image_id} as processed")
    
    def mark_image_failed(self, image_id: int, error_message: str):
        """Mark image processing as failed"""
        image = Image.objects.get(id=image_id)
        image.processing_error = error_message
        image.is_processed = False
        image.save()
        
        logger.error(f"Marked image {image_id} as failed: {error_message}")