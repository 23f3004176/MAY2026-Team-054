"""
Seed script — populates lookup tables + demo data for local development and
for manually exercising the API (Postman/curl) alongside the Milestone 2
frontend.

Names, flat numbers, expense categories, complaint categories, and vendor
names are deliberately copied from the Milestone 2 frontend's mock store
(src/stores/data.js, src/config/roles.js) so a Sprint 2 developer wiring the
real API in sees data that matches what they're used to from the prototype.

Usage:
    flask --app run seed          # drops + recreates all tables, then seeds
    flask --app run seed --keep   # seeds without dropping existing tables

DEV-ONLY: every seeded user shares the password below. Never reuse this in
a deployed environment.
"""
import click
from datetime import date, datetime, timedelta

from app.extensions import db
from app.models import (
    Complaint,
    ComplaintCategory,
    Expense,
    ExpenseCategory,
    Flat,
    MaintenanceBill,
    Payment,
    ResidentProfile,
    Role,
    Society,
    User,
    Vendor,
)
from app.services import routing_service

DEMO_PASSWORD = "Habitia@123"


def register_cli(app):
    @app.cli.command("seed")
    @click.option("--keep", is_flag=True, help="Seed without dropping existing tables first.")
    def seed_command(keep):
        with app.app_context():
            if not keep:
                db.drop_all()
            db.create_all()
            run_seed()
            click.echo("Habitia database seeded. Demo login password: " + DEMO_PASSWORD)


