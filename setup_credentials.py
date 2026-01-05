"""Helper script to configure Authorize.Net credentials."""
import os
from pathlib import Path


def setup_credentials():
    """Interactive script to set up Authorize.Net credentials."""
    print("=" * 60)
    print("Authorize.Net Sandbox Credentials Setup")
    print("=" * 60)
    print()
    
    # Get credentials from user
    api_login_id = input("Enter your API Login ID: ").strip()
    transaction_key = input("Enter your Transaction Key: ").strip()
    environment = input("Environment (sandbox/production) [sandbox]: ").strip() or "sandbox"
    
    # Validate inputs
    if not api_login_id:
        print("❌ Error: API Login ID is required!")
        return False
    
    if not transaction_key:
        print("❌ Error: Transaction Key is required!")
        return False
    
    # Create .env file content
    env_content = f"""# Authorize.Net Sandbox Credentials
AUTHORIZE_NET_API_LOGIN_ID={api_login_id}
AUTHORIZE_NET_TRANSACTION_KEY={transaction_key}
AUTHORIZE_NET_ENVIRONMENT={environment}

# FastAPI Configuration
API_HOST=0.0.0.0
API_PORT=8000

# Streamlit Configuration
STREAMLIT_PORT=8501
"""
    
    # Write .env file
    env_file = Path(".env")
    try:
        env_file.write_text(env_content)
        print()
        print("✅ Success! Credentials saved to .env file")
        print()
        print("Next steps:")
        print("1. Verify the configuration:")
        print("   python -c \"from app.config import settings; print('Config loaded successfully')\"")
        print()
        print("2. Run tests:")
        print("   pytest tests/ -v")
        print()
        print("3. Start the application:")
        print("   uvicorn app.main:app --reload")
        print("   streamlit run frontend/streamlit_app.py")
        return True
    except Exception as e:
        print(f"❌ Error writing .env file: {str(e)}")
        return False


if __name__ == "__main__":
    setup_credentials()

