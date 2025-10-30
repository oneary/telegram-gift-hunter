#!/bin/bash
# Quick script to enable turbo mode after getting API credentials

echo "========================================="
echo "🚀 TELEGRAM GIFT BOT - TURBO MODE ENABLER"
echo "========================================="
echo ""
echo "This will enable super-fast auto-detection across all Telegram."
echo ""
echo "Prerequisites:"
echo "1. Get API credentials from: https://my.telegram.org"
echo "2. Have your API_ID and API_HASH ready"
echo ""

# Check if API credentials are configured
if grep -q "TELEGRAM_API_ID=YOUR_API_ID" .env; then
    echo "⚠️  API credentials not configured yet!"
    echo ""
    echo "Please:"
    echo "1. Visit: https://my.telegram.org"
    echo "2. Go to 'API Development Tools'"
    echo "3. Create an app (name: Gift Hunter)"
    echo "4. Copy API ID and API Hash"
    echo ""
    read -p "Enter your API ID: " api_id
    read -p "Enter your API Hash: " api_hash
    
    # Update .env file
    sed -i "s/TELEGRAM_API_ID=YOUR_API_ID/TELEGRAM_API_ID=$api_id/" .env
    sed -i "s/TELEGRAM_API_HASH=YOUR_API_HASH/TELEGRAM_API_HASH=$api_hash/" .env
    
    echo "✅ Credentials saved to .env"
    echo ""
fi

echo "🛑 Stopping basic bot..."
pkill -f "bot/main.py"
sleep 2

echo "🚀 Starting ADVANCED bot with turbo mode..."
nohup python3 bot/main_advanced.py > logs/advanced_bot.log 2>&1 &
BOT_PID=$!
echo $BOT_PID > /home/zarnikhiaryan78/web_app.pid

sleep 3

# Check if bot started
if ps -p $BOT_PID > /dev/null; then
    echo "✅ ADVANCED BOT STARTED! (PID: $BOT_PID)"
    echo ""
    echo "📊 Bot will now:"
    echo "   • Auto-discover 100+ giveaway channels"
    echo "   • Join them automatically"
    echo "   • Monitor all for gifts 24/7"
    echo "   • Claim gifts in <0.5s"
    echo ""
    echo "📝 Watch live activity:"
    echo "   tail -f logs/advanced_bot.log"
    echo ""
    echo "💬 Test in Telegram:"
    echo "   Send /stats to @Mmskskdkfmjfjfnbot"
    echo ""
else
    echo "❌ Failed to start bot. Check logs:"
    echo "   tail -20 logs/advanced_bot.log"
fi
