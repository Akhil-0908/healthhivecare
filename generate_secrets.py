"""
Script to generate secure secret keys for deployment
Run this script to generate SECRET_KEY and JWT_SECRET_KEY
"""
import secrets

def generate_secret_key():
    """Generate a secure random secret key"""
    return secrets.token_hex(32)

if __name__ == '__main__':
    print("=" * 60)
    print("SECRET KEYS GENERATOR")
    print("=" * 60)
    print()
    print("Copy these keys to your environment variables:")
    print()
    print(f"SECRET_KEY={generate_secret_key()}")
    print(f"JWT_SECRET_KEY={generate_secret_key()}")
    print()
    print("=" * 60)
    print("IMPORTANT: Keep these keys secret and never commit them to Git!")
    print("=" * 60)

