"""
Serializers for AI Image Generation API

Django REST Framework serializers for all models
"""

from rest_framework import serializers
from users.models import User, Session, UserQuery
from images.models import Image
from mockups.models import ProductMockup


class UserSerializer(serializers.ModelSerializer):
    class Meta:
        model = User
        fields = [
            'id', 'username', 'discord_id', 'preferred_aspect_ratio',
            'subscription_tier', 'monthly_credits_used', 'total_generations',
            'daily_login_streak', 'achievements_earned', 'referral_count',
            'date_joined', 'last_login'
        ]
        read_only_fields = ['id', 'date_joined', 'last_login', 'api_key']


class SessionSerializer(serializers.ModelSerializer):
    class Meta:
        model = Session
        fields = [
            'id', 'session_key', 'user', 'channel_id', 'is_active',
            'created_at', 'last_activity', 'expires_at', 'original_prompt',
            'generation_count', 'response_id'
        ]
        read_only_fields = ['id', 'created_at', 'last_activity']


class ImageSerializer(serializers.ModelSerializer):
    user_username = serializers.CharField(source='user.username', read_only=True)
    
    class Meta:
        model = Image
        fields = [
            'id', 'user', 'user_username', 'session', 'image_hash', 'prompt',
            'aspect_ratio', 'file_size', 'mime_type', 'image_metadata', 'style',
            'created_at', 'is_processed', 'processing_error',
            'woocommerce_product_id', 'woocommerce_sync_status'
        ]
        read_only_fields = [
            'id', 'image_hash', 'created_at', 'file_size', 'is_processed',
            'processing_error', 'woocommerce_product_id', 'woocommerce_sync_status'
        ]


class ImageGenerationRequestSerializer(serializers.Serializer):
    """Serializer for image generation requests"""
    prompt = serializers.CharField(max_length=2000)
    aspect_ratio = serializers.CharField(max_length=10, default='16:9')
    style = serializers.CharField(max_length=50, required=False, allow_blank=True)
    user_id = serializers.CharField(max_length=20, required=False)
    session_key = serializers.CharField(max_length=50, required=False)
    channel_id = serializers.CharField(max_length=20, default='api')


class ImageEditRequestSerializer(serializers.Serializer):
    """Serializer for image editing requests"""
    image_id = serializers.IntegerField()
    edit_prompt = serializers.CharField(max_length=2000)
    edit_type = serializers.ChoiceField(choices=[
        ('enhance', 'Enhance'),
        ('style_transfer', 'Style Transfer'),
        ('background_removal', 'Background Removal'),
        ('upscale', 'Upscale')
    ])
    user_id = serializers.CharField(max_length=20, required=False)


class ProductMockupSerializer(serializers.ModelSerializer):
    user_username = serializers.CharField(source='user.username', read_only=True)
    original_image_prompt = serializers.CharField(source='original_image.prompt', read_only=True)
    
    class Meta:
        model = ProductMockup
        fields = [
            'id', 'original_image', 'original_image_prompt', 'user', 'user_username',
            'product_type', 'mockup_prompt', 'mockup_image_hash', 'file_size',
            'created_at', 'generation_status', 'error_message',
            'woocommerce_product_id', 'woocommerce_sync_status'
        ]
        read_only_fields = [
            'id', 'mockup_image_hash', 'file_size', 'created_at',
            'generation_status', 'error_message', 'woocommerce_product_id',
            'woocommerce_sync_status'
        ]


class MockupGenerationRequestSerializer(serializers.Serializer):
    """Serializer for mockup generation requests"""
    image_id = serializers.IntegerField()
    product_types = serializers.ListField(
        child=serializers.CharField(max_length=50),
        min_length=1,
        max_length=13  # All available product types
    )
    user_id = serializers.CharField(max_length=20, required=False)


class UserQuerySerializer(serializers.ModelSerializer):
    class Meta:
        model = UserQuery
        fields = [
            'id', 'user', 'session', 'query_type', 'query_text', 'channel_id',
            'response_status', 'response_time_ms', 'error_message', 'created_at'
        ]
        read_only_fields = ['id', 'created_at']


class HealthCheckSerializer(serializers.Serializer):
    """Serializer for health check response"""
    status = serializers.CharField()
    timestamp = serializers.DateTimeField()
    version = serializers.CharField()
    database = serializers.CharField()
    queue_manager = serializers.CharField()


class CreditBalanceSerializer(serializers.Serializer):
    """Serializer for user credit balance"""
    user_id = serializers.CharField()
    subscription_tier = serializers.CharField()
    monthly_credits_used = serializers.IntegerField()
    monthly_credits_limit = serializers.IntegerField()
    credits_remaining = serializers.IntegerField()
    reset_date = serializers.DateTimeField()