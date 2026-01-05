"""Script to verify Authorize.Net credentials are configured correctly."""
import sys
from pathlib import Path


def verify_credentials():
    """Verify that credentials are set up correctly."""
    print("=" * 60)
    print("Verifying Authorize.Net Configuration")
    print("=" * 60)
    print()
    
    # Check if .env file exists
    env_file = Path(".env")
    if not env_file.exists():
        print("[ERROR] .env file not found!")
        print()
        print("Please run: python setup_credentials.py")
        print("Or create .env file manually from .env.example")
        return False
    
    print("[OK] .env file found")
    
    # Try to load configuration
    try:
        from app.config import settings
        
        # Check if credentials are set
        if not settings.authorize_net_api_login_id:
            print("[ERROR] AUTHORIZE_NET_API_LOGIN_ID not set in .env")
            return False
        
        if not settings.authorize_net_transaction_key:
            print("[ERROR] AUTHORIZE_NET_TRANSACTION_KEY not set in .env")
            return False
        
        # Show configuration (masked)
        api_login = settings.authorize_net_api_login_id
        masked_login = api_login[:5] + "..." + api_login[-3:] if len(api_login) > 8 else "***"
        
        trans_key = settings.authorize_net_transaction_key
        masked_key = trans_key[:5] + "..." + trans_key[-3:] if len(trans_key) > 8 else "***"
        
        print(f"[OK] API Login ID: {masked_login}")
        print(f"[OK] Transaction Key: {masked_key}")
        print(f"[OK] Environment: {settings.authorize_net_environment}")
        print()
        print("[OK] Configuration loaded successfully!")
        print()
        print("You can now:")
        print("1. Run tests: pytest tests/ -v")
        print("2. Start the application")
        return True
        
    except ImportError as e:
        print(f"[ERROR] Error importing configuration: {str(e)}")
        print("Make sure you're in the project root directory")
        return False
    except Exception as e:
        print(f"[ERROR] Error loading configuration: {str(e)}")
        return False


if __name__ == "__main__":
    success = verify_credentials()
    sys.exit(0 if success else 1)

