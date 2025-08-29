"""
Celery tasks for AI Image Generation API

Replaces the Flask-based queue system with Celery tasks
"""

import logging
import requests
from celery import shared_task
from django.conf import settings
from images.models import Image
from mockups.models import ProductMockup
from users.models import User

logger = logging.getLogger('ai_image_api')


@shared_task(bind=True, max_retries=3, default_retry_delay=60)
def generate_image_task(self, image_id: int, prompt: str, aspect_ratio: str, style: str = ""):
    """
    Generate image using AI service
    
    Args:
        image_id: ID of the image record to update
        prompt: Text prompt for generation
        aspect_ratio: Desired aspect ratio
        style: Optional style parameter
    """
    try:
        image = Image.objects.get(id=image_id)
        
        # Use appropriate AI service based on configuration
        api_config = settings.API_CONFIG
        
        if api_config.get('FAL_API_KEY'):
            image_data = _generate_with_fal(prompt, aspect_ratio, style)
        elif api_config.get('REPLICATE_API_TOKEN'):
            image_data = _generate_with_replicate(prompt, aspect_ratio, style)
        else:
            raise Exception("No AI service configured")
        
        # Update image record with generated data
        from django_services.image_service import ImageService
        service = ImageService()
        service.mark_image_processed(
            image_id=image_id,
            image_data=image_data,
            metadata={'generated_at': str(timezone.now())}
        )
        
        logger.info(f"Successfully generated image {image_id}")
        
    except Exception as exc:
        logger.error(f"Failed to generate image {image_id}: {exc}")
        
        # Mark image as failed
        try:
            from django_services.image_service import ImageService
            service = ImageService()
            service.mark_image_failed(image_id, str(exc))
        except:
            pass
        
        # Refund credits if configured
        try:
            from django_services.credit_service import CreditService
            credit_service = CreditService()
            image = Image.objects.get(id=image_id)
            credit_service.refund_credits(
                user=image.user,
                operation_type='image',
                reason=f"Image generation failed: {exc}"
            )
        except:
            pass
        
        # Retry task
        raise self.retry(exc=exc)


@shared_task(bind=True, max_retries=3, default_retry_delay=60)
def edit_image_task(
    self, 
    image_id: int, 
    original_image_id: int, 
    edit_prompt: str, 
    edit_type: str
):
    """
    Edit existing image using AI service
    
    Args:
        image_id: ID of the new image record for edited version
        original_image_id: ID of the original image
        edit_prompt: Instructions for editing
        edit_type: Type of edit operation
    """
    try:
        image = Image.objects.get(id=image_id)
        original_image = Image.objects.get(id=original_image_id)
        
        # Use appropriate AI service for editing
        api_config = settings.API_CONFIG
        
        if api_config.get('FAL_API_KEY'):
            edited_data = _edit_with_fal(
                original_image.image_data, 
                edit_prompt, 
                edit_type
            )
        elif api_config.get('REPLICATE_API_TOKEN'):
            edited_data = _edit_with_replicate(
                original_image.image_data, 
                edit_prompt, 
                edit_type
            )
        else:
            raise Exception("No AI service configured for editing")
        
        # Update image record with edited data
        from django_services.image_service import ImageService
        service = ImageService()
        service.mark_image_processed(
            image_id=image_id,
            image_data=edited_data,
            metadata={
                'edit_type': edit_type,
                'original_image_id': original_image_id,
                'edited_at': str(timezone.now())
            }
        )
        
        logger.info(f"Successfully edited image {image_id}")
        
    except Exception as exc:
        logger.error(f"Failed to edit image {image_id}: {exc}")
        
        # Mark image as failed and refund credits
        try:
            from django_services.image_service import ImageService
            from django_services.credit_service import CreditService
            
            service = ImageService()
            service.mark_image_failed(image_id, str(exc))
            
            credit_service = CreditService()
            image = Image.objects.get(id=image_id)
            credit_service.refund_credits(
                user=image.user,
                operation_type='editing',
                reason=f"Image editing failed: {exc}"
            )
        except:
            pass
        
        # Retry task
        raise self.retry(exc=exc)


@shared_task(bind=True, max_retries=3, default_retry_delay=60)
def generate_mockup_task(self, mockup_id: int, image_id: int, product_type: str):
    """
    Generate product mockup from image
    
    Args:
        mockup_id: ID of the mockup record to update
        image_id: ID of the source image
        product_type: Type of product for mockup
    """
    try:
        mockup = ProductMockup.objects.get(id=mockup_id)
        image = Image.objects.get(id=image_id)
        
        # Generate mockup using appropriate service
        mockup_data = _generate_mockup(
            image.image_data, 
            product_type, 
            image.prompt
        )
        
        # Update mockup record
        from django_services.mockup_service import MockupService
        service = MockupService()
        service.mark_mockup_completed(
            mockup_id=mockup_id,
            mockup_data=mockup_data,
            metadata={'product_type': product_type}
        )
        
        logger.info(f"Successfully generated mockup {mockup_id}")
        
    except Exception as exc:
        logger.error(f"Failed to generate mockup {mockup_id}: {exc}")
        
        # Mark mockup as failed and refund credits
        try:
            from django_services.mockup_service import MockupService
            from django_services.credit_service import CreditService
            
            service = MockupService()
            service.mark_mockup_failed(mockup_id, str(exc))
            
            mockup = ProductMockup.objects.get(id=mockup_id)
            credit_service = CreditService()
            credit_service.refund_credits(
                user=mockup.user,
                operation_type='mockup',
                reason=f"Mockup generation failed: {exc}"
            )
        except:
            pass
        
        # Retry task
        raise self.retry(exc=exc)


def _generate_with_fal(prompt: str, aspect_ratio: str, style: str) -> bytes:
    """Generate image using FAL.ai service"""
    # TODO: Implement FAL.ai integration
    # This is a placeholder - the actual implementation would use the FAL.ai API
    raise NotImplementedError("FAL.ai integration not implemented in migration")


def _generate_with_replicate(prompt: str, aspect_ratio: str, style: str) -> bytes:
    """Generate image using Replicate service"""
    # TODO: Implement Replicate integration
    # This is a placeholder - the actual implementation would use the Replicate API
    raise NotImplementedError("Replicate integration not implemented in migration")


def _edit_with_fal(image_data: bytes, edit_prompt: str, edit_type: str) -> bytes:
    """Edit image using FAL.ai service"""
    # TODO: Implement FAL.ai editing integration
    raise NotImplementedError("FAL.ai editing not implemented in migration")


def _edit_with_replicate(image_data: bytes, edit_prompt: str, edit_type: str) -> bytes:
    """Edit image using Replicate service"""
    # TODO: Implement Replicate editing integration
    raise NotImplementedError("Replicate editing not implemented in migration")


def _generate_mockup(image_data: bytes, product_type: str, prompt: str) -> bytes:
    """Generate product mockup"""
    # TODO: Implement mockup generation
    # This would integrate with the existing mockup generation services
    raise NotImplementedError("Mockup generation not implemented in migration")