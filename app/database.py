"""Database configuration and models."""
from sqlalchemy import create_engine, Column, String, Float, DateTime, Integer, Boolean, Text
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import sessionmaker
from datetime import datetime
import os

# Database URL - using SQLite for simplicity
DATABASE_URL = os.getenv("DATABASE_URL", "sqlite:///./transactions.db")

# Create engine
engine = create_engine(
    DATABASE_URL,
    connect_args={"check_same_thread": False} if "sqlite" in DATABASE_URL else {}
)

# Create session factory
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

# Base class for models
Base = declarative_base()


class Transaction(Base):
    """Transaction model for storing all payment transactions."""
    __tablename__ = "transactions"
    
    id = Column(Integer, primary_key=True, index=True)
    transaction_id = Column(String, unique=True, index=True, nullable=True)  # Authorize.Net transaction ID
    transaction_type = Column(String, index=True)  # purchase, refund, void, authorize, capture
    amount = Column(Float, nullable=True)  # Transaction amount (None for void)
    status = Column(String)  # success, failed
    response_code = Column(String, nullable=True)
    auth_code = Column(String, nullable=True)
    message = Column(Text, nullable=True)
    
    # Card information (last 4 digits only for security)
    card_last_4 = Column(String(4), nullable=True)
    cardholder_name = Column(String, nullable=True)
    
    # Reference transaction (for refund, void, capture)
    ref_transaction_id = Column(String, nullable=True, index=True)
    
    # Additional metadata
    description = Column(Text, nullable=True)
    correlation_id = Column(String, nullable=True, index=True)
    
    # Timestamps
    created_at = Column(DateTime, default=datetime.utcnow, index=True)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    def to_dict(self):
        """Convert transaction to dictionary."""
        return {
            "id": self.id,
            "transaction_id": self.transaction_id,
            "transaction_type": self.transaction_type,
            "amount": self.amount,
            "status": self.status,
            "response_code": self.response_code,
            "auth_code": self.auth_code,
            "message": self.message,
            "card_last_4": self.card_last_4,
            "cardholder_name": self.cardholder_name,
            "ref_transaction_id": self.ref_transaction_id,
            "description": self.description,
            "correlation_id": self.correlation_id,
            "created_at": self.created_at.isoformat() if self.created_at else None,
            "updated_at": self.updated_at.isoformat() if self.updated_at else None,
        }


# Create tables
def init_db():
    """Initialize database and create tables."""
    Base.metadata.create_all(bind=engine)


# Dependency to get database session
def get_db():
    """Get database session."""
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

