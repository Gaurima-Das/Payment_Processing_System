"""Integration tests for FastAPI endpoints."""
import pytest
from fastapi.testclient import TestClient
from unittest.mock import patch, MagicMock

from app.main import app


@pytest.fixture
def client():
    """Create test client."""
    return TestClient(app)


@pytest.fixture
def mock_payment_service():
    """Mock payment service responses."""
    with patch('app.main.payment_service') as mock_service:
        yield mock_service


class TestHealthEndpoints:
    """Test health and root endpoints."""
    
    def test_root_endpoint(self, client):
        """Test root endpoint."""
        response = client.get("/")
        assert response.status_code == 200
        assert "Payment Processing API" in response.json()["message"]
    
    def test_health_endpoint(self, client):
        """Test health check endpoint."""
        response = client.get("/health")
        assert response.status_code == 200
        assert response.json()["status"] == "healthy"


class TestPurchaseEndpoint:
    """Test purchase endpoint."""
    
    def test_purchase_success(self, client, mock_payment_service):
        """Test successful purchase."""
        mock_payment_service.purchase.return_value = {
            "success": True,
            "transaction_id": "1234567890",
            "message": "This transaction has been approved.",
            "response_code": "1",
            "auth_code": "ABC123"
        }
        
        payload = {
            "amount": 10.00,
            "card_number": "4111111111111111",
            "expiration_date": "1225",
            "cvv": "123",
            "first_name": "John",
            "last_name": "Doe"
        }
        
        response = client.post("/api/payments/purchase", json=payload)
        
        assert response.status_code == 200
        assert response.json()["success"] is True
        assert response.json()["transaction_id"] == "1234567890"
    
    def test_purchase_failure(self, client, mock_payment_service):
        """Test failed purchase."""
        mock_payment_service.purchase.return_value = {
            "success": False,
            "transaction_id": None,
            "message": "Invalid credit card number",
            "response_code": None,
            "auth_code": None
        }
        
        payload = {
            "amount": 10.00,
            "card_number": "4111111111111111",
            "expiration_date": "1225",
            "cvv": "123",
            "first_name": "John",
            "last_name": "Doe"
        }
        
        response = client.post("/api/payments/purchase", json=payload)
        
        assert response.status_code == 400
        assert "Invalid credit card" in response.json()["detail"]


class TestRefundEndpoint:
    """Test refund endpoint."""
    
    def test_refund_success(self, client, mock_payment_service):
        """Test successful refund."""
        mock_payment_service.refund.return_value = {
            "success": True,
            "transaction_id": "9876543210",
            "message": "This transaction has been approved.",
            "response_code": "1",
            "auth_code": None
        }
        
        payload = {
            "transaction_id": "1234567890",
            "amount": 5.00
        }
        
        response = client.post("/api/payments/refund", json=payload)
        
        assert response.status_code == 200
        assert response.json()["success"] is True


class TestVoidEndpoint:
    """Test void endpoint."""
    
    def test_void_success(self, client, mock_payment_service):
        """Test successful void."""
        mock_payment_service.void.return_value = {
            "success": True,
            "transaction_id": "9876543210",
            "message": "This transaction has been approved.",
            "response_code": "1",
            "auth_code": None
        }
        
        payload = {
            "transaction_id": "1234567890"
        }
        
        response = client.post("/api/payments/void", json=payload)
        
        assert response.status_code == 200
        assert response.json()["success"] is True


class TestAuthorizeEndpoint:
    """Test authorize endpoint."""
    
    def test_authorize_success(self, client, mock_payment_service):
        """Test successful authorization."""
        mock_payment_service.authorize.return_value = {
            "success": True,
            "transaction_id": "1234567890",
            "message": "This transaction has been approved.",
            "response_code": "1",
            "auth_code": "ABC123"
        }
        
        payload = {
            "amount": 10.00,
            "card_number": "4111111111111111",
            "expiration_date": "1225",
            "cvv": "123",
            "first_name": "John",
            "last_name": "Doe"
        }
        
        response = client.post("/api/payments/authorize", json=payload)
        
        assert response.status_code == 200
        assert response.json()["success"] is True
        assert response.json()["auth_code"] == "ABC123"


