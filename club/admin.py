from django.contrib import admin
from .models import Badge, MemberBadge, MemberProfile, PointTransaction

@admin.register(MemberProfile)
class MemberProfileAdmin(admin.ModelAdmin):
    list_display = ("display_name", "user", "xp", "level", "created_at")
    search_fields = ("display_name", "user__username", "user__email")
    list_filter = ("created_at",)

@admin.register(Badge)
class BadgeAdmin(admin.ModelAdmin):
    list_display = ("icon", "name", "min_xp")
    ordering = ("min_xp",)

@admin.register(MemberBadge)
class MemberBadgeAdmin(admin.ModelAdmin):
    list_display = ("member", "badge", "earned_at")
    list_filter = ("badge",)

@admin.register(PointTransaction)
class PointTransactionAdmin(admin.ModelAdmin):
    list_display = ("member", "points", "reason", "awarded_by", "created_at")
    search_fields = ("member__user__username", "reason")
    list_filter = ("created_at",)
