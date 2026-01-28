"""Streamlit page for viewing stored transactions."""
import streamlit as st
import requests
from datetime import datetime
import pandas as pd

# Configuration
API_BASE_URL = "http://localhost:8001"


def main():
    """Main transaction viewer page."""
    st.set_page_config(
        page_title="Transaction History",
        page_icon="📊",
        layout="wide"
    )
    
    st.markdown('<div class="main-header">📊 Transaction History</div>', unsafe_allow_html=True)
    
    # Sidebar filters
    with st.sidebar:
        st.header("🔍 Filters")
        
        transaction_type = st.selectbox(
            "Transaction Type",
            ["All", "purchase", "refund", "void", "authorize", "capture"],
            key="filter_type"
        )
        
        status = st.selectbox(
            "Status",
            ["All", "success", "failed"],
            key="filter_status"
        )
        
        limit = st.slider("Results per page", 10, 100, 50, 10)
    
    # Main content
    st.markdown("---")
    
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
                # Convert to DataFrame for better display
                df_data = []
                for t in transactions:
                    df_data.append({
                        "ID": t.get("id"),
                        "Transaction ID": t.get("transaction_id", "N/A")[:20] + "..." if t.get("transaction_id") and len(t.get("transaction_id", "")) > 20 else t.get("transaction_id", "N/A"),
                        "Type": t.get("transaction_type", "").upper(),
                        "Amount": f"${t.get('amount', 0):.2f}" if t.get("amount") else "N/A",
                        "Status": "✅ Success" if t.get("status") == "success" else "❌ Failed",
                        "Card (Last 4)": t.get("card_last_4", "N/A"),
                        "Cardholder": t.get("cardholder_name", "N/A"),
                        "Date": datetime.fromisoformat(t.get("created_at", "")).strftime("%Y-%m-%d %H:%M:%S") if t.get("created_at") else "N/A"
                    })
                
                df = pd.DataFrame(df_data)
                
                # Display table
                st.dataframe(df, use_container_width=True, hide_index=True)
                
                # Transaction details expander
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
        search_id = st.text_input("Enter Authorize.Net Transaction ID", placeholder="e.g., 120076759228")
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


if __name__ == "__main__":
    main()

