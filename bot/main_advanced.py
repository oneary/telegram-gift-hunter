"""
Advanced Autonomous Gift Hunter Bot
Integrates all advanced features for 24/7 operation
"""

import os
import logging
import asyncio
from datetime import datetime, timedelta
from telegram import Update
from telegram.ext import (
    Application,
    CommandHandler,
    MessageHandler,
    filters,
    ContextTypes
)
from dotenv import load_dotenv
import sys
sys.path.append(os.path.dirname(os.path.dirname(__file__)))

from database.models import init_db, Gift, MonitoredChannel
from bot.gift_detector import GiftDetector
from bot.account_manager import AccountManager
from bot.auto_claimer import AutoClaimer, ClaimCoordinator
from bot.channel_discovery import ChannelDiscovery
from bot.notifier import EnhancedNotifier
from bot.channel_scorer import ChannelScorer
from telethon import TelegramClient

load_dotenv()

logging.basicConfig(
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    level=logging.INFO
)
logger = logging.getLogger(__name__)

# Global instances
session, engine = init_db()
account_manager = None
auto_claimer = None
claim_coordinator = None
channel_discovery = None
notifier = None
channel_scorer = None
telethon_client = None

# Admin user IDs
ADMIN_USER_IDS = [int(uid) for uid in os.getenv('ADMIN_USER_IDS', '').split(',') if uid]

async def initialize_advanced_features(application):
    """Initialize all advanced features"""
    global account_manager, auto_claimer, claim_coordinator, channel_discovery, notifier, channel_scorer, telethon_client
    
    logger.info("🚀 Initializing advanced features...")
    
    # Initialize Telethon client for advanced operations
    api_id = os.getenv('TELEGRAM_API_ID')
    api_hash = os.getenv('TELEGRAM_API_HASH')
    
    if api_id and api_hash:
        telethon_client = TelegramClient('sessions/main_bot', api_id, api_hash)
        await telethon_client.start(bot_token=os.getenv('TELEGRAM_BOT_TOKEN'))
        logger.info("✅ Telethon client initialized")
    
    # Initialize account manager
    account_manager = AccountManager()
    connected = await account_manager.connect_all()
    logger.info(f"✅ Account Manager initialized ({connected} accounts connected)")
    
    # Initialize auto-claimer
    auto_claimer = AutoClaimer(session)
    logger.info("✅ Auto-Claimer initialized")
    
    # Initialize claim coordinator
    claim_coordinator = ClaimCoordinator(account_manager, auto_claimer, session)
    logger.info("✅ Claim Coordinator initialized")
    
    # Initialize channel discovery
    if telethon_client:
        channel_discovery = ChannelDiscovery(telethon_client, session)
        logger.info("✅ Channel Discovery initialized")
    
    # Initialize notifier
    notifier = EnhancedNotifier(application.bot, ADMIN_USER_IDS)
    logger.info("✅ Enhanced Notifier initialized")
    
    # Initialize channel scorer
    channel_scorer = ChannelScorer(session)
    logger.info("✅ Channel Scorer initialized")
    
    # Send startup notification
    await notifier.notify_system_event("Bot Started", "All systems operational")

