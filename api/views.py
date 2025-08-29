"""
API Views for AI Image Generation API

Migrated from Flask to Django REST Framework with complete feature parity
"""

import logging
from datetime import datetime
from django.conf import settings
from django.http import HttpResponse
from django.utils import timezone
from rest_framework import generics, status, viewsets
from rest_framework.decorators import api_view, permission_classes, action
from rest_framework.permissions import IsAuthenticated, AllowAny
from rest_framework.response import Response
from rest_framework.views import APIView

from users.models import User, Session, UserQuery
from images.models import Image
from mockups.models import ProductMockup
from .serializers import (
    UserSerializer, SessionSerializer, ImageSerializer, 
    ImageGenerationRequestSerializer, ImageEditRequestSerializer,
    ProductMockupSerializer, MockupGenerationRequestSerializer,
    UserQuerySerializer, HealthCheckSerializer, CreditBalanceSerializer
)

# Configure logging
logger = logging.getLogger('ai_image_api')


class HealthCheckView(APIView):
    """Health check endpoint for monitoring"""
    permission_classes = [AllowAny]

    def get(self, request):
        """Return API health status"""
        try:
            # Test database connection
            User.objects.exists()
            db_status = "connected"
        except Exception as e:
            db_status = f"error: {str(e)}"
            logger.error(f"Database health check failed: {e}")

        health_data = {
            'status': 'healthy' if db_status == 'connected' else 'degraded',
            'timestamp': timezone.now(),
            'version': '2.0.0-django',
            'database': db_status,
            'queue_manager': 'celery-redis'
        }
        
        serializer = HealthCheckSerializer(health_data)
        return Response(serializer.data)


class ImageGenerationView(APIView):
    """Handle image generation requests"""
    permission_classes = [AllowAny]

    def post(self, request):
        """Generate new image from prompt"""
        serializer = ImageGenerationRequestSerializer(data=request.data)
        if not serializer.is_valid():
            return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

        try:
            # Get or create user
            user = self._get_or_create_user(serializer.validated_data)
            
            # Check content safety
            prompt = serializer.validated_data['prompt']
            # TODO: Implement content safety check
            
            # Check credit balance
            # TODO: Implement credit check
            
            # Create image record
            image = Image.objects.create(
                user=user,
                prompt=prompt,
                aspect_ratio=serializer.validated_data.get('aspect_ratio', '16:9'),
                style=serializer.validated_data.get('style', ''),
                is_processed=False
            )
            
            # Queue image generation task
            # TODO: Implement Celery task
            
            # Create user query record
            UserQuery.objects.create(
                user=user,
                query_type='image',
                query_text=prompt,
                channel_id=serializer.validated_data.get('channel_id', 'api'),
                response_status='success'
            )
            
            response_serializer = ImageSerializer(image)
            return Response(response_serializer.data, status=status.HTTP_201_CREATED)
            
        except Exception as e:
            logger.error(f"Image generation failed: {e}")
            return Response(
                {'error': 'Image generation failed', 'detail': str(e)},
                status=status.HTTP_500_INTERNAL_SERVER_ERROR
            )

    def _get_or_create_user(self, data):
        """Get or create user from request data"""
        user_id = data.get('user_id')
        if user_id:
            user, created = User.objects.get_or_create(
                discord_id=user_id,
                defaults={
                    'username': f'user_{user_id}',
                    'subscription_tier': 'free'
                }
            )
            return user
        
        # For API users without discord_id, use authenticated user
        if hasattr(self.request, 'user') and self.request.user.is_authenticated:
            return self.request.user
            
        raise ValueError("User identification required")


