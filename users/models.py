"""
User models for AI Image Generation API

Migrated from Flask SQLAlchemy to Django ORM with complete feature parity
"""

from django.contrib.auth.models import AbstractUser
from django.db import models
from django.utils import timezone
import uuid


class User(AbstractUser):
    """Extended user model with AI Image Generation features"""
    
    # Discord/API integration
    discord_id = models.CharField(max_length=20, unique=True, null=True, blank=True, db_index=True)
    
    # User preferences
    preferred_aspect_ratio = models.CharField(max_length=10, default='16:9')
    rate_limit_count = models.IntegerField(default=0)
    rate_limit_reset = models.DateTimeField(default=timezone.now)
    
    # Monthly subscription credits
    monthly_credits_used = models.IntegerField(default=0)
    monthly_credits_reset = models.DateTimeField(default=timezone.now)
    
    # Free tier sticker usage tracking
    free_stickers_used_this_month = models.IntegerField(default=0)
    free_stickers_reset = models.DateTimeField(default=timezone.now)
    
    # Weekly bonus tracking for new users
    weekly_bonus_claimed_count = models.IntegerField(default=0)
    last_weekly_bonus_claim = models.DateTimeField(null=True, blank=True)
    
    # Daily engagement tracking
    daily_login_streak = models.IntegerField(default=0)
    longest_login_streak = models.IntegerField(default=0)
    last_daily_bonus = models.DateTimeField(null=True, blank=True)
    total_generations = models.IntegerField(default=0)
    
    # Achievement tracking
    achievements_earned = models.JSONField(default=list)
    first_generation_bonus = models.BooleanField(default=False)
    
    # Referral system
    referred_by = models.CharField(max_length=20, null=True, blank=True)
    referral_count = models.IntegerField(default=0)
    referral_bonus_credits = models.IntegerField(default=0)
    referral_code = models.CharField(max_length=10, unique=True, null=True, blank=True)
    
    # Subscription tier
    TIER_CHOICES = [
        ('free', 'Free'),
        ('supporter', 'Supporter'),
        ('supporter_plus', 'Supporter Plus'),
        ('super_supporter', 'Super Supporter'),
    ]
    subscription_tier = models.CharField(max_length=20, choices=TIER_CHOICES, default='free')
    
    # API Access
    api_key = models.UUIDField(default=uuid.uuid4, unique=True)
    api_key_created_at = models.DateTimeField(auto_now_add=True)
    
    class Meta:
        db_table = 'users'
        
    def __str__(self):
        return f'{self.username}:{self.discord_id or self.id}'


class Session(models.Model):
    """Session model for persistent user sessions"""
    
    id = models.AutoField(primary_key=True)
    session_key = models.CharField(max_length=50, unique=True, db_index=True)
    user = models.ForeignKey(User, on_delete=models.CASCADE)
    channel_id = models.CharField(max_length=20, db_index=True)
    
    # Session state
    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)
    last_activity = models.DateTimeField(auto_now=True)
    expires_at = models.DateTimeField()
    
    # Session data
    original_prompt = models.TextField(blank=True)
    generation_count = models.IntegerField(default=0)
    
    # AI service data
    response_id = models.CharField(max_length=100, blank=True)
    conversation_context = models.JSONField(null=True, blank=True)
    
    class Meta:
        db_table = 'sessions'
        
    def __str__(self):
        return f'Session {self.session_key}'
    
    @property
    def is_expired(self):
        return timezone.now() > self.expires_at


class RateLimit(models.Model):
    """Rate limiting data for users"""
    
    user = models.OneToOneField(User, on_delete=models.CASCADE, primary_key=True)
    
    # Rate limiting
    request_count = models.IntegerField(default=0)
    window_start = models.DateTimeField(default=timezone.now)
    window_duration_minutes = models.IntegerField(default=10)
    max_requests = models.IntegerField(default=3)
    
    # Status
    is_blocked = models.BooleanField(default=False)
    blocked_until = models.DateTimeField(null=True, blank=True)
    last_request = models.DateTimeField(default=timezone.now)
    
    class Meta:
        db_table = 'rate_limits'
        
    def __str__(self):
        return f'RateLimit {self.user.username}:{self.request_count}/{self.max_requests}'


