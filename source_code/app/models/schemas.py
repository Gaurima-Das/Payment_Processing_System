"""Pydantic schemas for request/response models."""
from pydantic import BaseModel, Field
from typing import Optional, List
from datetime import datetime


class PaymentRequest(BaseModel):
    """Request model for payment transactions."""
    amount: float = Field(..., gt=0, description="Transaction amount")
    card_number: str = Field(..., min_length=13, max_length=19, description="Credit card number")
    expiration_date: str = Field(..., pattern=r"^\d{4}$", description="Expiration date (MMYY)")
    cvv: str = Field(..., min_length=3, max_length=4, description="CVV code")
    first_name: str = Field(..., min_length=1, description="Cardholder first name")
    last_name: str = Field(..., min_length=1, description="Cardholder last name")
    address: Optional[str] = Field(None, description="Billing address")
    city: Optional[str] = Field(None, description="City")
    state: Optional[str] = Field(None, description="State")
    zip_code: Optional[str] = Field(None, description="ZIP code")
    description: Optional[str] = Field(None, description="Transaction description")


class RefundRequest(BaseModel):
    """Request model for refund transactions."""
    transaction_id: str = Field(..., description="Original transaction ID to refund")
    amount: Optional[float] = Field(None, gt=0, description="Refund amount (partial refund). If not provided, full refund.")
    card_number: Optional[str] = Field(None, description="Last 4 digits of card (for some refund types)")


class VoidRequest(BaseModel):
    """Request model for void/cancel transactions."""
    transaction_id: str = Field(..., description="Transaction ID to void")


class AuthorizeRequest(BaseModel):
    """Request model for authorize transactions."""
    amount: float = Field(..., gt=0, description="Authorization amount")
    card_number: str = Field(..., min_length=13, max_length=19, description="Credit card number")
    expiration_date: str = Field(..., pattern=r"^\d{4}$", description="Expiration date (MMYY)")
    cvv: str = Field(..., min_length=3, max_length=4, description="CVV code")
    first_name: str = Field(..., min_length=1, description="Cardholder first name")
    last_name: str = Field(..., min_length=1, description="Cardholder last name")
    address: Optional[str] = Field(None, description="Billing address")
    city: Optional[str] = Field(None, description="City")
    state: Optional[str] = Field(None, description="State")
    zip_code: Optional[str] = Field(None, description="ZIP code")
    description: Optional[str] = Field(None, description="Transaction description")


class CaptureRequest(BaseModel):
    """Request model for capture transactions."""
    transaction_id: str = Field(..., description="Authorized transaction ID to capture")
    amount: Optional[float] = Field(None, gt=0, description="Capture amount (partial capture). If not provided, captures full authorized amount")


class PaymentResponse(BaseModel):
    """Response model for payment transactions."""
    success: bool
    transaction_id: Optional[str] = None
    message: str
    response_code: Optional[str] = None
    auth_code: Optional[str] = None
    timestamp: datetime = Field(default_factory=datetime.now)


class ErrorResponse(BaseModel):
    """Error response model."""
    success: bool = False
    error: str
    details: Optional[str] = None
    timestamp: datetime = Field(default_factory=datetime.now)


class TransactionResponse(BaseModel):
    """Response model for stored transaction."""
    id: int
    transaction_id: Optional[str]
    transaction_type: str
    amount: Optional[float]
    status: str
    response_code: Optional[str]
    auth_code: Optional[str]
    message: Optional[str]
    card_last_4: Optional[str]
    cardholder_name: Optional[str]
    ref_transaction_id: Optional[str]
    description: Optional[str]
    correlation_id: Optional[str]
    created_at: str
    updated_at: Optional[str]


class TransactionListResponse(BaseModel):
    """Response model for transaction list."""
    total: int
    transactions: List[TransactionResponse]
