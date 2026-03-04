from datetime import datetime
from typing import Annotated

from pydantic import BaseModel, ConfigDict, Field, field_validator, model_validator

# ---------------------------------------------------------------------------
# Coordinate constraints (reusable type aliases)
# ---------------------------------------------------------------------------

Latitude = Annotated[float, Field(ge=-90.0, le=90.0, description="Decimal latitude (-90 to 90)")]
Longitude = Annotated[float, Field(ge=-180.0, le=180.0, description="Decimal longitude (-180 to 180)")]


# ---------------------------------------------------------------------------
# Request schemas
# ---------------------------------------------------------------------------

class AddressCreate(BaseModel):
    """Payload for creating a new address."""

    street: str = Field(..., min_length=1, max_length=255, description="Street name and number")
    city: str = Field(..., min_length=1, max_length=100, description="City or town")
    state: str | None = Field(None, max_length=100, description="State or province (optional)")
    country: str = Field(..., min_length=1, max_length=100, description="Country")
    postal_code: str | None = Field(None, max_length=20, description="ZIP / postal code (optional)")
    latitude: Latitude
    longitude: Longitude

    @field_validator("street", "city", "country", mode="before")
    @classmethod
    def strip_whitespace(cls, value: str) -> str:
        """Remove accidental leading/trailing whitespace from text fields."""
        return value.strip()

    model_config = ConfigDict(
        json_schema_extra={
            "example": {
                "street": "12-22",
                "city": "Noida",
                "state": "UP",
                "country": "INDIA",
                "postal_code": "301307",
                "latitude": 28.5997,
                "longitude": 77.3471,
            }
        }
    )


class AddressUpdate(BaseModel):
    """
    Payload for partially updating an existing address.
    All fields are optional — only the provided fields will be updated.
    """

    street: str | None = Field(None, min_length=1, max_length=255)
    city: str | None = Field(None, min_length=1, max_length=100)
    state: str | None = Field(None, max_length=100)
    country: str | None = Field(None, min_length=1, max_length=100)
    postal_code: str | None = Field(None, max_length=20)
    latitude: Latitude | None = None
    longitude: Longitude | None = None

    @model_validator(mode="after")
    def at_least_one_field(self) -> "AddressUpdate":
        """Reject an update request where no fields are provided."""
        if all(v is None for v in self.model_dump().values()):
            raise ValueError("At least one field must be provided for an update.")
        return self

    model_config = ConfigDict(
        json_schema_extra={
            "example": {
                "city": "Greater Noida",
                "latitude": 28.4674,
                "longitude": 77.5165,
            }
        }
    )


# ---------------------------------------------------------------------------
# Response schema
# ---------------------------------------------------------------------------

class AddressResponse(BaseModel):
    """Full address representation returned from the API."""

    id: int
    street: str
    city: str
    state: str | None
    country: str
    postal_code: str | None
    latitude: float
    longitude: float
    created_at: datetime
    updated_at: datetime

    model_config = ConfigDict(from_attributes=True)


# ---------------------------------------------------------------------------
# Query parameter schema
# ---------------------------------------------------------------------------

class NearbyQuery(BaseModel):
    """Parameters for the nearby-address search endpoint."""

    latitude: Latitude
    longitude: Longitude
    distance_km: float = Field(..., gt=0, le=20_000, description="Search radius in kilometres (max 20 000 km)")

    model_config = ConfigDict(
        json_schema_extra={
            "example": {
                "latitude": 28.57,
                "longitude": 77.3271,
                "distance_km": 100.0,
            }
        }
    )
