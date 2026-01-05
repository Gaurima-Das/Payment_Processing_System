# Payment Processing System - Architecture Documentation

## Table of Contents
1. [System Overview](#system-overview)
2. [API Endpoints](#api-endpoints)
3. [Transaction Flows](#transaction-flows)
4. [Database Schema](#database-schema)
5. [Entity Relationships](#entity-relationships)
6. [Technology Stack](#technology-stack)

---

## System Overview

The Payment Processing System is a RESTful API built with FastAPI that integrates with Authorize.Net for payment processing. It supports multiple transaction types (purchase, authorize, capture, refund, void) and maintains a local SQLite database for transaction history and auditing.

### Key Features
- **Payment Processing**: Direct charge (purchase), authorization, and capture
- **Transaction Management**: Refund and void operations
- **Transaction Storage**: Local SQLite database for all transactions
- **Transaction History**: Query and filter stored transactions
- **Error Handling**: Comprehensive error handling and logging

---

## API Endpoints

### Base URL
```
http://localhost:8001
```

### Interactive API Documentation
- **Swagger UI**: `http://localhost:8001/docs`
- **ReDoc**: `http://localhost:8001/redoc`

---

### 1. Root Endpoint

**GET** `/`

Returns API information.

**Response:**
```json
{
  "message": "Payment Processing API",
  "version": "1.0.0",
  "docs": "/docs"
}
```

---

### 2. Health Check

**GET** `/health`

Check API health status.

**Response:**
```json
{
  "status": "healthy",
  "environment": "sandbox"
}
```

---

### 3. Purchase Transaction

**POST** `/api/payments/purchase`

Process a direct charge transaction (authorize and capture in one step).

**Request Body:**
```json
{
  "amount": 100.00,
  "card_number": "4111111111111111",
  "expiration_date": "1227",
  "cvv": "123",
  "first_name": "John",
  "last_name": "Doe",
  "address": "123 Main St",
  "city": "New York",
  "state": "NY",
  "zip_code": "10001",
  "description": "Payment for services"
}
```

**Response (Success - 200):**
```json
{
  "success": true,
  "transaction_id": "120076773630",
  "message": "This transaction has been approved.",
  "response_code": "1",
  "auth_code": "O3ADT8",
  "timestamp": "2026-01-05T11:50:07.028665"
}
```

**Response (Error - 400):**
```json
{
  "detail": "The credit card has expired."
}
```

**cURL Example:**
```bash
curl -X POST "http://localhost:8001/api/payments/purchase" \
  -H "Content-Type: application/json" \
  -d '{
    "amount": 100.00,
    "card_number": "4111111111111111",
    "expiration_date": "1227",
    "cvv": "123",
    "first_name": "John",
    "last_name": "Doe"
  }'
```

---

### 4. Authorize Transaction

**POST** `/api/payments/authorize`

Authorize a transaction without capturing funds. Use capture endpoint to charge later.

**Request Body:**
```json
{
  "amount": 100.00,
  "card_number": "4111111111111111",
  "expiration_date": "1227",
  "cvv": "123",
  "first_name": "John",
  "last_name": "Doe",
  "address": "123 Main St",
  "city": "New York",
  "state": "NY",
  "zip_code": "10001",
  "description": "Authorization for services"
}
```

**Response (Success - 200):**
```json
{
  "success": true,
  "transaction_id": "120076773630",
  "message": "This transaction has been approved.",
  "response_code": "1",
  "auth_code": "O3ADT8",
  "timestamp": "2026-01-05T11:50:07.028665"
}
```

**cURL Example:**
```bash
curl -X POST "http://localhost:8001/api/payments/authorize" \
  -H "Content-Type: application/json" \
  -d '{
    "amount": 100.00,
    "card_number": "4111111111111111",
    "expiration_date": "1227",
    "cvv": "123",
    "first_name": "John",
    "last_name": "Doe"
  }'
```

---

### 5. Capture Transaction

**POST** `/api/payments/capture`

Capture funds from a previously authorized transaction.

**Request Body:**
```json
{
  "transaction_id": "120076773630",
  "amount": 100.00
}
```

**Note:** If `amount` is not provided, captures the full authorized amount.

**Response (Success - 200):**
```json
{
  "success": true,
  "transaction_id": "120076773630",
  "message": "This transaction has been approved.",
  "response_code": "1",
  "auth_code": "O3ADT8",
  "timestamp": "2026-01-05T11:50:07.028665"
}
```

**Response (Error - 400):**
```json
{
  "detail": "The transaction cannot be found."
}
```

**cURL Example:**
```bash
curl -X POST "http://localhost:8001/api/payments/capture" \
  -H "Content-Type: application/json" \
  -d '{
    "transaction_id": "120076773630",
    "amount": 100.00
  }'
```

---

### 6. Refund Transaction

**POST** `/api/payments/refund`

Refund a settled transaction (usually 24+ hours old). Can be full or partial refund.

**Request Body:**
```json
{
  "transaction_id": "120076773630",
  "amount": 50.00,
  "card_number": "4111111111111111"
}
```

**Note:** 
- If `amount` is not provided, processes a full refund
- `card_number` is optional for transaction ID-based refunds

**Response (Success - 200):**
```json
{
  "success": true,
  "transaction_id": "120076773630",
  "message": "This transaction has been approved.",
  "response_code": "1",
  "auth_code": null,
  "timestamp": "2026-01-05T11:50:07.028665"
}
```

**Response (Error - 400):**
```json
{
  "detail": "The referenced transaction does not meet the criteria for issuing a credit."
}
```

**cURL Example:**
```bash
curl -X POST "http://localhost:8001/api/payments/refund" \
  -H "Content-Type: application/json" \
  -d '{
    "transaction_id": "120076773630",
    "amount": 50.00
  }'
```

---

### 7. Void Transaction

**POST** `/api/payments/void`

Cancel a transaction before it's settled (usually within 24 hours).

**Request Body:**
```json
{
  "transaction_id": "120076773630"
}
```

**Response (Success - 200):**
```json
{
  "success": true,
  "transaction_id": "120076773630",
  "message": "This transaction has been approved.",
  "response_code": "1",
  "auth_code": null,
  "timestamp": "2026-01-05T11:50:07.028665"
}
```

**cURL Example:**
```bash
curl -X POST "http://localhost:8001/api/payments/void" \
  -H "Content-Type: application/json" \
  -d '{
    "transaction_id": "120076773630"
  }'
```

---

### 8. Get All Transactions

**GET** `/api/transactions`

Retrieve all stored transactions with optional filters.

**Query Parameters:**
- `limit` (integer, default: 100, min: 1, max: 1000) - Maximum number of transactions to return
- `offset` (integer, default: 0, min: 0) - Number of transactions to skip
- `transaction_type` (string, optional) - Filter by type: `purchase`, `refund`, `void`, `authorize`, `capture`
- `status` (string, optional) - Filter by status: `success`, `failed`

**Example Request:**
```
GET /api/transactions?limit=50&offset=0&transaction_type=purchase&status=success
```

**Response (200):**
```json
{
  "total": 150,
  "transactions": [
    {
      "id": 1,
      "transaction_id": "120076773630",
      "transaction_type": "purchase",
      "amount": 100.00,
      "status": "success",
      "response_code": "1",
      "auth_code": "O3ADT8",
      "message": "This transaction has been approved.",
      "card_last_4": "1111",
      "cardholder_name": "John Doe",
      "ref_transaction_id": null,
      "description": "Payment for services",
      "correlation_id": null,
      "created_at": "2026-01-05T11:50:07.028665",
      "updated_at": "2026-01-05T11:50:07.028665"
    }
  ]
}
```

**cURL Example:**
```bash
curl -X GET "http://localhost:8001/api/transactions?limit=50&transaction_type=purchase&status=success"
```

---

### 9. Get Transaction by ID

**GET** `/api/transactions/{transaction_id}`

Retrieve a specific transaction by Authorize.Net transaction ID.

**Path Parameters:**
- `transaction_id` (string, required) - Authorize.Net transaction ID

**Example Request:**
```
GET /api/transactions/120076773630
```

**Response (200):**
```json
{
  "id": 1,
  "transaction_id": "120076773630",
  "transaction_type": "purchase",
  "amount": 100.00,
  "status": "success",
  "response_code": "1",
  "auth_code": "O3ADT8",
  "message": "This transaction has been approved.",
  "card_last_4": "1111",
  "cardholder_name": "John Doe",
  "ref_transaction_id": null,
  "description": "Payment for services",
  "correlation_id": null,
  "created_at": "2026-01-05T11:50:07.028665",
  "updated_at": "2026-01-05T11:50:07.028665"
}
```

**Response (404):**
```json
{
  "detail": "Transaction 120076773630 not found"
}
```

**cURL Example:**
```bash
curl -X GET "http://localhost:8001/api/transactions/120076773630"
```

---

### 10. Get Transactions by Reference ID

**GET** `/api/transactions/ref/{ref_transaction_id}`

Retrieve all transactions that reference a specific transaction ID (useful for viewing refunds, voids, or captures related to an original transaction).

**Path Parameters:**
- `ref_transaction_id` (string, required) - Reference transaction ID

**Example Request:**
```
GET /api/transactions/ref/120076773630
```

**Response (200):**
```json
{
  "total": 2,
  "transactions": [
    {
      "id": 2,
      "transaction_id": null,
      "transaction_type": "refund",
      "amount": 50.00,
      "status": "success",
      "response_code": "1",
      "auth_code": null,
      "message": "This transaction has been approved.",
      "card_last_4": "1111",
      "cardholder_name": "John Doe",
      "ref_transaction_id": "120076773630",
      "description": null,
      "correlation_id": null,
      "created_at": "2026-01-05T12:00:00.000000",
      "updated_at": "2026-01-05T12:00:00.000000"
    },
    {
      "id": 3,
      "transaction_id": null,
      "transaction_type": "void",
      "amount": null,
      "status": "success",
      "response_code": "1",
      "auth_code": null,
      "message": "This transaction has been approved.",
      "card_last_4": "1111",
      "cardholder_name": "John Doe",
      "ref_transaction_id": "120076773630",
      "description": null,
      "correlation_id": null,
      "created_at": "2026-01-05T12:30:00.000000",
      "updated_at": "2026-01-05T12:30:00.000000"
    }
  ]
}
```

**cURL Example:**
```bash
curl -X GET "http://localhost:8001/api/transactions/ref/120076773630"
```

---

## Transaction Flows

### 1. Purchase Flow (Direct Charge)

```
Client → POST /api/payments/purchase
  ↓
FastAPI Endpoint
  ↓
PaymentService.purchase()
  ↓
Authorize.Net API (authCaptureTransaction)
  ↓
Response Parsing
  ↓
Store in Database (transaction_type: "purchase")
  ↓
Return PaymentResponse
```

**Characteristics:**
- Single-step operation (authorize + capture)
- Funds are charged immediately
- Returns unique transaction_id
- Stored with transaction_type = "purchase"

---

### 2. Authorize-Capture Flow (Two-Step)

#### Step 1: Authorize
```
Client → POST /api/payments/authorize
  ↓
FastAPI Endpoint
  ↓
PaymentService.authorize()
  ↓
Authorize.Net API (authOnlyTransaction)
  ↓
Response Parsing
  ↓
Store in Database (transaction_type: "authorize")
  ↓
Return PaymentResponse with transaction_id
```

#### Step 2: Capture
```
Client → POST /api/payments/capture
  ↓
FastAPI Endpoint
  ↓
PaymentService.capture()
  ↓
Authorize.Net API (priorAuthCaptureTransaction)
  ↓
Response Parsing
  ↓
Store in Database (transaction_type: "capture", ref_transaction_id: original_transaction_id)
  ↓
Return PaymentResponse
```

**Characteristics:**
- Two-step operation
- Authorization reserves funds (doesn't charge)
- Capture charges the reserved funds
- Authorization expires after 30 days
- Capture uses same transaction_id as authorization (stored as NULL to avoid UNIQUE constraint)

---

### 3. Refund Flow

```
Client → POST /api/payments/refund
  ↓
FastAPI Endpoint
  ↓
PaymentService.refund()
  ↓
Authorize.Net API (refundTransaction)
  ↓
Response Parsing
  ↓
Store in Database (transaction_type: "refund", ref_transaction_id: original_transaction_id)
  ↓
Return PaymentResponse
```

**Characteristics:**
- Works only on settled transactions (24+ hours old)
- Can be full or partial refund
- Returns same transaction_id as original (stored as NULL to avoid UNIQUE constraint)
- Linked to original via ref_transaction_id

---

### 4. Void Flow

```
Client → POST /api/payments/void
  ↓
FastAPI Endpoint
  ↓
PaymentService.void()
  ↓
Authorize.Net API (voidTransaction)
  ↓
Response Parsing
  ↓
Store in Database (transaction_type: "void", ref_transaction_id: original_transaction_id)
  ↓
Return PaymentResponse
```

**Characteristics:**
- Works only on unsettled transactions (usually within 24 hours)
- Cancels the transaction completely
- Returns same transaction_id as original (stored as NULL to avoid UNIQUE constraint)
- Linked to original via ref_transaction_id

---

## Database Schema

### Database: SQLite
**File:** `transactions.db` (created automatically on first startup)

### Table: `transactions`

| Column Name | Type | Constraints | Description |
|------------|------|-------------|-------------|
| `id` | INTEGER | PRIMARY KEY, AUTO INCREMENT | Internal database ID |
| `transaction_id` | STRING | UNIQUE, INDEX, NULLABLE | Authorize.Net transaction ID |
| `transaction_type` | STRING | INDEX, NOT NULL | Type: `purchase`, `refund`, `void`, `authorize`, `capture` |
| `amount` | FLOAT | NULLABLE | Transaction amount (NULL for void) |
| `status` | STRING | NOT NULL | Status: `success` or `failed` |
| `response_code` | STRING | NULLABLE | Authorize.Net response code |
| `auth_code` | STRING | NULLABLE | Authorization code |
| `message` | TEXT | NULLABLE | Response message from Authorize.Net |
| `card_last_4` | STRING(4) | NULLABLE | Last 4 digits of card (PCI compliance) |
| `cardholder_name` | STRING | NULLABLE | Cardholder name |
| `ref_transaction_id` | STRING | INDEX, NULLABLE | Reference to original transaction (for refund, void, capture) |
| `description` | TEXT | NULLABLE | Transaction description |
| `correlation_id` | STRING | INDEX, NULLABLE | Correlation ID for tracing |
| `created_at` | DATETIME | INDEX, DEFAULT UTC_NOW | Transaction creation timestamp |
| `updated_at` | DATETIME | DEFAULT UTC_NOW, ON UPDATE UTC_NOW | Last update timestamp |

### Indexes
- `id` (Primary Key)
- `transaction_id` (Unique Index)
- `transaction_type` (Index)
- `ref_transaction_id` (Index)
- `correlation_id` (Index)
- `created_at` (Index)

### Special Considerations

1. **UNIQUE Constraint on `transaction_id`:**
   - Purchase and Authorize transactions always have unique transaction_ids
   - Capture, Refund, and Void operations return the same transaction_id as the original transaction
   - To avoid UNIQUE constraint violations, these operations store `transaction_id = NULL`
   - The relationship is maintained via `ref_transaction_id`

2. **PCI Compliance:**
   - Only last 4 digits of card number are stored
   - Full card numbers are never stored in the database
   - Card information is only used during API calls to Authorize.Net

---

## Entity Relationships

### Transaction Entity Diagram

```
┌─────────────────────────────────────┐
│         Transaction                │
├─────────────────────────────────────┤
│ id (PK)                             │
│ transaction_id (UNIQUE, nullable)   │
│ transaction_type                    │
│ amount                              │
│ status                              │
│ response_code                       │
│ auth_code                           │
│ message                             │
│ card_last_4                         │
│ cardholder_name                     │
│ ref_transaction_id (FK → self)      │
│ description                         │
│ correlation_id                      │
│ created_at                          │
│ updated_at                          │
└─────────────────────────────────────┘
            │
            │ (self-referential)
            │
            └──────────────┐
                           │
                           │ ref_transaction_id
                           │
                           ▼
              ┌────────────────────────┐
              │  Original Transaction   │
              │  (purchase/authorize)   │
              └────────────────────────┘
                           │
                           │
        ┌──────────────────┼──────────────────┐
        │                  │                    │
        ▼                  ▼                    ▼
┌──────────────┐  ┌──────────────┐  ┌──────────────┐
│   Refund     │  │    Void      │  │   Capture    │
│ Transaction  │  │ Transaction  │  │ Transaction  │
└──────────────┘  └──────────────┘  └──────────────┘
```

### Relationship Types

1. **Self-Referential Relationship:**
   - `ref_transaction_id` references `transaction_id` of another transaction in the same table
   - Used to link refunds, voids, and captures to their original transactions

2. **Transaction Type Hierarchy:**
   - **Original Transactions:** `purchase`, `authorize` (have unique transaction_ids)
   - **Derived Transactions:** `refund`, `void`, `capture` (reference original via ref_transaction_id)

### Example Transaction Chain

```
Purchase Transaction (ID: 1)
├── transaction_id: "120076773630"
├── transaction_type: "purchase"
└── ref_transaction_id: NULL
    │
    ├── Refund Transaction (ID: 2)
    │   ├── transaction_id: NULL (same as original)
    │   ├── transaction_type: "refund"
    │   └── ref_transaction_id: "120076773630"
    │
    └── Void Transaction (ID: 3)
        ├── transaction_id: NULL (same as original)
        ├── transaction_type: "void"
        └── ref_transaction_id: "120076773630"
```

### Query Examples

**Get all refunds for a purchase:**
```sql
SELECT * FROM transactions 
WHERE ref_transaction_id = '120076773630' 
AND transaction_type = 'refund';
```

**Get original transaction and all related transactions:**
```sql
-- Original transaction
SELECT * FROM transactions 
WHERE transaction_id = '120076773630';

-- Related transactions
SELECT * FROM transactions 
WHERE ref_transaction_id = '120076773630';
```

---

## Technology Stack

### Backend
- **Framework:** FastAPI 0.104+
- **Language:** Python 3.10+
- **ORM:** SQLAlchemy
- **Database:** SQLite
- **Payment Gateway:** Authorize.Net Python SDK
- **Validation:** Pydantic

### Frontend
- **Framework:** Streamlit
- **Language:** Python 3.10+

### Development Tools
- **Testing:** pytest, pytest-asyncio, pytest-cov
- **HTTP Client:** httpx (for testing)
- **Logging:** Python logging module

### Architecture Patterns
- **RESTful API:** Resource-based endpoints
- **Dependency Injection:** FastAPI Depends for database sessions
- **Service Layer:** Separation of concerns (PaymentService, TransactionStorageService)
- **Repository Pattern:** TransactionStorageService for database operations

---

## Error Handling

### HTTP Status Codes
- **200 OK:** Successful operation
- **400 Bad Request:** Invalid request data or business logic error
- **404 Not Found:** Transaction not found
- **500 Internal Server Error:** Unexpected server error

### Error Response Format
```json
{
  "detail": "Error message description"
}
```

### Common Error Scenarios

1. **Expired Card:**
   - Status: 400
   - Message: "The credit card has expired."

2. **Transaction Not Found:**
   - Status: 400
   - Message: "The transaction cannot be found."

3. **Refund Not Settled:**
   - Status: 400
   - Message: "The referenced transaction does not meet the criteria for issuing a credit."

4. **Database Constraint Violation:**
   - Status: 500
   - Message: "Internal server error: UNIQUE constraint failed..."

---

## Security Considerations

1. **PCI Compliance:**
   - Only last 4 digits of card numbers are stored
   - Full card numbers are never persisted
   - Card data is only transmitted to Authorize.Net

2. **Environment Variables:**
   - API credentials stored in `.env` file
   - Never committed to version control
   - Use environment-specific configurations

3. **CORS:**
   - Currently allows all origins (for development)
   - In production, restrict to specific domains

4. **HTTPS:**
   - Use HTTPS in production
   - Never transmit card data over HTTP

---

## Performance Considerations

1. **Database Indexing:**
   - Indexes on frequently queried fields (transaction_id, transaction_type, ref_transaction_id, created_at)

2. **Pagination:**
   - Transaction list endpoint supports limit/offset pagination
   - Default limit: 100, maximum: 1000

3. **Connection Pooling:**
   - SQLAlchemy session management for database connections
   - Automatic connection cleanup

---

## Future Enhancements

1. **Authentication & Authorization:**
   - API key authentication
   - Role-based access control

2. **Webhooks:**
   - Async event notifications
   - Transaction status updates

3. **Advanced Filtering:**
   - Date range queries
   - Amount range filters
   - Multiple transaction type filters

4. **Reporting:**
   - Transaction summaries
   - Revenue reports
   - Export functionality

---

## Postman Collection

A Postman collection is available for testing all endpoints. Import the following collection:

**Collection Name:** Payment Processing API

**Base URL Variable:** `{{base_url}}` = `http://localhost:8001`

### Collection Structure:
1. **Health Check**
   - GET `/health`

2. **Purchase**
   - POST `/api/payments/purchase`

3. **Authorize**
   - POST `/api/payments/authorize`

4. **Capture**
   - POST `/api/payments/capture`

5. **Refund**
   - POST `/api/payments/refund`

6. **Void**
   - POST `/api/payments/void`

7. **Get All Transactions**
   - GET `/api/transactions`

8. **Get Transaction by ID**
   - GET `/api/transactions/{transaction_id}`

9. **Get Transactions by Reference**
   - GET `/api/transactions/ref/{ref_transaction_id}`

**Note:** For a complete Postman collection JSON file, use the FastAPI `/docs` endpoint to export the OpenAPI schema and import it into Postman.

---

## Version History

- **v1.0.0** (Current)
  - Initial release
  - All core transaction types implemented
  - Transaction storage and retrieval
  - Basic error handling

---

## Contact & Support

For issues, questions, or contributions, please refer to the project repository.

---

**Last Updated:** January 2026

