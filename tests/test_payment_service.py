"""Unit tests for PaymentService."""
import pytest
from unittest.mock import Mock, MagicMock, patch, PropertyMock
from authorizenet import apicontractsv1
from authorizenet.constants import constants

from app.services.payment_service import PaymentService


class TestPaymentServiceInitialization:
    """Test PaymentService initialization."""
    
    @patch('app.services.payment_service.settings')
    def test_init_sandbox(self, mock_settings):
        """Test initialization with sandbox environment."""
        mock_settings.authorize_net_api_login_id = "test_login"
        mock_settings.authorize_net_transaction_key = "test_key"
        mock_settings.authorize_net_environment = "sandbox"
        
        service = PaymentService()
        
        assert service.merchant_auth.name == "test_login"
        assert service.merchant_auth.transactionKey == "test_key"
        assert constants.endpointUrl == constants.SANDBOX
    
    @patch('app.services.payment_service.settings')
    def test_init_production(self, mock_settings):
        """Test initialization with production environment."""
        mock_settings.authorize_net_api_login_id = "prod_login"
        mock_settings.authorize_net_transaction_key = "prod_key"
        mock_settings.authorize_net_environment = "production"
        
        service = PaymentService()
        
        assert service.merchant_auth.name == "prod_login"
        assert service.merchant_auth.transactionKey == "prod_key"
        assert constants.endpointUrl == constants.PRODUCTION


class TestHelperMethods:
    """Test helper methods."""
    
    @pytest.fixture
    def service(self):
        """Create PaymentService instance."""
        with patch('app.services.payment_service.settings') as mock_settings:
            mock_settings.authorize_net_api_login_id = "test"
            mock_settings.authorize_net_transaction_key = "test"
            mock_settings.authorize_net_environment = "sandbox"
            return PaymentService()
    
    def test_create_credit_card(self, service):
        """Test credit card creation."""
        card = service._create_credit_card("4111-1111-1111 1111", "1225", "123")
        
        assert card.cardNumber == "4111111111111111"
        assert card.expirationDate == "1225"
        assert card.cardCode == "123"
    
    def test_create_billing_address_complete(self, service):
        """Test billing address creation with all fields."""
        address = service._create_billing_address(
            "John", "Doe", "123 Main St", "New York", "NY", "10001"
        )
        
        assert address is not None
        assert address.firstName == "John"
        assert address.lastName == "Doe"
        assert address.address == "123 Main St"
        assert address.city == "New York"
        assert address.state == "NY"
        assert address.zip == "10001"
    
    def test_create_billing_address_none(self, service):
        """Test billing address creation with no fields."""
        address = service._create_billing_address("John", "Doe")
        assert address is None
    
    def test_create_billing_address_partial(self, service):
        """Test billing address creation with partial fields."""
        address = service._create_billing_address("John", "Doe", address="123 Main St")
        assert address is not None
        assert address.address == "123 Main St"
        assert address.city is None
    
    def test_create_transaction_request_with_ref_trans_id(self, service):
        """Test transaction request creation with reference transaction ID."""
        request = service._create_transaction_request(
            transaction_type="refundTransaction",
            ref_trans_id="1234567890"
        )
        assert request.transactionType == "refundTransaction"
        assert request.refTransId == "1234567890"
    
    def test_create_transaction_request_without_amount(self, service):
        """Test transaction request creation without amount."""
        request = service._create_transaction_request(
            transaction_type="voidTransaction"
        )
        assert request.transactionType == "voidTransaction"
        assert not hasattr(request, 'amount') or request.amount is None
    
    def test_create_transaction_request_without_description(self, service):
        """Test transaction request creation without description."""
        card = service._create_credit_card("4111111111111111", "1225", "123")
        request = service._create_transaction_request(
            transaction_type="authCaptureTransaction",
            amount=10.00,
            credit_card=card
        )
        assert request.transactionType == "authCaptureTransaction"
        assert not hasattr(request, 'order') or request.order is None
    
    def test_create_transaction_request(self, service):
        """Test transaction request creation."""
        card = service._create_credit_card("4111111111111111", "1225", "123")
        address = service._create_billing_address("John", "Doe", "123 Main St")
        
        request = service._create_transaction_request(
            transaction_type="authCaptureTransaction",
            amount=10.00,
            credit_card=card,
            billing_address=address,
            description="Test transaction"
        )
        
        assert request.transactionType == "authCaptureTransaction"
        assert request.amount == 10.00
        assert request.payment.creditCard == card
        assert request.billTo == address
        assert request.order.description == "Test transaction"
    
    def test_create_api_request(self, service):
        """Test API request creation."""
        trans_request = service._create_transaction_request(
            transaction_type="authCaptureTransaction",
            amount=10.00
        )
        
        api_request = service._create_api_request(trans_request)
        
        assert api_request.merchantAuthentication == service.merchant_auth
        assert api_request.transactionRequest == trans_request
        assert api_request.refId.startswith("ref_")


