import asyncio
import logging
from typing import Dict, List, Optional
from datetime import datetime
from telegram import Bot
import smtplib
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
import os

logger = logging.getLogger(__name__)

class EnhancedNotifier:
    """
    Multi-channel notification system for gift events
    Supports Telegram, Email, and Webhook notifications
    """
    
    def __init__(self, telegram_bot: Bot, admin_user_ids: List[int] = None):
        self.telegram_bot = telegram_bot
        self.admin_user_ids = admin_user_ids or []
        self.email_config = self._load_email_config()
        self.webhook_url = os.getenv('WEBHOOK_URL')
        self.notification_queue = asyncio.Queue()
        self.stats = {
            'sent': 0,
            'failed': 0,
            'by_type': {}
        }
    
    def _load_email_config(self) -> Optional[Dict]:
        """Load email configuration from environment"""
        email_enabled = os.getenv('EMAIL_NOTIFICATIONS', 'false').lower() == 'true'
        
        if not email_enabled:
            return None
        
        return {
            'smtp_host': os.getenv('SMTP_HOST', 'smtp.gmail.com'),
            'smtp_port': int(os.getenv('SMTP_PORT', 587)),
            'smtp_user': os.getenv('SMTP_USER'),
            'smtp_pass': os.getenv('SMTP_PASS'),
            'from_email': os.getenv('FROM_EMAIL'),
            'to_email': os.getenv('TO_EMAIL'),
        }
    
    async def notify_gift_found(self, gift_data: Dict):
        """
        Notify when a new gift is found
        
        Args:
            gift_data: Dictionary containing gift information
        """
        message = self._format_gift_found_message(gift_data)
        
        await self._send_notification(
            message=message,
            level='info',
            notification_type='gift_found',
            data=gift_data
        )
    
    async def notify_gift_claimed(self, gift_data: Dict, claim_result: Dict):
        """
        Notify when a gift is successfully claimed
        
        Args:
            gift_data: Dictionary containing gift information
            claim_result: Claiming result details
        """
        message = self._format_gift_claimed_message(gift_data, claim_result)
        
        await self._send_notification(
            message=message,
            level='success',
            notification_type='gift_claimed',
            data={'gift': gift_data, 'result': claim_result}
        )
    
    async def notify_gift_failed(self, gift_data: Dict, error: str):
        """
        Notify when gift claiming fails
        
        Args:
            gift_data: Dictionary containing gift information
            error: Error message
        """
        message = self._format_gift_failed_message(gift_data, error)
        
        await self._send_notification(
            message=message,
            level='warning',
            notification_type='gift_failed',
            data={'gift': gift_data, 'error': error}
        )
    
    async def notify_high_value_gift(self, gift_data: Dict):
        """
        Special notification for high-value gifts (e.g., 1 year premium)
        
        Args:
            gift_data: Dictionary containing gift information
        """
        message = (
            "🔥🔥🔥 HIGH VALUE GIFT 🔥🔥🔥\n\n"
            f"{self._format_gift_found_message(gift_data)}\n\n"
            "⚡ CLAIMING NOW WITH ALL ACCOUNTS!"
        )
        
        await self._send_notification(
            message=message,
            level='urgent',
            notification_type='high_value_gift',
            data=gift_data,
            priority=True
        )
    
    async def notify_daily_summary(self, stats: Dict):
        """
        Send daily summary of bot activity
        
        Args:
            stats: Dictionary containing daily statistics
        """
        message = self._format_daily_summary(stats)
        
        await self._send_notification(
            message=message,
            level='info',
            notification_type='daily_summary',
            data=stats
        )
    
    async def notify_system_event(self, event: str, details: str = None):
        """
        Notify about system events (errors, restarts, etc.)
        
        Args:
            event: Event description
            details: Additional details
        """
        message = f"🤖 System Event: {event}"
        if details:
            message += f"\n\n{details}"
        
        await self._send_notification(
            message=message,
            level='info',
            notification_type='system_event',
            data={'event': event, 'details': details}
        )
    
    async def _send_notification(
        self,
        message: str,
        level: str = 'info',
        notification_type: str = 'general',
        data: Dict = None,
        priority: bool = False
    ):
        """
        Send notification through all enabled channels
        
        Args:
            message: Notification message
            level: Notification level (info, success, warning, urgent)
            notification_type: Type of notification
            data: Additional data
            priority: High priority flag
        """
        tasks = []
        
        # Always send to Telegram
        tasks.append(self._send_telegram(message, priority))
        
        # Send email for high priority or urgent level
        if priority or level == 'urgent':
            if self.email_config:
                tasks.append(self._send_email(message, notification_type))
        
        # Send to webhook if configured
        if self.webhook_url:
            tasks.append(self._send_webhook(message, notification_type, data))
        
        # Execute all notifications in parallel
        results = await asyncio.gather(*tasks, return_exceptions=True)
        
        # Update stats
        for result in results:
            if isinstance(result, Exception):
                self.stats['failed'] += 1
                logger.error(f"Notification failed: {result}")
            else:
                self.stats['sent'] += 1
        
        self.stats['by_type'][notification_type] = self.stats['by_type'].get(notification_type, 0) + 1
    
    async def _send_telegram(self, message: str, priority: bool = False):
        """Send notification via Telegram"""
        try:
            for user_id in self.admin_user_ids:
                await self.telegram_bot.send_message(
                    chat_id=user_id,
                    text=message,
                    parse_mode='Markdown',
                    disable_notification=not priority
                )
            return True
        except Exception as e:
            logger.error(f"Telegram notification failed: {e}")
            raise
    
    async def _send_email(self, message: str, subject: str):
        """Send notification via email"""
        if not self.email_config or not self.email_config.get('smtp_user'):
            return False
        
        try:
            msg = MIMEMultipart()
            msg['From'] = self.email_config['from_email']
            msg['To'] = self.email_config['to_email']
            msg['Subject'] = f"Gift Bot: {subject}"
            
            msg.attach(MIMEText(message, 'plain'))
            
            # Send email in thread to avoid blocking
            loop = asyncio.get_event_loop()
            await loop.run_in_executor(None, self._send_email_sync, msg)
            
            return True
            
        except Exception as e:
            logger.error(f"Email notification failed: {e}")
            raise
    
    def _send_email_sync(self, msg):
        """Synchronous email sending"""
        with smtplib.SMTP(self.email_config['smtp_host'], self.email_config['smtp_port']) as server:
            server.starttls()
            server.login(self.email_config['smtp_user'], self.email_config['smtp_pass'])
            server.send_message(msg)
    
    async def _send_webhook(self, message: str, event_type: str, data: Dict = None):
        """Send notification to webhook"""
        try:
            import aiohttp
            
            payload = {
                'event': event_type,
                'message': message,
                'timestamp': datetime.now().isoformat(),
                'data': data or {}
            }
            
            async with aiohttp.ClientSession() as session:
                async with session.post(self.webhook_url, json=payload, timeout=5) as response:
                    if response.status == 200:
                        return True
                    else:
                        logger.warning(f"Webhook returned status {response.status}")
                        return False
                        
        except Exception as e:
            logger.error(f"Webhook notification failed: {e}")
            raise
    
    def _format_gift_found_message(self, gift_data: Dict) -> str:
        """Format gift found message"""
        return (
            "🎁 *NEW GIFT FOUND!*\n"
            "━━━━━━━━━━━━━━━━━━\n"
            f"*Type:* {gift_data.get('gift_type', 'Unknown')}\n"
            f"*Code:* `{gift_data.get('gift_code', 'N/A')[:50]}`\n"
            f"*Source:* {gift_data.get('source_chat_name', 'Unknown')}\n"
            f"*Time:* {datetime.now().strftime('%H:%M:%S')}\n\n"
            "⚡ Attempting to claim..."
        )
    
    def _format_gift_claimed_message(self, gift_data: Dict, claim_result: Dict) -> str:
        """Format gift claimed message"""
        claimed_by = claim_result.get('claimed_by', [])
        elapsed = claim_result.get('elapsed', 0)
        
        message = (
            "✅ *GIFT CLAIMED SUCCESSFULLY!*\n"
            "━━━━━━━━━━━━━━━━━━━━━━━━━\n"
            f"*Type:* {gift_data.get('gift_type', 'Unknown')}\n"
            f"*Code:* `{gift_data.get('gift_code', 'N/A')[:50]}`\n"
            f"*Source:* {gift_data.get('source_chat_name', 'Unknown')}\n"
        )
        
        if claimed_by:
            message += f"*Claimed by:* {', '.join(claimed_by)}\n"
        
        message += f"*Time taken:* {elapsed:.2f}s\n"
        
        return message
    
    def _format_gift_failed_message(self, gift_data: Dict, error: str) -> str:
        """Format gift failed message"""
        return (
            "❌ *Gift Claim Failed*\n"
            "━━━━━━━━━━━━━━━━━━\n"
            f"*Type:* {gift_data.get('gift_type', 'Unknown')}\n"
            f"*Code:* `{gift_data.get('gift_code', 'N/A')[:50]}`\n"
            f"*Source:* {gift_data.get('source_chat_name', 'Unknown')}\n"
            f"*Error:* {error}\n"
        )
    
    def _format_daily_summary(self, stats: Dict) -> str:
        """Format daily summary message"""
        return (
            "📊 *Daily Summary*\n"
            "━━━━━━━━━━━━━━━━━━━━━━━\n"
            f"*Gifts Found:* {stats.get('gifts_found', 0)}\n"
            f"*Gifts Claimed:* {stats.get('gifts_claimed', 0)}\n"
            f"*Success Rate:* {stats.get('success_rate', 0):.1f}%\n"
            f"*Top Channel:* {stats.get('top_channel', 'N/A')}\n"
            f"*Avg Claim Time:* {stats.get('avg_claim_time', 0):.2f}s\n"
            f"*Total Value:* ${stats.get('total_value', 0):.2f}\n\n"
            f"*Active Accounts:* {stats.get('active_accounts', 0)}\n"
            f"*Monitored Channels:* {stats.get('monitored_channels', 0)}\n"
        )
    
    def get_stats(self) -> Dict:
        """Get notification statistics"""
        return {
            'total_sent': self.stats['sent'],
            'total_failed': self.stats['failed'],
            'by_type': self.stats['by_type']
        }
