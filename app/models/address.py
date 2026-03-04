from datetime import datetime, timezone

from sqlalchemy import Column, DateTime, Float, Integer, String, func
from app.db.database import Base


class Address(Base):
    """Represents a single address entry in the address book."""

    __tablename__ = "addresses"

    id = Column(Integer, primary_key=True, index=True)

    # --- Human-readable address fields ---
    street = Column(String(255), nullable=False)
    city = Column(String(100), nullable=False)
    state = Column(String(100), nullable=True)
    country = Column(String(100), nullable=False)
    postal_code = Column(String(20), nullable=True)

    # --- Geographic coordinates ---
    latitude = Column(Float, nullable=False)
    longitude = Column(Float, nullable=False)

    # --- Audit timestamps (stored as UTC) ---
    created_at = Column(DateTime, server_default=func.now(), nullable=False)
    updated_at = Column(
        DateTime,
        server_default=func.now(),
        onupdate=lambda: datetime.now(timezone.utc),
        nullable=False,
    )

    def __repr__(self) -> str:
        return (
            f"<Address id={self.id} street='{self.street}' "
            f"city='{self.city}' lat={self.latitude} lon={self.longitude}>"
        )
