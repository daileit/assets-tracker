from datetime import datetime
from typing import Any

from pydantic import BaseModel, ConfigDict, Field

from app.models.asset import AssetType


# ──────────────────────────────────────────────────────────────────────────────
# Type-specific details schemas (used for documentation / validation hints)
# ──────────────────────────────────────────────────────────────────────────────


class CashDetails(BaseModel):
    bank_name: str | None = Field(None, description="Name of the bank or institution")


class GoldDetails(BaseModel):
    weight_grams: float = Field(..., gt=0, description="Weight in grams")
    purity: float = Field(
        ..., gt=0, le=999.9, description="Gold purity (e.g., 999.9 for 24K)"
    )
    gold_type: str = Field(
        "bar", description="Type of gold: bar, coin, or jewelry"
    )


class TermDepositDetails(BaseModel):
    principal: float = Field(..., gt=0, description="Initial deposit amount")
    interest_rate: float = Field(
        ..., gt=0, description="Annual interest rate as a percentage"
    )
    start_date: str = Field(..., description="Start date (YYYY-MM-DD)")
    maturity_date: str = Field(..., description="Maturity date (YYYY-MM-DD)")
    bank_name: str = Field(..., description="Name of the bank")


class FundCertDetails(BaseModel):
    fund_name: str = Field(..., description="Name of the fund")
    units: float = Field(..., gt=0, description="Number of units held")
    nav_per_unit: float = Field(
        ..., gt=0, description="Net Asset Value per unit"
    )


class LoanDetails(BaseModel):
    principal: float = Field(..., gt=0, description="Loan principal amount")
    interest_rate: float = Field(
        ..., ge=0, description="Annual interest rate as a percentage"
    )
    start_date: str = Field(..., description="Loan start date (YYYY-MM-DD)")
    end_date: str = Field(..., description="Loan end date (YYYY-MM-DD)")
    counterparty: str = Field(..., description="Name of the borrower or lender")
    direction: str = Field(
        "given",
        description="'given' if you lent the money, 'received' if you borrowed it",
    )


# ──────────────────────────────────────────────────────────────────────────────
# Asset CRUD schemas
# ──────────────────────────────────────────────────────────────────────────────


class AssetBase(BaseModel):
    name: str = Field(..., min_length=1, max_length=255)
    asset_type: AssetType
    amount: float = Field(..., description="Current market / face value of the asset")
    currency: str = Field("USD", min_length=3, max_length=3, description="ISO 4217 currency code")
    notes: str | None = None
    details: dict[str, Any] | None = Field(
        None,
        description=(
            "Type-specific details. "
            "cash → CashDetails, "
            "gold → GoldDetails, "
            "term_deposit → TermDepositDetails, "
            "fund_cert → FundCertDetails, "
            "loan → LoanDetails"
        ),
    )


class AssetCreate(AssetBase):
    pass


class AssetUpdate(BaseModel):
    name: str | None = Field(None, min_length=1, max_length=255)
    amount: float | None = None
    currency: str | None = Field(None, min_length=3, max_length=3)
    notes: str | None = None
    details: dict[str, Any] | None = None


class AssetResponse(AssetBase):
    id: int
    created_at: datetime
    updated_at: datetime

    model_config = ConfigDict(from_attributes=True)


# ──────────────────────────────────────────────────────────────────────────────
# Summary / evaluation schemas
# ──────────────────────────────────────────────────────────────────────────────


class AssetTypeSummary(BaseModel):
    asset_type: AssetType
    count: int
    total_amount: float
    currencies: list[str]


class PortfolioSummary(BaseModel):
    total_assets: int
    by_type: list[AssetTypeSummary]


class PortfolioEvaluation(BaseModel):
    total_assets: int
    assets_by_type: dict[str, int]
    total_value_by_currency: dict[str, float]
    net_value_by_currency: dict[str, float] = Field(
        description=(
            "Net value after subtracting received loans (liabilities) "
            "from other assets per currency"
        )
    )
