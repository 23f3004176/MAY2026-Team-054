"""
Security & Visitor Management business logic — Epic 2.

Story 2.1 Visitor Entry Verification -> verify_otp()
Story 2.2 Visitor Approval           -> create_visitor_pass()
Story 2.3 Courier Tracking           -> create_courier(), collect_courier()

Sprint 2 additions (frontend-prototype parity — see models/security.py):
  create_walkin_pass() — security logs an unannounced guest directly.
  create_visitor_pass() now branches on `recurring` to also cover standing
  passes with a persistent pass_code instead of a one-time OTP.
"""
import secrets
from datetime import date

from app.extensions import db
from app.models import Courier, Flat, ResidentProfile, Visitor, VisitorOTP, VisitorPass
from app.models.base import utcnow
from app.utils.errors import ConflictError, NotFoundError, ValidationApiError


def _generate_otp() -> str:
    """4-digit numeric OTP. secrets.randbelow is CSPRNG-backed, unlike random.randint."""
    return f"{secrets.randbelow(10000):04d}"


def _generate_pass_code() -> str:
    """Persistent code for recurring passes, e.g. 'GV-2291' (society-prefixed,
    easy for a resident to read aloud or a guard to jot down)."""
    return f"GV-{secrets.randbelow(10000):04d}"


def _resolve_flat_resident(flat_number: str) -> ResidentProfile:
    flat = Flat.query.filter_by(flat_number=flat_number).first()
    if not flat:
        raise ValidationApiError(
            "Unknown flat number.", details={"flat_number": f"No flat '{flat_number}' exists."}
        )
    resident = ResidentProfile.query.filter_by(flat_id=flat.flat_id).first()
    if not resident:
        raise ValidationApiError(
            "No resident is registered to this flat.",
            details={"flat_number": f"Flat '{flat_number}' has no resident profile."},
        )
    return resident


def create_visitor_pass(resident_id: int, data: dict) -> VisitorPass:
    visitor = Visitor(name=data["visitor_name"], phone=data.get("visitor_phone"), id_proof=data.get("id_proof"))
    db.session.add(visitor)
    db.session.flush()  # obtain visitor.visitor_id before creating the pass

    is_recurring = bool(data.get("recurring"))

    visitor_pass = VisitorPass(
        resident_id=resident_id,
        visitor_id=visitor.visitor_id,
        purpose=data["purpose"],
        status="awaiting",
        initiated_by_role="resident",
        pass_type="recurring" if is_recurring else "single_visit",
        visit_date=None if is_recurring else data["visit_date"],
        valid_until=data.get("valid_until") if is_recurring else None,
        pass_code=_generate_pass_code() if is_recurring else None,
    )
    db.session.add(visitor_pass)
    db.session.flush()

    if not is_recurring:
        otp = VisitorOTP(pass_id=visitor_pass.pass_id, otp_code=_generate_otp(), status="pending")
        db.session.add(otp)

    db.session.commit()
    return visitor_pass


def create_walkin_pass(flat_number: str, data: dict, logged_by_user_id: int) -> VisitorPass:
    """Story 2.1/2.3 gap-fill — a guard logging an unannounced guest they can
    see in front of them. Created already 'verified': there's no remote
    resident to authorize via OTP, the guard IS the verification."""
    resident = _resolve_flat_resident(flat_number)

    visitor = Visitor(name=data["visitor_name"], phone=data.get("visitor_phone"), id_proof=data.get("id_proof"))
    db.session.add(visitor)
    db.session.flush()

    visitor_pass = VisitorPass(
        resident_id=resident.resident_id,
        visitor_id=visitor.visitor_id,
        purpose=data["purpose"],
        status="verified",
        initiated_by_role="security",
        pass_type="single_visit",
        visit_date=utcnow(),
    )
    db.session.add(visitor_pass)
    db.session.flush()

    # Recorded for symmetry with the OTP flow (verified_by / verified_at),
    # even though there's no OTP challenge here — the guard's own login IS
    # the verification event.
    otp = VisitorOTP(
        pass_id=visitor_pass.pass_id,
        otp_code=_generate_otp(),
        status="verified",
        verified_by=logged_by_user_id,
        verified_at=utcnow(),
    )
    db.session.add(otp)
    db.session.commit()
    return visitor_pass