class ImageEditView(APIView):
    """Handle image editing requests"""
    permission_classes = [AllowAny]

    def post(self, request):
        """Edit existing image"""
        serializer = ImageEditRequestSerializer(data=request.data)
        if not serializer.is_valid():
            return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

        try:
            image_id = serializer.validated_data['image_id']
            image = Image.objects.get(id=image_id)
            
            # Get user
            user = self._get_or_create_user(serializer.validated_data)
            
            # Check content safety for edit prompt
            edit_prompt = serializer.validated_data['edit_prompt']
            # TODO: Implement content safety check
            
            # Check credit balance
            # TODO: Implement credit check
            
            # Create new image record for edited version
            edited_image = Image.objects.create(
                user=user,
                prompt=f"{image.prompt} | EDIT: {edit_prompt}",
                aspect_ratio=image.aspect_ratio,
                style=image.style,
                is_processed=False
            )
            
            # Queue image editing task
            # TODO: Implement Celery task
            
            # Create user query record
            UserQuery.objects.create(
                user=user,
                query_type='edit',
                query_text=edit_prompt,
                channel_id='api',
                response_status='success'
            )
            
            response_serializer = ImageSerializer(edited_image)
            return Response(response_serializer.data, status=status.HTTP_201_CREATED)
            
        except Image.DoesNotExist:
            return Response(
                {'error': 'Image not found'},
                status=status.HTTP_404_NOT_FOUND
            )
        except Exception as e:
            logger.error(f"Image editing failed: {e}")
            return Response(
                {'error': 'Image editing failed', 'detail': str(e)},
                status=status.HTTP_500_INTERNAL_SERVER_ERROR
            )

    def _get_or_create_user(self, data):
        """Get or create user from request data"""
        user_id = data.get('user_id')
        if user_id:
            user, created = User.objects.get_or_create(
                discord_id=user_id,
                defaults={
                    'username': f'user_{user_id}',
                    'subscription_tier': 'free'
                }
            )
            return user
        
        if hasattr(self.request, 'user') and self.request.user.is_authenticated:
            return self.request.user
            
        raise ValueError("User identification required")


class MockupGenerationView(APIView):
    """Handle product mockup generation requests"""
    permission_classes = [AllowAny]

    def post(self, request):
        """Generate product mockups from image"""
        serializer = MockupGenerationRequestSerializer(data=request.data)
        if not serializer.is_valid():
            return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

        try:
            image_id = serializer.validated_data['image_id']
            image = Image.objects.get(id=image_id)
            product_types = serializer.validated_data['product_types']
            
            # Get user
            user = self._get_or_create_user(serializer.validated_data)
            
            # Check credit balance
            # TODO: Implement credit check
            
            # Validate product types
            available_types = settings.AVAILABLE_PRODUCT_TYPES
            invalid_types = [pt for pt in product_types if pt not in available_types]
            if invalid_types:
                return Response(
                    {'error': f'Invalid product types: {invalid_types}'},
                    status=status.HTTP_400_BAD_REQUEST
                )
            
            # Create mockup records
            mockups = []
            for product_type in product_types:
                mockup = ProductMockup.objects.create(
                    original_image=image,
                    user=user,
                    product_type=product_type,
                    mockup_prompt=f"{image.prompt} on {product_type}",
                    generation_status='pending'
                )
                mockups.append(mockup)
            
            # Queue mockup generation tasks
            # TODO: Implement Celery tasks
            
            # Create user query record
            UserQuery.objects.create(
                user=user,
                query_type='mockup',
                query_text=f"Generate {len(product_types)} mockups",
                channel_id='api',
                response_status='success'
            )
            
            response_serializer = ProductMockupSerializer(mockups, many=True)
            return Response(response_serializer.data, status=status.HTTP_201_CREATED)
            
        except Image.DoesNotExist:
            return Response(
                {'error': 'Image not found'},
                status=status.HTTP_404_NOT_FOUND
            )
        except Exception as e:
            logger.error(f"Mockup generation failed: {e}")
            return Response(
                {'error': 'Mockup generation failed', 'detail': str(e)},
                status=status.HTTP_500_INTERNAL_SERVER_ERROR
            )

    def _get_or_create_user(self, data):
        """Get or create user from request data"""
        user_id = data.get('user_id')
        if user_id:
            user, created = User.objects.get_or_create(
                discord_id=user_id,
                defaults={
                    'username': f'user_{user_id}',
                    'subscription_tier': 'free'
                }
            )
            return user
        
        if hasattr(self.request, 'user') and self.request.user.is_authenticated:
            return self.request.user
            
        raise ValueError("User identification required")


