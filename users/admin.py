"""
Django admin configuration for Users app
"""

from django.contrib import admin
from django.contrib.auth.admin import UserAdmin
from .models import User, Session, RateLimit, ContentViolation, UserSuspension, UserQuery


@admin.register(User)
class CustomUserAdmin(UserAdmin):
    """Admin configuration for custom User model"""
    
    list_display = [
        'username', 'discord_id', 'subscription_tier', 'monthly_credits_used',
        'total_generations', 'is_staff', 'date_joined'
    ]
    list_filter = ['subscription_tier', 'is_staff', 'date_joined']
    search_fields = ['username', 'discord_id', 'email']
    
    fieldsets = UserAdmin.fieldsets + (
        ('AI Bot Settings', {
            'fields': (
                'discord_id', 'preferred_aspect_ratio', 'subscription_tier',
                'monthly_credits_used', 'monthly_credits_reset'
            )
        }),
        ('Engagement', {
            'fields': (
                'total_generations', 'daily_login_streak', 'longest_login_streak',
                'achievements_earned', 'first_generation_bonus'
            )
        }),
        ('Referrals', {
            'fields': (
                'referral_code', 'referred_by', 'referral_count', 'referral_bonus_credits'
            )
        }),
    )


@admin.register(Session)
class SessionAdmin(admin.ModelAdmin):
    """Admin configuration for Session model"""
    
    list_display = ['session_key', 'user', 'channel_id', 'is_active', 'created_at', 'expires_at']
    list_filter = ['is_active', 'created_at']
    search_fields = ['session_key', 'user__username', 'channel_id']
    readonly_fields = ['created_at', 'last_activity']


@admin.register(ContentViolation)
class ContentViolationAdmin(admin.ModelAdmin):
    """Admin configuration for ContentViolation model"""
    
    list_display = [
        'id', 'user', 'discord_user_id', 'violation_type', 'severity',
        'action_taken', 'created_at'
    ]
    list_filter = ['severity', 'violation_type', 'action_taken', 'created_at']
    search_fields = ['user__username', 'discord_user_id', 'prompt']
    readonly_fields = ['created_at', 'updated_at', 'prompt_hash']


@admin.register(UserSuspension)
class UserSuspensionAdmin(admin.ModelAdmin):
    """Admin configuration for UserSuspension model"""
    
    list_display = [
        'id', 'user', 'discord_user_id', 'suspension_type', 'suspension_reason',
        'suspended_at', 'suspended_until', 'is_active'
    ]
    list_filter = ['suspension_type', 'is_active', 'suspended_at']
    search_fields = ['user__username', 'discord_user_id', 'suspension_reason']
    readonly_fields = ['suspended_at', 'lifted_at']


@admin.register(UserQuery)
class UserQueryAdmin(admin.ModelAdmin):
    """Admin configuration for UserQuery model"""
    
    list_display = [
        'id', 'user', 'query_type', 'response_status', 'response_time_ms', 'created_at'
    ]
    list_filter = ['query_type', 'response_status', 'created_at']
    search_fields = ['user__username', 'query_text']
    readonly_fields = ['created_at']


@admin.register(RateLimit)
class RateLimitAdmin(admin.ModelAdmin):
    """Admin configuration for RateLimit model"""
    
    list_display = [
        'user', 'request_count', 'max_requests', 'is_blocked', 'last_request'
    ]
    list_filter = ['is_blocked', 'last_request']
    search_fields = ['user__username']
