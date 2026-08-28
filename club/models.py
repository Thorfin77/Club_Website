from django.contrib.auth.models import User
from django.db import models


class MemberProfile(models.Model):
    user = models.OneToOneField(User, on_delete=models.CASCADE, related_name="profile")
    display_name = models.CharField(max_length=100, blank=True)
    bio = models.CharField(max_length=300, blank=True)
    xp = models.PositiveIntegerField(default=0)
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.display_name or self.user.username} — {self.xp} XP"

    @property
    def level(self):
        return (self.xp // 100) + 1


class Badge(models.Model):
    name = models.CharField(max_length=80, unique=True)
    description = models.CharField(max_length=255)
    icon = models.CharField(max_length=10, default="🏅")
    min_xp = models.PositiveIntegerField(default=0)

    class Meta:
        ordering = ["min_xp"]

    def __str__(self):
        return f"{self.icon} {self.name} ({self.min_xp} XP)"


class MemberBadge(models.Model):
    member = models.ForeignKey(MemberProfile, on_delete=models.CASCADE, related_name="earned_badges")
    badge = models.ForeignKey(Badge, on_delete=models.CASCADE, related_name="members")
    earned_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        constraints = [
            models.UniqueConstraint(fields=["member", "badge"], name="unique_member_badge")
        ]
        ordering = ["-earned_at"]

    def __str__(self):
        return f"{self.member} → {self.badge}"


class PointTransaction(models.Model):
    member = models.ForeignKey(MemberProfile, on_delete=models.CASCADE, related_name="point_transactions")
    points = models.IntegerField()
    reason = models.CharField(max_length=255)
    awarded_by = models.ForeignKey(
        User, on_delete=models.SET_NULL, null=True, blank=True, related_name="awarded_transactions"
    )
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-created_at"]

    def __str__(self):
        return f"{self.member} {self.points:+} XP — {self.reason}"
