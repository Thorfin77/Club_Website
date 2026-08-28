from django.db import transaction
from .models import Badge, MemberBadge, MemberProfile, PointTransaction


@transaction.atomic
def award_points(*, member: MemberProfile, points: int, reason: str, awarded_by=None):
    if points == 0:
        raise ValueError("Points cannot be zero.")

    transaction_obj = PointTransaction.objects.create(
        member=member,
        points=points,
        reason=reason,
        awarded_by=awarded_by,
    )

    member.xp = max(0, member.xp + points)
    member.save(update_fields=["xp"])

    newly_earned = []
    for badge in Badge.objects.filter(min_xp__lte=member.xp):
        _, created = MemberBadge.objects.get_or_create(member=member, badge=badge)
        if created:
            newly_earned.append(badge)

    return transaction_obj, newly_earned
