from django.contrib.auth.models import User
from django.db.models import Sum
from rest_framework import status
from rest_framework.permissions import AllowAny, IsAuthenticated
from rest_framework.response import Response
from rest_framework.views import APIView
from rest_framework_simplejwt.tokens import RefreshToken

from .models import MemberProfile, PointTransaction
from .permissions import IsClubAdmin
from .serializers import (
    AwardPointsSerializer,
    MemberSerializer,
    PointTransactionSerializer,
    RegisterSerializer,
)
from .services import award_points


class RegisterView(APIView):
    permission_classes = [AllowAny]

    def post(self, request):
        serializer = RegisterSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        user = serializer.save()

        refresh = RefreshToken.for_user(user)
        return Response(
            {
                "message": "Account created successfully.",
                "access": str(refresh.access_token),
                "refresh": str(refresh),
                "member": MemberSerializer(user.profile).data,
            },
            status=status.HTTP_201_CREATED,
        )


class MeView(APIView):
    permission_classes = [IsAuthenticated]

    def get(self, request):
        return Response(MemberSerializer(request.user.profile).data)


class LeaderboardView(APIView):
    permission_classes = [AllowAny]

    def get(self, request):
        members = MemberProfile.objects.select_related("user").order_by("-xp", "user__username")
        return Response(MemberSerializer(members, many=True).data)


class MyTransactionsView(APIView):
    permission_classes = [IsAuthenticated]

    def get(self, request):
        qs = request.user.profile.point_transactions.select_related("awarded_by")[:50]
        return Response(PointTransactionSerializer(qs, many=True).data)


class AdminMembersView(APIView):
    permission_classes = [IsClubAdmin]

    def get(self, request):
        members = MemberProfile.objects.select_related("user").order_by("-xp", "user__username")
        return Response(MemberSerializer(members, many=True).data)


class AdminAwardPointsView(APIView):
    permission_classes = [IsClubAdmin]

    def post(self, request):
        serializer = AwardPointsSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)

        try:
            member = MemberProfile.objects.select_related("user").get(
                id=serializer.validated_data["member_id"]
            )
        except MemberProfile.DoesNotExist:
            return Response({"detail": "Member not found."}, status=status.HTTP_404_NOT_FOUND)

        transaction_obj, new_badges = award_points(
            member=member,
            points=serializer.validated_data["points"],
            reason=serializer.validated_data["reason"],
            awarded_by=request.user,
        )

        return Response(
            {
                "message": "Points awarded.",
                "transaction": PointTransactionSerializer(transaction_obj).data,
                "member": MemberSerializer(member).data,
                "new_badges": [
                    {"name": b.name, "icon": b.icon, "min_xp": b.min_xp}
                    for b in new_badges
                ],
            },
            status=status.HTTP_201_CREATED,
        )
