from datetime import UTC, datetime

from sqlalchemy.orm import Session

from app.models.asset import Asset, AssetType
from app.schemas.asset import AssetCreate, AssetUpdate


def get_asset(db: Session, asset_id: int) -> Asset | None:
    return db.query(Asset).filter(Asset.id == asset_id).first()


def get_assets(
    db: Session,
    asset_type: AssetType | None = None,
    currency: str | None = None,
    skip: int = 0,
    limit: int = 100,
) -> list[Asset]:
    query = db.query(Asset)
    if asset_type is not None:
        query = query.filter(Asset.asset_type == asset_type)
    if currency is not None:
        query = query.filter(Asset.currency == currency.upper())
    return query.offset(skip).limit(limit).all()


def create_asset(db: Session, asset_in: AssetCreate) -> Asset:
    db_asset = Asset(
        name=asset_in.name,
        asset_type=asset_in.asset_type,
        amount=asset_in.amount,
        currency=asset_in.currency.upper(),
        notes=asset_in.notes,
        details=asset_in.details,
        created_at=datetime.now(UTC).replace(tzinfo=None),
        updated_at=datetime.now(UTC).replace(tzinfo=None),
    )
    db.add(db_asset)
    db.commit()
    db.refresh(db_asset)
    return db_asset


def update_asset(db: Session, db_asset: Asset, asset_in: AssetUpdate) -> Asset:
    update_data = asset_in.model_dump(exclude_unset=True)
    if "currency" in update_data and update_data["currency"] is not None:
        update_data["currency"] = update_data["currency"].upper()
    for field, value in update_data.items():
        setattr(db_asset, field, value)
    db_asset.updated_at = datetime.now(UTC).replace(tzinfo=None)
    db.commit()
    db.refresh(db_asset)
    return db_asset


def delete_asset(db: Session, db_asset: Asset) -> None:
    db.delete(db_asset)
    db.commit()
