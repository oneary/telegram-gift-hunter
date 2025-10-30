import asyncio
import logging
import time
import aiohttp
from typing import Optional, Dict
from datetime import datetime
from telethon import TelegramClient, functions
from telethon.errors import FloodWaitError, RPCError

logger = logging.getLogger(__name__)

class AutoClaimer:
    """
    Lightning-fast gift claiming engine
    Optimized for speed and success rate
    """
    
    def __init__(self, session):
        self.session = session  # Database session
        self.claim_history = []
        self.total_attempts = 0
        self.total_successes = 0
    
    async def claim_gift(self, account, gift_code: str) -> bool:
        """
        Claim gift with a specific account
        
        Args:
            account: Account object with Telegram client
            gift_code: Gift code to claim
            
        Returns:
            bool: True if claimed successfully, False otherwise
        """
        start_time = time.time()
        self.total_attempts += 1
        
        try:
            if not account.client or not account.connected:
                logger.error(f"Account {account.name} not connected")
                return False
            
            # Method 1: Try direct API call (fastest)
            success = await self._claim_via_api(account.client, gift_code)
            
            if success:
                elapsed = time.time() - start_time
                self.total_successes += 1
                self.claim_history.append({
                    'account': account.name,
                    'gift_code': gift_code,
                    'success': True,
                    'elapsed': elapsed,
                    'timestamp': datetime.now().isoformat()
                })
                logger.info(f"✅ Claimed gift in {elapsed:.3f}s with {account.name}")
                return True
            
            # Method 2: Try via gift link (fallback)
            success = await self._claim_via_link(account.client, gift_code)
            
            if success:
                elapsed = time.time() - start_time
                self.total_successes += 1
                self.claim_history.append({
                    'account': account.name,
                    'gift_code': gift_code,
                    'success': True,
                    'elapsed': elapsed,
                    'timestamp': datetime.now().isoformat()
                })
                logger.info(f"✅ Claimed gift in {elapsed:.3f}s with {account.name} (fallback)")
                return True
            
            elapsed = time.time() - start_time
            self.claim_history.append({
                'account': account.name,
                'gift_code': gift_code,
                'success': False,
                'elapsed': elapsed,
                'timestamp': datetime.now().isoformat()
            })
            logger.warning(f"❌ Failed to claim gift with {account.name} ({elapsed:.3f}s)")
            return False
            
        except FloodWaitError as e:
            logger.error(f"FloodWait error for {account.name}: wait {e.seconds}s")
            raise  # Re-raise to handle in account manager
            
        except Exception as e:
            elapsed = time.time() - start_time
            logger.error(f"Error claiming with {account.name}: {e} ({elapsed:.3f}s)")
            return False
    
    async def _claim_via_api(self, client: TelegramClient, gift_code: str) -> bool:
        """
        Claim gift using direct Telegram API
        This is the fastest method
        """
        try:
            # Try to resolve gift link
            gift_url = f"https://t.me/giftcode/{gift_code}"
            
            # Use resolveUrl to get gift info
            result = await client(functions.messages.CheckGiftCodeRequest(slug=gift_code))
            
            if result:
                # Try to apply the gift
                apply_result = await client(functions.payments.ApplyGiftCodeRequest(slug=gift_code))
                
                if apply_result:
                    logger.info(f"Gift claimed via API: {gift_code}")
                    return True
            
            return False
            
        except RPCError as e:
            error_msg = str(e)
            
            if 'GIFT_SLUG_EXPIRED' in error_msg:
                logger.debug(f"Gift expired: {gift_code}")
            elif 'GIFT_SLUG_INVALID' in error_msg:
                logger.debug(f"Gift invalid: {gift_code}")
            elif 'GIFT_ALREADY_USED' in error_msg:
                logger.debug(f"Gift already used: {gift_code}")
            else:
                logger.debug(f"API claim failed: {error_msg}")
            
            return False
            
        except Exception as e:
            logger.debug(f"API claim exception: {e}")
            return False
    
    async def _claim_via_link(self, client: TelegramClient, gift_code: str) -> bool:
        """
        Claim gift by opening the gift link
        Fallback method if API doesn't work
        """
        try:
            gift_url = f"https://t.me/giftcode/{gift_code}"
            
            # Try to get entity from link
            result = await client.get_entity(gift_url)
            
            if result:
                logger.info(f"Gift claimed via link: {gift_code}")
                return True
            
            return False
            
        except Exception as e:
            logger.debug(f"Link claim failed: {e}")
            return False
    
    async def claim_with_retry(self, account, gift_code: str, max_retries: int = 3) -> bool:
        """
        Claim gift with automatic retry on failure
        
        Args:
            account: Account to use
            gift_code: Gift code to claim
            max_retries: Maximum number of retry attempts
            
        Returns:
            bool: True if claimed successfully
        """
        for attempt in range(max_retries):
            try:
                success = await self.claim_gift(account, gift_code)
                
                if success:
                    return True
                
                if attempt < max_retries - 1:
                    # Exponential backoff
                    wait_time = 0.5 * (2 ** attempt)
                    logger.debug(f"Retry {attempt + 1}/{max_retries} after {wait_time}s")
                    await asyncio.sleep(wait_time)
                    
            except FloodWaitError as e:
                logger.warning(f"Rate limited, cannot retry")
                raise
                
            except Exception as e:
                logger.error(f"Retry {attempt + 1} failed: {e}")
                
                if attempt < max_retries - 1:
                    await asyncio.sleep(0.5)
        
        return False
    
    def get_stats(self) -> Dict:
        """Get claiming statistics"""
        success_rate = 0
        if self.total_attempts > 0:
            success_rate = (self.total_successes / self.total_attempts) * 100
        
        avg_time = 0
        if self.claim_history:
            successful_claims = [c for c in self.claim_history if c['success']]
            if successful_claims:
                avg_time = sum(c['elapsed'] for c in successful_claims) / len(successful_claims)
        
        recent_claims = self.claim_history[-10:]  # Last 10 claims
        
        return {
            'total_attempts': self.total_attempts,
            'total_successes': self.total_successes,
            'success_rate': success_rate,
            'avg_claim_time': avg_time,
            'recent_claims': recent_claims
        }
    
    async def validate_before_claim(self, gift_code: str) -> Dict:
        """
        Validate gift before attempting to claim
        Saves time by not claiming expired/invalid gifts
        
        Returns:
            Dict with validation results
        """
        try:
            gift_url = f"https://t.me/giftcode/{gift_code}"
            
            # Quick HTTP check
            async with aiohttp.ClientSession() as session:
                try:
                    async with session.get(gift_url, timeout=aiohttp.ClientTimeout(total=3)) as response:
                        if response.status == 200:
                            html = await response.text()
                            
                            # Check for common error messages
                            if 'already been used' in html.lower():
                                return {
                                    'valid': False,
                                    'reason': 'Already claimed by maximum users',
                                    'should_try': False
                                }
                            
                            if 'expired' in html.lower():
                                return {
                                    'valid': False,
                                    'reason': 'Gift expired',
                                    'should_try': False
                                }
                            
                            if 'invalid' in html.lower():
                                return {
                                    'valid': False,
                                    'reason': 'Invalid gift code',
                                    'should_try': False
                                }
                            
                            # Looks potentially valid
                            return {
                                'valid': True,
                                'reason': 'Passed initial checks',
                                'should_try': True
                            }
                        else:
                            return {
                                'valid': False,
                                'reason': f'HTTP {response.status}',
                                'should_try': False
                            }
                            
                except asyncio.TimeoutError:
                    # Timeout might mean it's loading gift details (could be valid)
                    return {
                        'valid': True,
                        'reason': 'Timeout (might be valid)',
                        'should_try': True
                    }
                    
        except Exception as e:
            logger.debug(f"Validation error: {e}")
            # On error, assume it might be valid
            return {
                'valid': True,
                'reason': f'Validation error: {e}',
                'should_try': True
            }


