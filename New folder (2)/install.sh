#!/bin/bash

# Installation script for Ollama Deepseek-R1:14B Chatbot

echo "=== Ollama Deepseek-R1:14B Chatbot Installation ==="
echo "This script will install Ollama and set up the chatbot environment."
echo

# Check if Python is installed
if ! command -v python3 &> /dev/null; then
    echo "Python 3 is not installed. Please install Python 3.8 or higher."
    exit 1
fi

# Check Python version
PYTHON_VERSION=$(python3 -c 'import sys; print(f"{sys.version_info.major}.{sys.version_info.minor}")')
REQUIRED_VERSION="3.8"

if [ "$(printf '%s\n' "$REQUIRED_VERSION" "$PYTHON_VERSION" | sort -V | head -n1)" != "$REQUIRED_VERSION" ]; then
    echo "Python $REQUIRED_VERSION or higher is required. You have Python $PYTHON_VERSION."
    exit 1
fi

echo "Python $PYTHON_VERSION detected."

# Create virtual environment
echo "Creating virtual environment..."
python3 -m venv venv
source venv/bin/activate

# Install dependencies
echo "Installing dependencies..."
pip install --upgrade pip
pip install -r requirements.txt

# Check if Ollama is installed
if ! command -v ollama &> /dev/null; then
    echo "Ollama is not installed. Would you like to install it? (y/n)"
    read -r install_ollama
    
    if [[ $install_ollama == "y" || $install_ollama == "Y" ]]; then
        echo "Installing Ollama..."
        
        # Detect OS
        if [[ "$OSTYPE" == "linux-gnu"* ]]; then
            # Linux
            curl -fsSL https://ollama.com/install.sh | sh
        elif [[ "$OSTYPE" == "darwin"* ]]; then
            # macOS
            if command -v brew &> /dev/null; then
                brew install ollama
            else
                echo "Homebrew not found. Please install Ollama manually from https://ollama.com/download"
            fi
        else
            echo "Unsupported OS. Please install Ollama manually from https://ollama.com/download"
        fi
    else
        echo "Please install Ollama manually from https://ollama.com/download"
    fi
else
    echo "Ollama is already installed."
fi

# Pull the Deepseek-R1:14B model
echo "Would you like to pull the Deepseek-R1:14B model now? (y/n)"
echo "Note: This will download approximately 9GB of data."
read -r pull_model

if [[ $pull_model == "y" || $pull_model == "Y" ]]; then
    echo "Pulling Deepseek-R1:14B model..."
    ollama pull deepseek-r1:14b
else
    echo "You can pull the model later using: ollama pull deepseek-r1:14b"
fi

# Create .env file
if [ ! -f .env ]; then
    echo "Creating .env file..."
    cp .env.example .env
    echo ".env file created. You may need to edit it with your API keys."
fi

echo
echo "=== Installation Complete ==="
echo "To start the chatbot, run:"
echo "source venv/bin/activate"
echo "python src/main.py"
echo
echo "To start the web UI, run:"
echo "source venv/bin/activate"
echo "python src/main.py --web-ui"
echo
echo "Thank you for installing the Ollama Deepseek-R1:14B Chatbot!"