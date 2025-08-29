"""
URL configuration for AI Image Generation API

Migrated from Flask routing to Django URLs with complete feature parity
"""

from django.urls import path, include
from rest_framework.routers import DefaultRouter
from . import views

# Create router for viewsets
router = DefaultRouter()
router.register(r'images', views.ImageViewSet, basename='image')
router.register(r'mockups', views.MockupViewSet, basename='mockup')

app_name = 'api'

urlpatterns = [
    # Health check
    path('health/', views.HealthCheckView.as_view(), name='health'),
    
    # Image generation and editing
    path('generate/', views.ImageGenerationView.as_view(), name='generate-image'),
    path('edit/', views.ImageEditView.as_view(), name='edit-image'),
    
    # Mockup generation
    path('mockup/', views.MockupGenerationView.as_view(), name='generate-mockup'),
    
    # Credit system
    path('credits/', views.CreditBalanceView.as_view(), name='credit-balance'),
    
    # Available product types
    path('product-types/', views.available_product_types, name='product-types'),
    
    # Include router URLs
    path('', include(router.urls)),
]