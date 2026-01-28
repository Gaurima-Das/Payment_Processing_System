"""Service for storing transactions in database."""
from sqlalchemy.orm import Session
from app.database import Transaction
from datetime import datetime
from typing import Optional, Dict


class TransactionStorageService:
    """Service for storing and retrieving transactions."""
    
    def __init__(self, db: Session):
        """Initialize with database session."""
        self.db = db
    
    def store_transaction(
        self,
        transaction_type: str,
        status: str,
        transaction_id: Optional[str] = None,
        amount: Optional[float] = None,
        response_code: Optional[str] = None,
        auth_code: Optional[str] = None,
        message: Optional[str] = None,
        card_last_4: Optional[str] = None,
        cardholder_name: Optional[str] = None,
        ref_transaction_id: Optional[str] = None,
        description: Optional[str] = None,
        correlation_id: Optional[str] = None
    ) -> Transaction:
        """
        Store a transaction in the database.
        
        Args:
            transaction_type: Type of transaction (purchase, refund, void, authorize, capture)
            status: Transaction status (success, failed)
            transaction_id: Authorize.Net transaction ID
            amount: Transaction amount
            response_code: Response code from Authorize.Net
            auth_code: Authorization code
            message: Response message
            card_last_4: Last 4 digits of card (for security)
            cardholder_name: Cardholder name
            ref_transaction_id: Reference transaction ID (for refund, void, capture)
            description: Transaction description
            correlation_id: Correlation ID for tracing
        
        Returns:
            Transaction object
        """
        transaction = Transaction(
            transaction_id=transaction_id,
            transaction_type=transaction_type,
            amount=amount,
            status=status,
            response_code=response_code,
            auth_code=auth_code,
            message=message,
            card_last_4=card_last_4,
            cardholder_name=cardholder_name,
            ref_transaction_id=ref_transaction_id,
            description=description,
            correlation_id=correlation_id
        )
        
        self.db.add(transaction)
        self.db.commit()
        self.db.refresh(transaction)
        
        return transaction
    
    def get_transaction_by_id(self, transaction_id: str) -> Optional[Transaction]:
        """Get transaction by Authorize.Net transaction ID."""
        return self.db.query(Transaction).filter(
            Transaction.transaction_id == transaction_id
        ).first()
    
    def get_all_transactions(
        self,
        limit: int = 100,
        offset: int = 0,
        transaction_type: Optional[str] = None,
        status: Optional[str] = None
    ) -> list[Transaction]:
        """
        Get all transactions with optional filters.
        
        Args:
            limit: Maximum number of transactions to return
            offset: Number of transactions to skip
            transaction_type: Filter by transaction type
            status: Filter by status
        
        Returns:
            List of Transaction objects
        """
        query = self.db.query(Transaction)
        
        if transaction_type:
            query = query.filter(Transaction.transaction_type == transaction_type)
        
        if status:
            query = query.filter(Transaction.status == status)
        
        return query.order_by(Transaction.created_at.desc()).offset(offset).limit(limit).all()
    
    def get_transactions_by_ref_id(self, ref_transaction_id: str) -> list[Transaction]:
        """Get all transactions that reference a specific transaction ID."""
        return self.db.query(Transaction).filter(
            Transaction.ref_transaction_id == ref_transaction_id
        ).order_by(Transaction.created_at.desc()).all()
    
    def get_transaction_count(
        self,
        transaction_type: Optional[str] = None,
        status: Optional[str] = None
    ) -> int:
        """Get count of transactions with optional filters."""
        query = self.db.query(Transaction)
        
        if transaction_type:
            query = query.filter(Transaction.transaction_type == transaction_type)
        
        if status:
            query = query.filter(Transaction.status == status)
        
        return query.count()