class ContentViolation(models.Model):
    """Content safety violations for persistent tracking and enforcement"""
    
    SEVERITY_CHOICES = [
        ('minor', 'Minor'),
        ('moderate', 'Moderate'), 
        ('severe', 'Severe'),
        ('critical', 'Critical'),
    ]
    
    ACTION_CHOICES = [
        ('warning', 'Warning'),
        ('suspension', 'Suspension'),
        ('ban', 'Ban'),
    ]
    
    APPEAL_STATUS_CHOICES = [
        ('pending', 'Pending'),
        ('approved', 'Approved'),
        ('denied', 'Denied'),
    ]
    
    user = models.ForeignKey(User, on_delete=models.CASCADE)
    
    # Violation details
    discord_user_id = models.CharField(max_length=20, db_index=True)
    prompt = models.TextField()
    prompt_hash = models.CharField(max_length=64, db_index=True)
    
    # Violation analysis
    violation_type = models.CharField(max_length=50)
    severity = models.CharField(max_length=20, choices=SEVERITY_CHOICES)
    severity_score = models.IntegerField()
    confidence = models.IntegerField()
    
    # Detection details
    threat_categories = models.JSONField(null=True, blank=True)
    reinforced_threats = models.JSONField(null=True, blank=True)
    analysis_summary = models.JSONField(null=True, blank=True)
    
    # Enforcement tracking
    action_taken = models.CharField(max_length=20, choices=ACTION_CHOICES, default='warning')
    is_appealed = models.BooleanField(default=False)
    appeal_status = models.CharField(max_length=20, choices=APPEAL_STATUS_CHOICES, null=True, blank=True)
    appeal_notes = models.TextField(blank=True)
    
    # Timestamps
    created_at = models.DateTimeField(auto_now_add=True, db_index=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        db_table = 'content_violations'
        
    def __str__(self):
        return f'ContentViolation {self.id}:{self.discord_user_id}:{self.violation_type}'


class UserSuspension(models.Model):
    """User suspension tracking for content safety enforcement"""
    
    SUSPENSION_TYPE_CHOICES = [
        ('temporary', 'Temporary'),
        ('permanent', 'Permanent'),
    ]
    
    user = models.ForeignKey(User, on_delete=models.CASCADE)
    
    # Suspension details
    discord_user_id = models.CharField(max_length=20, db_index=True)
    suspension_type = models.CharField(max_length=20, choices=SUSPENSION_TYPE_CHOICES)
    suspension_reason = models.CharField(max_length=100)
    
    # Violation history
    total_violations = models.IntegerField()
    severe_violations = models.IntegerField(default=0)
    critical_violations = models.IntegerField(default=0)
    violation_ids = models.JSONField(null=True, blank=True)
    
    # Timing
    suspended_at = models.DateTimeField(auto_now_add=True)
    suspended_until = models.DateTimeField(null=True, blank=True)
    lifted_at = models.DateTimeField(null=True, blank=True)
    
    # Status
    is_active = models.BooleanField(default=True)
    lifted_by = models.CharField(max_length=20, null=True, blank=True)
    lift_reason = models.TextField(blank=True)
    
    class Meta:
        db_table = 'user_suspensions'
        
    def __str__(self):
        return f'UserSuspension {self.id}:{self.discord_user_id}:{self.suspension_type}'
    
    @property
    def is_expired(self):
        """Check if temporary suspension has expired"""
        if self.suspension_type == 'permanent':
            return False
        if self.suspended_until is None:
            return False
        return timezone.now() > self.suspended_until


class UserQuery(models.Model):
    """Track user queries and interactions for analytics"""
    
    QUERY_TYPE_CHOICES = [
        ('image', 'Image Generation'),
        ('edit', 'Image Editing'),
        ('mockup', 'Product Mockup'),
        ('help', 'Help'),
    ]
    
    RESPONSE_STATUS_CHOICES = [
        ('success', 'Success'),
        ('error', 'Error'),
        ('rate_limited', 'Rate Limited'),
    ]
    
    user = models.ForeignKey(User, on_delete=models.CASCADE)
    session = models.ForeignKey(Session, on_delete=models.SET_NULL, null=True, blank=True)
    
    # Query details
    query_type = models.CharField(max_length=20, choices=QUERY_TYPE_CHOICES)
    query_text = models.TextField(blank=True)
    channel_id = models.CharField(max_length=20)
    
    # Response details
    response_status = models.CharField(max_length=20, choices=RESPONSE_STATUS_CHOICES, default='success')
    response_time_ms = models.IntegerField(null=True, blank=True)
    error_message = models.TextField(blank=True)
    
    # Timestamp
    created_at = models.DateTimeField(auto_now_add=True)
    
    class Meta:
        db_table = 'user_queries'
        
    def __str__(self):
        return f'UserQuery {self.id}:{self.query_type}'
