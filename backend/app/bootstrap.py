"""
Bootstrap — creates a REAL society and its first real secretary account.

`flask seed` (app/seed.py) is for local development and demos: it wipes
the database and fills it with fictional Green Valley Heights data. This
is the opposite — it's how you start a real, live deployment: create the
tables (empty), register the five roles, and create exactly one real
account (a secretary) who can then log in and use the onboarding
endpoints (POST /api/v1/society, /api/v1/flats, /api/v1/users) to add
everything else for real.

Usage:
    flask --app run bootstrap \\
        --society-name "Your Society Name" \\
        --secretary-name "Your Name" \\
        --secretary-email "you@example.com"

A random, secure temporary password is generated and printed ONCE — it is
never stored in plaintext or logged anywhere else. The account is created
with must_change_password=True, so the very first login is required to
set a real password before anything else can be done.

This does NOT drop existing tables — safe to run once against a fresh
empty database. Running it twice will simply fail with "already exists"
errors rather than silently duplicating data.
"""
import click

from app.extensions import db
from app.models import Role, Society, User
from app.services.onboarding_service import generate_temp_password


def register_cli(app):
    @app.cli.command("bootstrap")
    @click.option("--society-name", required=True, help="Your society's real name.")
    @click.option("--secretary-name", required=True, help="The first secretary's real name.")
    @click.option("--secretary-email", required=True, help="The first secretary's real email — this is their login.")
    def bootstrap_command(society_name, secretary_name, secretary_email):
        with app.app_context():
            db.create_all()

            if Society.query.first():
                click.echo("A society already exists — bootstrap only runs once. Use the onboarding API to make changes.")
                return

            for role_name in ["secretary", "treasurer", "security", "resident", "committee"]:
                if not Role.query.filter_by(role_name=role_name).first():
                    db.session.add(Role(role_name=role_name))
            db.session.commit()

            society = Society(name=society_name)
            db.session.add(society)

            secretary_role = Role.query.filter_by(role_name="secretary").first()
            temp_password = generate_temp_password()
            secretary = User(
                name=secretary_name,
                email=secretary_email.lower().strip(),
                role_id=secretary_role.role_id,
                status="active",
                must_change_password=True,
            )
            secretary.set_password(temp_password)
            db.session.add(secretary)
            db.session.commit()

            click.echo("")
            click.echo("=" * 60)
            click.echo(f"Society '{society_name}' created.")
            click.echo(f"Secretary account: {secretary_email}")
            click.echo(f"Temporary password: {temp_password}")
            click.echo("This password is shown ONLY here — it is not stored anywhere in plaintext.")
            click.echo("Log in and change it immediately via POST /api/v1/auth/change-password.")
            click.echo("=" * 60)
