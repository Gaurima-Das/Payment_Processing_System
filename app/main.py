"""FastAPI application for payment processing."""
import logging
from fastapi import FastAPI, HTTPException, Depends, Query
from fastapi.middleware.cors import CORSMiddleware
from contextlib import asynccontextmanager
from sqlalchemy.orm import Session
from typing import Optional

from app.config import settings
from app.database import init_db, get_db
from app.models.schemas import (
    PaymentRequest,
    PaymentResponse,
    RefundRequest,
    VoidRequest,
    AuthorizeRequest,
    CaptureRequest,
    ErrorResponse,
    TransactionResponse,
    TransactionListResponse
)
from app.services.payment_service import PaymentService
from app.services.transaction_storage import TransactionStorageService

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

# Initialize payment service
payment_service = PaymentService()


@asynccontextmanager
async def lifespan(app: FastAPI):
    """Lifespan context manager for startup/shutdown events."""
    logger.info("Starting Payment Processing API...")
    logger.info(f"Authorize.Net Environment: {settings.authorize_net_environment}")
    # Initialize database
    init_db()
    logger.info("Database initialized")
    yield
    logger.info("Shutting down Payment Processing API...")


# Create FastAPI app
app = FastAPI(
    title="Payment Processing API",
    description="Payment processing API integrated with Authorize.Net",
    version="1.0.0",
    lifespan=lifespan
)

# Configure CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # In production, specify allowed origins
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.get("/")
async def root():
    """Root endpoint."""
    return {
        "message": "Payment Processing API",
        "version": "1.0.0",
        "docs": "/docs"
    }


@app.get("/health")
async def health_check():
    """Health check endpoint."""
    return {"status": "healthy", "environment": settings.authorize_net_environment}


@app.post("/api/payments/purchase", response_model=PaymentResponse)
async def purchase_payment(payment_request: PaymentRequest, db: Session = Depends(get_db)):
    """
    Process a purchase (direct charge) transaction.
    
    This endpoint charges the credit card immediately.
    """
    storage_service = TransactionStorageService(db)
    
    try:
        result = payment_service.purchase(
            amount=payment_request.amount,
            card_number=payment_request.card_number,
            expiration_date=payment_request.expiration_date,
            cvv=payment_request.cvv,
            first_name=payment_request.first_name,
            last_name=payment_request.last_name,
            address=payment_request.address,
            city=payment_request.city,
            state=payment_request.state,
            zip_code=payment_request.zip_code,
            description=payment_request.description
        )
        
        # Store transaction in database
        storage_service.store_transaction(
            transaction_type="purchase",
            status="success" if result["success"] else "failed",
            transaction_id=result.get("transaction_id"),
            amount=payment_request.amount,
            response_code=result.get("response_code"),
            auth_code=result.get("auth_code"),
            message=result.get("message"),
            card_last_4=payment_request.card_number[-4:] if payment_request.card_number else None,
            cardholder_name=f"{payment_request.first_name} {payment_request.last_name}" if payment_request.first_name and payment_request.last_name else None,
            description=payment_request.description
        )
        
        if result["success"]:
            return PaymentResponse(
                success=True,
                transaction_id=result["transaction_id"],
                message=result["message"],
                response_code=result["response_code"],
                auth_code=result["auth_code"]
            )
        else:
            raise HTTPException(
                status_code=400,
                detail=result["message"]
            )
    
    except HTTPException:
        raise
    except Exception as e:
        logger.exception(f"Error in purchase endpoint: {str(e)}")
        raise HTTPException(
            status_code=500,
            detail=f"Internal server error: {str(e)}"
        )


@app.post("/api/payments/refund", response_model=PaymentResponse)
async def refund_payment(refund_request: RefundRequest, db: Session = Depends(get_db)):
    """
    Process a refund transaction.
    
    Refunds can be full or partial. If amount is not provided, full refund is processed.
    """
    storage_service = TransactionStorageService(db)
    
    try:
        # Get original transaction for card info
        original_trans = storage_service.get_transaction_by_id(refund_request.transaction_id)
        
        result = payment_service.refund(
            transaction_id=refund_request.transaction_id,
            amount=refund_request.amount,
            card_number=refund_request.card_number
        )
        
        # Store refund transaction
        # Note: Refund operations may return the same transaction_id as the original transaction
        # To avoid UNIQUE constraint violation, we check if it exists and set to None if needed
        refund_transaction_id = result.get("transaction_id")
        
        # Check if this transaction_id already exists (it will be the original transaction)
        existing_trans = storage_service.get_transaction_by_id(refund_transaction_id) if refund_transaction_id else None
        
        # If transaction_id already exists, set it to None for refund to avoid UNIQUE constraint
        if existing_trans and existing_trans.transaction_type != "refund":
            refund_transaction_id = None
        
        storage_service.store_transaction(
            transaction_type="refund",
            status="success" if result["success"] else "failed",
            transaction_id=refund_transaction_id,  # May be None if it conflicts with original
            amount=refund_request.amount,
            response_code=result.get("response_code"),
            auth_code=result.get("auth_code"),
            message=result.get("message"),
            card_last_4=original_trans.card_last_4 if original_trans else (refund_request.card_number[-4:] if refund_request.card_number else None),
            cardholder_name=original_trans.cardholder_name if original_trans else None,
            ref_transaction_id=refund_request.transaction_id  # This links to the original transaction
        )
        
        if result["success"]:
            return PaymentResponse(
                success=True,
                transaction_id=result["transaction_id"],
                message=result["message"],
                response_code=result["response_code"],
                auth_code=result["auth_code"]
            )
        else:
            raise HTTPException(
                status_code=400,
                detail=result["message"]
            )
    
    except HTTPException:
        raise
    except Exception as e:
        logger.exception(f"Error in refund endpoint: {str(e)}")
        raise HTTPException(
            status_code=500,
            detail=f"Internal server error: {str(e)}"
        )


