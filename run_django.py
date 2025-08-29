#!/usr/bin/env python
"""
Django production startup script

Equivalent to run_api.py for the Flask version
"""

import os
import sys
import django
from django.core.management import execute_from_command_line

if __name__ == '__main__':
    # Set Django settings
    os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'ai_image_api.settings')
    
    # Setup Django
    django.setup()
    
    # Check if we should run the development server or production
    if len(sys.argv) > 1 and sys.argv[1] == 'production':
        # For production, you would typically use gunicorn
        print("For production deployment, use:")
        print("gunicorn ai_image_api.wsgi:application --bind 0.0.0.0:8000")
    else:
        # Run development server
        os.environ['DJANGO_DEVELOPMENT'] = '1'
        execute_from_command_line(['manage.py', 'runserver', '0.0.0.0:8000'])