def run_seed():
    # ---- Reference / lookup tables --------------------------------------
    roles = {name: Role(role_name=name) for name in
              ["secretary", "treasurer", "security", "resident", "committee"]}
    db.session.add_all(roles.values())

    expense_categories = {
        name: ExpenseCategory(category_name=name)
        for name in ["Maintenance", "Salaries", "Utilities", "Events", "Repairs"]
    }
    db.session.add_all(expense_categories.values())

    complaint_categories = {
        name: ComplaintCategory(name=name)
        for name in ["Plumbing", "Electrical", "Housekeeping", "Security", "Lift", "Other"]
    }
    db.session.add_all(complaint_categories.values())

    vendors = [
        Vendor(company_name="FixIt Plumbers", service_type="Plumbing", phone="9800000001"),
        Vendor(company_name="BrightSpark Electricals", service_type="Electrical", phone="9800000002"),
        Vendor(company_name="OtisCare", service_type="Lift", phone="9800000003"),
        Vendor(company_name="CleanCo", service_type="Housekeeping", phone="9800000004"),
        Vendor(company_name="SecureForce", service_type="Security", phone="9800000005"),
    ]
    db.session.add_all(vendors)

    # ---- Society & flats --------------------------------------------------
    society = Society(
        name="Green Valley Heights",
        registration_no="GVH-REG-2019-0042",
        address="Plot 14, Sector 21, Bengaluru",
        total_blocks=2,
    )
    db.session.add(society)
    db.session.flush()

    flat_b1204 = Flat(society_id=society.society_id, flat_number="B-1204", block_name="B", floor_no=12)
    flat_a0902 = Flat(society_id=society.society_id, flat_number="A-0902", block_name="A", floor_no=9)
    db.session.add_all([flat_b1204, flat_a0902])
    db.session.flush()

    # ---- Users (one demo login per role, matching frontend ROLE_META) ----
    def make_user(name, email, role_name):
        user = User(name=name, email=email, phone="9811100000", role_id=roles[role_name].role_id, status="active")
        user.set_password(DEMO_PASSWORD)
        db.session.add(user)
        db.session.flush()
        return user

    secretary = make_user("Shantanu Koirala", "secretary@habitia.test", "secretary")
    treasurer = make_user("Meera Nair", "treasurer@habitia.test", "treasurer")
    security_guard = make_user("Ramesh Yadav", "security@habitia.test", "security")
    resident_user = make_user("Anita Sharma", "resident@habitia.test", "resident")
    committee_user = make_user("Rajesh Gupta", "committee@habitia.test", "committee")
    second_resident_user = make_user("Karan Mehta", "karan.mehta@habitia.test", "resident")

    anita_profile = ResidentProfile(
        user_id=resident_user.user_id,
        flat_id=flat_b1204.flat_id,
        ownership_type="owner",
        move_in_date=date(2021, 6, 1),
        emergency_contact="9822200000",
    )
    karan_profile = ResidentProfile(
        user_id=second_resident_user.user_id,
        flat_id=flat_a0902.flat_id,
        ownership_type="tenant",
        move_in_date=date(2023, 2, 15),
        emergency_contact="9822200001",
    )
    db.session.add_all([anita_profile, karan_profile])
    db.session.flush()

    # ---- Finance: maintenance bills + one paid history, matching mock ----
    db.session.add_all(
        [
            MaintenanceBill(
                resident_id=anita_profile.resident_id, bill_month="2026-06", amount=4500,
                due_date=date(2026, 7, 5), status="pending",
            ),
            MaintenanceBill(
                resident_id=anita_profile.resident_id, bill_month="2026-05", amount=4500,
                due_date=date(2026, 6, 5), status="paid",
            ),
            MaintenanceBill(
                resident_id=karan_profile.resident_id, bill_month="2026-06", amount=4200,
                due_date=date(2026, 7, 5), status="pending",
            ),
        ]
    )
    db.session.flush()

    paid_bill = MaintenanceBill.query.filter_by(
        resident_id=anita_profile.resident_id, bill_month="2026-05"
    ).first()
    db.session.add(
        Payment(
            bill_id=paid_bill.bill_id, amount_paid=4500, payment_method="upi",
            transaction_ref="UPI-DEMO-000123", payment_date=datetime(2026, 6, 3),
        )
    )

    db.session.add(
        Expense(
            category_id=expense_categories["Maintenance"].category_id,
            recorded_by=treasurer.user_id,
            amount=18500,
            description="Lift annual maintenance contract",
            vendor="OtisCare",
            expense_date=date(2026, 6, 26),
        )
    )
    db.session.add(
        Expense(
            category_id=expense_categories["Repairs"].category_id,
            recorded_by=treasurer.user_id,
            amount=8200,
            description="Plumbing repairs Block C",
            vendor="FixIt Plumbers",
            expense_date=date(2026, 6, 5),
        )
    )

    # A few earlier months too, with a mild upward trend, so
    # GET /ai/finance/forecast has enough history to fit a real regression
    # line instead of falling back to a flat "insufficient data" projection.
    db.session.add_all(
        [
            Expense(
                category_id=expense_categories["Utilities"].category_id, recorded_by=treasurer.user_id,
                amount=15200, description="Common area electricity — March", vendor="State Electricity Board",
                expense_date=date(2026, 3, 18),
            ),
            Expense(
                category_id=expense_categories["Utilities"].category_id, recorded_by=treasurer.user_id,
                amount=16800, description="Common area electricity — April", vendor="State Electricity Board",
                expense_date=date(2026, 4, 18),
            ),
            Expense(
                category_id=expense_categories["Salaries"].category_id, recorded_by=treasurer.user_id,
                amount=21000, description="Staff salaries — May", vendor=None,
                expense_date=date(2026, 5, 28),
            ),
        ]
    )

    # Matching payment history across the same months, so the forecast has
    # a believable multi-month collection trend too (Anita's real monthly
    # maintenance bill, just for earlier months than the two already above).
    for month_num, bill_amount in [(2, 3600), (3, 3800), (4, 4100)]:
        extra_bill = MaintenanceBill(
            resident_id=anita_profile.resident_id, bill_month=f"2026-{month_num:02d}", amount=bill_amount,
            due_date=date(2026, month_num, 5), status="paid",
        )
        db.session.add(extra_bill)
        db.session.flush()
        db.session.add(
            Payment(
                bill_id=extra_bill.bill_id, amount_paid=bill_amount, payment_method="upi",
                transaction_ref=f"UPI-DEMO-HIST-{month_num}",
                payment_date=datetime(2026, month_num, 3),
            )
        )

    # ---- One demo complaint, routed automatically -------------------------
    demo_complaint = Complaint(
        resident_id=anita_profile.resident_id,
        category_id=complaint_categories["Plumbing"].category_id,
        title="Water leakage in basement parking",
        description="Steady water leakage near the Block B basement parking pillar.",
        priority="high",
        status="open",
    )
    db.session.add(demo_complaint)
    db.session.flush()
    routing_service.auto_assign(demo_complaint)

    db.session.commit()
