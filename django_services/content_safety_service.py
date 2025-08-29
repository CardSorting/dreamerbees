"""
Django Content Safety Service

Handles content moderation using Django patterns
"""

import logging
import hashlib
from typing import Dict, Any, Tuple
from django.conf import settings
from django.utils import timezone
from users.models import User, ContentViolation, UserSuspension

logger = logging.getLogger('ai_image_api')


class ContentSafetyService:
    """Service for content safety and moderation"""
    
    def __init__(self):
        self.settings = settings.CONTENT_SAFETY_SETTINGS
        
    def check_content_safety(self, user: User, prompt: str) -> Tuple[bool, str, Dict[str, Any]]:
        """
        Check if content is safe for processing
        
        Args:
            user: User submitting the content
            prompt: Text prompt to check
            
        Returns:
            tuple: (is_safe: bool, reason: str, details: dict)
        """
        # Check if user is suspended
        if self.is_user_suspended(user):
            return False, "User is currently suspended", {}
        
        # Basic profanity check (placeholder)
        # TODO: Integrate with the existing content safety system
        if self._contains_basic_violations(prompt):
            self.record_violation(
                user=user,
                prompt=prompt,
                violation_type="profanity",
                severity="minor",
                confidence=90
            )
            return False, "Content contains inappropriate language", {}
        
        return True, "Content approved", {}
    
    def record_violation(
        self, 
        user: User, 
        prompt: str, 
        violation_type: str,
        severity: str,
        confidence: int,
        details: Dict[str, Any] = None
    ):
        """Record a content violation"""
        prompt_hash = hashlib.sha256(prompt.encode()).hexdigest()
        
        # Check if this exact violation already exists
        if ContentViolation.objects.filter(
            user=user,
            prompt_hash=prompt_hash
        ).exists():
            return  # Don't duplicate violations
        
        severity_score = {
            'minor': 2,
            'moderate': 5,
            'severe': 8,
            'critical': 10
        }.get(severity, 2)
        
        violation = ContentViolation.objects.create(
            user=user,
            discord_user_id=user.discord_id or str(user.id),
            prompt=prompt,
            prompt_hash=prompt_hash,
            violation_type=violation_type,
            severity=severity,
            severity_score=severity_score,
            confidence=confidence,
            analysis_summary=details or {}
        )
        
        logger.warning(f"Recorded content violation {violation.id} for user {user.id}")
        
        # Check if user should be suspended
        if self.settings['AUTO_SUSPEND_ON_VIOLATIONS']:
            self.check_and_suspend_user(user)
    
    def check_and_suspend_user(self, user: User):
        """Check if user should be suspended based on violations"""
        # Count recent violations
        recent_violations = ContentViolation.objects.filter(
            user=user,
            created_at__gte=timezone.now() - timezone.timedelta(days=30)
        )
        
        violation_counts = {
            'total': recent_violations.count(),
            'severe': recent_violations.filter(severity='severe').count(),
            'critical': recent_violations.filter(severity='critical').count()
        }
        
        should_suspend = False
        suspension_reason = None
        suspension_type = 'temporary'
        
        if violation_counts['critical'] >= self.settings['VIOLATION_THRESHOLD_CRITICAL']:
            should_suspend = True
            suspension_reason = "critical_violations"
            suspension_type = 'permanent'
        elif violation_counts['severe'] >= self.settings['VIOLATION_THRESHOLD_SEVERE']:
            should_suspend = True
            suspension_reason = "severe_violations"
        elif violation_counts['total'] >= self.settings['VIOLATION_THRESHOLD_MINOR']:
            should_suspend = True
            suspension_reason = "violation_count"
        
        if should_suspend:
            self.suspend_user(user, suspension_type, suspension_reason, violation_counts)
    
    def suspend_user(
        self, 
        user: User, 
        suspension_type: str, 
        reason: str,
        violation_counts: Dict[str, int]
    ):
        """Suspend a user"""
        # Check if already suspended
        if self.is_user_suspended(user):
            return
        
        suspended_until = None
        if suspension_type == 'temporary':
            suspended_until = timezone.now() + timezone.timedelta(days=7)
        
        suspension = UserSuspension.objects.create(
            user=user,
            discord_user_id=user.discord_id or str(user.id),
            suspension_type=suspension_type,
            suspension_reason=reason,
            total_violations=violation_counts['total'],
            severe_violations=violation_counts['severe'],
            critical_violations=violation_counts['critical'],
            suspended_until=suspended_until
        )
        
        logger.warning(f"Suspended user {user.id}: {suspension_type} - {reason}")
    
    def is_user_suspended(self, user: User) -> bool:
        """Check if user is currently suspended"""
        active_suspensions = UserSuspension.objects.filter(
            user=user,
            is_active=True
        )
        
        for suspension in active_suspensions:
            # Check if temporary suspension has expired
            if not suspension.is_expired:
                return True
            else:
                # Mark expired suspension as inactive
                suspension.is_active = False
                suspension.save()
        
        return False
    
    def _contains_basic_violations(self, prompt: str) -> bool:
        """Basic content violation check (placeholder)"""
        # This is a simple placeholder - the real implementation would
        # use the existing content safety system from the Flask app
        basic_violations = [
            'hate', 'violence', 'illegal', 'harmful'
        ]
        
        prompt_lower = prompt.lower()
        return any(word in prompt_lower for word in basic_violations)