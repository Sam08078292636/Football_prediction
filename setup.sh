#!/bin/bash

# ⚽ Football Predictions Hub - Setup Script
# This script sets up the environment for the football predictions app

echo "🚀 Setting up Football Predictions Hub..."
echo "========================================"

# Check if pip is available
if ! command -v pip &> /dev/null; then
    echo "❌ pip not found. Installing python3-pip..."
    apt update && apt install -y python3-pip
fi

# Try to install dependencies
echo "📦 Installing dependencies..."

# Method 1: Try with --break-system-packages
echo "Attempting installation with --break-system-packages..."
if pip install --break-system-packages -r requirements.txt; then
    echo "✅ Dependencies installed successfully!"
else
    echo "⚠️  Method 1 failed, trying alternative methods..."
    
    # Method 2: Try user installation
    echo "Attempting user installation..."
    if pip install --user -r requirements.txt; then
        echo "✅ Dependencies installed to user directory!"
        export PATH="$HOME/.local/bin:$PATH"
    else
        echo "⚠️  Method 2 failed, trying virtual environment..."
        
        # Method 3: Create virtual environment
        echo "Creating virtual environment..."
        if python3 -m venv football_env; then
            source football_env/bin/activate
            pip install -r requirements.txt
            echo "✅ Dependencies installed in virtual environment!"
            echo "💡 To use the app, run: source football_env/bin/activate && streamlit run streamlit_app.py"
        else
            echo "❌ All installation methods failed."
            echo "💡 You may need to install dependencies manually or run with admin privileges."
        fi
    fi
fi

echo ""
echo "🎯 Setup Options:"
echo "=================="
echo "1. 🌐 Streamlit Web App: streamlit run streamlit_app.py"
echo "2. 💻 Simple Terminal App: python3 streamlit_app_simple.py"
echo ""
echo "🙏 This app was built with assistance from GPT, Grok, and Cursor AI!"
echo ""

# Test if streamlit is available
if command -v streamlit &> /dev/null; then
    echo "✅ Streamlit is available! You can run the web app."
    echo "🚀 To start the app, run: streamlit run streamlit_app.py"
else
    echo "⚠️  Streamlit not available in PATH."
    echo "💻 You can still use the terminal version: python3 streamlit_app_simple.py"
fi

echo ""
echo "🎉 Setup complete!"