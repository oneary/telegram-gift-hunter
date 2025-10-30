import asyncio
import json
import logging
from typing import List, Dict, Optional
from datetime import datetime, timedelta
from pathlib import Path
import os
from telethon import TelegramClient
from telethon.errors import SessionPasswordNeededError, FloodWaitError, PhoneCodeInvalidError

logger = logging.getLogger(__name__)

class Account:
    def __init__(self, data: Dict):
        self.name = data.get('name', 'Unknown')
        self.phone = data.get('phone')
        self.api_id = data.get('api_id')
        self.api_hash = data.get('api_hash')
        self.session_file = data.get('session_file', f'sessions/{self.phone}.session')
        self.active = data.get('active', True)
        self.gifts_claimed = data.get('gifts_claimed', 0)
        self.gifts_attempted = data.get('gifts_attempted', 0)
        self.last_claim_at = data.get('last_claim_at')
        self.rate_limited_until = None
        self.banned = False
        self.client: Optional[TelegramClient] = None
        self.connected = False
        
    def success_rate(self) -> float:
        if self.gifts_attempted == 0:
            return 0.0
        return (self.gifts_claimed / self.gifts_attempted) * 100
    
    def is_available(self) -> bool:
        """Check if account is available for claiming"""
        if not self.active or self.banned:
            return False
        
        if self.rate_limited_until:
            if datetime.now() < self.rate_limited_until:
                return False
            else:
                self.rate_limited_until = None
        
        return self.connected
    
    async def connect(self):
        """Connect to Telegram"""
        try:
            if not self.api_id or not self.api_hash:
                logger.error(f"Account {self.name}: Missing API credentials")
                return False
            
            session_path = Path(self.session_file)
            session_path.parent.mkdir(parents=True, exist_ok=True)
            
            self.client = TelegramClient(str(session_path), self.api_id, self.api_hash)
            await self.client.connect()
            
            if not await self.client.is_user_authorized():
                logger.warning(f"Account {self.name} not authorized. Session file may be invalid.")
                self.active = False
                return False
            
            self.connected = True
            logger.info(f"Account {self.name} connected successfully")
            return True
            
        except Exception as e:
            logger.error(f"Account {self.name} connection failed: {e}")
            self.connected = False
            return False
    
    async def disconnect(self):
        """Disconnect from Telegram"""
        if self.client:
            await self.client.disconnect()
            self.connected = False
    
    def to_dict(self) -> Dict:
        return {
            'name': self.name,
            'phone': self.phone,
            'api_id': self.api_id,
            'api_hash': self.api_hash,
            'session_file': self.session_file,
            'active': self.active,
            'gifts_claimed': self.gifts_claimed,
            'gifts_attempted': self.gifts_attempted,
            'last_claim_at': self.last_claim_at,
            'success_rate': self.success_rate()
        }


