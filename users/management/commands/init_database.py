"""
Django management command to initialize the database

Equivalent to the Flask database initialization
"""

from django.core.management.base import BaseCommand
from django.contrib.auth import get_user_model
# from rest_framework_api_key.models import APIKey

User = get_user_model()


class Command(BaseCommand):
    help = 'Initialize the database for AI Image Generation API'

    def add_arguments(self, parser):
        parser.add_argument(
            '--create-superuser',
            action='store_true',
            help='Create a superuser account'
        )
        # parser.add_argument(
        #     '--create-api-key',
        #     action='store_true',
        #     help='Create an API key for testing'
        # )

    def handle(self, *args, **options):
        self.stdout.write('Initializing AI Image Generation API database...')

        # Run migrations
        from django.core.management import call_command
        self.stdout.write('Running migrations...')
        call_command('migrate', verbosity=0)

        if options['create_superuser']:
            self.create_superuser()

        self.stdout.write(
            self.style.SUCCESS('Database initialization complete!')
        )

    def create_superuser(self):
        """Create a superuser if it doesn't exist"""
        if not User.objects.filter(is_superuser=True).exists():
            self.stdout.write('Creating superuser...')
            User.objects.create_superuser(
                username='admin',
                email='admin@example.com',
                password='admin123'
            )
            self.stdout.write('Superuser created: admin/admin123')
        else:
            self.stdout.write('Superuser already exists')

    # def create_api_key(self):
    #     """Create an API key for testing"""
    #     api_key, key = APIKey.objects.create_key(name="Test API Key")
    #     self.stdout.write(f'Created API key: {key}')
    #     self.stdout.write('Use this key in the X-API-Key header for requests')