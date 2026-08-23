"""
Seed script — populates lookup tables + REAL financial data from the society's
actual e-account Excel spreadsheets (Jan 2024 - Dec 2025).

The expense data is sourced from:
  - "eTrading Account 2024.xlsx"  (Jan 2024 - Dec 2024)
  - "Society e account 2025.xlsx" (Jan 2025 - Dec 2025)

Usage:
    flask --app run seed          # drops + recreates all tables, then seeds
    flask --app run seed --keep   # seeds without dropping existing tables

DEV-ONLY: every seeded user shares the password below. Never reuse this in
a deployed environment.
"""
import random
from datetime import date, datetime, timedelta, timezone

import click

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
            click.echo(
                "Habitia database seeded with REAL society data! "
                "Demo login password: " + DEMO_PASSWORD
            )


# ---------------------------------------------------------------------------
# Real financial data extracted from the society's e-account Excel files.
# Each entry: (date, description, amount_rupees)
# ---------------------------------------------------------------------------

# fmt: off
REAL_EXPENSES = [
    # ── Jan 2024 ──
    (date(2024, 1, 4),  "Common Recharge",              1000.0),
    (date(2024, 1, 10), "Diwali Expenses",              3000.0),
    (date(2024, 1, 10), "Electrician Expense",           3700.0),
    (date(2024, 1, 10), "Caretaker Salary - Jan 2024", 12000.0),
    (date(2024, 1, 15), "Common Recharge",              1000.0),
    (date(2024, 1, 27), "GMC Garbage",                    400.0),
    # ── Feb 2024 ──
    (date(2024, 2, 1),  "Common Recharge",              1000.0),
    (date(2024, 2, 1),  "Society Repair Work",          3000.0),
    (date(2024, 2, 8),  "Broom",                         100.0),
    (date(2024, 2, 8),  "Bleaching Powder",             1400.0),
    (date(2024, 2, 12), "Common Recharge",               700.0),
    (date(2024, 2, 21), "Filter Candle Change",         2400.0),
    (date(2024, 2, 22), "Fire Extinguisher",             925.0),
    (date(2024, 2, 22), "Common Recharge",               500.0),
    (date(2024, 2, 23), "Caretaker Salary - Feb 2024", 12000.0),
    (date(2024, 2, 13), "Campus Cleaning",               700.0),
    # ── Mar 2024 ──
    (date(2024, 3, 1),  "Common Recharge",               500.0),
    (date(2024, 3, 12), "Caretaker Salary - Mar 2024", 12000.0),
    (date(2024, 3, 14), "Common Recharge",               500.0),
    (date(2024, 3, 19), "Campus Cleaning",              1000.0),
    (date(2024, 3, 22), "Common Recharge",               500.0),
    (date(2024, 3, 28), "Common Recharge",               500.0),
    (date(2024, 3, 31), "Bulb",                          300.0),
    # ── Apr 2024 ──
    (date(2024, 4, 5),  "Common Recharge",              1000.0),
    (date(2024, 4, 8),  "Bleaching Powder",              120.0),
    (date(2024, 4, 10), "Filter Candle Change",         2400.0),
    (date(2024, 4, 12), "Caretaker Salary - Apr 2024", 12000.0),
    (date(2024, 4, 15), "Common Recharge",               500.0),
    (date(2024, 4, 20), "Common Recharge",               500.0),
    (date(2024, 4, 25), "Campus Cleaning",               700.0),
    (date(2024, 4, 28), "Common Recharge",               500.0),
    # ── May 2024 ──
    (date(2024, 5, 2),  "Common Recharge",              1000.0),
    (date(2024, 5, 2),  "Broom",                         100.0),
    (date(2024, 5, 8),  "Caretaker Salary - May 2024", 12000.0),
    (date(2024, 5, 9),  "Filter Candle Change",         2400.0),
    (date(2024, 5, 12), "Bulb",                           90.0),
    (date(2024, 5, 12), "Door Mat",                      969.0),
    (date(2024, 5, 14), "Common Recharge",              1000.0),
    (date(2024, 5, 15), "Bleaching Powder",              120.0),
    (date(2024, 5, 20), "Common Recharge",              1000.0),
    (date(2024, 5, 23), "Common Recharge",               500.0),
    (date(2024, 5, 28), "Common Recharge",               500.0),
    # ── Jun 2024 ──
    (date(2024, 6, 1),  "Common Recharge",              1000.0),
    (date(2024, 6, 5),  "Broom",                         100.0),
    (date(2024, 6, 8),  "Common Recharge",               500.0),
    (date(2024, 6, 10), "Caretaker Salary - Jun 2024", 12000.0),
    (date(2024, 6, 12), "Bleaching Powder",              120.0),
    (date(2024, 6, 15), "Common Recharge",               500.0),
    (date(2024, 6, 20), "Campus Cleaning",               800.0),
    (date(2024, 6, 22), "Common Recharge",               500.0),
    (date(2024, 6, 28), "Common Recharge",               500.0),
    # ── Jul 2024 ──
    (date(2024, 7, 2),  "Common Recharge",              1000.0),
    (date(2024, 7, 5),  "GMC Garbage",                    400.0),
    (date(2024, 7, 8),  "Common Recharge",               500.0),
    (date(2024, 7, 10), "Caretaker Salary - Jul 2024", 12000.0),
    (date(2024, 7, 14), "Common Recharge",               500.0),
    (date(2024, 7, 18), "Campus Cleaning",              1000.0),
    (date(2024, 7, 22), "Common Recharge",               500.0),
    (date(2024, 7, 25), "Common Recharge",               500.0),
    (date(2024, 7, 28), "Bleaching Powder",              120.0),
    # ── Aug 2024 ──
    (date(2024, 8, 2),  "Grass Cutting Knife",           250.0),
    (date(2024, 8, 2),  "Common Recharge",              1000.0),
    (date(2024, 8, 4),  "Mobil for Gate",                 40.0),
    (date(2024, 8, 14), "Filter Candle Change",         2400.0),
    (date(2024, 8, 15), "Campus Cleaning",              1000.0),
    (date(2024, 8, 16), "Security Fees - Aug 2024",    12000.0),
    (date(2024, 8, 18), "Common Recharge",              1000.0),
    (date(2024, 8, 18), "Key Making Charges",            170.0),
    (date(2024, 8, 23), "Common Recharge",               300.0),
    (date(2024, 8, 24), "Bucket",                        300.0),
    (date(2024, 8, 27), "Common Recharge",               500.0),
    # ── Sep 2024 ──
    (date(2024, 9, 2),  "Common Recharge",              1000.0),
    (date(2024, 9, 8),  "Drain Making Expenses",        8840.0),
    (date(2024, 9, 9),  "Broom",                         100.0),
    (date(2024, 9, 12), "Common Recharge",              1000.0),
    (date(2024, 9, 12), "Caretaker Salary - Sep 2024", 12000.0),
    (date(2024, 9, 21), "Common Recharge",               500.0),
    (date(2024, 9, 23), "GMC Garbage (Feb-Sep)",        1000.0),
    (date(2024, 9, 23), "Plumbing",                      500.0),
    (date(2024, 9, 30), "Common Recharge",              1100.0),
    # ── Oct 2024 ──
    (date(2024, 10, 4),  "Common Recharge",             1000.0),
    (date(2024, 10, 10), "Caretaker Salary - Oct 2024",12000.0),
    (date(2024, 10, 14), "Common Recharge",              500.0),
    (date(2024, 10, 18), "Motor Repair",                1000.0),
    (date(2024, 10, 21), "Common Recharge",              500.0),
    (date(2024, 10, 24), "Common Recharge",              500.0),
    (date(2024, 10, 24), "Diwali Lights",               1420.0),
    (date(2024, 10, 24), "Diwali Fitting",              2500.0),
    (date(2024, 10, 27), "Common Recharge",              500.0),
    (date(2024, 10, 30), "Common Recharge",              500.0),
    # ── Nov 2024 ──
    (date(2024, 11, 3),  "Society Campus Cleaning",     1000.0),
    (date(2024, 11, 5),  "Cleaning Supplies",             50.0),
    (date(2024, 11, 5),  "Filter Candle Change",        2400.0),
    (date(2024, 11, 10), "Caretaker Salary - Nov 2024",12000.0),
    (date(2024, 11, 14), "Common Recharge",             2000.0),
    (date(2024, 11, 19), "Common Recharge",              500.0),
    (date(2024, 11, 23), "Common Recharge",              500.0),
    (date(2024, 11, 23), "Borewell Cleaning",           8000.0),
    (date(2024, 11, 23), "Borewell Cleaning Loan",      5000.0),
    (date(2024, 11, 27), "Common Recharge",              500.0),
    # ── Dec 2024 ──
    (date(2024, 12, 4),  "Common Recharge",              600.0),
    (date(2024, 12, 8),  "Common Recharge",              500.0),
    (date(2024, 12, 10), "Caretaker Salary - Dec 2024",12000.0),
    (date(2024, 12, 14), "Common Recharge",              500.0),
    (date(2024, 12, 19), "Common Recharge",              500.0),
    (date(2024, 12, 25), "Common Recharge",              600.0),
    (date(2024, 12, 31), "Loan Payment",                1000.0),
    # ── Jan 2025 ──
    (date(2025, 1, 1),  "Common Recharge",               700.0),
    (date(2025, 1, 7),  "Common Recharge",               500.0),
    (date(2025, 1, 14), "Common Recharge",               700.0),
    (date(2025, 1, 11), "Electrical and Plumbing Works",1200.0),
    (date(2025, 1, 11), "Caretaker Salary - Jan 2025", 12000.0),
    # ── Feb 2025 ──
    (date(2025, 2, 13), "Caretaker Salary - Feb 2025", 12000.0),
    (date(2025, 2, 13), "Boring Cleaning Loan Payment", 1000.0),
    (date(2025, 2, 16), "Common Recharge",               500.0),
    (date(2025, 2, 20), "Common Recharge",               500.0),
    (date(2025, 2, 23), "Motor Switch Repair",           450.0),
    (date(2025, 2, 24), "Common Recharge",               500.0),
    # ── Mar 2025 ──
    (date(2025, 3, 1),  "Common Recharge",               500.0),
    (date(2025, 3, 1),  "Septic Tank & Drain Outlet Repair", 5580.0),
    (date(2025, 3, 1),  "Broom",                         100.0),
    (date(2025, 3, 6),  "Common Recharge",               500.0),
    (date(2025, 3, 9),  "Common Recharge",               500.0),
    (date(2025, 3, 10), "Boring Cleaning Loan Payment", 1000.0),
    (date(2025, 3, 15), "Common Recharge",               500.0),
    (date(2025, 3, 15), "Caretaker Salary - Mar 2025", 12000.0),
    (date(2025, 3, 18), "Common Recharge",               500.0),
    (date(2025, 3, 25), "Common Recharge",               500.0),
    (date(2025, 3, 31), "Common Recharge",               500.0),
    # ── Apr 2025 ──
    (date(2025, 4, 3),  "Water Tank Fillup for Backwash", 500.0),
    (date(2025, 4, 3),  "Water Tank Fillup #2",          500.0),
    (date(2025, 4, 4),  "Common Recharge",               500.0),
    (date(2025, 4, 6),  "Common Recharge",               500.0),
    (date(2025, 4, 9),  "Common Recharge",               500.0),
    (date(2025, 4, 10), "Filter Candle Change",         2400.0),
    (date(2025, 4, 10), "Water Tank Fillup",             500.0),
    (date(2025, 4, 10), "Caretaker Salary - Apr 2025", 12000.0),
    (date(2025, 4, 14), "Common Recharge",               500.0),
    (date(2025, 4, 21), "Common Recharge",               500.0),
    (date(2025, 4, 28), "Common Recharge",               600.0),
    (date(2025, 4, 28), "Kudal (Land Digger)",           320.0),
    (date(2025, 4, 28), "Net for Filter (2 pcs)",        300.0),
    # ── May 2025 ──
    (date(2025, 5, 1),  "Common Recharge",               500.0),
    (date(2025, 5, 1),  "Campus Cleaning",               700.0),
    (date(2025, 5, 1),  "Loan Payment to JP Saxena",    1000.0),
    (date(2025, 5, 7),  "Common Recharge",               600.0),
    (date(2025, 5, 13), "Common Recharge",               700.0),
    (date(2025, 5, 13), "Caretaker Salary - May 2025", 12000.0),
    (date(2025, 5, 18), "Common Recharge",               500.0),
    (date(2025, 5, 20), "GMC Garbage Payment",          2000.0),
    (date(2025, 5, 23), "Common Recharge",               500.0),
    (date(2025, 5, 26), "Tank Cleaning",                1000.0),
    (date(2025, 5, 28), "Common Recharge",               500.0),
    (date(2025, 5, 30), "GMC Garbage (Feb-May 2025)",   2000.0),
    # ── Jun 2025 ──
    (date(2025, 6, 2),  "Door Mat for Terrace",          275.0),
    (date(2025, 6, 5),  "Garbage Bin Cover",            3000.0),
    (date(2025, 6, 5),  "Common Recharge",               500.0),
    (date(2025, 6, 6),  "Umbrella for Caretaker",        250.0),
    (date(2025, 6, 6),  "Phenyl",                        100.0),
    (date(2025, 6, 9),  "Common Recharge",               500.0),
    (date(2025, 6, 13), "Common Recharge",               500.0),
    (date(2025, 6, 14), "Caretaker Salary - Jun 2025", 12000.0),
    (date(2025, 6, 14), "Motor Change",                 9900.0),
    (date(2025, 6, 19), "Common Recharge",               500.0),
    (date(2025, 6, 25), "Common Recharge",               500.0),
    # ── Jul 2025 ──
    (date(2025, 7, 1),  "Common Recharge",               500.0),
    (date(2025, 7, 1),  "Filter Candle Change",         2900.0),
    (date(2025, 7, 9),  "Common Recharge",               500.0),
    (date(2025, 7, 14), "Common Recharge",               500.0),
    (date(2025, 7, 15), "GMC Garbage (May-Jul)",        1500.0),
    (date(2025, 7, 21), "Common Recharge",               500.0),
    (date(2025, 7, 29), "Common Recharge",               600.0),
    (date(2025, 7, 30), "Caretaker Salary - Jul 2025", 12000.0),
    # ── Aug 2025 ──
    (date(2025, 8, 3),  "Common Recharge",               500.0),
    (date(2025, 8, 5),  "Broom",                         100.0),
    (date(2025, 8, 11), "Common Recharge",               600.0),
    (date(2025, 8, 13), "Phenyl and Bleaching Powder",   150.0),
    (date(2025, 8, 14), "Bush Cleaning near Boundary",   100.0),
    (date(2025, 8, 14), "Gate Wheel (Cash)",            1500.0),
    (date(2025, 8, 16), "Pipe Cost",                    3685.0),
    (date(2025, 8, 16), "Mechanic Cost",                2000.0),
    (date(2025, 8, 16), "Common Recharge",               500.0),
    (date(2025, 8, 16), "Electrician for Panel Check",   100.0),
    (date(2025, 8, 17), "Submersible Motor Change",    24000.0),
    (date(2025, 8, 17), "Security Fees - Aug 2025",    12000.0),
    (date(2025, 8, 17), "Cleaning",                     1000.0),
    # ── Sep 2025 ──
    (date(2025, 9, 2),  "Common Recharge",               700.0),
    (date(2025, 9, 5),  "GMC Garbage (Aug 2025)",        500.0),
    (date(2025, 9, 19), "Common Recharge",               600.0),
    (date(2025, 9, 26), "Common Recharge",               600.0),
    (date(2025, 9, 26), "Broom",                         100.0),
    (date(2025, 9, 27), "Security Fees - Sep 2025",    12000.0),
    (date(2025, 9, 27), "Filter Candle",                3400.0),
    (date(2025, 9, 27), "Cleaning",                     1000.0),
    # ── Oct 2025 ──
    (date(2025, 10, 8),  "Common Recharge",              600.0),
    (date(2025, 10, 8),  "Filter Candle",               2900.0),
    (date(2025, 10, 10), "Campus Cleaning & Misc",      1200.0),
    (date(2025, 10, 16), "Common Recharge",              500.0),
    (date(2025, 10, 18), "GMC Garbage Fee",              500.0),
    (date(2025, 10, 22), "Common Recharge",              600.0),
    (date(2025, 10, 22), "Diwali Lights & Misc",        2000.0),
    (date(2025, 10, 28), "Common Recharge",              500.0),
    (date(2025, 10, 28), "Security Fees - Oct 2025",   12000.0),
    # ── Nov 2025 ──
    (date(2025, 11, 8),  "Common Recharge",              600.0),
    (date(2025, 11, 12), "Caretaker Salary - Nov 2025",12000.0),
    (date(2025, 11, 14), "Common Recharge",              500.0),
    (date(2025, 11, 15), "GMC Garbage (Oct 2025)",       500.0),
    (date(2025, 11, 20), "Bleaching Powder (2 pkts)",     90.0),
    (date(2025, 11, 20), "Common Recharge",              500.0),
    (date(2025, 11, 25), "Paint, Broom and Bulb",        850.0),
    # ── Dec 2025 ──
    (date(2025, 12, 3),  "Garbage Drum Clean",            50.0),
    (date(2025, 12, 3),  "Common Recharge",              700.0),
    (date(2025, 12, 9),  "Paint, Thinner and Sand Paper", 560.0),
    (date(2025, 12, 9),  "Common Recharge",              500.0),
    (date(2025, 12, 10), "Bucket",                        80.0),
    (date(2025, 12, 12), "Caretaker Salary - Dec 2025",12000.0),
    (date(2025, 12, 15), "Gate and Transformer Painting", 700.0),
    (date(2025, 12, 15), "Duplicate Key Making & Repair", 200.0),
    (date(2025, 12, 22), "Switch Board & Electrician",   900.0),
    (date(2025, 12, 22), "Common Recharge",              600.0),
    (date(2025, 12, 23), "Filter Candle x4",            3400.0),
    (date(2025, 12, 27), "GMC Garbage (Nov & Dec)",     1000.0),
    (date(2025, 12, 29), "Common Recharge",              500.0),
    (date(2025, 12, 29), "Campus and Drain Cleaning",    720.0),
    (date(2025, 12, 29), "Connector",                     50.0),
]