@app.post("/api/payments/void", response_model=PaymentResponse)
async def void_payment(void_request: VoidRequest, db: Session = Depends(get_db)):
    """
    Void (cancel) a transaction.
    
    This can only be done before the transaction is settled (usually within 24 hours).
    """
    storage_service = TransactionStorageService(db)
    
    try:
        # Get original transaction for info
        original_trans = storage_service.get_transaction_by_id(void_request.transaction_id)
        
        result = payment_service.void(
            transaction_id=void_request.transaction_id
        )
        
        # Store void transaction
        # Note: Void operations return the same transaction_id as the original transaction
        # To avoid UNIQUE constraint violation, we check if it exists and set to None if needed
        void_transaction_id = result.get("transaction_id")
        
        # Check if this transaction_id already exists (it will be the original transaction)
        existing_trans = storage_service.get_transaction_by_id(void_transaction_id) if void_transaction_id else None
        
        # If transaction_id already exists, set it to None for void to avoid UNIQUE constraint
        if existing_trans and existing_trans.transaction_type != "void":
            void_transaction_id = None
        
        storage_service.store_transaction(
            transaction_type="void",
            status="success" if result["success"] else "failed",
            transaction_id=void_transaction_id,  # May be None if it conflicts with original
            amount=None,  # Void has no amount
            response_code=result.get("response_code"),
            auth_code=result.get("auth_code"),
            message=result.get("message"),
            card_last_4=original_trans.card_last_4 if original_trans else None,
            cardholder_name=original_trans.cardholder_name if original_trans else None,
            ref_transaction_id=void_request.transaction_id  # This links to the original transaction
        )
        
        if result["success"]:
            return PaymentResponse(
                success=True,
                transaction_id=result["transaction_id"],
                message=result["message"],
                response_code=result["response_code"],
                auth_code=result["auth_code"]
            )
        else:
            raise HTTPException(
                status_code=400,
                detail=result["message"]
            )
    
    except HTTPException:
        raise
    except Exception as e:
        logger.exception(f"Error in void endpoint: {str(e)}")
        raise HTTPException(
            status_code=500,
            detail=f"Internal server error: {str(e)}"
        )


@app.post("/api/payments/authorize", response_model=PaymentResponse)
async def authorize_payment(authorize_request: AuthorizeRequest, db: Session = Depends(get_db)):
    """
    Authorize a transaction without capturing funds.
    
    This reserves the funds but doesn't charge them. Use the capture endpoint to charge later.
    """
    storage_service = TransactionStorageService(db)
    
    try:
        result = payment_service.authorize(
            amount=authorize_request.amount,
            card_number=authorize_request.card_number,
            expiration_date=authorize_request.expiration_date,
            cvv=authorize_request.cvv,
            first_name=authorize_request.first_name,
            last_name=authorize_request.last_name,
            address=authorize_request.address,
            city=authorize_request.city,
            state=authorize_request.state,
            zip_code=authorize_request.zip_code,
            description=authorize_request.description
        )
        
        # Store authorization transaction
        storage_service.store_transaction(
            transaction_type="authorize",
            status="success" if result["success"] else "failed",
            transaction_id=result.get("transaction_id"),
            amount=authorize_request.amount,
            response_code=result.get("response_code"),
            auth_code=result.get("auth_code"),
            message=result.get("message"),
            card_last_4=authorize_request.card_number[-4:] if authorize_request.card_number else None,
            cardholder_name=f"{authorize_request.first_name} {authorize_request.last_name}" if authorize_request.first_name and authorize_request.last_name else None,
            description=authorize_request.description
        )
        
        if result["success"]:
            return PaymentResponse(
                success=True,
                transaction_id=result["transaction_id"],
                message=result["message"],
                response_code=result["response_code"],
                auth_code=result["auth_code"]
            )
        else:
            raise HTTPException(
                status_code=400,
                detail=result["message"]
            )
    
    except HTTPException:
        raise
    except Exception as e:
        logger.exception(f"Error in authorize endpoint: {str(e)}")
        raise HTTPException(
            status_code=500,
            detail=f"Internal server error: {str(e)}"
        )


