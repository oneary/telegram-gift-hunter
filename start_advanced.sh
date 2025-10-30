#!/bin/bash
# Start Advanced Autonomous Gift Hunter Bot

echo "🎁 Starting Advanced Telegram Gift Hunter Bot..."
echo "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"
echo ""

# Check if .env exists
if [ ! -f .env ]; then
    echo "❌ .env file not found!"
    echo ""
    echo "Please configure your bot first:"
    echo "1. Copy .env.example to .env"
    echo "2. Add your TELEGRAM_BOT_TOKEN"
    echo "3. Add your TELEGRAM_API_ID and TELEGRAM_API_HASH from https://my.telegram.org"
    echo "4. (Optional) Add your Telegram user ID to ADMIN_USER_IDS for notifications"
    echo ""
    exit 1
fi

# Check if config directory exists
if [ ! -d "config" ]; then
    echo "📁 Creating config directory..."
    mkdir -p config sessions
fi

# Check if accounts.json exists
if [ ! -f "config/accounts.json" ]; then
    echo "⚠️  config/accounts.json not found. Using default configuration."
    echo "   To add multiple accounts, edit config/accounts.json"
fi

# Create virtual environment if it doesn't exist
if [ ! -d "venv" ]; then
    echo "📦 Creating virtual environment..."
    python3 -m venv venv
fi

# Activate virtual environment
echo "🔧 Activating virtual environment..."
source venv/bin/activate

# Install/update dependencies
echo "📥 Installing dependencies..."
pip install -q --upgrade pip
pip install -q -r requirements.txt

echo ""
echo "✅ Setup complete!"
echo ""
echo "🚀 Starting bot with advanced features:"
echo "   • Multi-account claiming"
echo "   • Auto-channel discovery"
echo "   • Lightning-fast claiming (<0.5s)"
echo "   • Real-time notifications"
echo "   • AI-powered channel scoring"
echo ""
echo "Press Ctrl+C to stop"
echo ""
echo "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"
echo ""

# Run the advanced bot
python bot/main_advanced.py
