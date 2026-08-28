from django.urls import path
from .views import (
    AdminAwardPointsView,
    AdminMembersView,
    LeaderboardView,
    MeView,
    MyTransactionsView,
    RegisterView,
)

urlpatterns = [
    path("auth/register/", RegisterView.as_view(), name="register"),
    path("me/", MeView.as_view(), name="me"),
    path("leaderboard/", LeaderboardView.as_view(), name="leaderboard"),
    path("me/transactions/", MyTransactionsView.as_view(), name="my-transactions"),
    path("admin/members/", AdminMembersView.as_view(), name="admin-members"),
    path("admin/award-points/", AdminAwardPointsView.as_view(), name="admin-award-points"),
]
