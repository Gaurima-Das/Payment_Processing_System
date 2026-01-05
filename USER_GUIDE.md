# Payment Processing System - User Guide

## 📖 Table of Contents

1. [Getting Started](#getting-started)
2. [Application Overview](#application-overview)
3. [Payment Operations](#payment-operations)
4. [Step-by-Step Guides](#step-by-step-guides)
5. [Common Scenarios](#common-scenarios)
6. [Troubleshooting](#troubleshooting)
7. [Test Card Information](#test-card-information)
8. [Best Practices](#best-practices)
9. [FAQ](#faq)

---

## Getting Started

### Prerequisites

Before using the application, ensure you have:

- ✅ Python 3.9 or higher installed
- ✅ Authorize.Net Sandbox account credentials
- ✅ FastAPI backend running on `http://localhost:8001`
- ✅ Streamlit frontend running on `http://localhost:8501`

### Accessing the Application

1. **Start the Backend API:**
   ```bash
   uvicorn app.main:app --reload --host 0.0.0.0 --port 8001
   ```

2. **Start the Frontend UI:**
   ```bash
   streamlit run frontend/streamlit_app.py --server.port 8501
   ```

3. **Open in Browser:**
   - Navigate to: `http://localhost:8501`
   - The application will open in your default web browser

### First Time Setup

1. **Check API Connection:**
   - Look at the sidebar on the left
   - You should see "✅ API Connected" in green
   - If you see "❌ API Not Connected", make sure the backend is running

2. **Verify Configuration:**
   - Ensure your `.env` file contains valid Authorize.Net credentials
   - The application uses Sandbox mode by default for testing

---

## Application Overview

### Main Interface

The application has a clean, user-friendly interface with:

- **Header:** Shows the application title
- **Sidebar:** Contains configuration status and helpful information
- **Main Area:** Contains the operation forms
- **Operation Selector:** Dropdown to choose between different payment operations

### Available Operations

1. **Purchase** - Direct charge (authorize + capture in one step)
2. **Refund** - Refund a previous transaction
3. **Void** - Cancel an unsettled transaction
4. **Authorize** - Authorize funds without capturing
5. **Capture** - Capture previously authorized funds

---

## Payment Operations

### 1. Purchase Transaction 💳

**What it does:**
- Charges the customer's card immediately
- Authorizes and captures funds in a single step
- Most common payment type

**When to use:**
- Immediate payment processing
- E-commerce transactions
- One-time payments

**Required Information:**
- Amount
- Card Number
- Expiration Date (MMYY format)
- CVV
- Cardholder Name (First & Last)
- Billing Address (optional but recommended)

**Result:**
- Transaction ID (save this for refunds/voids)
- Authorization Code
- Success/Error message

---

### 2. Refund Transaction ↩️

**What it does:**
- Returns money to the customer
- Can be full or partial refund
- Works on settled transactions (usually 24+ hours old)

**When to use:**
- Customer returns a product
- Service cancellation
- Overcharge correction

**Required Information:**
- Original Transaction ID (from Purchase)
- Full Card Number (from original transaction)
- Refund Amount (optional - leave empty for full refund)

**Important Notes:**
- ⚠️ **Use VOID for recent transactions** (< 24 hours)
- ⚠️ **Use REFUND for settled transactions** (24+ hours)
- If you get "criteria for issuing a credit" error, use VOID instead

**Result:**
- New Transaction ID (refund transaction)
- Success/Error message

---

### 3. Void Transaction ❌

**What it does:**
- Cancels a transaction before it's settled
- No money is charged to the customer
- Works on unsettled transactions (usually within 24 hours)

**When to use:**
- Cancel recent transactions
- Prevent settlement
- Quick cancellation

**Required Information:**
- Transaction ID (from Purchase or Authorize)

**Important Notes:**
- ✅ Works on recent transactions (< 24 hours)
- ✅ No card number required
- ✅ Faster than refund for recent transactions

**Result:**
- Success/Error message
- Transaction is cancelled

---

### 4. Authorize Transaction 🔐

**What it does:**
- Reserves funds on the customer's card
- Does NOT charge the customer yet
- Funds are held but not captured

**When to use:**
- Pre-authorization (hotel bookings, car rentals)
- Two-step payment processing
- Verify card validity before shipping

**Required Information:**
- Amount to authorize
- Card Number
- Expiration Date (MMYY format)
- CVV
- Cardholder Name (First & Last)
- Billing Address (optional)

**Important Notes:**
- ⚠️ Authorizations expire after 30 days
- ⚠️ Must use Capture to actually charge the customer
- ⚠️ Save the Transaction ID for Capture operation

**Result:**
- Transaction ID (save this for Capture)
- Authorization Code
- Success/Error message

---

### 5. Capture Transaction 💰

**What it does:**
- Charges funds from a previously authorized transaction
- Completes the two-step payment process
- Only works on Authorize transactions

**When to use:**
- After shipping a product (pre-authorized)
- Completing a reservation
- Finalizing a two-step payment

**Required Information:**
- Authorized Transaction ID (from Authorize operation)
- Capture Amount (optional - leave empty for full capture)

**Important Notes:**
- ⚠️ **ONLY works with Authorize transactions**
- ⚠️ **Cannot capture Purchase transactions** (they're already captured)
- ⚠️ Authorizations expire after 30 days
- ⚠️ Each authorization can only be captured once

**Result:**
- New Transaction ID (capture transaction)
- Success/Error message

---

## Step-by-Step Guides

### Guide 1: Processing a Purchase

1. **Select Operation:**
   - Open the application
   - From the dropdown, select "Purchase"

2. **Enter Payment Details:**
   - Enter the amount (e.g., 10.00)
   - Enter card number: `4111111111111111` (test card)
   - Enter expiration: `1227` (December 2027)
   - Enter CVV: `123`
   - Enter cardholder name: `John Doe`
   - (Optional) Enter billing address

3. **Submit:**
   - Click "Process Purchase" button
   - Wait for processing (spinner will show)

4. **Save Transaction ID:**
   - If successful, copy the Transaction ID
   - Save it for future refunds or voids

---

### Guide 2: Two-Step Payment (Authorize + Capture)

**Step 1: Authorize**

1. Select "Authorize" from dropdown
2. Enter payment details:
   - Amount: `50.00`
   - Card: `4111111111111111`
   - Expiration: `1227`
   - CVV: `123`
   - Name: `John Doe`
3. Click "Authorize Transaction"
4. **Copy the Transaction ID** (you'll need this for Capture)

**Step 2: Capture (Later)**

1. Select "Capture" from dropdown
2. Enter the Transaction ID from Step 1
3. (Optional) Enter amount for partial capture
4. Click "Capture Transaction"
5. Customer is now charged

---

### Guide 3: Refunding a Transaction

**For Recent Transactions (< 24 hours):**

1. Select "Void" from dropdown
2. Enter the Transaction ID from the original purchase
3. Click "Void Transaction"
4. Transaction is cancelled immediately

**For Old Transactions (24+ hours):**

1. Select "Refund" from dropdown
2. Enter the Transaction ID from the original purchase
3. Enter the full card number from the original transaction
4. (Optional) Enter refund amount (leave empty for full refund)
5. Click "Process Refund"
6. Money is returned to the customer

---

### Guide 4: Cancelling a Recent Transaction

1. Select "Void" from dropdown
2. Enter the Transaction ID you want to cancel
3. Click "Void Transaction"
4. Transaction is cancelled (no charge to customer)

---

## Common Scenarios

### Scenario 1: E-commerce Purchase

**Situation:** Customer buys a product online

**Steps:**
1. Use **Purchase** operation
2. Enter customer's payment details
3. Process the transaction
4. Save Transaction ID
5. If customer wants to return:
   - Recent (< 24h): Use **Void**
   - Old (24+ h): Use **Refund**

---

### Scenario 2: Hotel Booking

**Situation:** Reserve funds for a hotel stay, charge when customer checks in

**Steps:**
1. **Authorize** the full amount when booking
2. Save the Transaction ID
3. When customer checks in, **Capture** the transaction
4. If customer cancels before check-in, the authorization expires (no charge)

---

### Scenario 3: Partial Refund

**Situation:** Customer returns part of an order

**Steps:**
1. Use **Refund** operation
2. Enter original Transaction ID
3. Enter full card number
4. Enter partial refund amount (e.g., if original was $100, enter $30 for partial refund)
5. Process refund

---

### Scenario 4: Pre-Authorization for Shipping

**Situation:** Verify card before shipping, charge when shipped

**Steps:**
1. **Authorize** the amount when order is placed
2. Verify card is valid
3. Ship the product
4. **Capture** the transaction after shipping
5. Customer is charged

---

## Troubleshooting

### Problem: "API Not Connected"

**Solution:**
- Check if backend is running on port 8001
- Restart the backend: `uvicorn app.main:app --reload --host 0.0.0.0 --port 8001`
- Refresh the browser

---

### Problem: "Transaction Failed: Bad Request"

**Common Causes:**
- Invalid card number
- Expired card (check expiration date)
- Invalid CVV
- Missing required fields

**Solution:**
- Verify all fields are filled correctly
- Use test card: `4111111111111111`
- Use future expiration: `1227` (December 2027)
- Check error message for specific issue

---

### Problem: "The transaction cannot be found" (Capture)

**Cause:**
- Trying to capture a Purchase transaction (already captured)
- Using wrong Transaction ID
- Authorization expired (30 days)
- Transaction already captured

**Solution:**
- Only use Transaction IDs from **Authorize** operations
- Cannot capture Purchase transactions
- Create a new authorization if expired
- Check if transaction was already captured

---

### Problem: "The referenced transaction does not meet the criteria for issuing a credit" (Refund)

**Cause:**
- Transaction hasn't been settled yet (< 24 hours)

**Solution:**
- Use **Void** instead of **Refund** for recent transactions
- Wait 24+ hours for transaction to settle, then use Refund
- The UI will automatically suggest using Void

---

### Problem: "The credit card has expired"

**Cause:**
- Using an expired expiration date

**Solution:**
- Use a future date (e.g., `1227` for December 2027)
- Format: MMYY (4 digits)
- Example: `1227` = December 2027

---

### Problem: Transaction ID Not Working

**Causes:**
- Wrong Transaction ID
- Transaction already processed (captured/voided/refunded)
- Transaction expired

**Solution:**
- Double-check the Transaction ID
- Verify transaction status
- Use a fresh transaction if needed

---

## Test Card Information

### Test Cards (Authorize.Net Sandbox)

**Visa:**
- Card Number: `4111111111111111`
- CVV: Any 3 digits (e.g., `123`)
- Expiration: Any future date (e.g., `1227`)

**Mastercard:**
- Card Number: `5424000000000015`
- CVV: Any 3 digits
- Expiration: Any future date

**American Express:**
- Card Number: `370000000000002`
- CVV: Any 4 digits
- Expiration: Any future date

### Test Card Rules

- ✅ All test cards are approved
- ✅ Use any future expiration date (MMYY format)
- ✅ Use any CVV (3-4 digits)
- ✅ No real money is charged
- ✅ Works in Sandbox environment only

### Expiration Date Format

- **Format:** MMYY (4 digits)
- **Examples:**
  - `1227` = December 2027
  - `0128` = January 2028
  - `0630` = June 2030

---

## Best Practices

### 1. Save Transaction IDs

- ✅ Always save Transaction IDs from successful transactions
- ✅ Store them in your system for refunds/voids
- ✅ Transaction IDs are needed for refunds, voids, and captures

### 2. Choose the Right Operation

- ✅ **Purchase** for immediate charges
- ✅ **Authorize + Capture** for delayed charges
- ✅ **Void** for recent cancellations (< 24h)
- ✅ **Refund** for settled transactions (24+ h)

### 3. Handle Errors Gracefully

- ✅ Read error messages carefully
- ✅ Follow the suggested solutions in the UI
- ✅ Check transaction status before retrying

### 4. Test Before Production

- ✅ Always test in Sandbox first
- ✅ Verify all operations work correctly
- ✅ Test error scenarios
- ✅ Use test cards only

### 5. Security

- ✅ Never share your API credentials
- ✅ Use HTTPS in production
- ✅ Don't store full card numbers
- ✅ Follow PCI DSS guidelines

### 6. Transaction Timing

- ✅ Authorizations expire after 30 days
- ✅ Capture within 30 days
- ✅ Void within 24 hours for best results
- ✅ Refund after 24 hours (settled transactions)

---

## FAQ

### Q: What's the difference between Purchase and Authorize?

**A:** 
- **Purchase** = Immediate charge (authorize + capture in one step)
- **Authorize** = Reserve funds, charge later with Capture

### Q: Can I capture a Purchase transaction?

**A:** No. Purchase transactions are already captured. Only Authorize transactions can be captured.

### Q: When should I use Void vs Refund?

**A:**
- **Void** = Recent transactions (< 24 hours), unsettled
- **Refund** = Old transactions (24+ hours), settled

### Q: How long do authorizations last?

**A:** Authorizations expire after 30 days. Capture before expiration.

### Q: Can I do a partial refund?

**A:** Yes. Enter the partial amount in the Refund form.

### Q: Can I do a partial capture?

**A:** Yes. Enter the partial amount in the Capture form.

### Q: What if I get "transaction cannot be found"?

**A:** 
- Check if you're using the correct Transaction ID
- Ensure it's from an Authorize operation (for Capture)
- Verify the transaction hasn't expired or been processed

### Q: Do I need the card number for refunds?

**A:** Yes, for Refund operations. Not needed for Void operations.

### Q: Is this safe to use with real cards?

**A:** This is a Sandbox environment for testing. Use real credentials only in production with proper security measures.

### Q: How do I switch to production?

**A:** 
- Change `AUTHORIZE_NET_ENVIRONMENT=production` in `.env`
- Use production API credentials
- Ensure proper security measures are in place

---

## Quick Reference

### Operation Comparison

| Operation | When to Use | Card Required | Transaction ID Required |
|-----------|-------------|---------------|------------------------|
| **Purchase** | Immediate charge | ✅ Yes | ❌ No |
| **Authorize** | Reserve funds | ✅ Yes | ❌ No |
| **Capture** | Charge authorized | ❌ No | ✅ Yes (from Authorize) |
| **Void** | Cancel recent | ❌ No | ✅ Yes |
| **Refund** | Return money | ✅ Yes (full) | ✅ Yes |

### Transaction Flow

```
Purchase Flow:
Purchase → Transaction ID → (Save ID) → Refund/Void later

Authorize + Capture Flow:
Authorize → Transaction ID → (Save ID) → Capture → Transaction ID

Refund Flow:
Original Transaction ID + Card Number → Refund → New Transaction ID
```

### Error Code Reference

| Error | Meaning | Solution |
|-------|---------|----------|
| "Bad Request" | Invalid input | Check all fields |
| "Transaction cannot be found" | Wrong ID or type | Use Authorize ID for Capture |
| "Credit card expired" | Invalid expiration | Use future date (MMYY) |
| "Criteria for credit" | Not settled | Use Void instead of Refund |

---

## Support

### Getting Help

1. **Check Error Messages:** The UI provides helpful error messages
2. **Review This Guide:** Most common issues are covered here
3. **Check Transaction Status:** Verify transaction details
4. **Test with Test Cards:** Use provided test cards

### Additional Resources

- Authorize.Net Sandbox Documentation
- API Documentation: `http://localhost:8001/docs`
- Project README: See `README.md`

---

## Summary

This Payment Processing System provides a simple, user-friendly interface for processing payments through Authorize.Net. Remember:

- ✅ Use **Purchase** for immediate charges
- ✅ Use **Authorize + Capture** for delayed charges
- ✅ Use **Void** for recent cancellations
- ✅ Use **Refund** for settled transactions
- ✅ Always save Transaction IDs
- ✅ Follow the error messages for guidance

**Happy Processing! 💳**

---

*Last Updated: January 2026*  
*Version: 1.0*

