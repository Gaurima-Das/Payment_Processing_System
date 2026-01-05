"""Unit tests for Pydantic schemas."""
import pytest
from pydantic import ValidationError
from app.models.schemas import (
    PaymentRequest,
    PaymentResponse,
    RefundRequest,
    VoidRequest,
    AuthorizeRequest,
    CaptureRequest,
    ErrorResponse
)


class TestPaymentRequest:
    """Test PaymentRequest schema."""
    
    def test_valid_payment_request(self):
        """Test valid payment request."""
        request = PaymentRequest(
            amount=10.00,
            card_number="4111111111111111",
            expiration_date="1225",
            cvv="123",
            first_name="John",
            last_name="Doe"
        )
        assert request.amount == 10.00
        assert request.card_number == "4111111111111111"
    
    def test_payment_request_with_optional_fields(self):
        """Test payment request with optional fields."""
        request = PaymentRequest(
            amount=10.00,
            card_number="4111111111111111",
            expiration_date="1225",
            cvv="123",
            first_name="John",
            last_name="Doe",
            address="123 Main St",
            city="New York",
            state="NY",
            zip_code="10001",
            description="Test transaction"
        )
        assert request.address == "123 Main St"
        assert request.description == "Test transaction"
    
    def test_payment_request_invalid_amount(self):
        """Test payment request with invalid amount."""
        with pytest.raises(ValidationError):
            PaymentRequest(
                amount=-10.00,
                card_number="4111111111111111",
                expiration_date="1225",
                cvv="123",
                first_name="John",
                last_name="Doe"
            )
    
    def test_payment_request_invalid_card_number(self):
        """Test payment request with invalid card number."""
        with pytest.raises(ValidationError):
            PaymentRequest(
                amount=10.00,
                card_number="123",  # Too short
                expiration_date="1225",
                cvv="123",
                first_name="John",
                last_name="Doe"
            )
    
    def test_payment_request_invalid_expiration(self):
        """Test payment request with invalid expiration date."""
        with pytest.raises(ValidationError):
            PaymentRequest(
                amount=10.00,
                card_number="4111111111111111",
                expiration_date="12-25",  # Invalid format
                cvv="123",
                first_name="John",
                last_name="Doe"
            )
    
    def test_payment_request_empty_name(self):
        """Test payment request with empty name."""
        with pytest.raises(ValidationError):
            PaymentRequest(
                amount=10.00,
                card_number="4111111111111111",
                expiration_date="1225",
                cvv="123",
                first_name="",
                last_name="Doe"
            )


class TestRefundRequest:
    """Test RefundRequest schema."""
    
    def test_valid_refund_request(self):
        """Test valid refund request."""
        request = RefundRequest(transaction_id="1234567890")
        assert request.transaction_id == "1234567890"
        assert request.amount is None
        assert request.card_number is None
    
    def test_refund_request_with_amount(self):
        """Test refund request with amount."""
        request = RefundRequest(
            transaction_id="1234567890",
            amount=5.00
        )
        assert request.amount == 5.00
    
    def test_refund_request_with_card_number(self):
        """Test refund request with card number."""
        request = RefundRequest(
            transaction_id="1234567890",
            card_number="4111111111111111"
        )
        assert request.card_number == "4111111111111111"
    
    def test_refund_request_invalid_amount(self):
        """Test refund request with invalid amount."""
        with pytest.raises(ValidationError):
            RefundRequest(
                transaction_id="1234567890",
                amount=-5.00
            )


class TestVoidRequest:
    """Test VoidRequest schema."""
    
    def test_valid_void_request(self):
        """Test valid void request."""
        request = VoidRequest(transaction_id="1234567890")
        assert request.transaction_id == "1234567890"


class TestAuthorizeRequest:
    """Test AuthorizeRequest schema."""
    
    def test_valid_authorize_request(self):
        """Test valid authorize request."""
        request = AuthorizeRequest(
            amount=10.00,
            card_number="4111111111111111",
            expiration_date="1225",
            cvv="123",
            first_name="John",
            last_name="Doe"
        )
        assert request.amount == 10.00


class TestCaptureRequest:
    """Test CaptureRequest schema."""
    
    def test_valid_capture_request(self):
        """Test valid capture request."""
        request = CaptureRequest(transaction_id="1234567890")
        assert request.transaction_id == "1234567890"
        assert request.amount is None
    
    def test_capture_request_with_amount(self):
        """Test capture request with amount."""
        request = CaptureRequest(
            transaction_id="1234567890",
            amount=5.00
        )
        assert request.amount == 5.00


class TestPaymentResponse:
    """Test PaymentResponse schema."""
    
    def test_valid_payment_response(self):
        """Test valid payment response."""
        response = PaymentResponse(
            success=True,
            transaction_id="1234567890",
            message="Approved",
            response_code="1",
            auth_code="ABC123"
        )
        assert response.success is True
        assert response.transaction_id == "1234567890"
    
    def test_payment_response_failure(self):
        """Test payment response for failure."""
        response = PaymentResponse(
            success=False,
            message="Transaction failed"
        )
        assert response.success is False
        assert response.transaction_id is None


class TestErrorResponse:
    """Test ErrorResponse schema."""
    
    def test_valid_error_response(self):
        """Test valid error response."""
        response = ErrorResponse(error="Invalid request")
        assert response.success is False
        assert response.error == "Invalid request"
    
    def test_error_response_with_details(self):
        """Test error response with details."""
        response = ErrorResponse(
            error="Invalid request",
            details="Card number is invalid"
        )
        assert response.details == "Card number is invalid"