class TestCaptureEndpoint:
    """Test capture endpoint."""
    
    def test_capture_success(self, client, mock_payment_service):
        """Test successful capture."""
        mock_payment_service.capture.return_value = {
            "success": True,
            "transaction_id": "9876543210",
            "message": "This transaction has been approved.",
            "response_code": "1",
            "auth_code": "ABC123"
        }
        
        payload = {
            "transaction_id": "1234567890",
            "amount": 10.00
        }
        
        response = client.post("/api/payments/capture", json=payload)
        
        assert response.status_code == 200
        assert response.json()["success"] is True
    
    def test_capture_failure(self, client, mock_payment_service):
        """Test failed capture."""
        mock_payment_service.capture.return_value = {
            "success": False,
            "transaction_id": None,
            "message": "The transaction cannot be found.",
            "response_code": None,
            "auth_code": None
        }
        
        payload = {
            "transaction_id": "1234567890"
        }
        
        response = client.post("/api/payments/capture", json=payload)
        
        assert response.status_code == 400
        assert "cannot be found" in response.json()["detail"].lower()
    
    def test_capture_exception(self, client, mock_payment_service):
        """Test capture endpoint with exception."""
        mock_payment_service.capture.side_effect = Exception("Service error")
        
        payload = {
            "transaction_id": "1234567890"
        }
        
        response = client.post("/api/payments/capture", json=payload)
        
        assert response.status_code == 500
        assert "error" in response.json()["detail"].lower()


class TestEndpointErrorHandling:
    """Test error handling in endpoints."""
    
    def test_purchase_exception(self, client, mock_payment_service):
        """Test purchase endpoint with exception."""
        mock_payment_service.purchase.side_effect = Exception("Service error")
        
        payload = {
            "amount": 10.00,
            "card_number": "4111111111111111",
            "expiration_date": "1225",
            "cvv": "123",
            "first_name": "John",
            "last_name": "Doe"
        }
        
        response = client.post("/api/payments/purchase", json=payload)
        
        assert response.status_code == 500
        assert "error" in response.json()["detail"].lower()
    
    def test_refund_exception(self, client, mock_payment_service):
        """Test refund endpoint with exception."""
        mock_payment_service.refund.side_effect = Exception("Service error")
        
        payload = {
            "transaction_id": "1234567890"
        }
        
        response = client.post("/api/payments/refund", json=payload)
        
        assert response.status_code == 500
    
    def test_void_exception(self, client, mock_payment_service):
        """Test void endpoint with exception."""
        mock_payment_service.void.side_effect = Exception("Service error")
        
        payload = {
            "transaction_id": "1234567890"
        }
        
        response = client.post("/api/payments/void", json=payload)
        
        assert response.status_code == 500
    
    def test_authorize_exception(self, client, mock_payment_service):
        """Test authorize endpoint with exception."""
        mock_payment_service.authorize.side_effect = Exception("Service error")
        
        payload = {
            "amount": 10.00,
            "card_number": "4111111111111111",
            "expiration_date": "1225",
            "cvv": "123",
            "first_name": "John",
            "last_name": "Doe"
        }
        
        response = client.post("/api/payments/authorize", json=payload)
        
        assert response.status_code == 500


class TestEndpointValidation:
    """Test endpoint validation."""
    
    def test_purchase_invalid_request(self, client):
        """Test purchase with invalid request."""
        payload = {
            "amount": -10.00,  # Invalid amount
            "card_number": "4111111111111111",
            "expiration_date": "1225",
            "cvv": "123",
            "first_name": "John",
            "last_name": "Doe"
        }
        
        response = client.post("/api/payments/purchase", json=payload)
        
        assert response.status_code == 422  # Validation error
    
    def test_refund_invalid_amount(self, client):
        """Test refund with invalid amount."""
        payload = {
            "transaction_id": "1234567890",
            "amount": -5.00  # Invalid amount
        }
        
        response = client.post("/api/payments/refund", json=payload)
        
        assert response.status_code == 422
    
    def test_capture_invalid_amount(self, client):
        """Test capture with invalid amount."""
        payload = {
            "transaction_id": "1234567890",
            "amount": -5.00  # Invalid amount
        }
        
        response = client.post("/api/payments/capture", json=payload)
        
        assert response.status_code == 422

