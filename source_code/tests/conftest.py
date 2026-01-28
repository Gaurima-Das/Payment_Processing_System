"""Pytest configuration and fixtures."""
import pytest
from unittest.mock import Mock, MagicMock
from authorizenet import apicontractsv1


@pytest.fixture
def mock_settings(monkeypatch):
    """Mock application settings."""
    monkeypatch.setenv("AUTHORIZE_NET_API_LOGIN_ID", "test_api_login_id")
    monkeypatch.setenv("AUTHORIZE_NET_TRANSACTION_KEY", "test_transaction_key")
    monkeypatch.setenv("AUTHORIZE_NET_ENVIRONMENT", "sandbox")


@pytest.fixture
def mock_successful_response():
    """Mock a successful Authorize.Net API response."""
    response = MagicMock()
    response.messages.resultCode = "Ok"
    response.messages.message = [MagicMock(text="This transaction has been approved.")]
    
    # Transaction response
    trans_response = MagicMock()
    trans_response.transId = "1234567890"
    trans_response.authCode = "ABC123"
    trans_response.responseCode = "1"
    trans_response.messages = MagicMock()
    trans_response.messages.message = [MagicMock(description="This transaction has been approved.")]
    
    response.transactionResponse = trans_response
    return response


@pytest.fixture
def mock_error_response():
    """Mock an error Authorize.Net API response."""
    response = MagicMock()
    response.messages.resultCode = "Error"
    response.messages.message = [MagicMock(text="Invalid API credentials")]
    return response


@pytest.fixture
def mock_transaction_error_response():
    """Mock a transaction-level error response."""
    response = MagicMock()
    response.messages.resultCode = "Ok"
    response.messages.message = [MagicMock(text="Transaction processed")]
    
    # Transaction response with error
    trans_response = MagicMock()
    trans_response.responseCode = "2"
    trans_response.errors = MagicMock()
    trans_response.errors.error = [MagicMock(errorText="The credit card number is invalid.")]
    
    response.transactionResponse = trans_response
    return response


@pytest.fixture
def mock_no_response():
    """Mock a None response (no response from API)."""
    return None


@pytest.fixture
def sample_card_data():
    """Sample credit card data for testing."""
    return {
        "card_number": "4111111111111111",
        "expiration_date": "1225",
        "cvv": "123",
        "first_name": "John",
        "last_name": "Doe",
        "address": "123 Main St",
        "city": "New York",
        "state": "NY",
        "zip_code": "10001"
    }


@pytest.fixture
def sample_transaction_id():
    """Sample transaction ID for testing."""
    return "1234567890"


@pytest.fixture
def mock_response_with_no_messages():
    """Mock response with no transaction messages."""
    response = MagicMock()
    response.messages.resultCode = "Ok"
    response.messages.message = [MagicMock(text="Success")]
    
    trans_response = MagicMock()
    trans_response.transId = "1234567890"
    trans_response.responseCode = "1"
    trans_response.messages = None  # No messages
    trans_response.errors = None
    
    response.transactionResponse = trans_response
    return response


@pytest.fixture
def mock_response_api_error_with_transaction_error():
    """Mock API error response with transaction-level error."""
    response = MagicMock()
    response.messages.resultCode = "Error"
    response.messages.message = [MagicMock(text="API Error")]
    
    trans_response = MagicMock()
    trans_response.errors = MagicMock()
    trans_response.errors.error = [MagicMock(errorText="Transaction error")]
    trans_response.responseCode = "2"
    
    response.transactionResponse = trans_response
    return response