# Monthly credit/income entries from the Excel sheets' credit side.
# (month_str, total_society_fees, balance_carried_forward)
REAL_CREDITS = [
    ("2024-01", 20500.0,  6176.0),
    ("2024-02", 20500.0,  5576.0),
    ("2024-03", 20500.0,  3351.0),
    ("2024-04", 20500.0,  6551.0),
    ("2024-05", 20500.0,  9051.0),
    ("2024-06", 20500.0,  9872.0),
    ("2024-07", 20500.0,  9872.0),
    ("2024-08", 20500.0, 16052.0),
    ("2024-09", 20500.0, 17592.0),
    ("2024-10", 20500.0, 12052.0),
    ("2024-11", 20500.0, 12132.0),
    ("2024-12", 20500.0,  5682.0),
    ("2025-01", 20500.0, 10482.0),
    ("2025-02", 20500.0, 15882.0),
    ("2025-03", 20500.0, 21432.0),
    ("2025-04", 20500.0, 19752.0),
    ("2025-05", 20500.0, 20632.0),
    ("2025-06", 20500.0, 19132.0),
    ("2025-07", 20500.0, 11607.0),
    ("2025-08", 20500.0, 13107.0),
    ("2025-09", 20500.0,  7372.0),
    ("2025-10", 20500.0,  8972.0),
    ("2025-11", 20500.0,  9272.0),
    ("2025-12", 20500.0, 15332.0),
]
# fmt: on


