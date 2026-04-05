from collections import defaultdict

from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy.orm import Session

from app import crud
from app.database import get_db
from app.models.asset import AssetType
from app.schemas.asset import (
    AssetCreate,
    AssetResponse,
    AssetTypeSummary,
    AssetUpdate,
    PortfolioEvaluation,
    PortfolioSummary,
)

router = APIRouter(prefix="/assets", tags=["assets"])


@router.get("/summary", response_model=PortfolioSummary)
def get_portfolio_summary(db: Session = Depends(get_db)):
    """Return asset counts and total amounts grouped by asset type."""
    all_assets = crud.get_assets(db, limit=10_000)

    groups: dict[AssetType, list] = defaultdict(list)
    for asset in all_assets:
        groups[asset.asset_type].append(asset)

    by_type: list[AssetTypeSummary] = []
    for asset_type, assets in groups.items():
        total = sum(float(a.amount) for a in assets)
        currencies = sorted({a.currency for a in assets})
        by_type.append(
            AssetTypeSummary(
                asset_type=asset_type,
                count=len(assets),
                total_amount=round(total, 4),
                currencies=currencies,
            )
        )

    return PortfolioSummary(total_assets=len(all_assets), by_type=by_type)


@router.get("/evaluate", response_model=PortfolioEvaluation)
def evaluate_portfolio(db: Session = Depends(get_db)):
    """
    Evaluate the total portfolio value.

    - ``total_value_by_currency``: gross sum of all asset amounts per currency.
    - ``net_value_by_currency``: gross total minus received-loan liabilities per currency.
    """
    all_assets = crud.get_assets(db, limit=10_000)

    assets_by_type: dict[str, int] = defaultdict(int)
    total_value: dict[str, float] = defaultdict(float)
    liabilities: dict[str, float] = defaultdict(float)

    for asset in all_assets:
        assets_by_type[asset.asset_type.value] += 1
        total_value[asset.currency] += float(asset.amount)

        if asset.asset_type == AssetType.LOAN:
            direction = (asset.details or {}).get("direction", "given")
            if direction == "received":
                liabilities[asset.currency] += float(asset.amount)

    net_value = {
        currency: round(total - liabilities.get(currency, 0.0), 4)
        for currency, total in total_value.items()
    }

    return PortfolioEvaluation(
        total_assets=len(all_assets),
        assets_by_type=dict(assets_by_type),
        total_value_by_currency={k: round(v, 4) for k, v in total_value.items()},
        net_value_by_currency=net_value,
    )


@router.get("", response_model=list[AssetResponse])
def list_assets(
    asset_type: AssetType | None = Query(None, description="Filter by asset type"),
    currency: str | None = Query(None, description="Filter by currency (e.g. USD)"),
    skip: int = Query(0, ge=0),
    limit: int = Query(100, ge=1, le=500),
    db: Session = Depends(get_db),
):
    """List assets with optional filters."""
    return crud.get_assets(db, asset_type=asset_type, currency=currency, skip=skip, limit=limit)


@router.post("", response_model=AssetResponse, status_code=status.HTTP_201_CREATED)
def create_asset(asset_in: AssetCreate, db: Session = Depends(get_db)):
    """Create a new asset."""
    return crud.create_asset(db, asset_in)


@router.get("/{asset_id}", response_model=AssetResponse)
def get_asset(asset_id: int, db: Session = Depends(get_db)):
    """Retrieve a single asset by ID."""
    db_asset = crud.get_asset(db, asset_id)
    if db_asset is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Asset not found")
    return db_asset


@router.put("/{asset_id}", response_model=AssetResponse)
def update_asset(asset_id: int, asset_in: AssetUpdate, db: Session = Depends(get_db)):
    """Update an existing asset (partial update supported)."""
    db_asset = crud.get_asset(db, asset_id)
    if db_asset is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Asset not found")
    return crud.update_asset(db, db_asset, asset_in)


@router.delete("/{asset_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_asset(asset_id: int, db: Session = Depends(get_db)):
    """Delete an asset."""
    db_asset = crud.get_asset(db, asset_id)
    if db_asset is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Asset not found")
    crud.delete_asset(db, db_asset)