async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Start command handler"""
    await update.message.reply_text(
        "🎁 *Advanced Telegram Gift Hunter Bot*\n\n"
        "✨ *Autonomous Features:*\n"
        "• Auto-discovery and joining of channels\n"
        "• Multi-account gift claiming\n"
        "• Lightning-fast claim speed (<0.5s)\n"
        "• Real-time notifications\n"
        "• AI-powered channel scoring\n\n"
        "*Commands:*\n"
        "/start - Show this message\n"
        "/stats - Show comprehensive statistics\n"
        "/accounts - Account manager status\n"
        "/top_channels - Show best channels\n"
        "/discover - Auto-discover new channels\n"
        "/claim_stats - Claiming performance\n"
        "/health - System health check\n\n"
        "🤖 Bot is running autonomously 24/7!",
        parse_mode='Markdown'
    )

async def stats(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Show comprehensive statistics"""
    total_gifts = session.query(Gift).count()
    claimed_gifts = session.query(Gift).filter_by(claimed=True).count()
    active_channels = session.query(MonitoredChannel).filter_by(active=True).count()
    
    # Account stats
    acc_stats = account_manager.get_stats() if account_manager else {}
    
    # Claimer stats
    claim_stats = auto_claimer.get_stats() if auto_claimer else {}
    
    # Channel scorer stats
    scorer_stats = channel_scorer.get_summary_stats() if channel_scorer else {}
    
    message = (
        "📊 *Bot Statistics*\n"
        "━━━━━━━━━━━━━━━━━━━━━━━\n\n"
        "*Gifts:*\n"
        f"• Found: *{total_gifts}*\n"
        f"• Claimed: *{claimed_gifts}*\n"
        f"• Success Rate: *{(claimed_gifts/max(total_gifts,1)*100):.1f}%*\n\n"
        "*Accounts:*\n"
        f"• Active: *{acc_stats.get('available_accounts', 0)}/{acc_stats.get('total_accounts', 0)}*\n"
        f"• Total Claims: *{acc_stats.get('total_claimed', 0)}*\n"
        f"• Avg Success: *{acc_stats.get('avg_success_rate', 0):.1f}%*\n\n"
        "*Channels:*\n"
        f"• Monitored: *{active_channels}*\n"
        f"• Top Channel: *{scorer_stats.get('top_channel', 'N/A')}*\n"
        f"• Avg Score: *{scorer_stats.get('avg_channel_score', 0):.1f}/100*\n\n"
        "*Performance:*\n"
        f"• Claim Attempts: *{claim_stats.get('total_attempts', 0)}*\n"
        f"• Successes: *{claim_stats.get('total_successes', 0)}*\n"
        f"• Avg Claim Time: *{claim_stats.get('avg_claim_time', 0):.2f}s*\n"
    )
    
    await update.message.reply_text(message, parse_mode='Markdown')