def _categorize_expense(description: str) -> str:
    """Map a raw expense description from the Excel sheet to a category."""
    desc = description.lower()
    if any(kw in desc for kw in ["recharge", "rechg", "common rech"]):
        return "Utilities"
    if any(kw in desc for kw in ["caretaker", "security fees", "security -"]):
        return "Salaries"
    if any(kw in desc for kw in [
        "filter", "candle", "broom", "jharu", "bleaching",
        "phenyl", "bucket", "door mat", "mat for",
        "net for", "bulb", "umbrella", "mop",
        "connector", "key making", "mobil for",
    ]):
        return "Maintenance"
    if any(kw in desc for kw in [
        "motor", "repair", "electric", "plumbing",
        "pipe", "gate wheel", "septic", "drain making",
        "switch", "panel", "submers", "painting",
        "paint", "kudal", "fire ext", "mechanic",
    ]):
        return "Repairs"
    if any(kw in desc for kw in [
        "cleaning", "clean", "garbage", "gmc",
        "tank", "campus", "bush", "grass",
    ]):
        return "Cleaning"
    if any(kw in desc for kw in ["diwali", "light", "festival", "event", "fitting"]):
        return "Events"
    if any(kw in desc for kw in ["loan", "boring", "borewell"]):
        return "Loan Payments"
    if any(kw in desc for kw in ["water tank", "fillup", "water shortage"]):
        return "Utilities"
    return "Maintenance"  # fallback