class TestResponseParsing:
    """Test response parsing methods."""
    
    @pytest.fixture
    def service(self):
        """Create PaymentService instance."""
        with patch('app.services.payment_service.settings') as mock_settings:
            mock_settings.authorize_net_api_login_id = "test"
            mock_settings.authorize_net_transaction_key = "test"
            mock_settings.authorize_net_environment = "sandbox"
            return PaymentService()
    
    def test_parse_successful_response(self, service, mock_successful_response):
        """Test parsing a successful response."""
        result = service._parse_response(mock_successful_response, "Test")
        
        assert result["success"] is True
        assert result["transaction_id"] == "1234567890"
        assert result["auth_code"] == "ABC123"
        assert result["response_code"] == "1"
        assert "approved" in result["message"].lower()
    
    def test_parse_error_response(self, service):
        """Test parsing an error response."""
        # Create a proper error response mock
        response = MagicMock()
        response.messages.resultCode = "Error"
        error_message = MagicMock()
        error_message.text = "Invalid API credentials"
        response.messages.message = [error_message]
        # No transactionResponse attribute - remove it if it exists
        if hasattr(response, 'transactionResponse'):
            delattr(response, 'transactionResponse')
        
        result = service._parse_response(response, "Test")
        
        assert result["success"] is False
        assert result["transaction_id"] is None
        assert "credentials" in result["message"].lower()
    
    def test_parse_transaction_error_response(self, service, mock_transaction_error_response):
        """Test parsing a transaction-level error response."""
        result = service._parse_response(mock_transaction_error_response, "Test")
        
        assert result["success"] is False
        assert result["transaction_id"] is None
        assert "invalid" in result["message"].lower()
        assert result["response_code"] == "2"
    
    def test_parse_no_response(self, service, mock_no_response):
        """Test parsing when no response is received."""
        result = service._parse_response(mock_no_response, "Test")
        
        assert result["success"] is False
        assert result["transaction_id"] is None
        assert "no response" in result["message"].lower()
    
    def test_parse_response_no_transaction_response(self, service):
        """Test parsing response without transactionResponse."""
        response = MagicMock()
        response.messages.resultCode = "Error"
        response.messages.message = [MagicMock(text="API Error")]
        # Remove transactionResponse attribute if it exists
        if hasattr(response, 'transactionResponse'):
            delattr(response, 'transactionResponse')
        
        result = service._parse_response(response, "Test")
        
        assert result["success"] is False
        assert "API Error" in result["message"]
    
    def test_parse_response_api_error_with_transaction_errors(self, service):
        """Test parsing API error with transaction-level errors."""
        response = MagicMock()
        response.messages.resultCode = "Error"
        response.messages.message = [MagicMock(text="API Error")]
        
        trans_response = MagicMock()
        trans_response.errors = MagicMock()
        trans_response.errors.error = [MagicMock(errorText="Transaction error")]
        trans_response.responseCode = "2"
        
        response.transactionResponse = trans_response
        
        result = service._parse_response(response, "Test")
        
        assert result["success"] is False
        assert result["response_code"] == "2"
    
    def test_parse_response_success_no_auth_code(self, service):
        """Test parsing successful response without auth code."""
        response = MagicMock()
        response.messages.resultCode = "Ok"
        response.messages.message = [MagicMock(text="Success")]
        
        trans_response = MagicMock()
        trans_response.transId = "1234567890"
        trans_response.responseCode = "1"
        trans_response.messages = MagicMock()
        trans_response.messages.message = [MagicMock(description="Approved")]
        # Make getattr return None for authCode
        type(trans_response).authCode = PropertyMock(return_value=None)
        
        response.transactionResponse = trans_response
        
        result = service._parse_response(response, "Test")
        
        assert result["success"] is True
        assert result["transaction_id"] == "1234567890"
        assert result["auth_code"] is None
    
    def test_parse_response_failed_with_errors(self, service):
        """Test parsing failed response with errors."""
        response = MagicMock()
        response.messages.resultCode = "Ok"
        response.messages.message = [MagicMock(text="Processed")]
        
        trans_response = MagicMock()
        trans_response.responseCode = "2"
        trans_response.errors = MagicMock()
        trans_response.errors.error = [MagicMock(errorText="Card declined")]
        trans_response.messages = None
        
        response.transactionResponse = trans_response
        
        result = service._parse_response(response, "Test")
        
        assert result["success"] is False
        assert "declined" in result["message"].lower()
        assert result["response_code"] == "2"
    
    def test_parse_response_failed_no_errors(self, service):
        """Test parsing failed response without errors."""
        response = MagicMock()
        response.messages.resultCode = "Ok"
        response.messages.message = [MagicMock(text="Processed")]
        
        trans_response = MagicMock()
        trans_response.responseCode = "2"
        trans_response.errors = None
        trans_response.messages = None
        
        response.transactionResponse = trans_response
        
        result = service._parse_response(response, "Test")
        
        assert result["success"] is False
        assert "unknown error" in result["message"].lower()


