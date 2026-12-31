import uuid
from typing import Optional

from sqlalchemy.orm import Session

from app.models.profile import Profile


def get_by_id(db: Session, user_id: uuid.UUID) -> Optional[Profile]:
    return db.get(Profile, user_id)


def update_display_name(db: Session, profile: Profile, display_name: str) -> Profile:
    profile.display_name = display_name
    db.add(profile)
    db.commit()
    db.refresh(profile)
    return profile