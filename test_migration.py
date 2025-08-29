#!/usr/bin/env python
"""
Quick test script to verify Django migration

Tests basic functionality of the migrated system
"""

import os
import sys
import django
from django.conf import settings

# Setup Django
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'ai_image_api.settings')
django.setup()

from django.test import TestCase
from django.contrib.auth import get_user_model
from images.models import Image
from mockups.models import ProductMockup
from users.models import ContentViolation, UserSuspension
from django_services.credit_service import CreditService
from django_services.content_safety_service import ContentSafetyService

User = get_user_model()

def test_basic_functionality():
    """Test basic model creation and service functionality"""
    print("🧪 Testing Django Migration...")
    
    # Test 1: User creation
    print("✓ Testing User model...")
    user = User.objects.create_user(
        username='testuser',
        discord_id='12345',
        subscription_tier='free'
    )
    assert user.subscription_tier == 'free'
    assert user.discord_id == '12345'
    print("  ✅ User model works")
    
    # Test 2: Image creation
    print("✓ Testing Image model...")
    image = Image.objects.create(
        user=user,
        prompt="A beautiful sunset",
        image_hash="abcd1234",
        aspect_ratio="16:9"
    )
    assert image.prompt == "A beautiful sunset"
    assert image.user == user
    print("  ✅ Image model works")
    
    # Test 3: Mockup creation
    print("✓ Testing ProductMockup model...")
    mockup = ProductMockup.objects.create(
        original_image=image,
        user=user,
        product_type="shirt",
        mockup_image_hash="efgh5678"
    )
    assert mockup.product_type == "shirt"
    assert mockup.original_image == image
    print("  ✅ ProductMockup model works")
    
    # Test 4: Credit Service
    print("✓ Testing CreditService...")
    credit_service = CreditService()
    credit_info = credit_service.get_user_credit_info(user)
    assert credit_info['subscription_tier'] == 'free'
    assert credit_info['monthly_credits_limit'] == 10
    print("  ✅ CreditService works")
    
    # Test 5: Content Safety Service
    print("✓ Testing ContentSafetyService...")
    safety_service = ContentSafetyService()
    is_safe, reason, details = safety_service.check_content_safety(user, "A beautiful sunset")
    assert is_safe == True
    print("  ✅ ContentSafetyService works")
    
    # Test 6: Settings access
    print("✓ Testing Settings...")
    assert hasattr(settings, 'API_CONFIG')
    assert hasattr(settings, 'AVAILABLE_PRODUCT_TYPES')
    assert hasattr(settings, 'CREDIT_SYSTEM_SETTINGS')
    print("  ✅ Settings work")
    
    print("\n🎉 All basic tests passed! Migration appears successful.")
    print("📋 Next steps:")
    print("   1. Install dependencies: pip install -r requirements_django.txt")
    print("   2. Set up environment: cp env_django.example .env")
    print("   3. Initialize database: python manage.py init_database")
    print("   4. Run server: python run_django.py")
    
    # Cleanup
    mockup.delete()
    image.delete()  
    user.delete()

if __name__ == '__main__':
    try:
        test_basic_functionality()
    except Exception as e:
        print(f"❌ Test failed: {e}")
        sys.exit(1)