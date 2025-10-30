import asyncio
import logging
import json
import re
from typing import List, Dict, Optional
from pathlib import Path
from datetime import datetime, timedelta
import aiohttp
from telethon import TelegramClient
from telethon.tl.functions.channels import JoinChannelRequest, GetFullChannelRequest
from telethon.tl.functions.messages import ImportChatInviteRequest
from telethon.errors import FloodWaitError, UserAlreadyParticipantError, ChannelPrivateError

logger = logging.getLogger(__name__)

class ChannelDiscovery:
    """
    Automatically discover and join Telegram giveaway channels
    """
    
    # Known giveaway channels (curated list)
    KNOWN_CHANNELS = [
        '@telegram_premium_giveaway',
        '@free_premium_gifts',
        '@gift_codes_telegram',
        '@premium_giveaway_bot',
        '@telegram_gifts_free',
        '@premium_hunt',
        '@giveaway_telegram',
        '@free_telegram_premium',
        '@premium_codes_tg',
        '@telegram_premium_free',
    ]
    
    # Keywords to identify giveaway channels
    GIVEAWAY_KEYWORDS = [
        'giveaway', 'premium', 'gift', 'free premium', 'codes',
        'розыгрыш', 'премиум', 'подарок',  # Russian
        'هدیه', 'پریمیوم', 'رایگان',  # Persian
    ]
    
    def __init__(self, client: TelegramClient, db_session, config_file: str = 'config/channels.json'):
        self.client = client
        self.db_session = db_session
        self.config_file = config_file
        self.discovered_channels = []
        self.joined_channels = []
        self.failed_channels = []
        self.load_config()
    
    def load_config(self):
        """Load channel list from config"""
        try:
            config_path = Path(self.config_file)
            
            if config_path.exists():
                with open(config_path, 'r') as f:
                    data = json.load(f)
                    self.discovered_channels = data.get('discovered', [])
                    self.joined_channels = data.get('joined', [])
                    self.failed_channels = data.get('failed', [])
            else:
                self._create_default_config()
                
        except Exception as e:
            logger.error(f"Error loading channel config: {e}")
    
    def _create_default_config(self):
        """Create default channel config"""
        config_path = Path(self.config_file)
        config_path.parent.mkdir(parents=True, exist_ok=True)
        
        default_config = {
            'discovered': [],
            'joined': self.KNOWN_CHANNELS,
            'failed': [],
            'last_discovery': None
        }
        
        with open(config_path, 'w') as f:
            json.dump(default_config, f, indent=2)
    
    def save_config(self):
        """Save channel list to config"""
        try:
            config_path = Path(self.config_file)
            config_path.parent.mkdir(parents=True, exist_ok=True)
            
            data = {
                'discovered': self.discovered_channels,
                'joined': self.joined_channels,
                'failed': self.failed_channels,
                'last_discovery': datetime.now().isoformat()
            }
            
            with open(config_path, 'w') as f:
                json.dump(data, f, indent=2)
                
        except Exception as e:
            logger.error(f"Error saving channel config: {e}")
    
    async def discover_channels_from_search(self, keyword: str, limit: int = 20) -> List[str]:
        """
        Discover channels using Telegram search
        
        Args:
            keyword: Search keyword
            limit: Maximum number of results
            
        Returns:
            List of channel usernames
        """
        discovered = []
        
        try:
            # Search for channels
            from telethon.tl.functions.contacts import SearchRequest
            
            result = await self.client(SearchRequest(
                q=keyword,
                limit=limit
            ))
            
            for chat in result.chats:
                if hasattr(chat, 'username') and chat.username:
                    channel_name = f"@{chat.username}"
                    
                    # Check if it's likely a giveaway channel
                    if self._is_giveaway_channel(chat):
                        discovered.append(channel_name)
                        logger.info(f"Discovered channel: {channel_name}")
            
        except Exception as e:
            logger.error(f"Error searching for '{keyword}': {e}")
        
        return discovered
    
    def _is_giveaway_channel(self, chat) -> bool:
        """Check if a channel is likely a giveaway channel"""
        try:
            # Check title
            if hasattr(chat, 'title'):
                title_lower = chat.title.lower()
                if any(kw in title_lower for kw in self.GIVEAWAY_KEYWORDS):
                    return True
            
            # Check username
            if hasattr(chat, 'username'):
                username_lower = chat.username.lower()
                if any(kw in username_lower for kw in ['gift', 'giveaway', 'premium', 'free']):
                    return True
            
            return False
            
        except Exception:
            return False
    
    async def discover_channels_from_aggregators(self) -> List[str]:
        """
        Discover channels from giveaway aggregator channels
        Join aggregator channels and extract mentioned channels
        """
        discovered = []
        
        aggregator_channels = [
            '@giveaway_list',
            '@telegram_channels',
            '@premium_list',
        ]
        
        for agg_channel in aggregator_channels:
            try:
                # Join aggregator channel
                await self.join_channel(agg_channel)
                
                # Get recent messages
                messages = await self.client.get_messages(agg_channel, limit=50)
                
                # Extract channel mentions
                for msg in messages:
                    if msg.text:
                        # Find @username mentions
                        mentions = re.findall(r'@(\w+)', msg.text)
                        for mention in mentions:
                            channel_name = f"@{mention}"
                            if channel_name not in discovered:
                                discovered.append(channel_name)
                
                logger.info(f"Found {len(discovered)} channels from {agg_channel}")
                
            except Exception as e:
                logger.error(f"Error processing aggregator {agg_channel}: {e}")
        
        return discovered
    
    async def join_channel(self, channel_username: str) -> bool:
        """
        Join a Telegram channel
        
        Args:
            channel_username: Channel username (e.g., @channel_name)
            
        Returns:
            bool: True if joined successfully
        """
        try:
            # Clean username
            channel_username = channel_username.strip()
            if not channel_username.startswith('@'):
                channel_username = f"@{channel_username}"
            
            # Check if already joined
            if channel_username in self.joined_channels:
                logger.debug(f"Already joined: {channel_username}")
                return True
            
            # Check if previously failed
            if channel_username in self.failed_channels:
                logger.debug(f"Previously failed: {channel_username}")
                return False
            
            # Try to get entity first (to verify it exists)
            entity = await self.client.get_entity(channel_username)
            
            # Try to join
            await self.client(JoinChannelRequest(entity))
            
            self.joined_channels.append(channel_username)
            self.save_config()
            
            logger.info(f"✅ Joined channel: {channel_username}")
            
            # Add small delay to avoid flood
            await asyncio.sleep(2)
            
            return True
            
        except UserAlreadyParticipantError:
            self.joined_channels.append(channel_username)
            self.save_config()
            logger.debug(f"Already participant: {channel_username}")
            return True
            
        except ChannelPrivateError:
            self.failed_channels.append(channel_username)
            self.save_config()
            logger.warning(f"Private channel: {channel_username}")
            return False
            
        except FloodWaitError as e:
            logger.error(f"FloodWait: need to wait {e.seconds}s before joining more channels")
            raise
            
        except Exception as e:
            self.failed_channels.append(channel_username)
            self.save_config()
            logger.error(f"Error joining {channel_username}: {e}")
            return False
    
    async def join_channels_batch(self, channels: List[str], delay: int = 5) -> Dict:
        """
        Join multiple channels with delay between each
        
        Args:
            channels: List of channel usernames
            delay: Delay in seconds between joins
            
        Returns:
            Dict with results
        """
        success = 0
        failed = 0
        
        for i, channel in enumerate(channels):
            try:
                result = await self.join_channel(channel)
                
                if result:
                    success += 1
                else:
                    failed += 1
                
                # Add delay between joins (except for last one)
                if i < len(channels) - 1:
                    logger.debug(f"Waiting {delay}s before next join...")
                    await asyncio.sleep(delay)
                    
            except FloodWaitError as e:
                logger.error(f"Rate limited. Stopping batch join. Wait {e.seconds}s")
                break
                
            except Exception as e:
                logger.error(f"Error in batch join: {e}")
                failed += 1
        
        return {
            'success': success,
            'failed': failed,
            'total': len(channels)
        }
    
    async def auto_discover_and_join(self, max_channels: int = 100) -> Dict:
        """
        Automatically discover and join giveaway channels
        
        Args:
            max_channels: Maximum number of channels to join
            
        Returns:
            Dict with discovery results
        """
        logger.info(f"🔍 Starting auto-discovery (max {max_channels} channels)...")
        
        all_discovered = set()
        
        # Step 1: Add known channels
        all_discovered.update(self.KNOWN_CHANNELS)
        logger.info(f"Added {len(self.KNOWN_CHANNELS)} known channels")
        
        # Step 2: Search for channels with keywords
        for keyword in self.GIVEAWAY_KEYWORDS[:5]:  # Use first 5 keywords
            try:
                channels = await self.discover_channels_from_search(keyword, limit=10)
                all_discovered.update(channels)
                logger.info(f"Found {len(channels)} channels for '{keyword}'")
                await asyncio.sleep(2)  # Rate limit protection
            except Exception as e:
                logger.error(f"Error searching for '{keyword}': {e}")
        
        # Step 3: Discover from aggregators
        try:
            agg_channels = await self.discover_channels_from_aggregators()
            all_discovered.update(agg_channels)
            logger.info(f"Found {len(agg_channels)} channels from aggregators")
        except Exception as e:
            logger.error(f"Error discovering from aggregators: {e}")
        
        # Step 4: Filter out already joined and failed
        to_join = [
            ch for ch in all_discovered
            if ch not in self.joined_channels and ch not in self.failed_channels
        ]
        
        # Limit to max_channels
        to_join = to_join[:max_channels]
        
        logger.info(f"📋 Found {len(to_join)} new channels to join")
        
        # Step 5: Join channels in batches
        if to_join:
            result = await self.join_channels_batch(to_join, delay=10)
            logger.info(f"✅ Joined {result['success']}/{result['total']} channels")
            return result
        else:
            logger.info("No new channels to join")
            return {'success': 0, 'failed': 0, 'total': 0}
    
    async def get_channel_info(self, channel_username: str) -> Optional[Dict]:
        """Get detailed info about a channel"""
        try:
            entity = await self.client.get_entity(channel_username)
            full = await self.client(GetFullChannelRequest(entity))
            
            return {
                'username': channel_username,
                'title': entity.title if hasattr(entity, 'title') else None,
                'members': full.full_chat.participants_count if hasattr(full.full_chat, 'participants_count') else 0,
                'description': full.full_chat.about if hasattr(full.full_chat, 'about') else None,
            }
            
        except Exception as e:
            logger.error(f"Error getting info for {channel_username}: {e}")
            return None
    
    def get_stats(self) -> Dict:
        """Get discovery statistics"""
        return {
            'discovered': len(self.discovered_channels),
            'joined': len(self.joined_channels),
            'failed': len(self.failed_channels),
            'active': len([ch for ch in self.joined_channels if ch not in self.failed_channels])
        }