class TestPurchase:
    """Test purchase transaction."""
    
    @pytest.fixture
    def service(self):
        """Create PaymentService instance."""
        with patch('app.services.payment_service.settings') as mock_settings:
            mock_settings.authorize_net_api_login_id = "test"
            mock_settings.authorize_net_transaction_key = "test"
            mock_settings.authorize_net_environment = "sandbox"
            return PaymentService()
    
    @patch('app.services.payment_service.createTransactionController')
    def test_purchase_success(self, mock_controller, service, mock_successful_response, sample_card_data):
        """Test successful purchase transaction."""
        # Mock controller
        mock_controller_instance = MagicMock()
        mock_controller_instance.getresponse.return_value = mock_successful_response
        mock_controller.return_value = mock_controller_instance
        
        result = service.purchase(
            amount=10.00,
            **sample_card_data
        )
        
        assert result["success"] is True
        assert result["transaction_id"] == "1234567890"
        mock_controller_instance.execute.assert_called_once()
    
    @patch('app.services.payment_service.createTransactionController')
    def test_purchase_error(self, mock_controller, service, mock_error_response, sample_card_data):
        """Test purchase transaction with error."""
        mock_controller_instance = MagicMock()
        mock_controller_instance.getresponse.return_value = mock_error_response
        mock_controller.return_value = mock_controller_instance
        
        result = service.purchase(
            amount=10.00,
            **sample_card_data
        )
        
        assert result["success"] is False
        assert result["transaction_id"] is None
    
    @patch('app.services.payment_service.createTransactionController')
    def test_purchase_exception(self, mock_controller, service, sample_card_data):
        """Test purchase transaction with exception."""
        mock_controller.side_effect = Exception("Network error")
        
        result = service.purchase(
            amount=10.00,
            **sample_card_data
        )
        
        assert result["success"] is False
        assert "error" in result["message"].lower()


