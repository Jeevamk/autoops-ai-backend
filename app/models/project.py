
import uuid
from datetime import datetime

from sqlalchemy import String, DateTime, ForeignKey, Uuid, Text
from sqlalchemy.orm import Mapped, mapped_column

from app.db.base import Base


class Project(Base):
    __tablename__ = "projects"

    id: Mapped[uuid.UUID] = mapped_column(
        Uuid,
        primary_key=True,
        default=uuid.uuid4
    )

    company_id: Mapped[uuid.UUID] = mapped_column(
        Uuid,
        ForeignKey("companies.id"),
        nullable=False,
        index=True
    )

    name: Mapped[str] = mapped_column(
        String(150),
        nullable=False
    )

    description: Mapped[str | None] = mapped_column(
        Text,
        nullable=True
    )

    environment: Mapped[str] = mapped_column(
        String(30),
        default="development",
        nullable=False
    )

    created_at: Mapped[datetime] = mapped_column(
        DateTime,
        default=datetime.utcnow,
        nullable=False
    )

    # Soft delete: NULL means active. When set, the project is hidden from
    # every API, but its row (and later its logs) is kept in the database.
    deleted_at: Mapped[datetime | None] = mapped_column(
        DateTime,
        nullable=True
    )
