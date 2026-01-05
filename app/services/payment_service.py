"""Payment service for Authorize.Net integration."""
import logging
import time
from typing import Dict, Optional, TypedDict
from authorizenet import apicontractsv1
from authorizenet.apicontrollers import createTransactionController
from authorizenet.constants import constants

from app.config import settings

logger = logging.getLogger(__name__)


class TransactionResponse(TypedDict, total=False):
    """Type definition for transaction response."""
    success: bool
    transaction_id: Optional[str]
    message: str
    response_code: Optional[str]
    auth_code: Optional[str]


class PaymentService:
    """Service for handling payment operations with Authorize.Net."""
    
    def __init__(self):
        """Initialize the payment service with Authorize.Net credentials."""
        self.merchant_auth = apicontractsv1.merchantAuthenticationType()
        self.merchant_auth.name = settings.authorize_net_api_login_id
        self.merchant_auth.transactionKey = settings.authorize_net_transaction_key
        
        # Set environment (sandbox or production)
        if settings.authorize_net_environment == "sandbox":
            constants.endpointUrl = constants.SANDBOX
        else:
            constants.endpointUrl = constants.PRODUCTION
    
    def _create_credit_card(self, card_number: str, expiration_date: str, cvv: str) -> apicontractsv1.creditCardType:
        """Create a credit card object for Authorize.Net."""
        credit_card = apicontractsv1.creditCardType()
        # Remove spaces and dashes from card number
        credit_card.cardNumber = card_number.replace(" ", "").replace("-", "")
        credit_card.expirationDate = expiration_date
        credit_card.cardCode = cvv
        return credit_card
    
    def _create_billing_address(
        self, 
        first_name: str, 
        last_name: str,
        address: Optional[str] = None,
        city: Optional[str] = None,
        state: Optional[str] = None,
        zip_code: Optional[str] = None
    ) -> Optional[apicontractsv1.customerAddressType]:
        """Create a billing address object."""
        if not any([address, city, state, zip_code]):
            return None
        
        billing_address = apicontractsv1.customerAddressType()
        billing_address.firstName = first_name
        billing_address.lastName = last_name
        if address:
            billing_address.address = address
        if city:
            billing_address.city = city
        if state:
            billing_address.state = state
        if zip_code:
            billing_address.zip = zip_code
        return billing_address
    
    def _create_transaction_request(
        self,
        transaction_type: str,
        amount: Optional[float] = None,
        ref_trans_id: Optional[str] = None,
        credit_card: Optional[apicontractsv1.creditCardType] = None,
        billing_address: Optional[apicontractsv1.customerAddressType] = None,
        description: Optional[str] = None
    ) -> apicontractsv1.transactionRequestType:
        """Create a transaction request object."""
        transaction_request = apicontractsv1.transactionRequestType()
        transaction_request.transactionType = transaction_type
        
        if amount is not None:
            transaction_request.amount = amount
        
        if ref_trans_id:
            transaction_request.refTransId = ref_trans_id
        
        if credit_card:
            payment = apicontractsv1.paymentType()
            payment.creditCard = credit_card
            transaction_request.payment = payment
        
        if billing_address:
            transaction_request.billTo = billing_address
        
        if description:
            transaction_request.order = apicontractsv1.orderType()
            transaction_request.order.description = description
        
        return transaction_request
    
    def _create_api_request(
        self,
        transaction_request: apicontractsv1.transactionRequestType
    ) -> apicontractsv1.createTransactionRequest:
        """Create an API request with authentication."""
        request = apicontractsv1.createTransactionRequest()
        request.merchantAuthentication = self.merchant_auth
        request.refId = f"ref_{int(time.time())}"
        request.transactionRequest = transaction_request
        return request
    
    def _parse_response(
        self,
        response,
        operation_name: str
    ) -> TransactionResponse:
        """
        Parse Authorize.Net API response into a standardized format.
        
        Args:
            response: Authorize.Net API response object
            operation_name: Name of the operation for logging (e.g., "Purchase", "Refund")
        
        Returns:
            TransactionResponse dictionary with standardized fields
        """
        if response is None:
            logger.error(f"{operation_name} failed: No response from Authorize.Net")
            return {
                "success": False,
                "transaction_id": None,
                "message": "No response from payment gateway",
                "response_code": None,
                "auth_code": None
            }
        
        # Check transaction response first (may have detailed errors)
        if not hasattr(response, "transactionResponse"):
            # No transaction response - use top-level message
            if response.messages.resultCode != "Ok":
                error_msg = response.messages.message[0].text
            else:
                error_msg = "No transaction response in API response"
            logger.error(f"{operation_name} failed: {error_msg}")
            return {
                "success": False,
                "transaction_id": None,
                "message": error_msg,
                "response_code": None,
                "auth_code": None
            }
        
        trans_response = response.transactionResponse
        
        # Check if the overall API call was successful
        if response.messages.resultCode != "Ok":
            # API call failed - check for detailed error in transaction response first
            if hasattr(trans_response, "errors") and trans_response.errors and hasattr(trans_response.errors, "error"):
                error_msg = str(trans_response.errors.error[0].errorText) if trans_response.errors.error[0].errorText else "Transaction failed"
                response_code = str(getattr(trans_response, "responseCode", None)) if getattr(trans_response, "responseCode", None) else None
            else:
                error_msg = str(response.messages.message[0].text) if response.messages.message[0].text else "Transaction failed"
                response_code = None
            logger.error(f"{operation_name} failed: {error_msg}")
            return {
                "success": False,
                "transaction_id": None,
                "message": error_msg,
                "response_code": response_code,
                "auth_code": None
            }
        
        # Check if transaction was successful
        if hasattr(trans_response, "messages") and trans_response.messages is not None and len(trans_response.messages.message) > 0:
            # Convert to strings - Authorize.Net SDK returns XML element types
            transaction_id = str(trans_response.transId) if trans_response.transId else None
            auth_code = str(getattr(trans_response, "authCode", None)) if getattr(trans_response, "authCode", None) else None
            message = str(trans_response.messages.message[0].description) if trans_response.messages.message[0].description else None
            response_code = str(trans_response.responseCode) if trans_response.responseCode else None
            
            logger.info(f"{operation_name} successful: Transaction ID {transaction_id}")
            
            return {
                "success": True,
                "transaction_id": transaction_id,
                "message": message,
                "response_code": response_code,
                "auth_code": auth_code
            }
        
        # Transaction failed - extract error message
        if hasattr(trans_response, "errors") and trans_response.errors is not None and hasattr(trans_response.errors, "error") and len(trans_response.errors.error) > 0:
            error_msg = str(trans_response.errors.error[0].errorText) if trans_response.errors.error[0].errorText else "Transaction failed"
            response_code = str(trans_response.responseCode) if trans_response.responseCode else None
        else:
            error_msg = "Transaction failed with unknown error"
            response_code = str(getattr(trans_response, "responseCode", None)) if getattr(trans_response, "responseCode", None) else None
        
        logger.error(f"{operation_name} failed: {error_msg}")
        
        # Enhance error message for capture operations
        if operation_name == "Capture":
            error_lower = error_msg.lower()
            if "cannot be found" in error_lower or "transaction cannot be found" in error_lower:
                enhanced_msg = (
                    f"{error_msg}. "
                    "Common causes: (1) Transaction ID is from a Purchase (not Authorize), "
                    "(2) Transaction already captured, (3) Authorization expired (30 days), "
                    "(4) Invalid transaction ID. Only Authorize transactions can be captured."
                )
                error_msg = enhanced_msg
        
        return {
            "success": False,
            "transaction_id": None,
            "message": error_msg,
            "response_code": response_code,
            "auth_code": None
        }
    
    def _execute_transaction(
        self,
        transaction_request: apicontractsv1.transactionRequestType,
        operation_name: str
    ) -> TransactionResponse:
        """
        Execute a transaction request and return parsed response.
        
        Args:
            transaction_request: The transaction request object
            operation_name: Name of the operation for logging
        
        Returns:
            TransactionResponse dictionary
        """
        try:
            # Create and execute the API request
            request = self._create_api_request(transaction_request)
            controller = createTransactionController(request)
            controller.execute()
            
            # Parse and return the response
            response = controller.getresponse()
            return self._parse_response(response, operation_name)
        
        except Exception as e:
            logger.exception(f"{operation_name} exception: {str(e)}")
            return {
                "success": False,
                "transaction_id": None,
                "message": f"Error processing {operation_name.lower()}: {str(e)}",
                "response_code": None,
                "auth_code": None
            }
    
    def purchase(
        self,
        amount: float,
        card_number: str,
        expiration_date: str,
        cvv: str,
        first_name: str,
        last_name: str,
        address: Optional[str] = None,
        city: Optional[str] = None,
        state: Optional[str] = None,
        zip_code: Optional[str] = None,
        description: Optional[str] = None
    ) -> Dict:
        """
        Process a purchase (direct charge) transaction.
        
        Returns:
            Dict with success status, transaction_id, message, and response details
        """
        credit_card = self._create_credit_card(card_number, expiration_date, cvv)
        billing_address = self._create_billing_address(
            first_name, last_name, address, city, state, zip_code
        )
        
        transaction_request = self._create_transaction_request(
            transaction_type="authCaptureTransaction",
            amount=amount,
            credit_card=credit_card,
            billing_address=billing_address,
            description=description
        )
        
        return self._execute_transaction(transaction_request, "Purchase")
    
    def refund(
        self,
        transaction_id: str,
        amount: Optional[float] = None,
        card_number: Optional[str] = None
    ) -> Dict:
        """
        Process a refund transaction.
        
        Args:
            transaction_id: Original transaction ID to refund
            amount: Refund amount (for partial refund). If None, full refund.
            card_number: Last 4 digits of card (optional, typically not needed for transaction ID refunds)
        
        Returns:
            Dict with success status, transaction_id, message, and response details
        """
        # For transaction ID-based refunds, card_number is typically not required
        # Only include card details if explicitly provided (rare case)
        credit_card = None
        if card_number:
            # If card number is provided, use a valid future expiration date
            # Using December 2027 (1227) as a valid future date
            credit_card = self._create_credit_card(card_number, "1227", "000")
        
        transaction_request = self._create_transaction_request(
            transaction_type="refundTransaction",
            amount=amount,
            ref_trans_id=transaction_id,
            credit_card=credit_card
        )
        
        return self._execute_transaction(transaction_request, "Refund")
    
    def void(
        self,
        transaction_id: str
    ) -> Dict:
        """
        Void (cancel) a transaction before settlement.
        
        Args:
            transaction_id: Transaction ID to void
        
        Returns:
            Dict with success status, transaction_id, message, and response details
        """
        transaction_request = self._create_transaction_request(
            transaction_type="voidTransaction",
            ref_trans_id=transaction_id
        )
        
        return self._execute_transaction(transaction_request, "Void")
    
    def authorize(
        self,
        amount: float,
        card_number: str,
        expiration_date: str,
        cvv: str,
        first_name: str,
        last_name: str,
        address: Optional[str] = None,
        city: Optional[str] = None,
        state: Optional[str] = None,
        zip_code: Optional[str] = None,
        description: Optional[str] = None
    ) -> Dict:
        """
        Authorize a transaction (without capturing funds).
        
        Returns:
            Dict with success status, transaction_id, message, and response details
        """
        credit_card = self._create_credit_card(card_number, expiration_date, cvv)
        billing_address = self._create_billing_address(
            first_name, last_name, address, city, state, zip_code
        )
        
        transaction_request = self._create_transaction_request(
            transaction_type="authOnlyTransaction",
            amount=amount,
            credit_card=credit_card,
            billing_address=billing_address,
            description=description
        )
        
        return self._execute_transaction(transaction_request, "Authorization")
    
    def capture(
        self,
        transaction_id: str,
        amount: Optional[float] = None
    ) -> Dict:
        """
        Capture a previously authorized transaction.
        
        Args:
            transaction_id: Authorized transaction ID to capture
            amount: Capture amount (for partial capture). If None, captures full authorized amount
        
        Returns:
            Dict with success status, transaction_id, message, and response details
        """
        transaction_request = self._create_transaction_request(
            transaction_type="priorAuthCaptureTransaction",
            amount=amount,
            ref_trans_id=transaction_id
        )
        
        return self._execute_transaction(transaction_request, "Capture")