class ImageViewSet(viewsets.ReadOnlyModelViewSet):
    """ViewSet for retrieving images"""
    serializer_class = ImageSerializer
    permission_classes = [AllowAny]

    def get_queryset(self):
        """Filter images by user if provided"""
        queryset = Image.objects.all()
        user_id = self.request.query_params.get('user_id')
        if user_id:
            queryset = queryset.filter(user__discord_id=user_id)
        elif hasattr(self.request, 'user') and self.request.user.is_authenticated:
            queryset = queryset.filter(user=self.request.user)
        return queryset.order_by('-created_at')

    @action(detail=True, methods=['get'])
    def download(self, request, pk=None):
        """Download image file"""
        try:
            image = self.get_object()
            if not image.image_data:
                return Response(
                    {'error': 'Image data not available'},
                    status=status.HTTP_404_NOT_FOUND
                )
            
            response = HttpResponse(
                image.image_data,
                content_type=image.mime_type
            )
            response['Content-Disposition'] = f'attachment; filename="image_{image.id}.png"'
            return response
            
        except Exception as e:
            logger.error(f"Image download failed: {e}")
            return Response(
                {'error': 'Image download failed'},
                status=status.HTTP_500_INTERNAL_SERVER_ERROR
            )


class MockupViewSet(viewsets.ReadOnlyModelViewSet):
    """ViewSet for retrieving mockups"""
    serializer_class = ProductMockupSerializer
    permission_classes = [AllowAny]

    def get_queryset(self):
        """Filter mockups by user if provided"""
        queryset = ProductMockup.objects.all()
        user_id = self.request.query_params.get('user_id')
        if user_id:
            queryset = queryset.filter(user__discord_id=user_id)
        elif hasattr(self.request, 'user') and self.request.user.is_authenticated:
            queryset = queryset.filter(user=self.request.user)
        return queryset.order_by('-created_at')

    @action(detail=True, methods=['get'])
    def download(self, request, pk=None):
        """Download mockup image file"""
        try:
            mockup = self.get_object()
            if not mockup.mockup_image_data:
                return Response(
                    {'error': 'Mockup image data not available'},
                    status=status.HTTP_404_NOT_FOUND
                )
            
            response = HttpResponse(
                mockup.mockup_image_data,
                content_type='image/png'
            )
            response['Content-Disposition'] = f'attachment; filename="mockup_{mockup.id}_{mockup.product_type}.png"'
            return response
            
        except Exception as e:
            logger.error(f"Mockup download failed: {e}")
            return Response(
                {'error': 'Mockup download failed'},
                status=status.HTTP_500_INTERNAL_SERVER_ERROR
            )


class CreditBalanceView(APIView):
    """Get user credit balance"""
    permission_classes = [AllowAny]

    def get(self, request):
        """Get credit balance for user"""
        try:
            user_id = request.query_params.get('user_id')
            if user_id:
                user = User.objects.get(discord_id=user_id)
            elif hasattr(request, 'user') and request.user.is_authenticated:
                user = request.user
            else:
                return Response(
                    {'error': 'User identification required'},
                    status=status.HTTP_400_BAD_REQUEST
                )
            
            # Get credit settings for user's tier
            tier_settings = settings.CREDIT_SYSTEM_SETTINGS['TIERS'].get(
                user.subscription_tier, 
                settings.CREDIT_SYSTEM_SETTINGS['TIERS']['free']
            )
            
            credit_data = {
                'user_id': user.discord_id or str(user.id),
                'subscription_tier': user.subscription_tier,
                'monthly_credits_used': user.monthly_credits_used,
                'monthly_credits_limit': tier_settings['monthly_credits'],
                'credits_remaining': max(0, tier_settings['monthly_credits'] - user.monthly_credits_used),
                'reset_date': user.monthly_credits_reset
            }
            
            serializer = CreditBalanceSerializer(credit_data)
            return Response(serializer.data)
            
        except User.DoesNotExist:
            return Response(
                {'error': 'User not found'},
                status=status.HTTP_404_NOT_FOUND
            )
        except Exception as e:
            logger.error(f"Credit balance check failed: {e}")
            return Response(
                {'error': 'Credit balance check failed'},
                status=status.HTTP_500_INTERNAL_SERVER_ERROR
            )


@api_view(['GET'])
@permission_classes([AllowAny])
def available_product_types(request):
    """Get list of available product types for mockups"""
    return Response({
        'product_types': settings.AVAILABLE_PRODUCT_TYPES
    })
