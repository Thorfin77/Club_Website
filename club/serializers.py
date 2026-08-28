from django.contrib.auth.models import User
from rest_framework import serializers

from .models import Badge, MemberBadge, MemberProfile, PointTransaction


class RegisterSerializer(serializers.Serializer):
    username = serializers.CharField(min_length=3, max_length=150)
    email = serializers.EmailField()
    password = serializers.CharField(min_length=8, write_only=True)
    display_name = serializers.CharField(max_length=100, required=False, allow_blank=True)

    def validate_username(self, value):
        if User.objects.filter(username__iexact=value).exists():
            raise serializers.ValidationError("This username is already taken.")
        return value

    def create(self, validated_data):
        display_name = validated_data.pop("display_name", "") or validated_data["username"]
        user = User.objects.create_user(**validated_data)
        user.profile.display_name = display_name
        user.profile.save(update_fields=["display_name"])
        return user


class BadgeSerializer(serializers.ModelSerializer):
    class Meta:
        model = Badge
        fields = ["id", "name", "description", "icon", "min_xp"]


class MemberBadgeSerializer(serializers.ModelSerializer):
    badge = BadgeSerializer(read_only=True)

    class Meta:
        model = MemberBadge
        fields = ["badge", "earned_at"]


class PointTransactionSerializer(serializers.ModelSerializer):
    awarded_by = serializers.CharField(source="awarded_by.username", read_only=True)

    class Meta:
        model = PointTransaction
        fields = ["id", "points", "reason", "awarded_by", "created_at"]


class MemberSerializer(serializers.ModelSerializer):
    username = serializers.CharField(source="user.username", read_only=True)
    email = serializers.EmailField(source="user.email", read_only=True)
    is_staff = serializers.BooleanField(source="user.is_staff", read_only=True)
    level = serializers.IntegerField(read_only=True)
    badges = MemberBadgeSerializer(source="earned_badges", many=True, read_only=True)

    class Meta:
        model = MemberProfile
        fields = [
            "id", "username", "email", "display_name", "bio",
            "xp", "level", "is_staff", "badges", "created_at"
        ]


class AwardPointsSerializer(serializers.Serializer):
    member_id = serializers.IntegerField()
    points = serializers.IntegerField(min_value=1, max_value=1000)
    reason = serializers.CharField(max_length=255)
