"""Standalone script to view transactions in the database."""
import sqlite3
import json
from datetime import datetime
from typing import Optional

DB_PATH = "transactions.db"


def view_all_transactions(limit: int = 50, transaction_type: Optional[str] = None):
    """View all transactions from the database."""
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    cursor = conn.cursor()
    
    query = "SELECT * FROM transactions"
    params = []
    
    if transaction_type:
        query += " WHERE transaction_type = ?"
        params.append(transaction_type)
    
    query += " ORDER BY created_at DESC LIMIT ?"
    params.append(limit)
    
    cursor.execute(query, params)
    rows = cursor.fetchall()
    
    print(f"\n{'='*100}")
    print(f"Transaction History (Showing {len(rows)} transactions)")
    print(f"{'='*100}\n")
    
    if rows:
        for row in rows:
            print(f"ID: {row['id']}")
            print(f"  Transaction ID: {row['transaction_id'] or 'N/A'}")
            print(f"  Type: {row['transaction_type'].upper()}")
            print(f"  Status: {'✅ Success' if row['status'] == 'success' else '❌ Failed'}")
            print(f"  Amount: ${row['amount']:.2f}" if row['amount'] else "  Amount: N/A")
            print(f"  Card (Last 4): {row['card_last_4'] or 'N/A'}")
            print(f"  Cardholder: {row['cardholder_name'] or 'N/A'}")
            print(f"  Reference Transaction: {row['ref_transaction_id'] or 'N/A'}")
            print(f"  Response Code: {row['response_code'] or 'N/A'}")
            print(f"  Auth Code: {row['auth_code'] or 'N/A'}")
            print(f"  Created: {row['created_at']}")
            if row['message']:
                print(f"  Message: {row['message']}")
            print("-" * 100)
    else:
        print("No transactions found.")
    
    conn.close()


def view_transaction_by_id(transaction_id: str):
    """View a specific transaction by Authorize.Net transaction ID."""
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    cursor = conn.cursor()
    
    cursor.execute("SELECT * FROM transactions WHERE transaction_id = ?", (transaction_id,))
    row = cursor.fetchone()
    
    if row:
        print(f"\n{'='*100}")
        print(f"Transaction Details")
        print(f"{'='*100}\n")
        print(f"ID: {row['id']}")
        print(f"Transaction ID: {row['transaction_id']}")
        print(f"Type: {row['transaction_type'].upper()}")
        print(f"Status: {'✅ Success' if row['status'] == 'success' else '❌ Failed'}")
        print(f"Amount: ${row['amount']:.2f}" if row['amount'] else "Amount: N/A")
        print(f"Card (Last 4): {row['card_last_4'] or 'N/A'}")
        print(f"Cardholder: {row['cardholder_name'] or 'N/A'}")
        print(f"Reference Transaction: {row['ref_transaction_id'] or 'N/A'}")
        print(f"Response Code: {row['response_code'] or 'N/A'}")
        print(f"Auth Code: {row['auth_code'] or 'N/A'}")
        print(f"Description: {row['description'] or 'N/A'}")
        print(f"Created: {row['created_at']}")
        if row['message']:
            print(f"Message: {row['message']}")
    else:
        print(f"Transaction {transaction_id} not found.")
    
    conn.close()


def get_statistics():
    """Get transaction statistics."""
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()
    
    # Total transactions
    cursor.execute("SELECT COUNT(*) FROM transactions")
    total = cursor.fetchone()[0]
    
    # By type
    cursor.execute("SELECT transaction_type, COUNT(*) FROM transactions GROUP BY transaction_type")
    by_type = dict(cursor.fetchall())
    
    # By status
    cursor.execute("SELECT status, COUNT(*) FROM transactions GROUP BY status")
    by_status = dict(cursor.fetchall())
    
    print(f"\n{'='*100}")
    print("Transaction Statistics")
    print(f"{'='*100}\n")
    print(f"Total Transactions: {total}")
    print(f"\nBy Type:")
    for t_type, count in by_type.items():
        print(f"  {t_type.upper()}: {count}")
    print(f"\nBy Status:")
    for status, count in by_status.items():
        print(f"  {status.upper()}: {count}")
    
    conn.close()


if __name__ == "__main__":
    import sys
    
    if len(sys.argv) > 1:
        if sys.argv[1] == "--stats":
            get_statistics()
        elif sys.argv[1] == "--id" and len(sys.argv) > 2:
            view_transaction_by_id(sys.argv[2])
        elif sys.argv[1] == "--type" and len(sys.argv) > 2:
            view_all_transactions(transaction_type=sys.argv[2])
        else:
            print("Usage:")
            print("  python view_transactions.py                    # View all transactions")
            print("  python view_transactions.py --stats            # View statistics")
            print("  python view_transactions.py --id <transaction_id>  # View specific transaction")
            print("  python view_transactions.py --type <type>       # View by type (purchase, refund, etc.)")
    else:
        view_all_transactions()