def run_seed():
    # ── 1. Roles ──
    roles = {
        name: Role(role_name=name)
        for name in ["secretary", "treasurer", "security", "resident", "committee"]
    }
    db.session.add_all(roles.values())

    # ── 2. Expense Categories (from real data) ──
    expense_categories = {
        name: ExpenseCategory(category_name=name)
        for name in [
            "Utilities", "Salaries", "Maintenance", "Repairs",
            "Cleaning", "Events", "Loan Payments",
        ]
    }
    db.session.add_all(expense_categories.values())

    # ── 3. Complaint Categories ──
    complaint_categories = {
        name: ComplaintCategory(name=name)
        for name in ["Plumbing", "Electrical", "Housekeeping", "Security", "Lift", "Other"]
    }
    db.session.add_all(complaint_categories.values())

    # ── 4. Vendors ──
    vendors = [
        Vendor(company_name="FixIt Plumbers", service_type="Plumbing",
               contact_person="Ramesh Yadav", phone="9800011001",
               email="fixit.plumbers@gmail.com"),
        Vendor(company_name="BrightSpark Electricals", service_type="Electrical",
               contact_person="Sunil Sharma", phone="9800022002",
               email="brightspark.elec@gmail.com"),
        Vendor(company_name="OtisCare Lift Services", service_type="Lift",
               contact_person="Vinod Kapoor", phone="9800033003",
               email="service@otiscare.in"),
        Vendor(company_name="CleanCo Facility Services", service_type="Housekeeping",
               contact_person="Geeta Bai", phone="9800044004",
               email="cleanco.goa@gmail.com"),
        Vendor(company_name="SecureForce Solutions", service_type="Security",
               contact_person="Major (Retd.) P.K. Singh", phone="9800055005",
               email="ops@secureforce.co.in"),
    ]
    db.session.add_all(vendors)

    # ── 5. Society (real details) ──
    society = Society(
        name="Silver Oaks Residency",
        registration_no="SOR-2024-9981",
        address="Sector 45, Cyber City, Gurugram",
        total_blocks=2,
    )
    db.session.add(society)
    db.session.flush()

    # ── 6. Flats (20 flats, Block A + B) ──
    flat_records = {}
    for block in ["A", "B"]:
        for floor in range(1, 6):
            for unit in [1, 2]:
                f_num = f"{block}-{floor}0{unit}"
                flat = Flat(
                    society_id=society.society_id,
                    flat_number=f_num, block_name=block, floor_no=floor,
                )
                db.session.add(flat)
                flat_records[f_num] = flat
    db.session.flush()

    # ── 7. Staff & Committee users ──
    def make_user(name, email, role_name):
        user = User(
            name=name, email=email,
            phone=f"9876543{random.randint(100, 999)}",
            role_id=roles[role_name].role_id, status="active",
        )
        user.set_password(DEMO_PASSWORD)
        db.session.add(user)
        db.session.flush()
        return user

    make_user("Shantanu Koirala", "secretary@habitia.test", "secretary")
    treasurer = make_user("Neha Gupta", "treasurer@habitia.test", "treasurer")
    make_user("Ramesh Watchman", "security@habitia.test", "security")
    make_user("Suresh Gatekeeper", "security2@habitia.test", "security")
    make_user("Anand Kumar", "committee@habitia.test", "committee")
    make_user("Priya Sharma", "committee2@habitia.test", "committee")

    # ── 8. Residents (18 residents in 18 of the 20 flats) ──
    resident_names = [
        "Anita Sharma", "Karan Mehta", "Rohan Iyer", "Sneha Desai",
        "Karan Malhotra", "Pooja Joshi", "Arjun Nair", "Kavya Menon",
        "Rahul Verma", "Anjali Saxena", "Aditya Rao", "Ishita Bhatia",
        "Varun Chauhan", "Meera Kapoor", "Siddharth Jain",
        "Tanvi Agarwal", "Rishabh Pandey", "Nidhi Tiwari",
    ]

    resident_profiles = []
    flat_keys = list(flat_records.keys())

    for i, name in enumerate(resident_names):
        if name == "Anita Sharma":
            email = "resident@habitia.test"
        elif name == "Karan Mehta":
            email = "karan.mehta@habitia.test"
        else:
            email_prefix = name.lower().replace(" ", ".")
            email = f"{email_prefix}@habitia.test"
        user = make_user(name, email, "resident")
        flat = flat_records[flat_keys[i]]
        profile = ResidentProfile(
            user_id=user.user_id, flat_id=flat.flat_id,
            ownership_type="owner" if i % 3 != 0 else "tenant",
            move_in_date=date(2023, random.randint(1, 12), random.randint(1, 28)),
            emergency_contact=f"9998887{random.randint(100, 999)}",
        )
        db.session.add(profile)
        resident_profiles.append(profile)
    db.session.flush()

    # ── 9. REAL Expenses from Excel data ──
    for exp_date, desc, amount in REAL_EXPENSES:
        cat_name = _categorize_expense(desc)
        db.session.add(Expense(
            category_id=expense_categories[cat_name].category_id,
            recorded_by=treasurer.user_id,
            amount=amount,
            description=desc,
            vendor=None,
            expense_date=exp_date,
        ))

    # ── 10. Maintenance Bills & Payments (from real credits) ──
    # Each month the society collects ₹20,500 total fees, split across
    # occupied flats. We generate individual bills per resident.
    for month_str, total_fees, _cf in REAL_CREDITS:
        year, month = map(int, month_str.split("-"))
        per_flat = round(total_fees / len(resident_profiles), 2)

        for profile in resident_profiles:
            # Most residents pay; a few might be pending for the latest month
            is_current = (year == 2025 and month == 12)
            if is_current and profile.resident_id == 1:
                is_paid = False
            else:
                is_paid = not is_current or random.random() > 0.33

            bill = MaintenanceBill(
                resident_id=profile.resident_id,
                bill_month=month_str,
                amount=per_flat,
                due_date=date(year, month, 5),
                status="paid" if is_paid else "pending",
            )
            db.session.add(bill)
            db.session.flush()

            if is_paid:
                pay_day = random.randint(1, 10)
                db.session.add(Payment(
                    bill_id=bill.bill_id,
                    amount_paid=per_flat,
                    payment_method=random.choice(["upi", "card", "bank_transfer"]),
                    transaction_ref=f"TXN-{year}{month:02d}-{random.randint(1000, 9999)}",
                    payment_date=datetime(year, month, pay_day, random.randint(9, 18), 0),
                ))

    # ── 11. Complaints (realistic variety) ──
    from app.models.complaints import ComplaintUpdate

    complaint_data = [
        # (category, title, description, priority, status, days_ago)
        ("Plumbing", "Leaking pipe in master bathroom",
         "Steady drip from the ceiling of flat B-201. Water is seeping through from the upstairs bathroom. Plaster is getting damaged.", "high", "open", 1),
        ("Electrical", "Corridor lights flickering on 4th floor",
         "Three tube lights on the 4th floor corridor of Block A have been flickering since yesterday evening. One has completely gone off.", "low", "resolved", 14),
        ("Security", "Unknown car parked in my reserved spot",
         "White Honda City (GJ-05-XX-1234) has been parked in spot A-101 since last night. This is my designated parking. Please get it towed.", "high", "in_progress", 2),
        ("Lift", "Block B lift making grinding noise",
         "The lift in Block B is making a loud grinding sound when moving between 2nd and 3rd floor. Residents are scared to use it.", "high", "open", 0),
        ("Housekeeping", "Garbage not collected from Block A lobby",
         "Dustbins in Block A ground floor lobby have been overflowing since yesterday morning. Bad smell spreading to the corridor.", "medium", "resolved", 7),
        ("Plumbing", "No water pressure in kitchen tap",
         "Kitchen tap in flat A-302 has very low pressure since yesterday morning. Bathroom taps are fine. Might be a valve issue.", "medium", "in_progress", 3),
        ("Other", "Loud music late at night from B-402",
         "Flat B-402 has been playing extremely loud music past midnight for the last 3 days. Multiple residents have complained verbally. Please issue a formal notice.", "low", "open", 5),
        ("Electrical", "Power outage in Block B common area",
         "The entire common area of Block B including stairwell lights and corridor fans are not working since the thunderstorm last night.", "high", "in_progress", 1),
        ("Plumbing", "Water tank overflow on terrace",
         "The overhead tank on Block A terrace is overflowing every evening around 6 PM. The float valve seems to be stuck. Water is wasting and causing algae on the wall.", "high", "resolved", 21),
        ("Housekeeping", "Staircase not cleaned for 3 days",
         "Block B staircase from ground to 3rd floor has not been swept or mopped for the last 3 days. Dust and mud everywhere.", "medium", "resolved", 10),
        ("Security", "Main gate left unattended",
         "The main gate was completely unattended between 2 PM and 3:30 PM today. Any outsider could have walked in. This is a serious security concern.", "high", "resolved", 5),
        ("Lift", "Lift door not closing properly",
         "Block A lift door takes 3-4 attempts to close properly. Sometimes it opens back up automatically. Dangerous for children and elderly.", "high", "open", 2),
        ("Other", "Stray dogs entering the campus",
         "Stray dogs have been entering the campus through the back gate which is broken. They bark all night and have chased children twice this week.", "medium", "open", 4),
        ("Electrical", "Intercom not working in A-201",
         "Flat A-201 intercom has been dead for 2 weeks. Security cannot buzz us for visitors and couriers. Have to use mobile every time.", "low", "in_progress", 12),
        ("Plumbing", "Sewage smell from drain near Block B",
         "Strong sewage smell coming from the open drain near Block B entrance, especially in the evenings. Extremely unpleasant and unhygienic.", "medium", "open", 3),
    ]

    sec_user = User.query.filter_by(email="secretary@habitia.test").first()
    sec_user_id = sec_user.user_id

    for cat_name, title, desc, priority, status, days_ago in complaint_data:
        c = Complaint(
            resident_id=random.choice(resident_profiles).resident_id,
            category_id=complaint_categories[cat_name].category_id,
            title=title, description=desc,
            priority=priority, status=status,
        )
        # Backdate created_at for realism
        c.created_at = datetime.now(timezone.utc) - timedelta(days=days_ago, hours=random.randint(6, 18))
        db.session.add(c)
        db.session.flush()
        if status != "resolved":
            routing_service.auto_assign(c)

        # Add realistic complaint updates / history for resolved and in_progress complaints
        if status == "resolved":
            db.session.add(ComplaintUpdate(
                complaint_id=c.complaint_id, updated_by=sec_user_id,
                remarks="Acknowledged. Assigning vendor for inspection.",
                status_after_update="in_progress",
                created_at=c.created_at + timedelta(hours=random.randint(2, 8)),
            ))
            db.session.add(ComplaintUpdate(
                complaint_id=c.complaint_id, updated_by=sec_user_id,
                remarks="Vendor visited and fixed the issue. Verified by committee member on site.",
                status_after_update="resolved",
                created_at=c.created_at + timedelta(days=random.randint(1, 3)),
            ))
        elif status == "in_progress":
            db.session.add(ComplaintUpdate(
                complaint_id=c.complaint_id, updated_by=sec_user_id,
                remarks="Received. Vendor has been notified and will visit tomorrow.",
                status_after_update="in_progress",
                created_at=c.created_at + timedelta(hours=random.randint(1, 6)),
            ))

    # ── 12. Community (Announcements, Documents, Polls) ──
    from app.models.community import Announcement, Document, Poll, PollOption, PollVote
    from app.models.operations import StaffMember, UtilityMeterReading, WorkItem
    from app.models.security import Courier, Visitor, VisitorPass

    comm1_user_id = User.query.filter_by(email="committee@habitia.test").first().user_id

    # -- Announcements (realistic society notices) --
    announcements = [
        ("Annual General Meeting — Sunday, 10 AM",
         "Dear Residents,\n\nThe Annual General Meeting (AGM) of Silver Oaks Residency is scheduled for this Sunday at 10:00 AM in the community hall. Agenda includes:\n\n1. Approval of last year's audited accounts\n2. Budget proposal for 2026-27\n3. Election of new committee members\n4. Discussion on CCTV upgrade proposal\n5. Open floor for resident concerns\n\nPlease make it a point to attend. Proxy forms are available at the secretary's office.\n\n— Society Secretary",
         sec_user_id, True, 0),
        ("Water Supply Disruption — 14th August",
         "Due to GMC pipeline maintenance work on the main road, water supply will be disrupted on 14th August from 6 AM to 6 PM. Please store sufficient water the previous night. The society's borewell will be operational as backup.\n\nThank you for your cooperation.",
         sec_user_id, True, 2),
        ("Lift Maintenance Notice — Block A",
         "The lift in Block A will undergo scheduled maintenance on Saturday from 2:00 PM to 5:00 PM. During this time, residents are requested to use the staircase. We apologize for the inconvenience.\n\nThe maintenance is being carried out by OtisCare and includes cable inspection and motor lubrication.",
         sec_user_id, False, 5),
        ("Monsoon Preparedness Advisory",
         "With the monsoon season in full swing, residents are advised to:\n\n• Remove all loose items from balconies (flower pots, chairs, drying racks)\n• Ensure windows are properly latched before leaving home\n• Report any water seepage or leakage immediately to the office\n• Avoid parking two-wheelers near trees\n• Keep emergency numbers handy\n\nThe society has stocked sandbags at the ground floor entrance of both blocks as a precaution.",
         sec_user_id, False, 8),
        ("New Parking Rules Effective from 1st September",
         "After discussions in the last committee meeting, the following parking rules are now in effect:\n\n1. Each flat is entitled to ONE reserved car parking spot only\n2. Visitor parking is limited to the 6 marked visitor spots near the main gate\n3. Two-wheeler parking is on the designated covered area only\n4. No parking in front of the fire exit or on the ramp\n5. Violators will be issued a warning notice; repeat offenders will be fined ₹500\n\nParking stickers will be distributed flat-wise next week. Please collect yours from the guard room.",
         sec_user_id, False, 15),
        ("Diwali Celebration — Community Event",
         "Silver Oaks Residency Diwali Celebration 🪔\n\nDate: Saturday, 25th October\nTime: 6:30 PM onwards\nVenue: Society Garden & Community Hall\n\nActivities:\n• Rangoli competition (Adults & Kids categories)\n• Lamp lighting ceremony at 7 PM\n• Potluck dinner — sign up on the notice board\n• Cultural performances by residents\n\nContributions for decoration: ₹200 per flat (optional)\n\nLet's celebrate together as one family!",
         comm1_user_id, False, 45),
        ("Society Audit Report — FY 2024-25 Available",
         "The audited financial statement for FY 2024-25 has been completed by M/s Sharma & Associates, Chartered Accountants. The report is available for viewing at the secretary's office during office hours (10 AM - 1 PM, Mon-Sat).\n\nKey highlights:\n• Total income: ₹4,92,000\n• Total expenditure: ₹4,90,024\n• Closing balance: ₹15,332\n• No financial irregularities found\n\nHard copies can be requested at ₹50/copy.",
         sec_user_id, False, 30),
        ("Pest Control Drive — 20th August",
         "A professional pest control drive will be conducted across all common areas on Wednesday, 20th August from 9 AM to 12 PM.\n\nAreas covered: Staircases, lift lobbies, garbage room, garden, basement\n\nResidents who wish to get their individual flats treated can register by calling the office (charges: ₹400/flat). Last date for registration: 18th August.",
         sec_user_id, False, 3),
        ("CCTV Camera Installation Update",
         "We are pleased to inform you that 8 new HD CCTV cameras have been installed at the following locations:\n\n1. Main gate (2 cameras — entry & exit)\n2. Block A ground floor lobby\n3. Block B ground floor lobby\n4. Parking area (2 cameras)\n5. Garden area\n6. Back gate\n\nThe NVR system with 30-day recording storage has been set up in the guard room. Committee members can access footage upon written request.\n\nTotal cost: ₹45,000 (approved in last AGM)",
         comm1_user_id, False, 20),
        ("Independence Day Celebration Photos",
         "Thank you to everyone who joined our Independence Day celebration on 15th August! 🇮🇳\n\nSpecial thanks to:\n• Mr. Arjun Nair for the flag hoisting\n• The children who performed patriotic songs\n• Mrs. Kavya Menon for organizing refreshments\n\nPhotos have been shared in the WhatsApp group. Please contact the office if you'd like printed copies.",
         sec_user_id, False, 7),
    ]

    for title, body, author_id, pinned, days_ago in announcements:
        ann = Announcement(
            title=title, body=body,
            author_user_id=author_id, pinned=pinned,
        )
        ann.created_at = datetime.now(timezone.utc) - timedelta(days=days_ago, hours=random.randint(8, 14))
        db.session.add(ann)

    # -- Documents (society documents with real placeholder files) --
    import os

    upload_dir = os.path.join(os.path.dirname(os.path.dirname(__file__)), "instance", "uploads", "documents")
    os.makedirs(upload_dir, exist_ok=True)

    document_data = [
        ("Society_Bylaws_2024.pdf", "PDF", 245760, "Legal",
         "Official bylaws and rules of Silver Oaks Residency as amended in AGM 2024."),
        ("AGM_Minutes_March_2025.pdf", "PDF", 189440, "Meetings",
         "Minutes of the Annual General Meeting held on 16th March 2025."),
        ("Audit_Report_FY2024-25.pdf", "PDF", 512000, "Finance",
         "Audited financial statement for FY 2024-25 by M/s Sharma & Associates, CA."),
        ("Fire_Safety_Certificate_2025.pdf", "PDF", 102400, "Safety",
         "Fire safety compliance certificate issued by the Fire Department."),
        ("Maintenance_Rate_Card_2025.xlsx", "XLSX", 35840, "Finance",
         "Flat-wise monthly maintenance rates effective from April 2025."),
        ("Committee_Members_2025.pdf", "PDF", 81920, "Legal",
         "List of elected committee members for the term 2025-2027."),
        ("Pest_Control_Contract_2025.pdf", "PDF", 143360, "Maintenance",
         "Annual pest control service contract with CleanGuard Pest Solutions."),
        ("Insurance_Policy_Society.pdf", "PDF", 276480, "Legal",
         "Building insurance policy document — valid till March 2026."),
    ]

    for filename, ftype, size, category, _desc in document_data:
        filepath = os.path.join(upload_dir, filename)
        if not os.path.exists(filepath):
            with open(filepath, "wb") as f:
                f.write(b"%" + filename.encode() + b" placeholder")  # minimal placeholder
        db.session.add(Document(
            name=filename, file_type=ftype, size_bytes=size,
            category=category, storage_path=filepath,
            uploaded_by=sec_user_id,
        ))

    # -- Polls (one closed with results, one active, one upcoming-ish) --
    # Poll 1: Closed poll — gym equipment (decided)
    poll1 = Poll(
        question="Should we upgrade the gym equipment this year?",
        closes_on=date.today() - timedelta(days=10),
        created_by=sec_user_id,
    )
    poll1.created_at = datetime.now(timezone.utc) - timedelta(days=20)
    db.session.add(poll1)
    db.session.flush()
    p1_opt1 = PollOption(poll_id=poll1.poll_id, text="Yes, buy new treadmills and dumbbells", display_order=1)
    p1_opt2 = PollOption(poll_id=poll1.poll_id, text="No, current equipment is fine for now", display_order=2)
    p1_opt3 = PollOption(poll_id=poll1.poll_id, text="Yes, but only if cost is under ₹50,000", display_order=3)
    db.session.add_all([p1_opt1, p1_opt2, p1_opt3])
    db.session.flush()
    for prof in resident_profiles[:14]:
        db.session.add(PollVote(
            poll_id=poll1.poll_id,
            option_id=random.choice([p1_opt1.option_id, p1_opt2.option_id, p1_opt3.option_id]),
            user_id=prof.user_id,
        ))

    # Poll 2: Active poll — CCTV upgrade
    poll2 = Poll(
        question="Should we install CCTV cameras in the parking area? (Estimated cost: ₹25,000 from society fund)",
        closes_on=date.today() + timedelta(days=5),
        created_by=sec_user_id,
    )
    db.session.add(poll2)
    db.session.flush()
    p2_opt1 = PollOption(poll_id=poll2.poll_id, text="Yes, safety is the priority", display_order=1)
    p2_opt2 = PollOption(poll_id=poll2.poll_id, text="No, the current setup is sufficient", display_order=2)
    p2_opt3 = PollOption(poll_id=poll2.poll_id, text="Yes, but split the cost equally among flats", display_order=3)
    db.session.add_all([p2_opt1, p2_opt2, p2_opt3])
    db.session.flush()
    for prof in resident_profiles[:8]:
        db.session.add(PollVote(
            poll_id=poll2.poll_id,
            option_id=random.choice([p2_opt1.option_id, p2_opt2.option_id, p2_opt3.option_id]),
            user_id=prof.user_id,
        ))

    # Poll 3: Active poll — weekend cleaning schedule
    poll3 = Poll(
        question="Should we change weekend common area cleaning to Saturday instead of Sunday?",
        closes_on=date.today() + timedelta(days=12),
        created_by=comm1_user_id,
    )
    db.session.add(poll3)
    db.session.flush()
    p3_opt1 = PollOption(poll_id=poll3.poll_id, text="Saturday morning (before 10 AM)", display_order=1)
    p3_opt2 = PollOption(poll_id=poll3.poll_id, text="Keep Sunday as-is", display_order=2)
    db.session.add_all([p3_opt1, p3_opt2])
    db.session.flush()
    for prof in resident_profiles[:5]:
        db.session.add(PollVote(
            poll_id=poll3.poll_id,
            option_id=random.choice([p3_opt1.option_id, p3_opt2.option_id]),
            user_id=prof.user_id,
        ))

    # ── 13. Security (Visitors, Couriers) — realistic variety ──
    visitor_data = [
        ("Raju Kumar (Plumber)", "9988776655", "Aadhaar-XXXX4231"),
        ("Sunita Devi (Maid)", "9988776656", "Aadhaar-XXXX5678"),
        ("Deepak Electricals", "9871234567", "Aadhaar-XXXX9012"),
        ("Meena (Cook)", "9876541230", "Aadhaar-XXXX3456"),
        ("Rajesh Carpenter", "9845671234", "Aadhaar-XXXX7890"),
        ("Dr. Sanjay Mehta", "9812345678", None),
        ("Anil Kumar (AC Repair)", "9834567890", "DL-XXXX1234"),
        ("Priya Sharma (Tutor)", "9856789012", None),
        ("FedEx Delivery — Pankaj", "9823456789", "Company-ID-FX892"),
        ("Swiggy Delivery", "9878901234", None),
    ]

    visitors = []
    for name, phone, id_proof in visitor_data:
        v = Visitor(name=name, phone=phone, id_proof=id_proof)
        db.session.add(v)
        visitors.append(v)
    db.session.flush()

    # Visitor passes — mix of single visits and recurring
    visitor_passes = [
        # (visitor_idx, resident_idx, purpose, status, pass_type, valid_days, pass_code)
        (0, 0, "Fix kitchen sink leak", "inside", "single_visit", None, None),
        (1, 1, "Daily housekeeping", "verified", "recurring", 90, "SO-MAID-A102"),
        (2, 4, "Repair corridor light fitting", "verified", "single_visit", None, None),
        (3, 2, "Daily cooking", "verified", "recurring", 60, "SO-COOK-A201"),
        (4, 6, "Wardrobe repair work", "expired", "single_visit", None, None),
        (5, 8, "Medical checkup for elderly resident", "verified", "single_visit", None, None),
        (6, 10, "AC annual maintenance", "awaiting", "single_visit", None, None),
        (7, 3, "Tuition for kids — Mon/Wed/Fri", "verified", "recurring", 120, "SO-TUTOR-A202"),
        (8, 5, "Package delivery", "inside", "single_visit", None, None),
        (9, 12, "Food delivery", "expired", "single_visit", None, None),
    ]

    for v_idx, r_idx, purpose, status, ptype, valid_days, pcode in visitor_passes:
        vp = VisitorPass(
            resident_id=resident_profiles[r_idx].resident_id,
            visitor_id=visitors[v_idx].visitor_id,
            visit_date=datetime.now(timezone.utc) - timedelta(hours=random.randint(0, 48)) if ptype == "single_visit" else None,
            purpose=purpose, status=status, pass_type=ptype,
            valid_until=date.today() + timedelta(days=valid_days) if valid_days else None,
            pass_code=pcode,
        )
        db.session.add(vp)

    # Couriers — realistic delivery partner variety
    courier_data = [
        (0, "Amazon", "AMZ-IN-9912834561", "at-gate"),
        (1, "Flipkart", "FKT-OD-7823456", "collected"),
        (2, "Myntra", "MYN-2025-445612", "at-gate"),
        (4, "Amazon", "AMZ-IN-1123456789", "collected"),
        (6, "Meesho", "MSH-98765432", "at-gate"),
        (8, "BigBasket", "BB-ORD-2025-7891", "collected"),
        (10, "Swiggy Instamart", "SWG-IM-334455", "at-gate"),
        (14, "DTDC Express", "DTDC-G45782341IN", "at-gate"),
    ]

    for r_idx, partner, tracking, status in courier_data:
        c = Courier(
            resident_id=resident_profiles[r_idx].resident_id,
            courier_partner=partner, tracking_number=tracking, status=status,
        )
        if status == "collected":
            c.received_at = datetime.now(timezone.utc) - timedelta(hours=random.randint(2, 24))
        db.session.add(c)

    # ── 14. Operations (Staff, Utilities, WorkItems) ──
    db.session.add_all([
        StaffMember(name="Ram Bahadur", designation="Security",
                    shift="Night", phone="9900990011", present=True),
        StaffMember(name="Sukhdev Singh", designation="Security",
                    shift="Day", phone="9900990012", present=True),
        StaffMember(name="Lakshmi Devi", designation="Housekeeping",
                    shift="Morning", phone="9900990022", present=True),
        StaffMember(name="Kamla Bai", designation="Housekeeping",
                    shift="Day", phone="9900990023", present=True),
        StaffMember(name="Harish Patel", designation="Gardener",
                    shift="Day", phone="9900990033", present=False),
        StaffMember(name="Mohan Lal", designation="Electrician",
                    shift="On-call", phone="9900990044", present=True),
        StaffMember(name="Dinesh Kumar", designation="Plumber",
                    shift="On-call", phone="9900990055", present=True),
    ])

    # Utility meter readings — 6 months of history for both blocks
    meter_history = [
        # Block A electricity
        ("Block A", "electricity", "2025-07", 12800.0, 13450.0),
        ("Block A", "electricity", "2025-08", 13450.0, 14100.5),
        ("Block A", "electricity", "2025-09", 14100.5, 14520.0),
        ("Block A", "electricity", "2025-10", 14520.0, 14850.0),
        ("Block A", "electricity", "2025-11", 14850.0, 15200.0),
        ("Block A", "electricity", "2025-12", 15200.0, 15680.5),
        # Block B electricity
        ("Block B", "electricity", "2025-07", 11200.0, 11780.0),
        ("Block B", "electricity", "2025-08", 11780.0, 12350.5),
        ("Block B", "electricity", "2025-09", 12350.5, 12720.0),
        ("Block B", "electricity", "2025-10", 12720.0, 13050.0),
        ("Block B", "electricity", "2025-11", 13050.0, 13400.0),
        ("Block B", "electricity", "2025-12", 13400.0, 13820.0),
        # Block A water
        ("Block A", "water", "2025-07", 1450.0, 1580.5),
        ("Block A", "water", "2025-08", 1580.5, 1720.0),
        ("Block A", "water", "2025-09", 1720.0, 1850.0),
        ("Block A", "water", "2025-10", 1850.0, 1960.5),
        ("Block A", "water", "2025-11", 1960.5, 2080.0),
        ("Block A", "water", "2025-12", 2080.0, 2210.0),
        # Block B water
        ("Block B", "water", "2025-07", 1320.0, 1440.0),
        ("Block B", "water", "2025-08", 1440.0, 1570.0),
        ("Block B", "water", "2025-09", 1570.0, 1690.5),
        ("Block B", "water", "2025-10", 1690.5, 1810.0),
        ("Block B", "water", "2025-11", 1810.0, 1950.0),
        ("Block B", "water", "2025-12", 1950.0, 2100.5),
    ]

    for block, mtype, month, prev, curr in meter_history:
        db.session.add(UtilityMeterReading(
            block_name=block, meter_type=mtype,
            previous_reading=prev, current_reading=curr,
            reading_month=month, recorded_by=sec_user_id,
        ))

    # Work items — mix of completed, in-progress, and upcoming
    db.session.add_all([
        WorkItem(
            title="Lobby Painting — Block A & B",
            vendor_id=vendors[3].vendor_id, progress_percent=45,
            due_date=date.today() + timedelta(days=10),
            status="in-progress", created_by=sec_user_id),
        WorkItem(
            title="Lift Wire Rope Replacement — Block B",
            vendor_id=vendors[2].vendor_id, progress_percent=100,
            due_date=date.today() - timedelta(days=5),
            status="done", created_by=sec_user_id),
        WorkItem(
            title="Borewell Motor Installation",
            vendor_id=vendors[0].vendor_id, progress_percent=100,
            due_date=date.today() - timedelta(days=15),
            status="done", created_by=sec_user_id),
        WorkItem(
            title="CCTV Camera Installation (8 units)",
            vendor_id=vendors[4].vendor_id, progress_percent=75,
            due_date=date.today() + timedelta(days=3),
            status="in-progress", created_by=sec_user_id),
        WorkItem(
            title="Boundary Wall Waterproofing",
            vendor_id=vendors[3].vendor_id, progress_percent=10,
            due_date=date.today() + timedelta(days=25),
            status="in-progress", created_by=sec_user_id),
    ])

    db.session.commit()

