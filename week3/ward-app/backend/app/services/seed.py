"""Demo accounts: one patient (the replayed CGMacros persona) and one clinician."""
from __future__ import annotations

from sqlalchemy import select
from sqlalchemy.orm import Session

from ..core.config import Settings
from ..core.security import hash_password
from ..db.models import User


def seed_demo_users(db: Session, settings: Settings, patient_id: str) -> None:
    demo = [
        ("patient", settings.demo_patient_password.get_secret_value(), "patient", "Demo patient (P036)", patient_id),
        ("clinician", settings.demo_clinician_password.get_secret_value(), "clinician", "Dr. Demo Clinician", None),
    ]
    for username, password, role, name, pid in demo:
        if db.scalar(select(User).where(User.username == username)) is None:
            db.add(User(username=username, password_hash=hash_password(password), role=role,
                        display_name=name, patient_id=pid))
    db.commit()
