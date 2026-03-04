import logging
from typing import Sequence
from fastapi import HTTPException, status
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from app.models.address import Address
from app.schemas.address import AddressCreate, AddressUpdate
from app.utils.geo import haversine_distance

logger = logging.getLogger(__name__)

async def create_address(db: AsyncSession, payload: AddressCreate) -> Address:
    """
    Persist a new address to the database.

    Args:
        db:      Active async database session.
        payload: Validated address creation data.

    Returns:
        The newly created Address ORM instance (with ``id`` populated).
    """
    address = Address(**payload.model_dump())
    db.add(address)
    await db.commit()
    await db.refresh(address)
    logger.info("Created address id=%d: %s, %s", address.id, address.street, address.city)
    return address


async def get_address(db: AsyncSession, address_id: int) -> Address:
    """
    Fetch a single address by its primary key.

    Raises:
        HTTPException 404: If no address with the given id exists.
    """
    address = await db.get(Address, address_id)
    if address is None:
        logger.warning("Address id=%d not found.", address_id)
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Address with id {address_id} not found.",
        )
    return address


async def list_addresses(
    db: AsyncSession, skip: int = 0, limit: int = 100
) -> Sequence[Address]:
    """
    Return a paginated list of all addresses.

    Args:
        db:    Active async database session.
        skip:  Number of records to skip (offset).
        limit: Maximum number of records to return.
    """
    result = await db.execute(select(Address).offset(skip).limit(limit))
    addresses = result.scalars().all()
    logger.debug("Listed %d addresses (skip=%d, limit=%d).", len(addresses), skip, limit)
    return addresses


async def update_address(
    db: AsyncSession, address_id: int, payload: AddressUpdate
) -> Address:
    """
    Apply a partial update to an existing address.

    Only fields explicitly provided in *payload* are modified; ``None`` values
    are interpreted as "leave unchanged".

    Raises:
        HTTPException 404: If the address does not exist.
    """
    address = await get_address(db, address_id)

    update_data = payload.model_dump(exclude_none=True)
    for field, value in update_data.items():
        setattr(address, field, value)

    await db.commit()
    await db.refresh(address)
    logger.info(
        "Updated address id=%d with fields: %s", address_id, list(update_data.keys())
    )
    return address


async def delete_address(db: AsyncSession, address_id: int) -> None:
    """
    Permanently delete an address from the database.

    Raises:
        HTTPException 404: If the address does not exist.
    """
    address = await get_address(db, address_id)
    await db.delete(address)
    await db.commit()
    logger.info("Deleted address id=%d.", address_id)


async def get_addresses_within_distance(
    db: AsyncSession,
    latitude: float,
    longitude: float,
    distance_km: float,
) -> list[Address]:
    """
    Return all addresses that fall within *distance_km* kilometres of the
    given coordinates.

    Args:
        db:          Active async database session.
        latitude:    Centre-point latitude in decimal degrees.
        longitude:   Centre-point longitude in decimal degrees.
        distance_km: Search radius in kilometres.

    Returns:
        List of Address objects ordered by ascending distance.
    """
    # Fetch all rows — acceptable for an SQLite address book at moderate scale.
    result = await db.execute(select(Address))
    all_addresses = result.scalars().all()

    nearby: list[tuple[float, Address]] = []
    for addr in all_addresses:
        dist = haversine_distance(latitude, longitude, addr.latitude, addr.longitude)
        if dist <= distance_km:
            nearby.append((dist, addr))

    # Sort by distance so the closest addresses appear first
    nearby.sort(key=lambda t: t[0])

    logger.info(
        "Nearby search (lat=%.4f, lon=%.4f, radius=%.1f km) → %d result(s).",
        latitude,
        longitude,
        distance_km,
        len(nearby),
    )
    return [addr for _, addr in nearby]
