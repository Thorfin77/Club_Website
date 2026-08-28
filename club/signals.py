from django.contrib.auth.models import User
from django.db.models.signals import post_save
from django.dispatch import receiver

from .models import Badge, MemberProfile

DEFAULT_BADGES = [
    ("Rookie", "Welcome to the club.", "🌱", 0),
    ("Explorer", "Completed the fundamentals.", "🧭", 100),
    ("Operator", "Consistent lab and challenge progress.", "🛡️", 250),
    ("Specialist", "Strong technical progress.", "⚡", 500),
    ("Elite", "High-level challenges and projects.", "💎", 800),
    ("Mentor", "Outstanding contribution to the community.", "👑", 1200),
]


@receiver(post_save, sender=User)
def create_profile_and_seed_badges(sender, instance, created, **kwargs):
    if created:
        MemberProfile.objects.get_or_create(
            user=instance,
            defaults={"display_name": instance.username},
        )

    for name, description, icon, min_xp in DEFAULT_BADGES:
        Badge.objects.get_or_create(
            name=name,
            defaults={
                "description": description,
                "icon": icon,
                "min_xp": min_xp,
            },
        )
