"""
MODULE 18: Resume Builder — seeds the two default templates.
Run: python manage.py seed_resume_templates
"""

from django.core.management.base import BaseCommand
from resumeai.models import ResumeTemplate

TEMPLATES = [
    {"name": "Modern", "slug": "modern", "description": "Clean layout with a blue accent color."},
    {"name": "Classic", "slug": "classic", "description": "Simple black-and-white professional layout."},
]


class Command(BaseCommand):
    help = "Seeds the default resume builder templates (Modern, Classic)."

    def handle(self, *args, **options):
        for data in TEMPLATES:
            _, created = ResumeTemplate.objects.get_or_create(slug=data["slug"], defaults=data)
            self.stdout.write(self.style.SUCCESS(f"{'Created' if created else 'Already exists'}: {data['name']}"))
