import re
from typing import Optional, List, Dict

class GiftDetector:
    """Detects various types of Telegram gift codes and links"""
    
    PATTERNS = {
        'premium_gift': r't\.me/giftcode/([a-zA-Z0-9_-]+)',
        'gift_link': r't\.me/(?:premium_)?gift/([a-zA-Z0-9_-]+)',
        'tg_link': r'tg://(?:premium_)?gift[/?]([a-zA-Z0-9_-]+)',
        'raw_code': r'\b([A-Z0-9]{16,32})\b',
    }
    
    KEYWORDS = [
        'gift', 'premium', 'giveaway', 'free premium',
        'подарок', 'премиум', 'розыгрыш',
        'هدیه', 'پریمیوم', 'رایگان'
    ]
    
    @classmethod
    def detect_gift(cls, text: str) -> Optional[Dict[str, str]]:
        """
        Detect gift codes in text message
        Returns dict with 'code' and 'type' if found, None otherwise
        """
        if not text:
            return None
        
        text_lower = text.lower()
        has_keyword = any(keyword in text_lower for keyword in cls.KEYWORDS)
        
        for gift_type, pattern in cls.PATTERNS.items():
            matches = re.findall(pattern, text, re.IGNORECASE)
            if matches:
                return {
                    'code': matches[0],
                    'type': gift_type,
                    'full_match': text
                }
        
        if has_keyword and 't.me/' in text_lower:
            return {
                'code': text.strip(),
                'type': 'potential_gift',
                'full_match': text
            }
        
        return None
    
    @classmethod
    def extract_all_gifts(cls, text: str) -> List[Dict[str, str]]:
        """Extract all potential gift codes from text"""
        gifts = []
        
        for gift_type, pattern in cls.PATTERNS.items():
            matches = re.findall(pattern, text, re.IGNORECASE)
            for match in matches:
                gifts.append({
                    'code': match,
                    'type': gift_type
                })
        
        return gifts
    
    @classmethod
    def is_likely_gift_message(cls, text: str) -> bool:
        """Quick check if message likely contains a gift"""
        if not text:
            return False
        
        text_lower = text.lower()
        has_keyword = any(keyword in text_lower for keyword in cls.KEYWORDS)
        has_link = 't.me/' in text_lower or 'tg://' in text_lower
        
        return has_keyword and has_link