class ClaimCoordinator:
    """
    Coordinates claiming across multiple accounts
    Optimizes for maximum success rate
    """
    
    def __init__(self, account_manager, auto_claimer, db_session):
        self.account_manager = account_manager
        self.auto_claimer = auto_claimer
        self.db_session = db_session
    
    async def claim_gift_optimized(self, gift_code: str, gift_data: Dict) -> Dict:
        """
        Coordinate gift claiming across all accounts
        Uses intelligent strategies to maximize success
        
        Returns:
            Dict with claiming results
        """
        start_time = time.time()
        
        # Step 1: Quick validation
        validation = await self.auto_claimer.validate_before_claim(gift_code)
        
        if not validation['should_try']:
            logger.info(f"Skipping gift {gift_code}: {validation['reason']}")
            return {
                'success': False,
                'reason': validation['reason'],
                'elapsed': time.time() - start_time
            }
        
        # Step 2: Get available accounts
        available_accounts = self.account_manager.get_available_accounts()
        
        if not available_accounts:
            logger.warning("No available accounts for claiming")
            return {
                'success': False,
                'reason': 'No available accounts',
                'elapsed': time.time() - start_time
            }
        
        # Step 3: Claim with all accounts in parallel
        logger.info(f"🎯 Claiming gift {gift_code} with {len(available_accounts)} accounts...")
        
        result = await self.account_manager.claim_with_all_accounts(
            gift_code,
            self.auto_claimer
        )
        
        result['elapsed'] = time.time() - start_time
        
        if result['success']:
            logger.info(f"🎉 Successfully claimed by: {', '.join(result['claimed_by'])} in {result['elapsed']:.2f}s")
        else:
            logger.warning(f"❌ All {result['attempts']} accounts failed to claim")
        
        return result
