"""
Onboarding & administration — the piece needed to move from seeded demo
data to a real, live society. None of this maps to a numbered Milestone 1
user story (it's system-bootstrapping infrastructure every epic depends
on, not a resident/guard/secretary-facing workflow of its own) — see
backend/docs/user_feedback_and_next_sprint.md for how it's documented in
the report.

Society settings  -> get_or_create_society(), update_society()
Flat management   -> create_flat(), list_flats(), update_flat(), delete_flat()
User onboarding   -> create_user(), list_users(), update_user()
Password change    -> change_password()
"""
import secrets
import string

from app.extensions import db
from app.models import Flat, ResidentProfile, Role, Society, User
from app.utils.errors import ConflictError, NotFoundError, ValidationApiError


def generate_temp_password() -> str:
    """12-char random password (letters+digits+punctuation), CSPRNG-backed.
    Returned exactly once, in the create-user response — never logged,
    never retrievable again. The account's must_change_password flag forces
    a real password on first login."""
    alphabet = string.ascii_letters + string.digits + "!@#$%"
    return "".join(secrets.choice(alphabet) for _ in range(12))


# ---------------------------------------------------------------------------
# Society (singleton)
# ---------------------------------------------------------------------------
def get_or_create_society() -> Society:
    society = Society.query.first()
    if not society:
        society = Society(name="Unnamed Society")
        db.session.add(society)
        db.session.commit()
    return society


def update_society(data: dict) -> Society:
    society = get_or_create_society()
    society.name = data["name"]
    society.registration_no = data.get("registration_no")
    society.address = data.get("address")
    society.total_blocks = data.get("total_blocks", society.total_blocks)
    db.session.commit()
    return society


# ---------------------------------------------------------------------------
# Flats
# ---------------------------------------------------------------------------
def create_flat(data: dict) -> Flat:
    society = get_or_create_society()
    existing = Flat.query.filter_by(flat_number=data["flat_number"]).first()
    if existing:
        raise ConflictError(f"Flat '{data['flat_number']}' already exists.")

    flat = Flat(
        society_id=society.society_id,
        flat_number=data["flat_number"],
        block_name=data.get("block_name"),
        floor_no=data.get("floor_no"),
        occupancy_status=data.get("occupancy_status", "vacant"),
    )
    db.session.add(flat)
    db.session.commit()
    return flat


def list_flats():
    return Flat.query.order_by(Flat.block_name, Flat.flat_number).all()


def update_flat(flat_id: int, data: dict) -> Flat:
    flat = Flat.query.get(flat_id)
    if not flat:
        raise NotFoundError(f"No flat with id {flat_id}.")
    if "block_name" in data:
        flat.block_name = data["block_name"]
    if "floor_no" in data:
        flat.floor_no = data["floor_no"]
    if "occupancy_status" in data:
        flat.occupancy_status = data["occupancy_status"]
    db.session.commit()
    return flat


def delete_flat(flat_id: int) -> None:
    flat = Flat.query.get(flat_id)
    if not flat:
        raise NotFoundError(f"No flat with id {flat_id}.")
    if ResidentProfile.query.filter_by(flat_id=flat_id).first():
        raise ConflictError("Cannot delete a flat that has a resident assigned. Reassign or remove the resident first.")
    db.session.delete(flat)
    db.session.commit()


# ---------------------------------------------------------------------------
# Users
# ---------------------------------------------------------------------------
def create_user(data: dict) -> dict:
    if User.query.filter_by(email=data["email"].lower().strip()).first():
        raise ConflictError(f"An account with email '{data['email']}' already exists.")

    role = Role.query.filter_by(role_name=data["role"]).first()
    if not role:
        raise ValidationApiError("Unknown role.", details={"role": f"'{data['role']}' is not a valid role."})

    flat = None
    if data.get("role") == "resident":
        flat = Flat.query.get(data["flat_id"])
        if not flat:
            raise ValidationApiError("Unknown flat.", details={"flat_id": "No such flat_id exists."})
        if ResidentProfile.query.filter_by(flat_id=flat.flat_id).first():
            raise ConflictError(f"Flat '{flat.flat_number}' already has a resident assigned.")

    temp_password = generate_temp_password()
    user = User(
        name=data["name"],
        email=data["email"].lower().strip(),
        phone=data.get("phone"),
        role_id=role.role_id,
        status="active",
        must_change_password=True,
    )
    user.set_password(temp_password)
    db.session.add(user)
    db.session.flush()

    if flat is not None:
        profile = ResidentProfile(
            user_id=user.user_id, flat_id=flat.flat_id, ownership_type=data.get("ownership_type", "owner")
        )
        db.session.add(profile)
        flat.occupancy_status = "occupied"

    db.session.commit()

    # Lazy import: app.tasks.email_tasks -> app.celery_app -> create_app() ->
    # (eventually) this same module, if imported at module level. Deferring
    # the import to call-time breaks that cycle cleanly.
    from app.tasks.email_tasks import send_welcome_email

    send_welcome_email.delay(user.email, user.name, temp_password)

    result = user.to_public_dict()
    result["temporary_password"] = temp_password  # only ever present in THIS response
    return result


def list_users():
    return User.query.order_by(User.name).all()


def update_user(user_id: int, data: dict) -> User:
    user = User.query.get(user_id)
    if not user:
        raise NotFoundError(f"No user with id {user_id}.")
    user.status = data["status"]
    db.session.commit()
    return user


# ---------------------------------------------------------------------------
# Password change
# ---------------------------------------------------------------------------
def change_password(user: User, current_password: str, new_password: str) -> None:
    if not user.check_password(current_password):
        raise ValidationApiError(
            "Current password is incorrect.", details={"current_password": "Does not match."}
        )
    user.set_password(new_password)
    user.must_change_password = False
    db.session.commit()