def list_visitor_passes(resident_id: int | None = None):
    query = VisitorPass.query.order_by(VisitorPass.created_at.desc())
    if resident_id is not None:
        query = query.filter(VisitorPass.resident_id == resident_id)
    return query


def verify_otp(pass_id: int, verified_by_user_id: int, otp_code: str) -> VisitorPass:
    visitor_pass = VisitorPass.query.get(pass_id)
    if not visitor_pass:
        raise NotFoundError(f"No visitor pass with id {pass_id}.")

    if visitor_pass.pass_type == "recurring":
        return _verify_recurring_pass(visitor_pass, otp_code)
    return _verify_single_visit_pass(visitor_pass, verified_by_user_id, otp_code)


def _verify_single_visit_pass(visitor_pass: VisitorPass, verified_by_user_id: int, otp_code: str) -> VisitorPass:
    if visitor_pass.status != "awaiting":
        raise ConflictError(f"This visitor pass is already '{visitor_pass.status}'.")

    otp = visitor_pass.otp
    if not otp:
        raise NotFoundError("No OTP record exists for this visitor pass.")

    if otp.otp_code != otp_code:
        otp.status = "failed"
        db.session.commit()
        raise ValidationApiError("Incorrect OTP.", details={"otp_code": "Does not match the issued OTP."})

    otp.status = "verified"
    otp.verified_by = verified_by_user_id
    otp.verified_at = utcnow()
    visitor_pass.status = "verified"
    db.session.commit()
    return visitor_pass


def _verify_recurring_pass(visitor_pass: VisitorPass, pass_code: str) -> VisitorPass:
    """Recurring passes are reusable — a correct code just logs an entry, it
    doesn't consume the pass. Only checked against expiry."""
    if visitor_pass.pass_code != pass_code:
        raise ValidationApiError(
            "Incorrect pass code.", details={"otp_code": "Does not match this recurring pass's code."}
        )
    if visitor_pass.valid_until and date.today() > visitor_pass.valid_until:
        raise ConflictError(f"This recurring pass expired on {visitor_pass.valid_until.isoformat()}.")

    visitor_pass.last_used_at = utcnow()
    db.session.commit()
    return visitor_pass


def mark_inside(pass_id: int) -> VisitorPass:
    """A verified visitor has now physically entered — the final step in the
    single-visit pass lifecycle (awaiting -> verified -> inside)."""
    visitor_pass = VisitorPass.query.get(pass_id)
    if not visitor_pass:
        raise NotFoundError(f"No visitor pass with id {pass_id}.")
    if visitor_pass.status != "verified":
        raise ConflictError(f"Only a 'verified' pass can be marked inside (this one is '{visitor_pass.status}').")

    visitor_pass.status = "inside"
    db.session.commit()
    return visitor_pass


def create_courier(flat_number: str, data: dict) -> Courier:
    resident = _resolve_flat_resident(flat_number)

    courier = Courier(
        resident_id=resident.resident_id,
        courier_partner=data["courier_partner"],
        tracking_number=data.get("tracking_number"),
        status="at-gate",
    )
    db.session.add(courier)
    db.session.commit()
    return courier


def list_couriers(resident_id: int | None = None):
    query = Courier.query.order_by(Courier.received_at.desc())
    if resident_id is not None:
        query = query.filter(Courier.resident_id == resident_id)
    return query


def collect_courier(courier_id: int) -> Courier:
    courier = Courier.query.get(courier_id)
    if not courier:
        raise NotFoundError(f"No courier with id {courier_id}.")
    if courier.status == "collected":
        raise ConflictError("This courier has already been marked as collected.")
    courier.status = "collected"
    db.session.commit()
    return courier
