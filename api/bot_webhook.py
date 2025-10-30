"""
Vercel-compatible webhook handler for Telegram bot
Serverless function that processes incoming Telegram updates
"""

import os
import sys
import json
import logging
from http.server import BaseHTTPRequestHandler
from urllib.parse import parse_qs

# Add parent directory to path
sys.path.insert(0, os.path.dirname(os.path.dirname(__file__)))

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Import after path is set
try:
    from telegram import Update, Bot
    from telegram.ext import Application
    from database.models import init_db, Gift, MonitoredChannel
    from bot.gift_detector import GiftDetector
except ImportError as e:
    logger.error(f"Import error: {e}")
    # Graceful degradation

# Initialize bot
BOT_TOKEN = os.getenv('TELEGRAM_BOT_TOKEN')
bot = None
session = None

if BOT_TOKEN:
    try:
        bot = Bot(token=BOT_TOKEN)
        session, engine = init_db()
        logger.info("Bot initialized successfully")
    except Exception as e:
        logger.error(f"Bot initialization error: {e}")


async def process_update(update_data):
    """Process a single Telegram update"""
    try:
        if not bot or not session:
            return {"ok": False, "error": "Bot not initialized"}
        
        update = Update.de_json(update_data, bot)
        
        # Get message
        message = update.message or update.channel_post
        
        if not message or not message.text:
            return {"ok": True, "message": "No text message"}
        
        # Handle commands
        if message.text.startswith('/'):
            return await handle_command(message)
        
        # Detect gifts
        chat = message.chat
        gift_data = GiftDetector.detect_gift(message.text)
        
        if gift_data:
            # Check if already exists
            existing = session.query(Gift).filter_by(gift_code=gift_data['code']).first()
            
            if not existing:
                # Save new gift
                new_gift = Gift(
                    gift_code=gift_data['code'],
                    gift_type=gift_data['type'],
                    source_chat_id=str(chat.id),
                    source_chat_name=chat.title or chat.first_name,
                    message_id=message.message_id,
                    message_text=message.text
                )
                session.add(new_gift)
                session.commit()
                
                logger.info(f"New gift saved: {gift_data['code']}")
                
                # Send notification
                if chat.type == 'private':
                    await bot.send_message(
                        chat_id=chat.id,
                        text=f"🎁 *Gift Detected!*\n\n"
                             f"Type: {gift_data['type']}\n"
                             f"Code: `{gift_data['code']}`\n\n"
                             f"Saved to database! View all gifts at: /list",
                        parse_mode='Markdown'
                    )
                
                return {"ok": True, "gift_saved": True, "code": gift_data['code']}
        
        return {"ok": True, "message": "No gift detected"}
        
    except Exception as e:
        logger.error(f"Error processing update: {e}")
        return {"ok": False, "error": str(e)}


async def handle_command(message):
    """Handle bot commands"""
    try:
        command = message.text.split()[0].lower()
        chat_id = message.chat.id
        
        if command == '/start':
            await bot.send_message(
                chat_id=chat_id,
                text="🎁 *Telegram Gift Hunter Bot*\n\n"
                     "I detect and save Telegram gift codes!\n\n"
                     "*Available Commands:*\n"
                     "/start - Show this message\n"
                     "/list - Show recent gifts\n"
                     "/stats - Show statistics\n"
                     "/help - Get help\n\n"
                     "_Note: Running on Vercel (webhook mode)_",
                parse_mode='Markdown'
            )
        
        elif command == '/list':
            gifts = session.query(Gift).order_by(Gift.discovered_at.desc()).limit(10).all()
            
            if not gifts:
                await bot.send_message(chat_id=chat_id, text="No gifts found yet!")
            else:
                text = "🎁 *Recent Gifts:*\n\n"
                for gift in gifts:
                    status = "✅" if gift.claimed else "⏳"
                    text += f"{status} `{gift.gift_code[:30]}...`\n"
                    text += f"   From: {gift.source_chat_name or 'Unknown'}\n\n"
                
                await bot.send_message(chat_id=chat_id, text=text, parse_mode='Markdown')
        
        elif command == '/stats':
            total = session.query(Gift).count()
            claimed = session.query(Gift).filter_by(claimed=True).count()
            
            text = (
                "📊 *Statistics:*\n\n"
                f"Total Gifts: {total}\n"
                f"Claimed: {claimed}\n"
                f"Unclaimed: {total - claimed}\n"
            )
            
            await bot.send_message(chat_id=chat_id, text=text, parse_mode='Markdown')
        
        elif command == '/help':
            await bot.send_message(
                chat_id=chat_id,
                text="ℹ️ *Help*\n\n"
                     "This bot detects Telegram gift codes and saves them.\n\n"
                     "*How it works:*\n"
                     "1. Add bot to channels with giveaways\n"
                     "2. Bot detects gift links automatically\n"
                     "3. View saved gifts with /list\n\n"
                     "*Note:* Running on Vercel means:\n"
                     "• Webhook mode (instant responses)\n"
                     "• No 24/7 background monitoring\n"
                     "• Manual gift claiming required\n\n"
                     "For full features, run locally!",
                parse_mode='Markdown'
            )
        
        return {"ok": True, "command": command}
        
    except Exception as e:
        logger.error(f"Command error: {e}")
        return {"ok": False, "error": str(e)}


class handler(BaseHTTPRequestHandler):
    """Vercel serverless function handler"""
    
    def do_GET(self):
        """Handle GET requests (health check)"""
        self.send_response(200)
        self.send_header('Content-type', 'application/json')
        self.end_headers()
        
        response = {
            "status": "ok",
            "bot": "Telegram Gift Hunter",
            "mode": "webhook",
            "platform": "Vercel"
        }
        
        self.wfile.write(json.dumps(response).encode())
    
    def do_POST(self):
        """Handle POST requests (Telegram webhooks)"""
        try:
            # Read request body
            content_length = int(self.headers['Content-Length'])
            body = self.rfile.read(content_length)
            update_data = json.loads(body)
            
            # Process update
            import asyncio
            result = asyncio.run(process_update(update_data))
            
            # Send response
            self.send_response(200)
            self.send_header('Content-type', 'application/json')
            self.end_headers()
            self.wfile.write(json.dumps(result).encode())
            
        except Exception as e:
            logger.error(f"Webhook error: {e}")
            self.send_response(500)
            self.send_header('Content-type', 'application/json')
            self.end_headers()
            error_response = {"ok": False, "error": str(e)}
            self.wfile.write(json.dumps(error_response).encode())