async def accounts_status(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Show account manager status"""
    if not account_manager:
        await update.message.reply_text("Account manager not initialized")
        return
    
    stats = account_manager.get_stats()
    available = account_manager.get_available_accounts()
    
    message = (
        "👥 *Account Manager Status*\n"
        "━━━━━━━━━━━━━━━━━━━━━━━\n\n"
        f"*Total Accounts:* {stats['total_accounts']}\n"
        f"*Active:* {stats['active_accounts']}\n"
        f"*Connected:* {stats['connected_accounts']}\n"
        f"*Available:* {stats['available_accounts']}\n\n"
        f"*Performance:*\n"
        f"• Total Claimed: {stats['total_claimed']}\n"
        f"• Total Attempted: {stats['total_attempted']}\n"
        f"• Success Rate: {stats['avg_success_rate']:.1f}%\n\n"
    )
    
    if available:
        message += "*Available Accounts:*\n"
        for acc in available[:5]:
            message += f"• {acc.name}: {acc.success_rate():.1f}% success\n"
    
    await update.message.reply_text(message, parse_mode='Markdown')

async def top_channels(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Show top performing channels"""
    if not channel_scorer:
        await update.message.reply_text("Channel scorer not initialized")
        return
    
    top = channel_scorer.get_top_channels(limit=10)
    
    if not top:
        await update.message.reply_text("No channels data available yet")
        return
    
    message = "🏆 *Top Channels*\n━━━━━━━━━━━━━━━━━━━━━━━\n\n"
    
    for i, channel in enumerate(top, 1):
        stars = "⭐" * int(channel['score'] / 20)
        message += (
            f"{i}. *{channel['channel_name']}* {stars}\n"
            f"   Score: {channel['score']:.1f}/100\n"
            f"   Gifts: {channel['stats']['total_gifts']} "
            f"(Claimed: {channel['stats']['gifts_claimed']})\n\n"
        )
    
    await update.message.reply_text(message, parse_mode='Markdown')

async def discover_channels(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Trigger channel discovery"""
    if not channel_discovery:
        await update.message.reply_text("Channel discovery not available (Telethon not configured)")
        return
    
    await update.message.reply_text("🔍 Starting channel discovery... This may take a few minutes.")
    
    try:
        result = await channel_discovery.auto_discover_and_join(max_channels=50)
        
        message = (
            "✅ *Channel Discovery Complete*\n\n"
            f"• Joined: {result['success']} channels\n"
            f"• Failed: {result['failed']} channels\n"
            f"• Total: {result['total']} channels processed\n"
        )
        
        await update.message.reply_text(message, parse_mode='Markdown')
        
    except Exception as e:
        logger.error(f"Discovery error: {e}")
        await update.message.reply_text(f"❌ Discovery failed: {str(e)}")

async def claim_stats_cmd(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Show detailed claiming statistics"""
    if not auto_claimer:
        await update.message.reply_text("Auto-claimer not initialized")
        return
    
    stats = auto_claimer.get_stats()
    recent = stats.get('recent_claims', [])
    
    message = (
        "⚡ *Claiming Performance*\n"
        "━━━━━━━━━━━━━━━━━━━━━━━\n\n"
        f"*Overall:*\n"
        f"• Total Attempts: {stats['total_attempts']}\n"
        f"• Successes: {stats['total_successes']}\n"
        f"• Success Rate: {stats['success_rate']:.1f}%\n"
        f"• Avg Time: {stats['avg_claim_time']:.2f}s\n\n"
    )
    
    if recent:
        message += "*Recent Claims:*\n"
        for claim in recent[-5:]:
            status = "✅" if claim['success'] else "❌"
            message += (
                f"{status} {claim['account']}: "
                f"{claim['elapsed']:.2f}s\n"
            )
    
    await update.message.reply_text(message, parse_mode='Markdown')

async def health_check_cmd(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Perform system health check"""
    await update.message.reply_text("🔧 Running health check...")
    
    issues = []
    
    # Check account manager
    if account_manager:
        await account_manager.health_check()
        stats = account_manager.get_stats()
        if stats['available_accounts'] == 0:
            issues.append("⚠️ No available accounts")
    else:
        issues.append("❌ Account manager not initialized")
    
    # Check database
    try:
        gift_count = session.query(Gift).count()
        if gift_count == 0:
            issues.append("⚠️ No gifts in database yet")
    except Exception as e:
        issues.append(f"❌ Database error: {str(e)}")
    
    # Check channels
    try:
        active_channels = session.query(MonitoredChannel).filter_by(active=True).count()
        if active_channels < 10:
            issues.append(f"⚠️ Only {active_channels} channels monitored (consider adding more)")
    except Exception as e:
        issues.append(f"❌ Channel check error: {str(e)}")
    
    if issues:
        message = "⚠️ *Health Check - Issues Found:*\n\n" + "\n".join(issues)
    else:
        message = "✅ *Health Check - All Systems Operational!*"
    
    await update.message.reply_text(message, parse_mode='Markdown')

async def handle_message(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Handle all messages and detect gifts"""
    message = update.message or update.channel_post
    
    if not message or not message.text:
        return
    
    chat = message.chat
    
    # Check if channel is monitored
    monitored = session.query(MonitoredChannel).filter_by(
        chat_id=str(chat.id),
        active=True
    ).first()
    
    if not monitored and chat.type not in ['private']:
        return
    
    # Detect gift
    gift_data_raw = GiftDetector.detect_gift(message.text)
    
    if gift_data_raw:
        gift_code = gift_data_raw['code']
        
        # Check if already in database
        existing = session.query(Gift).filter_by(gift_code=gift_code).first()
        
        if existing:
            logger.debug(f"Gift already in database: {gift_code}")
            return
        
        # Save to database
        new_gift = Gift(
            gift_code=gift_code,
            gift_type=gift_data_raw['type'],
            source_chat_id=str(chat.id),
            source_chat_name=chat.title or chat.first_name,
            message_id=message.message_id,
            message_text=message.text
        )
        session.add(new_gift)
        
        if monitored:
            monitored.gifts_found += 1
            monitored.last_gift_at = datetime.now()
        
        session.commit()
        
        logger.info(f"🎁 NEW GIFT DETECTED: {gift_code} from {chat.title or chat.id}")
        
        # Notify
        if notifier:
            gift_dict = {
                'gift_code': gift_code,
                'gift_type': gift_data_raw['type'],
                'source_chat_name': chat.title or chat.first_name
            }
            await notifier.notify_gift_found(gift_dict)
        
        # Attempt to claim
        if claim_coordinator:
            logger.info(f"⚡ Attempting to claim: {gift_code}")
            
            result = await claim_coordinator.claim_gift_optimized(gift_code, gift_dict)
            
            # Update database
            new_gift.claimed = result.get('success', False)
            if result.get('success'):
                new_gift.claimed_at = datetime.now()
                new_gift.claim_status = 'claimed'
                if monitored:
                    monitored.gifts_claimed = monitored.gifts_claimed or 0 + 1
            else:
                new_gift.claim_status = 'failed'
            
            new_gift.claim_attempts = result.get('attempts', 0)
            session.commit()
            
            # Notify result
            if notifier:
                if result.get('success'):
                    await notifier.notify_gift_claimed(gift_dict, result)
                else:
                    await notifier.notify_gift_failed(gift_dict, result.get('reason', 'Unknown error'))

async def periodic_health_check(context: ContextTypes.DEFAULT_TYPE):
    """Periodic health check job"""
    logger.info("Running periodic health check...")
    
    if account_manager:
        await account_manager.health_check()

async def periodic_channel_discovery(context: ContextTypes.DEFAULT_TYPE):
    """Periodic channel discovery job"""
    if not channel_discovery:
        return
    
    logger.info("Running periodic channel discovery...")
    
    try:
        result = await channel_discovery.auto_discover_and_join(max_channels=20)
        logger.info(f"Discovery complete: Joined {result['success']} new channels")
    except Exception as e:
        logger.error(f"Periodic discovery error: {e}")

async def daily_summary(context: ContextTypes.DEFAULT_TYPE):
    """Send daily summary"""
    if not notifier:
        return
    
    # Calculate daily stats
    today = datetime.now().replace(hour=0, minute=0, second=0, microsecond=0)
    
    gifts_found = session.query(Gift).filter(Gift.discovered_at >= today).count()
    gifts_claimed = session.query(Gift).filter(Gift.discovered_at >= today, Gift.claimed == True).count()
    
    success_rate = (gifts_claimed / max(gifts_found, 1)) * 100
    
    # Get top channel
    top_channels = channel_scorer.get_top_channels(limit=1) if channel_scorer else []
    top_channel = top_channels[0]['channel_name'] if top_channels else 'N/A'
    
    # Get claim stats
    claim_stats = auto_claimer.get_stats() if auto_claimer else {}
    
    stats = {
        'gifts_found': gifts_found,
        'gifts_claimed': gifts_claimed,
        'success_rate': success_rate,
        'top_channel': top_channel,
        'avg_claim_time': claim_stats.get('avg_claim_time', 0),
        'total_value': gifts_claimed * 5,  # Rough estimate
        'active_accounts': account_manager.get_stats().get('available_accounts', 0) if account_manager else 0,
        'monitored_channels': session.query(MonitoredChannel).filter_by(active=True).count()
    }
    
    await notifier.notify_daily_summary(stats)

def main():
    """Start the bot"""
    token = os.getenv('TELEGRAM_BOT_TOKEN')
    
    if not token:
        logger.error("TELEGRAM_BOT_TOKEN not found in environment!")
        return
    
    application = Application.builder().token(token).build()
    
    # Initialize advanced features
    application.post_init = initialize_advanced_features
    
    # Command handlers
    application.add_handler(CommandHandler("start", start))
    application.add_handler(CommandHandler("stats", stats))
    application.add_handler(CommandHandler("accounts", accounts_status))
    application.add_handler(CommandHandler("top_channels", top_channels))
    application.add_handler(CommandHandler("discover", discover_channels))
    application.add_handler(CommandHandler("claim_stats", claim_stats_cmd))
    application.add_handler(CommandHandler("health", health_check_cmd))
    
    # Message handler
    application.add_handler(MessageHandler(
        filters.TEXT & ~filters.COMMAND,
        handle_message
    ))
    
    # Job queue for periodic tasks
    job_queue = application.job_queue
    
    # Health check every hour
    job_queue.run_repeating(periodic_health_check, interval=3600, first=60)
    
    # Channel discovery every 6 hours
    job_queue.run_repeating(periodic_channel_discovery, interval=21600, first=300)
    
    # Daily summary at 9 AM
    job_queue.run_daily(daily_summary, time=datetime.strptime("09:00", "%H:%M").time())
    
    logger.info("🚀 Advanced Gift Hunter Bot started!")
    application.run_polling(allowed_updates=Update.ALL_TYPES)

if __name__ == '__main__':
    main()