class TestRefund:
    """Test refund transaction."""
    
    @pytest.fixture
    def service(self):
        """Create PaymentService instance."""
        with patch('app.services.payment_service.settings') as mock_settings:
            mock_settings.authorize_net_api_login_id = "test"
            mock_settings.authorize_net_transaction_key = "test"
            mock_settings.authorize_net_environment = "sandbox"
            return PaymentService()
    
    @patch('app.services.payment_service.createTransactionController')
    def test_refund_full(self, mock_controller, service, mock_successful_response, sample_transaction_id):
        """Test full refund."""
        mock_controller_instance = MagicMock()
        mock_controller_instance.getresponse.return_value = mock_successful_response
        mock_controller.return_value = mock_controller_instance
        
        result = service.refund(sample_transaction_id)
        
        assert result["success"] is True
        assert result["transaction_id"] == "1234567890"
    
    @patch('app.services.payment_service.createTransactionController')
    def test_refund_partial(self, mock_controller, service, mock_successful_response, sample_transaction_id):
        """Test partial refund."""
        mock_controller_instance = MagicMock()
        mock_controller_instance.getresponse.return_value = mock_successful_response
        mock_controller.return_value = mock_controller_instance
        
        result = service.refund(sample_transaction_id, amount=5.00)
        
        assert result["success"] is True
    
    @patch('app.services.payment_service.createTransactionController')
    def test_refund_with_card_number(self, mock_controller, service, mock_successful_response, sample_transaction_id):
        """Test refund with card number."""
        mock_controller_instance = MagicMock()
        mock_controller_instance.getresponse.return_value = mock_successful_response
        mock_controller.return_value = mock_controller_instance
        
        result = service.refund(sample_transaction_id, card_number="4111111111111111")
        
        assert result["success"] is True
    
    @patch('app.services.payment_service.createTransactionController')
    def test_refund_error(self, mock_controller, service, mock_error_response, sample_transaction_id):
        """Test refund with error."""
        mock_controller_instance = MagicMock()
        mock_controller_instance.getresponse.return_value = mock_error_response
        mock_controller.return_value = mock_controller_instance
        
        result = service.refund(sample_transaction_id)
        
        assert result["success"] is False


class TestVoid:
    """Test void transaction."""
    
    @pytest.fixture
    def service(self):
        """Create PaymentService instance."""
        with patch('app.services.payment_service.settings') as mock_settings:
            mock_settings.authorize_net_api_login_id = "test"
            mock_settings.authorize_net_transaction_key = "test"
            mock_settings.authorize_net_environment = "sandbox"
            return PaymentService()
    
    @patch('app.services.payment_service.createTransactionController')
    def test_void_success(self, mock_controller, service, mock_successful_response, sample_transaction_id):
        """Test successful void transaction."""
        mock_controller_instance = MagicMock()
        mock_controller_instance.getresponse.return_value = mock_successful_response
        mock_controller.return_value = mock_controller_instance
        
        result = service.void(sample_transaction_id)
        
        assert result["success"] is True
        assert result["transaction_id"] == "1234567890"
    
    @patch('app.services.payment_service.createTransactionController')
    def test_void_error(self, mock_controller, service, mock_error_response, sample_transaction_id):
        """Test void with error."""
        mock_controller_instance = MagicMock()
        mock_controller_instance.getresponse.return_value = mock_error_response
        mock_controller.return_value = mock_controller_instance
        
        result = service.void(sample_transaction_id)
        
        assert result["success"] is False


