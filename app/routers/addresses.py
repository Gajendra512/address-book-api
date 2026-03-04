import logging
from typing import Annotated
from fastapi import APIRouter, Depends, Query, status
from sqlalchemy.ext.asyncio import AsyncSession
from app.db.database import get_db
from app.schemas.address import AddressCreate, AddressResponse, AddressUpdate
from app.services import address_service

logger = logging.getLogger(__name__)

router = APIRouter(prefix="/addresses")

# Reusable dependency type alias for cleaner function signatures
DBSession = Annotated[AsyncSession, Depends(get_db)]


# ---------------------------------------------------------------------------
# Create
# ---------------------------------------------------------------------------

@router.post(
    "/",
    response_model=AddressResponse,
    status_code=status.HTTP_201_CREATED,
    summary="Create a new address",
)
async def create_address(payload: AddressCreate, db: DBSession):
    """
    Add a new address to the address book.

    The request body must include valid latitude/longitude coordinates along
    with at least a street, city, and country.
    """
    return await address_service.create_address(db, payload)


# ---------------------------------------------------------------------------
# List (with pagination)
# ---------------------------------------------------------------------------

@router.get(
    "/",
    response_model=list[AddressResponse],
    summary="List all addresses",
)
async def list_addresses(
    db: DBSession,
    skip: int = Query(default=0, ge=0, description="Number of records to skip"),
    limit: int = Query(default=100, ge=1, le=500, description="Max records to return"),
):
    """
    Retrieve a paginated list of all stored addresses.
    Use ``skip`` and ``limit`` query parameters for pagination.
    """
    return await address_service.list_addresses(db, skip=skip, limit=limit)


# ---------------------------------------------------------------------------
# Nearby search — must be declared BEFORE /{address_id} to avoid route clash
# ---------------------------------------------------------------------------

@router.get(
    "/nearby",
    response_model=list[AddressResponse],
    summary="Find addresses within a given distance",
)
async def get_addresses_nearby(
    db: DBSession,
    latitude: float = Query(..., ge=-90, le=90, description="Centre-point latitude"),
    longitude: float = Query(..., ge=-180, le=180, description="Centre-point longitude"),
    distance_km: float = Query(..., gt=0, le=20_000, description="Search radius in kilometres"),
):
    """
    Return all addresses that are within **distance_km** kilometres of the
    supplied coordinate.  Results are ordered by ascending distance.

    Example:
        ``GET /api/v1/addresses/nearby?latitude=52.37&longitude=4.90&distance_km=5``
    """
    return await address_service.get_addresses_within_distance(
        db, latitude=latitude, longitude=longitude, distance_km=distance_km
    )


# ---------------------------------------------------------------------------
# Get single
# ---------------------------------------------------------------------------

@router.get(
    "/{address_id}",
    response_model=AddressResponse,
    summary="Get a single address by ID",
)
async def get_address(address_id: int, db: DBSession):
    """Retrieve one address by its numeric identifier."""
    return await address_service.get_address(db, address_id)


# ---------------------------------------------------------------------------
# Update (partial)
# ---------------------------------------------------------------------------

@router.patch(
    "/{address_id}",
    response_model=AddressResponse,
    summary="Partially update an address",
)
async def update_address(address_id: int, payload: AddressUpdate, db: DBSession):
    """
    Update one or more fields of an existing address.
    Only the fields included in the request body are modified.
    """
    return await address_service.update_address(db, address_id, payload)


# ---------------------------------------------------------------------------
# Delete
# ---------------------------------------------------------------------------

@router.delete(
    "/{address_id}",
    status_code=status.HTTP_204_NO_CONTENT,
    summary="Delete an address",
)
async def delete_address(address_id: int, db: DBSession):
    """Permanently remove an address from the address book."""
    await address_service.delete_address(db, address_id)
