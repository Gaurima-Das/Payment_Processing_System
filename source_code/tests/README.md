# Test Suite Documentation

## Overview

This test suite provides comprehensive coverage for the payment processing system, including unit tests for the payment service and integration tests for the FastAPI endpoints.

## Test Structure

```
tests/
├── __init__.py
├── conftest.py              # Pytest fixtures and configuration
├── test_payment_service.py # Unit tests for PaymentService
├── test_api_endpoints.py   # Integration tests for FastAPI endpoints
└── README.md               # This file
```

## Running Tests

### Run All Tests
```bash
pytest
```

### Run with Coverage
```bash
pytest --cov=app --cov-report=html
```
Coverage report will be generated in `htmlcov/index.html`

### Run Specific Test File
```bash
pytest tests/test_payment_service.py
```

### Run Specific Test
```bash
pytest tests/test_payment_service.py::TestPurchase::test_purchase_success
```

### Run with Verbose Output
```bash
pytest -v
```

## Test Categories

### Unit Tests (`test_payment_service.py`)
- **TestPaymentServiceInitialization**: Tests service initialization
- **TestHelperMethods**: Tests internal helper methods
- **TestResponseParsing**: Tests response parsing logic
- **TestPurchase**: Tests purchase transactions
- **TestRefund**: Tests refund transactions
- **TestVoid**: Tests void transactions
- **TestAuthorize**: Tests authorization transactions
- **TestCapture**: Tests capture transactions

### Integration Tests (`test_api_endpoints.py`)
- **TestHealthEndpoints**: Tests health check endpoints
- **TestPurchaseEndpoint**: Tests purchase API endpoint
- **TestRefundEndpoint**: Tests refund API endpoint
- **TestVoidEndpoint**: Tests void API endpoint
- **TestAuthorizeEndpoint**: Tests authorize API endpoint
- **TestCaptureEndpoint**: Tests capture API endpoint

## Test Fixtures

### Available Fixtures (in `conftest.py`)

- `mock_settings`: Mocks application settings
- `mock_successful_response`: Mock successful API response
- `mock_error_response`: Mock error API response
- `mock_transaction_error_response`: Mock transaction-level error
- `mock_no_response`: Mock None response
- `sample_card_data`: Sample credit card data
- `sample_transaction_id`: Sample transaction ID

## Writing New Tests

### Example Unit Test
```python
def test_my_feature(service, mock_successful_response):
    """Test description."""
    with patch('app.services.payment_service.createTransactionController') as mock_controller:
        mock_controller_instance = MagicMock()
        mock_controller_instance.getresponse.return_value = mock_successful_response
        mock_controller.return_value = mock_controller_instance
        
        result = service.my_method()
        
        assert result["success"] is True
```

### Example Integration Test
```python
def test_my_endpoint(client, mock_payment_service):
    """Test endpoint."""
    mock_payment_service.my_method.return_value = {
        "success": True,
        "transaction_id": "123"
    }
    
    response = client.post("/api/payments/my-endpoint", json={...})
    
    assert response.status_code == 200
```

## Test Coverage Goals

- **Target Coverage**: 80%+
- **Critical Paths**: 100% coverage for payment operations
- **Helper Methods**: 90%+ coverage

## Continuous Integration

Tests should be run:
- Before committing code
- In CI/CD pipeline
- Before deploying to production

## Notes

- All tests use mocks to avoid actual API calls to Authorize.Net
- Tests are isolated and can run in any order
- No external dependencies required (except pytest)
- Tests run quickly (< 5 seconds for full suite)

