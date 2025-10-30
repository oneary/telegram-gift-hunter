#!/bin/bash
# Quick setup script

echo "🎁 Telegram Gift Hunter Bot - Setup"
echo "===================================="
echo ""

# Create .env from example if it doesn't exist
if [ ! -f .env ]; then
    echo "📝 Creating .env file..."
    cp .env.example .env
    echo "✅ .env file created"
    echo ""
    echo "⚠️  IMPORTANT: Edit .env and add your TELEGRAM_BOT_TOKEN"
    echo ""
    read -p "Enter your Telegram Bot Token: " bot_token
    
    if [ ! -z "$bot_token" ]; then
        # Replace token in .env file
        if [[ "$OSTYPE" == "darwin"* ]]; then
            sed -i '' "s/your_bot_token_here/$bot_token/" .env
        else
            sed -i "s/your_bot_token_here/$bot_token/" .env
        fi
        echo "✅ Bot token saved to .env"
    fi
else
    echo "✅ .env file already exists"
fi

echo ""

# Create virtual environment
if [ ! -d "venv" ]; then
    echo "📦 Creating virtual environment..."
    python3 -m venv venv
    echo "✅ Virtual environment created"
else
    echo "✅ Virtual environment already exists"
fi

echo ""
echo "🔧 Activating virtual environment..."
source venv/bin/activate

echo "📥 Installing dependencies..."
pip install -q --upgrade pip
pip install -q -r requirements.txt
echo "✅ Dependencies installed"

echo ""
echo "✅ Setup complete!"
echo ""
echo "To start the bot and dashboard:"
echo "  bash start_all.sh"
echo ""
echo "Or start individually:"
echo "  python bot/main.py          # Start bot"
echo "  python web/dashboard.py     # Start dashboard"
echo ""
