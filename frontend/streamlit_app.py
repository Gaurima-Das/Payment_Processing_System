"""Streamlit frontend for payment processing application."""
import streamlit as st
import requests
from datetime import datetime
import json
import pandas as pd

# Configuration
API_BASE_URL = "http://localhost:8001"

# Page configuration - MUST be first Streamlit command
st.set_page_config(
    page_title="Payment Processing System",
    page_icon="💳",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Custom CSS
st.markdown("""
    <style>
    .main-header {
        font-size: 2.5rem;
        font-weight: bold;
        color: #1f77b4;
        text-align: center;
        margin-bottom: 2rem;
    }
    .success-box {
        padding: 1rem;
        border-radius: 0.5rem;
        background-color: #d4edda;
        border: 1px solid #c3e6cb;
        color: #155724;
        margin: 1rem 0;
    }
    .error-box {
        padding: 1rem;
        border-radius: 0.5rem;
        background-color: #f8d7da;
        border: 1px solid #f5c6cb;
        color: #721c24;
        margin: 1rem 0;
    }
    .info-box {
        padding: 1rem;
        border-radius: 0.5rem;
        background-color: #d1ecf1;
        border: 1px solid #bee5eb;
        color: #0c5460;
        margin: 1rem 0;
    }
    </style>
""", unsafe_allow_html=True)


def check_api_connection():
    """Check if the API is available."""
    try:
        response = requests.get(f"{API_BASE_URL}/health", timeout=2)
        return response.status_code == 200
    except:
        return False


def display_response(response_data, is_success=True):
    """Display API response in a formatted way."""
    if is_success and response_data.get("success"):
        st.markdown(f"""
            <div class="success-box">
                <h4>✅ Transaction Successful</h4>
                <p><strong>Transaction ID:</strong> {response_data.get('transaction_id', 'N/A')}</p>
                <p><strong>Message:</strong> {response_data.get('message', 'N/A')}</p>
                <p><strong>Response Code:</strong> {response_data.get('response_code', 'N/A')}</p>
                {f"<p><strong>Auth Code:</strong> {response_data.get('auth_code', 'N/A')}</p>" if response_data.get('auth_code') else ""}
            </div>
        """, unsafe_allow_html=True)
    else:
        error_msg = response_data.get("detail") or response_data.get("message") or "Unknown error"
        st.markdown(f"""
            <div class="error-box">
                <h4>❌ Transaction Failed</h4>
                <p><strong>Error:</strong> {error_msg}</p>
            </div>
        """, unsafe_allow_html=True)


def purchase_form():
    """Form for purchase transactions."""
    st.header("💳 Purchase Transaction")
    st.markdown("Process a direct charge transaction (authorize and capture in one step).")
    
    with st.form("purchase_form"):
        col1, col2 = st.columns(2)
        
        with col1:
            amount = st.number_input("Amount ($)", min_value=0.01, value=10.00, step=0.01, format="%.2f")
            card_number = st.text_input("Card Number", placeholder="4111111111111111", help="Use test card: 4111111111111111")
            expiration_date = st.text_input("Expiration Date (MMYY)", placeholder="1225", help="Format: MMYY (e.g., 1225 for December 2025)")
            cvv = st.text_input("CVV", placeholder="123", max_chars=4)
        
        with col2:
            first_name = st.text_input("First Name", placeholder="John")
            last_name = st.text_input("Last Name", placeholder="Doe")
            address = st.text_input("Address (Optional)", placeholder="123 Main St")
            city = st.text_input("City (Optional)", placeholder="New York")
            state = st.text_input("State (Optional)", placeholder="NY", max_chars=2)
            zip_code = st.text_input("ZIP Code (Optional)", placeholder="10001")
        
        description = st.text_input("Description (Optional)", placeholder="Payment for services")
        
        submitted = st.form_submit_button("Process Purchase", use_container_width=True)
        
        if submitted:
            if not all([card_number, expiration_date, cvv, first_name, last_name]):
                st.error("Please fill in all required fields (Card Number, Expiration Date, CVV, First Name, Last Name)")
            else:
                with st.spinner("Processing purchase..."):
                    try:
                        payload = {
                            "amount": amount,
                            "card_number": card_number,
                            "expiration_date": expiration_date,
                            "cvv": cvv,
                            "first_name": first_name,
                            "last_name": last_name,
                            "address": address if address else None,
                            "city": city if city else None,
                            "state": state if state else None,
                            "zip_code": zip_code if zip_code else None,
                            "description": description if description else None
                        }
                        response = requests.post(f"{API_BASE_URL}/api/payments/purchase", json=payload)
                        response_data = response.json()
                        if response.status_code != 200:
                            # Show detailed error from API
                            error_detail = response_data.get("detail", "Unknown error")
                            if isinstance(error_detail, list):
                                error_detail = "; ".join([str(e.get("msg", e)) for e in error_detail])
                            st.error(f"Transaction Failed: {error_detail}")
                        else:
                            display_response(response_data, response.status_code == 200)
                    except requests.exceptions.RequestException as e:
                        st.error(f"Connection Error: {str(e)}")
                    except Exception as e:
                        st.error(f"Error: {str(e)}")


def refund_form():
    """Form for refund transactions."""
    st.header("↩️ Refund Transaction")
    st.markdown("""
    **Refund** a settled transaction (usually 24+ hours old). Can be full or partial refund.
    
    ⚠️ **Important:** 
    - **VOID** is for unsettled transactions (usually within 24 hours) - Use the "Void" operation instead
    - **REFUND** is for settled transactions only
    - If you get an error about "criteria for issuing a credit", the transaction may not be settled yet - try VOID instead
    """)
    
    with st.form("refund_form"):
        transaction_id = st.text_input("Original Transaction ID", placeholder="Enter transaction ID to refund")
        amount = st.number_input("Refund Amount ($) - Leave empty for full refund", min_value=0.01, value=None, step=0.01, format="%.2f")
        card_number = st.text_input("Full Card Number (Required for Refunds)", placeholder="4111111111111111", help="Full card number is required for refunds. Use the same card number from the original transaction.")
        
        submitted = st.form_submit_button("Process Refund", use_container_width=True)
        
        if submitted:
            if not transaction_id:
                st.error("Please enter a transaction ID")
            else:
                with st.spinner("Processing refund..."):
                    try:
                        # Clean card number if provided
                        cleaned_card_number = None
                        if card_number:
                            cleaned_card_number = card_number.strip().replace(" ", "").replace("-", "")
                            if len(cleaned_card_number) < 13:
                                st.error("Please enter a valid full card number (at least 13 digits)")
                                return
                        
                        payload = {
                            "transaction_id": transaction_id,
                            "amount": amount if amount else None,
                            "card_number": cleaned_card_number
                        }
                        response = requests.post(f"{API_BASE_URL}/api/payments/refund", json=payload)
                        response_data = response.json()
                        if response.status_code != 200:
                            error_detail = response_data.get("detail", "Unknown error")
                            if isinstance(error_detail, list):
                                error_detail = "; ".join([str(e.get("msg", e)) for e in error_detail])
                            
                            # Check if this is the "not settled" error and suggest VOID
                            if "criteria for issuing a credit" in str(error_detail).lower() or "does not meet the criteria" in str(error_detail).lower():
                                st.error(f"Transaction Failed: {error_detail}")
                                st.warning("""
                                ⚠️ **This transaction hasn't been settled yet.**
                                
                                **Use VOID instead for recent transactions:**
                                1. Select "Void" from the dropdown above
                                2. Enter the same Transaction ID
                                3. Click "Void Transaction"
                                4. No card number required
                                
                                VOID works for unsettled transactions (usually within 24 hours).
                                REFUND only works for settled transactions (24+ hours old).
                                """)
                            else:
                                st.error(f"Transaction Failed: {error_detail}")
                        else:
                            display_response(response_data, response.status_code == 200)
                    except requests.exceptions.RequestException as e:
                        st.error(f"Connection Error: {str(e)}")
                    except Exception as e:
                        st.error(f"Error: {str(e)}")


def void_form():
    """Form for void/cancel transactions."""
    st.header("❌ Void Transaction")
    st.markdown("Cancel a transaction before it's settled (usually within 24 hours).")
    
    with st.form("void_form"):
        transaction_id = st.text_input("Transaction ID to Void", placeholder="Enter transaction ID to cancel")
        
        submitted = st.form_submit_button("Void Transaction", use_container_width=True)
        
        if submitted:
            if not transaction_id:
                st.error("Please enter a transaction ID")
            else:
                with st.spinner("Processing void..."):
                    try:
                        payload = {"transaction_id": transaction_id}
                        response = requests.post(f"{API_BASE_URL}/api/payments/void", json=payload)
                        response_data = response.json()
                        display_response(response_data, response.status_code == 200)
                    except Exception as e:
                        st.error(f"Error: {str(e)}")


def authorize_form():
    """Form for authorize transactions."""
    st.header("🔐 Authorize Transaction")
    st.markdown("Authorize a transaction without capturing funds. Use Capture to charge later.")
    
    with st.form("authorize_form"):
        col1, col2 = st.columns(2)
        
        with col1:
            amount = st.number_input("Authorization Amount ($)", min_value=0.01, value=10.00, step=0.01, format="%.2f")
            card_number = st.text_input("Card Number", placeholder="4111111111111111", help="Use test card: 4111111111111111")
            expiration_date = st.text_input("Expiration Date (MMYY)", placeholder="1225", help="Format: MMYY")
            cvv = st.text_input("CVV", placeholder="123", max_chars=4)
        
        with col2:
            first_name = st.text_input("First Name", placeholder="John")
            last_name = st.text_input("Last Name", placeholder="Doe")
            address = st.text_input("Address (Optional)", placeholder="123 Main St")
            city = st.text_input("City (Optional)", placeholder="New York")
            state = st.text_input("State (Optional)", placeholder="NY", max_chars=2)
            zip_code = st.text_input("ZIP Code (Optional)", placeholder="10001")
        
        description = st.text_input("Description (Optional)", placeholder="Authorization for services")
        
        submitted = st.form_submit_button("Authorize Transaction", use_container_width=True)
        
        if submitted:
            if not all([card_number, expiration_date, cvv, first_name, last_name]):
                st.error("Please fill in all required fields")
            else:
                with st.spinner("Processing authorization..."):
                    try:
                        payload = {
                            "amount": amount,
                            "card_number": card_number,
                            "expiration_date": expiration_date,
                            "cvv": cvv,
                            "first_name": first_name,
                            "last_name": last_name,
                            "address": address if address else None,
                            "city": city if city else None,
                            "state": state if state else None,
                            "zip_code": zip_code if zip_code else None,
                            "description": description if description else None
                        }
                        response = requests.post(f"{API_BASE_URL}/api/payments/authorize", json=payload)
                        response_data = response.json()
                        display_response(response_data, response.status_code == 200)
                    except Exception as e:
                        st.error(f"Error: {str(e)}")


def capture_form():
    """Form for capture transactions."""
    st.header("💰 Capture Transaction")
    st.markdown("""
    **Capture** funds from a previously **authorized** transaction.
    
    ⚠️ **Important:** 
    - You can ONLY capture transactions created with **"Authorize"** operation
    - You CANNOT capture transactions created with **"Purchase"** (they're already captured)
    - Authorizations expire after 30 days
    - Each authorization can only be captured once
    """)
    
    with st.form("capture_form"):
        transaction_id = st.text_input("Authorized Transaction ID", placeholder="Enter transaction ID from Authorize operation", help="Must be from an 'Authorize' transaction, not a 'Purchase' transaction")
        amount = st.number_input("Capture Amount ($) - Leave empty for full capture", min_value=0.01, value=None, step=0.01, format="%.2f")
        
        submitted = st.form_submit_button("Capture Transaction", use_container_width=True)
        
        if submitted:
            if not transaction_id:
                st.error("Please enter a transaction ID")
            else:
                with st.spinner("Processing capture..."):
                    try:
                        payload = {
                            "transaction_id": transaction_id,
                            "amount": amount if amount else None
                        }
                        response = requests.post(f"{API_BASE_URL}/api/payments/capture", json=payload)
                        response_data = response.json()
                        if response.status_code != 200:
                            error_detail = response_data.get("detail", "Unknown error")
                            if isinstance(error_detail, list):
                                error_detail = "; ".join([str(e.get("msg", e)) for e in error_detail])
                            
                            # Check for common capture errors and provide helpful guidance
                            error_lower = str(error_detail).lower()
                            if "cannot be found" in error_lower or "transaction cannot be found" in error_lower:
                                st.error(f"Transaction Failed: {error_detail}")
                                st.warning("""
                                ⚠️ **Transaction Not Found - Common Causes:**
                                
                                1. **Wrong Transaction Type:** You're trying to capture a **Purchase** transaction.
                                   - Purchase transactions are already captured
                                   - Only **Authorize** transactions can be captured
                                   - Solution: Use the transaction ID from an "Authorize" operation
                                
                                2. **Already Captured:** This transaction was already captured.
                                   - Each authorization can only be captured once
                                   - Solution: Check if you've already captured this transaction
                                
                                3. **Expired Authorization:** The authorization expired (30 days).
                                   - Authorizations must be captured within 30 days
                                   - Solution: Create a new authorization
                                
                                4. **Invalid Transaction ID:** The transaction ID doesn't exist.
                                   - Double-check the transaction ID
                                   - Solution: Verify the transaction ID from your Authorize operation
                                """)
                            else:
                                st.error(f"Transaction Failed: {error_detail}")
                        else:
                            display_response(response_data, response.status_code == 200)
                    except requests.exceptions.RequestException as e:
                        st.error(f"Connection Error: {str(e)}")
                    except Exception as e:
                        st.error(f"Error: {str(e)}")


def view_transactions_form():
    """Form for viewing stored transactions."""
    st.header("📊 Transaction History")
    st.markdown("View all stored transactions from the database.")
    
    # Filters
    col1, col2, col3 = st.columns(3)
    
    with col1:
        transaction_type = st.selectbox(
            "Transaction Type",
            ["All", "purchase", "refund", "void", "authorize", "capture"],
            key="view_type"
        )
    
    with col2:
        status = st.selectbox(
            "Status",
            ["All", "success", "failed"],
            key="view_status"
        )
    
    with col3:
        limit = st.slider("Results per page", 10, 100, 50, 10, key="view_limit")
    
    # Build query parameters
    params = {"limit": limit, "offset": 0}
    if transaction_type != "All":
        params["transaction_type"] = transaction_type
    if status != "All":
        params["status"] = status
    
    # Fetch transactions
    try:
        response = requests.get(f"{API_BASE_URL}/api/transactions", params=params)
        
        if response.status_code == 200:
            data = response.json()
            transactions = data.get("transactions", [])
            total = data.get("total", 0)
            
            st.info(f"📈 Total Transactions: {total} | Showing: {len(transactions)}")
            
            if transactions:
                # Display transactions in a table
                df_data = []
                for t in transactions:
                    df_data.append({
                        "ID": t.get("id"),
                        "Transaction ID": t.get("transaction_id", "N/A")[:25] + "..." if t.get("transaction_id") and len(str(t.get("transaction_id", ""))) > 25 else t.get("transaction_id", "N/A"),
                        "Type": t.get("transaction_type", "").upper(),
                        "Amount": f"${t.get('amount', 0):.2f}" if t.get("amount") else "N/A",
                        "Status": "✅ Success" if t.get("status") == "success" else "❌ Failed",
                        "Card (Last 4)": t.get("card_last_4", "N/A"),
                        "Date": datetime.fromisoformat(t.get("created_at", "")).strftime("%Y-%m-%d %H:%M") if t.get("created_at") else "N/A"
                    })
                
                df = pd.DataFrame(df_data)
                st.dataframe(df, use_container_width=True, hide_index=True)
                
                # Transaction details
                st.markdown("---")
                st.subheader("📋 Transaction Details")
                
                selected_id = st.selectbox(
                    "Select Transaction to View Details",
                    [t.get("id") for t in transactions],
                    format_func=lambda x: f"ID: {x} - {next((t.get('transaction_type', '').upper() for t in transactions if t.get('id') == x), '')}"
                )
                
                if selected_id:
                    selected_trans = next((t for t in transactions if t.get("id") == selected_id), None)
                    if selected_trans:
                        col1, col2 = st.columns(2)
                        
                        with col1:
                            st.markdown("### Transaction Information")
                            st.write(f"**ID:** {selected_trans.get('id')}")
                            st.write(f"**Transaction ID:** {selected_trans.get('transaction_id', 'N/A')}")
                            st.write(f"**Type:** {selected_trans.get('transaction_type', '').upper()}")
                            st.write(f"**Status:** {'✅ Success' if selected_trans.get('status') == 'success' else '❌ Failed'}")
                            st.write(f"**Amount:** ${selected_trans.get('amount', 0):.2f}" if selected_trans.get('amount') else "**Amount:** N/A")
                            st.write(f"**Response Code:** {selected_trans.get('response_code', 'N/A')}")
                            st.write(f"**Auth Code:** {selected_trans.get('auth_code', 'N/A')}")
                        
                        with col2:
                            st.markdown("### Card Information")
                            st.write(f"**Card (Last 4):** {selected_trans.get('card_last_4', 'N/A')}")
                            st.write(f"**Cardholder:** {selected_trans.get('cardholder_name', 'N/A')}")
                            st.write(f"**Reference Transaction:** {selected_trans.get('ref_transaction_id', 'N/A')}")
                            st.write(f"**Description:** {selected_trans.get('description', 'N/A')}")
                            st.write(f"**Created:** {datetime.fromisoformat(selected_trans.get('created_at', '')).strftime('%Y-%m-%d %H:%M:%S') if selected_trans.get('created_at') else 'N/A'}")
                        
                        if selected_trans.get('message'):
                            st.markdown("### Message")
                            st.info(selected_trans.get('message'))
            else:
                st.warning("No transactions found with the selected filters.")
        else:
            st.error(f"Error fetching transactions: {response.status_code}")
            st.json(response.json())
    
    except requests.exceptions.RequestException as e:
        st.error(f"Connection Error: {str(e)}")
        st.warning("Make sure the FastAPI server is running on http://localhost:8001")
    except Exception as e:
        st.error(f"Error: {str(e)}")
    
    # Search by Transaction ID
    st.markdown("---")
    st.subheader("🔍 Search by Transaction ID")
    
    with st.form("search_form"):
        search_id = st.text_input("Enter Authorize.Net Transaction ID", placeholder="e.g., 120076759228", key="search_trans_id")
        submitted = st.form_submit_button("Search", use_container_width=True)
        
        if submitted:
            if search_id:
                try:
                    response = requests.get(f"{API_BASE_URL}/api/transactions/{search_id}")
                    
                    if response.status_code == 200:
                        transaction = response.json()
                        
                        st.success("Transaction Found!")
                        col1, col2 = st.columns(2)
                        
                        with col1:
                            st.markdown("### Transaction Information")
                            st.write(f"**ID:** {transaction.get('id')}")
                            st.write(f"**Transaction ID:** {transaction.get('transaction_id', 'N/A')}")
                            st.write(f"**Type:** {transaction.get('transaction_type', '').upper()}")
                            st.write(f"**Status:** {'✅ Success' if transaction.get('status') == 'success' else '❌ Failed'}")
                            st.write(f"**Amount:** ${transaction.get('amount', 0):.2f}" if transaction.get('amount') else "**Amount:** N/A")
                            st.write(f"**Response Code:** {transaction.get('response_code', 'N/A')}")
                            st.write(f"**Auth Code:** {transaction.get('auth_code', 'N/A')}")
                        
                        with col2:
                            st.markdown("### Card Information")
                            st.write(f"**Card (Last 4):** {transaction.get('card_last_4', 'N/A')}")
                            st.write(f"**Cardholder:** {transaction.get('cardholder_name', 'N/A')}")
                            st.write(f"**Reference Transaction:** {transaction.get('ref_transaction_id', 'N/A')}")
                            st.write(f"**Description:** {transaction.get('description', 'N/A')}")
                            st.write(f"**Created:** {datetime.fromisoformat(transaction.get('created_at', '')).strftime('%Y-%m-%d %H:%M:%S') if transaction.get('created_at') else 'N/A'}")
                        
                        if transaction.get('message'):
                            st.markdown("### Message")
                            st.info(transaction.get('message'))
                        
                        # Show related transactions
                        if transaction.get('transaction_id'):
                            st.markdown("---")
                            st.subheader("🔗 Related Transactions")
                            
                            ref_response = requests.get(f"{API_BASE_URL}/api/transactions/ref/{transaction.get('transaction_id')}")
                            if ref_response.status_code == 200:
                                related = ref_response.json()
                                if related.get('transactions'):
                                    st.write(f"Found {related.get('total', 0)} related transaction(s):")
                                    for rel_t in related.get('transactions', []):
                                        st.write(f"- **{rel_t.get('transaction_type', '').upper()}** (ID: {rel_t.get('id')}) - {rel_t.get('status', '').upper()}")
                                else:
                                    st.info("No related transactions found.")
                    else:
                        st.error(f"Transaction not found: {search_id}")
                
                except requests.exceptions.RequestException as e:
                    st.error(f"Connection Error: {str(e)}")
                except Exception as e:
                    st.error(f"Error: {str(e)}")
            else:
                st.warning("Please enter a transaction ID")


def main():
    """Main application."""
    # Header
    st.markdown('<div class="main-header">💳 Payment Processing System</div>', unsafe_allow_html=True)
    
    # Sidebar
    with st.sidebar:
        st.header("🔧 Configuration")
        
        # API Connection Status
        if check_api_connection():
            st.success("✅ API Connected")
        else:
            st.error("❌ API Not Connected")
            st.warning("Make sure the FastAPI server is running on http://localhost:8001")
        
        st.markdown("---")
        st.header("📊 View Transactions")
        st.markdown("**View Transaction History:**")
        st.markdown("Run: `streamlit run frontend/transaction_viewer.py`")
        st.markdown("Or use the API: `http://localhost:8001/api/transactions`")
        
        st.markdown("---")
        st.header("📚 Information")
        st.markdown("""
        **Test Card Numbers:**
        - Visa: 4111111111111111
        - Mastercard: 5424000000000015
        - Amex: 370000000000002
        
        **Test CVV:** Any 3-4 digits
        
        **Test Expiration:** Any future date (MMYY format)
        """)
        
        st.markdown("---")
        st.markdown("**Authorize.Net Sandbox**")
        st.caption("This application uses Authorize.Net Sandbox for testing.")
    
    # Main content - Operation selection
    st.markdown("## 🔧 Select Payment Operation")
    st.markdown("**Choose what you want to do:**")
    operation = st.selectbox(
        "",
        ["Purchase", "Refund", "Void", "Authorize", "Capture", "📊 View Transactions"],
        key="operation_selector",
        label_visibility="collapsed",
        help="Select the payment operation you want to perform"
    )
    st.info(f"**Currently selected:** {operation}")
    
    st.markdown("---")
    
    # Display appropriate form based on selection
    if operation == "Purchase":
        purchase_form()
    elif operation == "Refund":
        refund_form()
    elif operation == "Void":
        void_form()
    elif operation == "Authorize":
        authorize_form()
    elif operation == "Capture":
        capture_form()
    elif operation == "View Transactions" or operation == "📊 View Transactions":
        view_transactions_form()
    
    # Footer
    st.markdown("---")
    st.caption(f"Payment Processing System | {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")


if __name__ == "__main__":
    main()

