"""
Society Operations business logic — Epic 5 (Sprint 2).

Story 5.1 Staff Management        -> create_staff(), list_staff(), toggle_staff_present()
Story 5.2 Utility Meter Reading   -> create_meter_reading(), list_meter_readings(), update_meter_reading()
Story 5.3 Work Progress Tracking  -> create_work_item(), list_work_items(), update_work_item_progress()
"""
from app.extensions import db
from app.models import StaffMember, UtilityMeterReading, Vendor, WorkItem
from app.utils.errors import ConflictError, NotFoundError, ValidationApiError


# ---------------------------------------------------------------------------
# Staff
# ---------------------------------------------------------------------------
def create_staff(data: dict) -> StaffMember:
    staff = StaffMember(
        name=data["name"], designation=data["designation"], shift=data["shift"], phone=data.get("phone"),
        present=True,
    )
    db.session.add(staff)
    db.session.commit()
    return staff


def list_staff():
    return StaffMember.query.order_by(StaffMember.name).all()


def toggle_staff_present(staff_id: int) -> StaffMember:
    staff = StaffMember.query.get(staff_id)
    if not staff:
        raise NotFoundError(f"No staff member with id {staff_id}.")
    staff.present = not staff.present
    db.session.commit()
    return staff


def update_staff(staff_id: int, data: dict) -> StaffMember:
    staff = StaffMember.query.get(staff_id)
    if not staff:
        raise NotFoundError(f"No staff member with id {staff_id}.")
    for field in ("name", "designation", "shift", "phone"):
        if field in data:
            setattr(staff, field, data[field])
    db.session.commit()
    return staff


def delete_staff(staff_id: int) -> None:
    staff = StaffMember.query.get(staff_id)
    if not staff:
        raise NotFoundError(f"No staff member with id {staff_id}.")
    db.session.delete(staff)
    db.session.commit()


# ---------------------------------------------------------------------------
# Utility meter readings
# ---------------------------------------------------------------------------
def create_meter_reading(recorded_by: int, data: dict) -> UtilityMeterReading:
    existing = UtilityMeterReading.query.filter_by(
        block_name=data["block_name"], meter_type=data["meter_type"], reading_month=data["reading_month"]
    ).first()
    if existing:
        raise ConflictError(
            f"A {data['meter_type']} reading for {data['block_name']} in {data['reading_month']} already exists."
        )

    if data["current_reading"] < data["previous_reading"]:
        raise ValidationApiError(
            "Current reading cannot be less than the previous reading.",
            details={"current_reading": "Must be >= previous_reading."},
        )

    reading = UtilityMeterReading(
        block_name=data["block_name"],
        meter_type=data["meter_type"],
        previous_reading=data["previous_reading"],
        current_reading=data["current_reading"],
        reading_month=data["reading_month"],
        recorded_by=recorded_by,
    )
    db.session.add(reading)
    db.session.commit()
    return reading


def list_meter_readings():
    return UtilityMeterReading.query.order_by(UtilityMeterReading.reading_month.desc()).all()


def update_meter_reading(reading_id: int, data: dict) -> UtilityMeterReading:
    reading = UtilityMeterReading.query.get(reading_id)
    if not reading:
        raise NotFoundError(f"No meter reading with id {reading_id}.")

    if data["current_reading"] < reading.previous_reading:
        raise ValidationApiError(
            "Current reading cannot be less than the previous reading.",
            details={"current_reading": "Must be >= previous_reading."},
        )

    reading.current_reading = data["current_reading"]
    db.session.commit()
    return reading


def delete_meter_reading(reading_id: int) -> None:
    reading = UtilityMeterReading.query.get(reading_id)
    if not reading:
        raise NotFoundError(f"No meter reading with id {reading_id}.")
    db.session.delete(reading)
    db.session.commit()


# ---------------------------------------------------------------------------
# Work items
# ---------------------------------------------------------------------------
def create_work_item(created_by: int, data: dict) -> WorkItem:
    vendor = Vendor.query.get(data["vendor_id"])
    if not vendor:
        raise ValidationApiError(
            "Unknown vendor.", details={"vendor_id": "No such vendor_id exists."}
        )

    work_item = WorkItem(
        title=data["title"], vendor_id=data["vendor_id"], due_date=data["due_date"],
        progress_percent=0, status="in-progress", created_by=created_by,
    )
    db.session.add(work_item)
    db.session.commit()
    return work_item


def list_work_items():
    return WorkItem.query.order_by(WorkItem.due_date).all()


def update_work_item_progress(work_item_id: int, progress_percent: int) -> WorkItem:
    work_item = WorkItem.query.get(work_item_id)
    if not work_item:
        raise NotFoundError(f"No work item with id {work_item_id}.")

    work_item.progress_percent = progress_percent
    work_item.status = "done" if progress_percent >= 100 else "in-progress"
    db.session.commit()
    return work_item


def update_work_item(work_item_id: int, data: dict) -> WorkItem:
    """Edit project details (title/due_date/vendor) — distinct from
    update_work_item_progress, which only ever touches progress/status."""
    work_item = WorkItem.query.get(work_item_id)
    if not work_item:
        raise NotFoundError(f"No work item with id {work_item_id}.")

    if "vendor_id" in data:
        if not Vendor.query.get(data["vendor_id"]):
            raise ValidationApiError("Unknown vendor.", details={"vendor_id": "No such vendor_id exists."})
        work_item.vendor_id = data["vendor_id"]
    if "title" in data:
        work_item.title = data["title"]
    if "due_date" in data:
        work_item.due_date = data["due_date"]

    db.session.commit()
    return work_item


def delete_work_item(work_item_id: int) -> None:
    work_item = WorkItem.query.get(work_item_id)
    if not work_item:
        raise NotFoundError(f"No work item with id {work_item_id}.")
    db.session.delete(work_item)
    db.session.commit()
