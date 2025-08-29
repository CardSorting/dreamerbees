"""
Django Credit Service

Handles user credits and subscription management using Django patterns
"""

import logging
from datetime import datetime, timedelta
from django.conf import settings
from django.utils import timezone
from django.db import transaction
from users.models import User

logger = logging.getLogger('ai_image_api')


class CreditService:
    """Service for managing user credits and subscriptions"""
    
    def __init__(self):
        self.credit_settings = settings.CREDIT_SYSTEM_SETTINGS
        self.tiers = self.credit_settings['TIERS']
        
    def get_user_credit_info(self, user: User) -> dict:
        """
        Get complete credit information for a user
        
        Args:
            user: User to check credits for
            
        Returns:
            dict: Credit information
        """
        tier_config = self.tiers.get(user.subscription_tier, self.tiers['free'])
        
        return {
            'user_id': user.discord_id or str(user.id),
            'subscription_tier': user.subscription_tier,
            'monthly_credits_used': user.monthly_credits_used,
            'monthly_credits_limit': tier_config['monthly_credits'],
            'credits_remaining': max(0, tier_config['monthly_credits'] - user.monthly_credits_used),
            'reset_date': user.monthly_credits_reset,
            'costs': {
                'image_generation': tier_config['image_cost'],
                'image_editing': tier_config['editing_cost'],
                'mockup_generation': tier_config['mockup_cost']
            }
        }
    
    def check_and_deduct_credits(
        self, 
        user: User, 
        operation_type: str, 
        quantity: int = 1
    ) -> tuple[bool, str]:
        """
        Check if user has sufficient credits and deduct if available
        
        Args:
            user: User to deduct credits from
            operation_type: Type of operation (image, editing, mockup)
            quantity: Number of operations
            
        Returns:
            tuple: (success: bool, message: str)
        """
        # Reset credits if needed
        self._reset_monthly_credits_if_needed(user)
        
        tier_config = self.tiers.get(user.subscription_tier, self.tiers['free'])
        
        # Determine cost per operation
        cost_per_op = {
            'image': tier_config['image_cost'],
            'editing': tier_config['editing_cost'],
            'mockup': tier_config['mockup_cost']
        }.get(operation_type, 1)
        
        total_cost = cost_per_op * quantity
        credits_remaining = tier_config['monthly_credits'] - user.monthly_credits_used
        
        if credits_remaining < total_cost:
            return False, f"Insufficient credits. Need {total_cost}, have {credits_remaining}"
        
        # Deduct credits atomically
        with transaction.atomic():
            user.monthly_credits_used += total_cost
            user.save()
            
        logger.info(f"Deducted {total_cost} credits from user {user.id} for {operation_type}")
        return True, f"Deducted {total_cost} credits"
    
    def refund_credits(
        self, 
        user: User, 
        operation_type: str, 
        quantity: int = 1,
        reason: str = "Operation failed"
    ):
        """
        Refund credits to user
        
        Args:
            user: User to refund credits to
            operation_type: Type of operation to refund
            quantity: Number of operations to refund
            reason: Reason for refund
        """
        if not self.credit_settings['REFUND_ON_ERROR']:
            return
            
        tier_config = self.tiers.get(user.subscription_tier, self.tiers['free'])
        
        cost_per_op = {
            'image': tier_config['image_cost'],
            'editing': tier_config['editing_cost'],
            'mockup': tier_config['mockup_cost']
        }.get(operation_type, 1)
        
        refund_amount = cost_per_op * quantity
        
        with transaction.atomic():
            user.monthly_credits_used = max(0, user.monthly_credits_used - refund_amount)
            user.save()
            
        logger.info(f"Refunded {refund_amount} credits to user {user.id}: {reason}")
    
    def _reset_monthly_credits_if_needed(self, user: User):
        """Reset monthly credits if the reset period has passed"""
        now = timezone.now()
        
        # Check if we need to reset (monthly cycle)
        if user.monthly_credits_reset <= now:
            # Calculate next reset date (1 month from now)
            next_reset = now.replace(day=1)
            if next_reset.month == 12:
                next_reset = next_reset.replace(year=next_reset.year + 1, month=1)
            else:
                next_reset = next_reset.replace(month=next_reset.month + 1)
            
            with transaction.atomic():
                user.monthly_credits_used = 0
                user.monthly_credits_reset = next_reset
                user.save()
                
            logger.info(f"Reset monthly credits for user {user.id}")
    
    def upgrade_user_tier(self, user: User, new_tier: str) -> bool:
        """
        Upgrade user's subscription tier
        
        Args:
            user: User to upgrade
            new_tier: New subscription tier
            
        Returns:
            bool: Success status
        """
        if new_tier not in self.tiers:
            logger.error(f"Invalid tier: {new_tier}")
            return False
            
        user.subscription_tier = new_tier
        user.save()
        
        logger.info(f"Upgraded user {user.id} to {new_tier}")
        return True
    
    def get_tier_info(self, tier_name: str) -> dict:
        """Get information about a specific tier"""
        return self.tiers.get(tier_name, self.tiers['free']).copy()
    
    def get_all_tiers(self) -> dict:
        """Get information about all available tiers"""
        return self.tiers.copy()