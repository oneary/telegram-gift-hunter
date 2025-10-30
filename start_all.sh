#!/bin/bash
# Start both bot and web dashboard

echo "🎁 Starting Telegram Gift Hunter Bot..."
echo ""

# Check if .env exists
if [ ! -f .env ]; then
    echo "⚠️  .env file not found!"
    echo "Please copy .env.example to .env and add your bot token"
    echo ""
    echo "Steps:"
    echo "1. cp .env.example .env"
    echo "2. Edit .env and add your TELEGRAM_BOT_TOKEN"
    echo ""
    exit 1
fi

# Check if virtual environment exists
if [ ! -d "venv" ]; then
    echo "📦 Creating virtual environment..."
    python3 -m venv venv
fi

# Activate virtual environment
echo "🔧 Activating virtual environment..."
source venv/bin/activate

# Install dependencies
echo "📥 Installing dependencies..."
pip install -q -r requirements.txt

# Start bot in background
echo "🤖 Starting Telegram bot..."
python bot/main.py &
BOT_PID=$!

# Wait a bit for bot to initialize
sleep 2

# Start web dashboard
echo "🌐 Starting web dashboard..."
echo ""
echo "✅ Bot is running (PID: $BOT_PID)"
echo "✅ Dashboard will be available at http://localhost:5000"
echo ""
echo "Press Ctrl+C to stop both services"
echo ""

# Start dashboard (this will block)
python web/dashboard.py

# When dashboard stops, kill bot too
kill $BOT_PID 2>/dev/null
echo ""
echo "👋 Services stopped"