@app.post("/api/payments/capture", response_model=PaymentResponse)
async def capture_payment(capture_request: CaptureRequest, db: Session = Depends(get_db)):
    """
    Capture a previously authorized transaction.
    
    This charges the funds that were previously authorized.
    """
    storage_service = TransactionStorageService(db)
    
    try:
        # Get original authorization for info
        original_trans = storage_service.get_transaction_by_id(capture_request.transaction_id)
        
        result = payment_service.capture(
            transaction_id=capture_request.transaction_id,
            amount=capture_request.amount
        )
        
        # Store capture transaction
        # Note: Capture operations return the same transaction_id as the original authorization
        # To avoid UNIQUE constraint violation, we set transaction_id to None for captures
        # and use ref_transaction_id to link to the original authorization
        capture_transaction_id = result.get("transaction_id")
        
        # Check if this transaction_id already exists (it will be the original authorization)
        existing_trans = storage_service.get_transaction_by_id(capture_transaction_id) if capture_transaction_id else None
        
        # If transaction_id already exists, set it to None for capture to avoid UNIQUE constraint
        if existing_trans and existing_trans.transaction_type != "capture":
            capture_transaction_id = None
        
        storage_service.store_transaction(
            transaction_type="capture",
            status="success" if result["success"] else "failed",
            transaction_id=capture_transaction_id,  # May be None if it conflicts with original
            amount=capture_request.amount or (original_trans.amount if original_trans else None),
            response_code=result.get("response_code"),
            auth_code=result.get("auth_code"),
            message=result.get("message"),
            card_last_4=original_trans.card_last_4 if original_trans else None,
            cardholder_name=original_trans.cardholder_name if original_trans else None,
            ref_transaction_id=capture_request.transaction_id  # This links to the original authorization
        )
        
        if result["success"]:
            return PaymentResponse(
                success=True,
                transaction_id=result["transaction_id"],
                message=result["message"],
                response_code=result["response_code"],
                auth_code=result["auth_code"]
            )
        else:
            raise HTTPException(
                status_code=400,
                detail=result["message"]
            )
    
    except HTTPException:
        raise
    except Exception as e:
        logger.exception(f"Error in capture endpoint: {str(e)}")
        raise HTTPException(
            status_code=500,
            detail=f"Internal server error: {str(e)}"
        )


# Transaction viewing endpoints
@app.get("/api/transactions", response_model=TransactionListResponse)
async def get_transactions(
    limit: int = Query(100, ge=1, le=1000),
    offset: int = Query(0, ge=0),
    transaction_type: Optional[str] = Query(None, description="Filter by transaction type"),
    status: Optional[str] = Query(None, description="Filter by status"),
    db: Session = Depends(get_db)
):
    """
    Get all transactions with optional filters.
    
    - **limit**: Maximum number of transactions to return (1-1000)
    - **offset**: Number of transactions to skip
    - **transaction_type**: Filter by type (purchase, refund, void, authorize, capture)
    - **status**: Filter by status (success, failed)
    """
    storage_service = TransactionStorageService(db)
    
    transactions = storage_service.get_all_transactions(
        limit=limit,
        offset=offset,
        transaction_type=transaction_type,
        status=status
    )
    
    total = storage_service.get_transaction_count(
        transaction_type=transaction_type,
        status=status
    )
    
    return TransactionListResponse(
        total=total,
        transactions=[TransactionResponse(**t.to_dict()) for t in transactions]
    )


@app.get("/api/transactions/{transaction_id}", response_model=TransactionResponse)
async def get_transaction(transaction_id: str, db: Session = Depends(get_db)):
    """
    Get a specific transaction by Authorize.Net transaction ID.
    """
    storage_service = TransactionStorageService(db)
    
    transaction = storage_service.get_transaction_by_id(transaction_id)
    
    if not transaction:
        raise HTTPException(
            status_code=404,
            detail=f"Transaction {transaction_id} not found"
        )
    
    return TransactionResponse(**transaction.to_dict())


@app.get("/api/transactions/ref/{ref_transaction_id}", response_model=TransactionListResponse)
async def get_transactions_by_ref(
    ref_transaction_id: str,
    db: Session = Depends(get_db)
):
    """
    Get all transactions that reference a specific transaction ID.
    
    Useful for viewing refunds, voids, or captures related to an original transaction.
    """
    storage_service = TransactionStorageService(db)
    
    transactions = storage_service.get_transactions_by_ref_id(ref_transaction_id)
    
    return TransactionListResponse(
        total=len(transactions),
        transactions=[TransactionResponse(**t.to_dict()) for t in transactions]
    )


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(
        "app.main:app",
        host=settings.api_host,
        port=settings.api_port,
        reload=True
    )

