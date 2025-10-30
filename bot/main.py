import os
import logging
from datetime import datetime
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

load_dotenv()

logging.basicConfig(
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    level=logging.INFO
)
logger = logging.getLogger(__name__)

session, engine = init_db()

async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Start command handler"""
    await update.message.reply_text(
        "🎁 *Telegram Gift Hunter Bot*\n\n"
        "I automatically detect and collect Telegram gift codes!\n\n"
        "*Commands:*\n"
        "/start - Show this message\n"
        "/monitor - Monitor current chat for gifts\n"
        "/stop_monitor - Stop monitoring current chat\n"
        "/list_gifts - Show all found gifts\n"
        "/stats - Show statistics\n"
        "/channels - List monitored channels\n\n"
        "Add me to channels/groups and I'll find gift codes automatically!",
        parse_mode='Markdown'
    )

async def monitor_chat(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Start monitoring current chat"""
    chat = update.effective_chat
    
    existing = session.query(MonitoredChannel).filter_by(chat_id=str(chat.id)).first()
    
    if existing:
        existing.active = True
        message = f"✅ Reactivated monitoring for *{chat.title or 'this chat'}*"
    else:
        new_channel = MonitoredChannel(
            chat_id=str(chat.id),
            chat_name=chat.title or chat.first_name,
            chat_username=chat.username
        )
        session.add(new_channel)
        message = f"✅ Now monitoring *{chat.title or 'this chat'}* for gifts!"
    
    session.commit()
    await update.message.reply_text(message, parse_mode='Markdown')

async def stop_monitor(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Stop monitoring current chat"""
    chat = update.effective_chat
    
    channel = session.query(MonitoredChannel).filter_by(chat_id=str(chat.id)).first()
    
    if channel:
        channel.active = False
        session.commit()
        await update.message.reply_text(f"⏹ Stopped monitoring *{chat.title or 'this chat'}*", parse_mode='Markdown')
    else:
        await update.message.reply_text("This chat is not being monitored.")

async def list_gifts(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """List all found gifts"""
    gifts = session.query(Gift).order_by(Gift.discovered_at.desc()).limit(20).all()
    
    if not gifts:
        await update.message.reply_text("No gifts found yet. Add me to channels with giveaways!")
        return
    
    message = "🎁 *Recent Gifts Found:*\n\n"
    
    for gift in gifts:
        status = "✅ Claimed" if gift.claimed else "⏳ Unclaimed"
        message += (
            f"*Code:* `{gift.gift_code[:30]}...`\n"
            f"*Type:* {gift.gift_type}\n"
            f"*Source:* {gift.source_chat_name or 'Unknown'}\n"
            f"*Status:* {status}\n"
            f"*Found:* {gift.discovered_at.strftime('%Y-%m-%d %H:%M')}\n\n"
        )
    
    await update.message.reply_text(message, parse_mode='Markdown')

async def show_stats(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Show bot statistics"""
    total_gifts = session.query(Gift).count()
    claimed_gifts = session.query(Gift).filter_by(claimed=True).count()
    active_channels = session.query(MonitoredChannel).filter_by(active=True).count()
    
    message = (
        "📊 *Bot Statistics:*\n\n"
        f"🎁 Total Gifts Found: *{total_gifts}*\n"
        f"✅ Claimed: *{claimed_gifts}*\n"
        f"⏳ Unclaimed: *{total_gifts - claimed_gifts}*\n"
        f"📺 Monitored Channels: *{active_channels}*\n"
    )
    
    await update.message.reply_text(message, parse_mode='Markdown')

async def list_channels(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """List monitored channels"""
    channels = session.query(MonitoredChannel).filter_by(active=True).all()
    
    if not channels:
        await update.message.reply_text("No channels being monitored. Use /monitor in a channel to start!")
        return
    
    message = "📺 *Monitored Channels:*\n\n"
    
    for channel in channels:
        message += (
            f"*{channel.chat_name}*\n"
            f"ID: `{channel.chat_id}`\n"
            f"Gifts Found: {channel.gifts_found}\n\n"
        )
    
    await update.message.reply_text(message, parse_mode='Markdown')

async def handle_message(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Handle all messages and detect gifts"""
    message = update.message or update.channel_post
    
    if not message or not message.text:
        return
    
    chat = message.chat
    
    monitored = session.query(MonitoredChannel).filter_by(
        chat_id=str(chat.id),
        active=True
    ).first()
    
    if not monitored and chat.type not in ['private']:
        return
    
    gift_data = GiftDetector.detect_gift(message.text)
    
    if gift_data:
        existing = session.query(Gift).filter_by(gift_code=gift_data['code']).first()
        
        if not existing:
            new_gift = Gift(
                gift_code=gift_data['code'],
                gift_type=gift_data['type'],
                source_chat_id=str(chat.id),
                source_chat_name=chat.title or chat.first_name,
                message_id=message.message_id,
                message_text=message.text
            )
            session.add(new_gift)
            
            if monitored:
                monitored.gifts_found += 1
            
            session.commit()
            
            logger.info(f"New gift found: {gift_data['code']} in {chat.title or chat.id}")
            
            if message.chat.type == 'private':
                await message.reply_text(
                    f"🎁 *Gift Detected!*\n\n"
                    f"Type: {gift_data['type']}\n"
                    f"Code: `{gift_data['code']}`\n\n"
                    f"Saved to database!",
                    parse_mode='Markdown'
                )

def main():
    """Start the bot"""
    token = os.getenv('TELEGRAM_BOT_TOKEN')
    
    if not token:
        logger.error("TELEGRAM_BOT_TOKEN not found in environment!")
        return
    
    application = Application.builder().token(token).build()
    
    application.add_handler(CommandHandler("start", start))
    application.add_handler(CommandHandler("monitor", monitor_chat))
    application.add_handler(CommandHandler("stop_monitor", stop_monitor))
    application.add_handler(CommandHandler("list_gifts", list_gifts))
    application.add_handler(CommandHandler("stats", show_stats))
    application.add_handler(CommandHandler("channels", list_channels))
    
    application.add_handler(MessageHandler(
        filters.TEXT & ~filters.COMMAND,
        handle_message
    ))
    
    logger.info("Bot started successfully!")
    application.run_polling(allowed_updates=Update.ALL_TYPES)

if __name__ == '__main__':
    main()