class TestAuthorize:
    """Test authorize transaction."""
    
    @pytest.fixture
    def service(self):
        """Create PaymentService instance."""
        with patch('app.services.payment_service.settings') as mock_settings:
            mock_settings.authorize_net_api_login_id = "test"
            mock_settings.authorize_net_transaction_key = "test"
            mock_settings.authorize_net_environment = "sandbox"
            return PaymentService()
    
    @patch('app.services.payment_service.createTransactionController')
    def test_authorize_success(self, mock_controller, service, mock_successful_response, sample_card_data):
        """Test successful authorization."""
        mock_controller_instance = MagicMock()
        mock_controller_instance.getresponse.return_value = mock_successful_response
        mock_controller.return_value = mock_controller_instance
        
        result = service.authorize(
            amount=10.00,
            **sample_card_data
        )
        
        assert result["success"] is True
        assert result["transaction_id"] == "1234567890"
        assert result["auth_code"] == "ABC123"
    
    @patch('app.services.payment_service.createTransactionController')
    def test_authorize_error(self, mock_controller, service, mock_error_response, sample_card_data):
        """Test authorization with error."""
        mock_controller_instance = MagicMock()
        mock_controller_instance.getresponse.return_value = mock_error_response
        mock_controller.return_value = mock_controller_instance
        
        result = service.authorize(
            amount=10.00,
            **sample_card_data
        )
        
        assert result["success"] is False


class TestCapture:
    """Test capture transaction."""
    
    @pytest.fixture
    def service(self):
        """Create PaymentService instance."""
        with patch('app.services.payment_service.settings') as mock_settings:
            mock_settings.authorize_net_api_login_id = "test"
            mock_settings.authorize_net_transaction_key = "test"
            mock_settings.authorize_net_environment = "sandbox"
            return PaymentService()
    
    @patch('app.services.payment_service.createTransactionController')
    def test_capture_full(self, mock_controller, service, mock_successful_response, sample_transaction_id):
        """Test full capture."""
        mock_controller_instance = MagicMock()
        mock_controller_instance.getresponse.return_value = mock_successful_response
        mock_controller.return_value = mock_controller_instance
        
        result = service.capture(sample_transaction_id)
        
        assert result["success"] is True
        assert result["transaction_id"] == "1234567890"
    
    @patch('app.services.payment_service.createTransactionController')
    def test_capture_partial(self, mock_controller, service, mock_successful_response, sample_transaction_id):
        """Test partial capture."""
        mock_controller_instance = MagicMock()
        mock_controller_instance.getresponse.return_value = mock_successful_response
        mock_controller.return_value = mock_controller_instance
        
        result = service.capture(sample_transaction_id, amount=5.00)
        
        assert result["success"] is True
    
    @patch('app.services.payment_service.createTransactionController')
    def test_capture_error(self, mock_controller, service, mock_error_response, sample_transaction_id):
        """Test capture with error."""
        mock_controller_instance = MagicMock()
        mock_controller_instance.getresponse.return_value = mock_error_response
        mock_controller.return_value = mock_controller_instance
        
        result = service.capture(sample_transaction_id)
        
        assert result["success"] is False
    
    @patch('app.services.payment_service.createTransactionController')
    def test_capture_not_found_error(self, mock_controller, service, sample_transaction_id):
        """Test capture with 'transaction cannot be found' error."""
        # Create a mock response with transaction cannot be found error
        response = MagicMock()
        response.messages.resultCode = "Ok"
        response.messages.message = [MagicMock(text="Transaction processed")]
        
        trans_response = MagicMock()
        trans_response.responseCode = "3"
        trans_response.errors = MagicMock()
        trans_response.errors.error = [MagicMock(errorText="The transaction cannot be found.")]
        trans_response.messages = None
        
        response.transactionResponse = trans_response
        
        mock_controller_instance = MagicMock()
        mock_controller_instance.getresponse.return_value = response
        mock_controller.return_value = mock_controller_instance
        
        result = service.capture(sample_transaction_id)
        
        assert result["success"] is False
        assert "cannot be found" in result["message"].lower()
        assert "Common causes" in result["message"]

