#!/bin/bash
cd "$(dirname "$0")"

# Check if .env exists
if [ ! -f .env ]; then
    echo "Creating .env file..."
    cp .env.example .env
    # Generate encryption key
    ENCRYPTION_KEY=$(python3 -c "from cryptography.fernet import Fernet; print(Fernet.generate_key().decode())")
    sed -i "s/ENCRYPTION_KEY=generate-with-fernet-generate-key/ENCRYPTION_KEY=$ENCRYPTION_KEY/" .env
    echo "Generated encryption key: $ENCRYPTION_KEY"
fi

# Create necessary directories
mkdir -p data sessions logs

# Install dependencies if needed
if [ ! -d "venv" ]; then
    echo "Creating virtual environment..."
    python3 -m venv venv
    source venv/bin/activate
    pip install -r requirements.txt
fi

# Start the application
source venv/bin/activate
python3 run.py