class AccountManager:
    def __init__(self, config_file: str = 'config/accounts.json'):
        self.config_file = config_file
        self.accounts: List[Account] = []
        self.load_accounts()
    
    def load_accounts(self):
        """Load accounts from config file"""
        try:
            config_path = Path(self.config_file)
            
            if not config_path.exists():
                logger.warning(f"Account config not found: {self.config_file}")
                self._create_default_config()
                return
            
            with open(config_path, 'r') as f:
                data = json.load(f)
                
            for account_data in data.get('accounts', []):
                account = Account(account_data)
                self.accounts.append(account)
            
            logger.info(f"Loaded {len(self.accounts)} accounts from config")
            
        except Exception as e:
            logger.error(f"Error loading accounts: {e}")
            self._create_default_config()
    
    def _create_default_config(self):
        """Create default config file"""
        config_path = Path(self.config_file)
        config_path.parent.mkdir(parents=True, exist_ok=True)
        
        default_config = {
            "accounts": [
                {
                    "name": "Main Account",
                    "phone": "+1234567890",
                    "api_id": "YOUR_API_ID",
                    "api_hash": "YOUR_API_HASH",
                    "session_file": "sessions/main.session",
                    "active": True
                }
            ],
            "instructions": "Add your Telegram accounts here. Get API credentials from https://my.telegram.org"
        }
        
        with open(config_path, 'w') as f:
            json.dump(default_config, f, indent=2)
        
        logger.info(f"Created default config at {self.config_file}")
    
    def save_accounts(self):
        """Save accounts to config file"""
        try:
            config_path = Path(self.config_file)
            config_path.parent.mkdir(parents=True, exist_ok=True)
            
            data = {
                'accounts': [acc.to_dict() for acc in self.accounts]
            }
            
            with open(config_path, 'w') as f:
                json.dump(data, f, indent=2)
                
        except Exception as e:
            logger.error(f"Error saving accounts: {e}")
    
    async def connect_all(self):
        """Connect all accounts"""
        tasks = [account.connect() for account in self.accounts if account.active]
        results = await asyncio.gather(*tasks, return_exceptions=True)
        
        connected = sum(1 for r in results if r is True)
        logger.info(f"Connected {connected}/{len(self.accounts)} accounts")
        
        return connected
    
    async def disconnect_all(self):
        """Disconnect all accounts"""
        tasks = [account.disconnect() for account in self.accounts if account.connected]
        await asyncio.gather(*tasks, return_exceptions=True)
    
    def get_available_accounts(self) -> List[Account]:
        """Get all available accounts for claiming"""
        return [acc for acc in self.accounts if acc.is_available()]
    
    def get_best_account(self) -> Optional[Account]:
        """Get best performing available account"""
        available = self.get_available_accounts()
        
        if not available:
            return None
        
        return max(available, key=lambda acc: acc.success_rate())
    
    async def claim_with_all_accounts(self, gift_code: str, claimer) -> Dict:
        """
        Try to claim gift with ALL available accounts simultaneously
        
        Returns:
            Dict with results: {
                'success': bool,
                'claimed_by': List[str],
                'attempts': int,
                'errors': List[str]
            }
        """
        available = self.get_available_accounts()
        
        if not available:
            logger.warning("No available accounts for claiming")
            return {
                'success': False,
                'claimed_by': [],
                'attempts': 0,
                'errors': ['No available accounts']
            }
        
        logger.info(f"Attempting to claim with {len(available)} accounts: {gift_code}")
        
        # Create claim tasks for all accounts
        tasks = []
        for account in available:
            task = claimer.claim_gift(account, gift_code)
            tasks.append((account, task))
        
        # Execute all claims in parallel
        results = await asyncio.gather(*[task for _, task in tasks], return_exceptions=True)
        
        # Process results
        claimed_by = []
        errors = []
        
        for i, (account, result) in enumerate(zip(available, results)):
            account.gifts_attempted += 1
            
            if isinstance(result, Exception):
                error_msg = str(result)
                errors.append(f"{account.name}: {error_msg}")
                logger.error(f"Account {account.name} claim error: {error_msg}")
                
                # Handle rate limiting
                if 'flood' in error_msg.lower() or 'rate' in error_msg.lower():
                    account.rate_limited_until = datetime.now() + timedelta(hours=1)
                    logger.warning(f"Account {account.name} rate limited for 1 hour")
                
            elif result:
                account.gifts_claimed += 1
                account.last_claim_at = datetime.now().isoformat()
                claimed_by.append(account.name)
                logger.info(f"✅ Account {account.name} successfully claimed gift!")
        
        # Save updated stats
        self.save_accounts()
        
        return {
            'success': len(claimed_by) > 0,
            'claimed_by': claimed_by,
            'attempts': len(available),
            'errors': errors
        }
    
    def get_stats(self) -> Dict:
        """Get overall account statistics"""
        total_accounts = len(self.accounts)
        active_accounts = len([a for a in self.accounts if a.active])
        connected_accounts = len([a for a in self.accounts if a.connected])
        available_accounts = len(self.get_available_accounts())
        
        total_claimed = sum(a.gifts_claimed for a in self.accounts)
        total_attempted = sum(a.gifts_attempted for a in self.accounts)
        
        avg_success_rate = 0
        if total_attempted > 0:
            avg_success_rate = (total_claimed / total_attempted) * 100
        
        return {
            'total_accounts': total_accounts,
            'active_accounts': active_accounts,
            'connected_accounts': connected_accounts,
            'available_accounts': available_accounts,
            'total_claimed': total_claimed,
            'total_attempted': total_attempted,
            'avg_success_rate': avg_success_rate
        }
    
    async def health_check(self):
        """Check health of all accounts"""
        logger.info("Running account health check...")
        
        for account in self.accounts:
            if not account.active:
                continue
            
            if not account.connected:
                logger.warning(f"Account {account.name} disconnected, attempting reconnect...")
                await account.connect()
            
            # Clear old rate limits
            if account.rate_limited_until and datetime.now() >= account.rate_limited_until:
                account.rate_limited_until = None
                logger.info(f"Account {account.name} rate limit cleared")
        
        stats = self.get_stats()
        logger.info(f"Health check complete: {stats['available_accounts']}/{stats['total_accounts']} accounts available")
