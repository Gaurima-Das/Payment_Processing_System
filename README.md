# Payment Processing System with Authorize.Net

A payment processing application built with Python, FastAPI (backend), and Streamlit (frontend), integrated with Authorize.Net Sandbox API.

## Features

- **Purchase**: Direct charge transactions
- **Refund**: Refund previous transactions
- **Cancel/Void**: Cancel transactions before settlement
- **Authorize/Capture**: Two-step transaction processing

## Tech Stack

- **Backend**: FastAPI
- **Frontend**: Streamlit
- **Payment Gateway**: Authorize.Net Sandbox API
- **Language**: Python 3.9+

## Setup Instructions

### 1. Prerequisites

- Python 3.9 or higher
- Authorize.Net Sandbox account
- API Login ID and Transaction Key from Authorize.Net

### 2. Installation

```bash
# Create virtual environment
python -m venv venv

# Activate virtual environment
# Windows:
venv\Scripts\activate
# Linux/Mac:
source venv/bin/activate

# Install dependencies
pip install -r requirements.txt
```

### 3. Configuration

1. Copy `.env.example` to `.env`:
```bash
copy .env.example .env  # Windows
cp .env.example .env     # Linux/Mac
```

2. Edit `.env` and add your Authorize.Net credentials:
```
AUTHORIZE_NET_API_LOGIN_ID=your_api_login_id
AUTHORIZE_NET_TRANSACTION_KEY=your_transaction_key
AUTHORIZE_NET_ENVIRONMENT=sandbox
```

### 4. Get Authorize.Net Sandbox Credentials

1. Sign up at [Authorize.Net Sandbox](https://sandbox.authorize.net/)
2. Log in to the Merchant Interface
3. Go to Account → Settings → Security Settings → API Credentials & Keys
4. Create a new Transaction Key or use existing credentials

### 5. Running the Application

#### Start FastAPI Backend

```bash
uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```

The API will be available at: `http://localhost:8000`
API Documentation: `http://localhost:8000/docs`

#### Start Streamlit Frontend

In a new terminal:

```bash
streamlit run frontend/streamlit_app.py
```

The frontend will be available at: `http://localhost:8501`

## Project Structure

```
payment_processing_system/
├── app/
│   ├── __init__.py
│   ├── main.py              # FastAPI application
│   ├── config.py            # Configuration settings
│   ├── services/
│   │   ├── __init__.py
│   │   └── payment_service.py  # Authorize.Net integration
│   └── models/
│       ├── __init__.py
│       └── schemas.py       # Pydantic models
├── frontend/
│   └── streamlit_app.py    # Streamlit UI
├── requirements.txt
├── .env.example
├── .gitignore
└── README.md
```

## API Endpoints

- `POST /api/payments/purchase` - Process a purchase transaction
- `POST /api/payments/refund` - Refund a transaction
- `POST /api/payments/void` - Cancel/void a transaction
- `POST /api/payments/authorize` - Authorize a transaction
- `POST /api/payments/capture` - Capture a previously authorized transaction

## Testing

Use the Streamlit frontend or the FastAPI interactive docs at `/docs` to test the endpoints.

## Security Notes

- Never commit `.env` file to version control
- Use environment variables for sensitive credentials
- In production, use HTTPS and proper authentication
- For PCI compliance, consider using Accept.js for client-side payment collection

## License

MIT

