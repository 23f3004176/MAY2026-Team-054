"""Small shared helper used by every route that's restricted to the
'resident' role and needs that resident's own ResidentProfile row (to scope
queries to "my bills", "my complaints", etc.)."""
from app.models import ResidentProfile
from app.utils.errors import NotFoundError


def get_resident_profile_or_404(user_id: int) -> ResidentProfile:
    profile = ResidentProfile.query.filter_by(user_id=user_id).first()
    if not profile:
        raise NotFoundError(
            "No resident profile is linked to this account.",
            details={"user_id": user_id},
        )
    return profile
