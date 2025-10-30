#!/bin/bash
# Real-time bot monitoring dashboard

clear

echo "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"
echo "🎁 TELEGRAM GIFT HUNTER - LIVE MONITOR"
echo "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"
echo ""

# Check bot status
if pgrep -f "bot/main.py" > /dev/null; then
    BOT_PID=$(pgrep -f "bot/main.py")
    echo "✅ Bot Status: RUNNING (PID: $BOT_PID)"
elif pgrep -f "bot/main_advanced.py" > /dev/null; then
    BOT_PID=$(pgrep -f "bot/main_advanced.py")
    echo "🚀 Advanced Bot Status: RUNNING (PID: $BOT_PID)"
else
    echo "❌ Bot Status: NOT RUNNING"
    BOT_PID="N/A"
fi

# Get bot type
if [ -f "/home/zarnikhiaryan78/telegram_gift_bot/logs/advanced_bot.log" ]; then
    LOG_FILE="logs/advanced_bot.log"
    BOT_TYPE="Advanced"
else
    LOG_FILE="logs/bot.log"
    BOT_TYPE="Basic"
fi

echo "🤖 Bot Type: $BOT_TYPE"
echo ""

# Database stats
if [ -f "gifts.db" ]; then
    GIFTS_COUNT=$(sqlite3 gifts.db "SELECT COUNT(*) FROM gifts;" 2>/dev/null || echo "0")
    CLAIMED_COUNT=$(sqlite3 gifts.db "SELECT COUNT(*) FROM gifts WHERE claimed=1;" 2>/dev/null || echo "0")
    CHANNELS_COUNT=$(sqlite3 gifts.db "SELECT COUNT(*) FROM monitored_channels WHERE active=1;" 2>/dev/null || echo "0")
    
    echo "📊 Database Stats:"
    echo "   • Total Gifts: $GIFTS_COUNT"
    echo "   • Claimed: $CLAIMED_COUNT"
    echo "   • Active Channels: $CHANNELS_COUNT"
else
    echo "⚠️  Database not found"
fi

echo ""
echo "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"
echo "📝 RECENT ACTIVITY (Last 10 events):"
echo "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"

if [ -f "$LOG_FILE" ]; then
    # Show important events
    tail -100 "$LOG_FILE" | grep -E "(INFO|ERROR|WARNING|Gift|Joined|Claimed|Started)" | tail -10 | while read line; do
        # Colorize output
        if echo "$line" | grep -q "ERROR"; then
            echo "❌ $line"
        elif echo "$line" | grep -q "Gift"; then
            echo "🎁 $line"
        elif echo "$line" | grep -q "Joined"; then
            echo "✅ $line"
        elif echo "$line" | grep -q "Claimed"; then
            echo "⚡ $line"
        else
            echo "ℹ️  $line"
        fi
    done
else
    echo "⚠️  Log file not found: $LOG_FILE"
fi

echo ""
echo "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"
echo "🔧 CONTROLS:"
echo "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"
echo "• Watch live: tail -f $LOG_FILE"
echo "• Restart bot: ./quick_enable_turbo.sh"
echo "• Stop bot: pkill -f 'bot/main'"
echo "• Check status: ps aux | grep 'bot/main'"
echo ""
echo "💬 Test bot in Telegram: @Mmskskdkfmjfjfnbot"
echo ""

# API credentials check
if grep -q "TELEGRAM_API_ID=YOUR_API_ID" .env 2>/dev/null; then
    echo "⚠️  API CREDENTIALS NOT CONFIGURED"
    echo "   → To enable super-fast auto-discovery:"
    echo "   1. Get credentials from: https://my.telegram.org"
    echo "   2. Run: ./quick_enable_turbo.sh"
    echo ""
else
    echo "✅ API credentials configured"
    if [ "$BOT_TYPE" = "Basic" ]; then
        echo "   ⚠️  But running basic bot! Run: ./quick_enable_turbo.sh"
    else
        echo "   ✅ Advanced features enabled!"
    fi
    echo ""
fi
