"""ORM models. All persistence goes through SQLAlchemy — no raw SQL."""

from datetime import date, datetime
from typing import Optional

from sqlalchemy import Date, DateTime, Float, ForeignKey, String, Text, func
from sqlalchemy.orm import Mapped, mapped_column, relationship

from resonance.extensions import db


class User(db.Model):
    """Local profile row keyed to a Clerk user id. Passwords never live here."""

    __tablename__ = "users"

    id: Mapped[int] = mapped_column(primary_key=True)
    clerk_user_id: Mapped[str] = mapped_column(String(64), unique=True, index=True)
    email: Mapped[str] = mapped_column(String(255), default="")
    display_name: Mapped[str] = mapped_column(String(120), default="")
    created_at: Mapped[datetime] = mapped_column(DateTime, server_default=func.now())

    pets: Mapped[list["Pet"]] = relationship(
        back_populates="owner",
        cascade="all, delete-orphan",
        passive_deletes=True,
    )

    @classmethod
    def get_by_clerk_id(cls, clerk_user_id: str) -> Optional["User"]:
        return db.session.execute(
            db.select(cls).filter_by(clerk_user_id=clerk_user_id)
        ).scalar_one_or_none()

    @classmethod
    def upsert_from_clerk(
        cls, clerk_user_id: str, email: str, display_name: str
    ) -> "User":
        user = cls.get_by_clerk_id(clerk_user_id)
        if user is None:
            user = cls(
                clerk_user_id=clerk_user_id,
                email=email,
                display_name=display_name,
            )
            db.session.add(user)
        else:
            user.email = email or user.email
            user.display_name = display_name or user.display_name
        db.session.commit()
        return user


class Pet(db.Model):
    """Canine subject. Deleting a pet cascade-deletes its weight history."""

    __tablename__ = "pets"

    id: Mapped[int] = mapped_column(primary_key=True)
    user_id: Mapped[int] = mapped_column(
        ForeignKey("users.id", ondelete="CASCADE"), index=True
    )
    name: Mapped[str] = mapped_column(String(80))
    breed: Mapped[str] = mapped_column(String(80), default="")
    sex: Mapped[str] = mapped_column(String(16), default="unknown")
    reproductive_status: Mapped[str] = mapped_column(String(16), default="neutered")
    birth_date: Mapped[Optional[date]] = mapped_column(Date, nullable=True)
    activity_level: Mapped[str] = mapped_column(String(24), default="typical")
    target_weight_kg: Mapped[Optional[float]] = mapped_column(Float, nullable=True)
    notes: Mapped[str] = mapped_column(Text, default="")
    created_at: Mapped[datetime] = mapped_column(DateTime, server_default=func.now())

    owner: Mapped[User] = relationship(back_populates="pets")
    weight_records: Mapped[list["WeightRecord"]] = relationship(
        back_populates="pet",
        cascade="all, delete-orphan",
        passive_deletes=True,
        order_by="WeightRecord.recorded_on.asc()",
    )

    @classmethod
    def for_owner(cls, user_id: int) -> list["Pet"]:
        return list(
            db.session.execute(
                db.select(cls).filter_by(user_id=user_id).order_by(cls.name)
            ).scalars()
        )

    @classmethod
    def get_owned(cls, pet_id: int, user_id: int) -> Optional["Pet"]:
        return db.session.execute(
            db.select(cls).filter_by(id=pet_id, user_id=user_id)
        ).scalar_one_or_none()

    def age_years(self, on: Optional[date] = None) -> Optional[float]:
        if self.birth_date is None:
            return None
        on = on or date.today()
        return max((on - self.birth_date).days / 365.25, 0.0)

    def latest_weight(self) -> Optional["WeightRecord"]:
        if not self.weight_records:
            return None
        return max(self.weight_records, key=lambda row: row.recorded_on)


class WeightRecord(db.Model):
    __tablename__ = "weight_records"

    id: Mapped[int] = mapped_column(primary_key=True)
    pet_id: Mapped[int] = mapped_column(
        ForeignKey("pets.id", ondelete="CASCADE"), index=True
    )
    recorded_on: Mapped[date] = mapped_column(Date, index=True)
    weight_kg: Mapped[float] = mapped_column(Float)
    created_at: Mapped[datetime] = mapped_column(DateTime, server_default=func.now())

    pet: Mapped[Pet] = relationship(back_populates="weight_records")


class ContactInquiry(db.Model):
    __tablename__ = "contact_inquiries"

    id: Mapped[int] = mapped_column(primary_key=True)
    name: Mapped[str] = mapped_column(String(120))
    email: Mapped[str] = mapped_column(String(255))
    topic: Mapped[str] = mapped_column(String(80), default="general")
    message: Mapped[str] = mapped_column(Text)
    created_at: Mapped[datetime] = mapped_column(DateTime, server_default=func.now())
