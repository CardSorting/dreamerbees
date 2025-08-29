#!/usr/bin/env python
"""
Celery worker startup script

Replaces the queue management from the Flask version
"""

import os
import django
from celery import Celery

# Set Django settings
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'ai_image_api.settings')

# Setup Django
django.setup()

# Get Celery app
from ai_image_api.celery import app as celery_app

if __name__ == '__main__':
    print("Starting Celery worker for AI Image Generation API...")
    celery_app.start(['worker', '--loglevel=info', '--pool=solo'])