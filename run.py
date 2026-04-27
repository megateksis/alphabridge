#!/usr/bin/env python3
import os
import sys
from cryptography.fernet import Fernet

def generate_encryption_key():
    return Fernet.generate_key().decode()

if __name__ == "__main__":
    if not os.path.exists(".env"):
        print("Creating .env file...")
        with open(".env.example", "r") as f:
            env_content = f.read()
        
        encryption_key = generate_encryption_key()
        env_content = env_content.replace(
            'ENCRYPTION_KEY=generate-with-fernet-generate-key',
            f'ENCRYPTION_KEY={encryption_key}'
        )
        
        with open(".env", "w") as f:
            f.write(env_content)
        print(f"Created .env with encryption key: {encryption_key}")
    
    print("Starting AlphaBridge...")
    os.system("uvicorn app.main:app --host 0.0.0.0 --port 8000 --reload")
