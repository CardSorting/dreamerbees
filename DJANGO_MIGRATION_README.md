# Django Migration Guide

This document outlines the migration from Flask to Django for the AI Image Generation API.

## Architecture Changes

### Framework Migration
- **From**: Flask + SQLAlchemy + Custom Queue System
- **To**: Django + Django REST Framework + Celery + Redis

### Key Benefits
- **Batteries Included**: Django provides admin interface, ORM, authentication out of the box
- **Opinionated Structure**: Clear separation of concerns with apps and models
- **Production Ready**: Built-in security features, scalability patterns
- **Ecosystem**: Rich ecosystem of Django packages and extensions

## Project Structure

```
ai_image_api/          # Main Django project
├── settings.py        # Django settings (replaces api_config.py)
├── urls.py           # URL routing
├── celery.py         # Celery configuration
├── wsgi.py           # WSGI application
└── asgi.py           # ASGI application (for async features)

api/                   # Main API app
├── views.py          # API endpoints (replaces Flask routes)
├── serializers.py    # Data serialization
└── urls.py           # API URL patterns

users/                 # User management app
├── models.py         # User, Session, ContentViolation models
├── admin.py          # Django admin configuration
└── management/       # Custom management commands

images/                # Image handling app
├── models.py         # Image model
└── admin.py          # Image admin interface

mockups/               # Product mockup app
├── models.py         # ProductMockup model
└── admin.py          # Mockup admin interface

django_services/       # Service layer
├── image_service.py   # Image generation service
├── mockup_service.py  # Mockup generation service
├── credit_service.py  # Credit management service
├── content_safety_service.py  # Content safety service
└── tasks.py          # Celery background tasks
```

## Database Migration

### Models Migration
All SQLAlchemy models have been migrated to Django ORM:

- `User` → Extended Django User model with custom fields
- `Image` → Django Image model
- `ProductMockup` → Django ProductMockup model
- `Session` → Django Session model
- `ContentViolation` → Django ContentViolation model
- `UserSuspension` → Django UserSuspension model

### Key Changes
- Foreign keys use Django's ForeignKey relationships
- JSON fields use Django's JSONField
- Automatic timestamps with `auto_now` and `auto_now_add`
- Choices defined as model constants

## API Migration

### Endpoint Mapping
All Flask routes have been converted to Django REST Framework views:

| Flask Route | Django Endpoint | View Class |
|-------------|-----------------|------------|
| `/api/health` | `/api/health/` | `HealthCheckView` |
| `/api/generate` | `/api/generate/` | `ImageGenerationView` |
| `/api/edit` | `/api/edit/` | `ImageEditView` |
| `/api/mockup` | `/api/mockup/` | `MockupGenerationView` |
| `/api/images` | `/api/images/` | `ImageViewSet` |
| `/api/mockups` | `/api/mockups/` | `MockupViewSet` |
| `/api/credits` | `/api/credits/` | `CreditBalanceView` |

### Authentication
- Replaced custom API key system with `django-rest-framework-api-key`
- Maintains backward compatibility with `X-API-Key` header
- Added support for Django session authentication

## Queue System Migration

### From Flask Custom Queue to Celery
- **Before**: Custom UnifiedJobQueue with threading
- **After**: Celery with Redis backend

### Task Types
- `generate_image_task` - Image generation
- `edit_image_task` - Image editing  
- `generate_mockup_task` - Product mockup generation

## Configuration Migration

### Settings
- Flask config → Django settings with `django-environ`
- Environment variables remain the same
- Added Django-specific configurations (CORS, DRF, Celery)

## Installation & Setup

### 1. Install Dependencies
```bash
pip install -r requirements_django.txt
```

### 2. Environment Setup
```bash
cp env_django.example .env
# Edit .env with your configuration
```

### 3. Database Setup
```bash
python manage.py init_database --create-superuser --create-api-key
```

### 4. Run Development Server
```bash
python run_django.py
```

### 5. Run Celery Worker (in separate terminal)
```bash
python celery_worker.py
```

## Production Deployment

### WSGI Server
```bash
gunicorn ai_image_api.wsgi:application --bind 0.0.0.0:8000
```

### Celery Worker
```bash
celery -A ai_image_api worker --loglevel=info
```

### Celery Beat (for scheduled tasks)
```bash
celery -A ai_image_api beat --loglevel=info
```

## Admin Interface

Django provides a built-in admin interface at `/admin/` with:
- User management with custom fields
- Image and mockup browsing
- Content violation monitoring
- System health monitoring

## API Documentation

The API maintains complete backward compatibility. Use `/api/` prefix for all endpoints.

### Key Endpoints
- `GET /api/health/` - Health check
- `POST /api/generate/` - Generate image
- `POST /api/edit/` - Edit image
- `POST /api/mockup/` - Generate mockups
- `GET /api/images/` - List images
- `GET /api/credits/` - Check credit balance

## Migration Notes

### Completed
- ✅ Database models migration
- ✅ API endpoints migration
- ✅ Service layer migration
- ✅ Queue system migration (Celery)
- ✅ Configuration migration
- ✅ Authentication system
- ✅ Admin interface
- ✅ Management commands

### TODO for Production
- Integrate existing AI service implementations (FAL.ai, Replicate)
- Migrate existing content safety rules and configurations
- Migrate existing WooCommerce integration
- Data migration script for existing Flask database
- Comprehensive testing suite
- Production deployment configuration

## Benefits of Migration

1. **Developer Experience**: Django admin, built-in commands, extensive documentation
2. **Scalability**: Better async support, connection pooling, caching
3. **Security**: Built-in security features, CSRF protection, SQL injection prevention  
4. **Maintainability**: Clear structure, separation of concerns, testable code
5. **Ecosystem**: Rich package ecosystem, community support
6. **Production Ready**: Built for scale with proper logging, monitoring, deployment patterns