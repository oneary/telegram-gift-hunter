"""
Vercel Edge Config Integration
Feature flags and dynamic configuration
"""
import os
import requests
from typing import Any, Optional
import json

class EdgeConfig:
    """Client for Vercel Edge Config"""
    
    def __init__(self):
        self.edge_config_id = os.getenv('EDGE_CONFIG')
        self.enabled = bool(self.edge_config_id)
        self._cache = {}
    
    def get(self, key: str, default: Any = None) -> Any:
        """Get a value from Edge Config with caching"""
        if not self.enabled:
            return default
        
        # Check cache first
        if key in self._cache:
            return self._cache[key]
        
        try:
            # Fetch from Edge Config
            url = f"https://edge-config.vercel.com/{self.edge_config_id}/item/{key}"
            response = requests.get(url, timeout=2)
            
            if response.status_code == 200:
                value = response.json()
                self._cache[key] = value
                return value
            else:
                return default
        except Exception as e:
            print(f"Edge Config error: {e}")
            return default
    
    def get_all(self) -> dict:
        """Get all Edge Config values"""
        if not self.enabled:
            return {}
        
        try:
            url = f"https://edge-config.vercel.com/{self.edge_config_id}/items"
            response = requests.get(url, timeout=2)
            
            if response.status_code == 200:
                return response.json()
            else:
                return {}
        except Exception as e:
            print(f"Edge Config error: {e}")
            return {}
    
    def is_feature_enabled(self, feature_name: str) -> bool:
        """Check if a feature flag is enabled"""
        return self.get(f'feature_{feature_name}', False)

# Global instance
edge_config = EdgeConfig()

# Feature flag helpers
def is_auto_claim_enabled() -> bool:
    """Check if auto-claiming is enabled"""
    return edge_config.is_feature_enabled('auto_claim')

def is_ai_detection_enabled() -> bool:
    """Check if AI-powered gift detection is enabled"""
    return edge_config.is_feature_enabled('ai_detection')

def get_max_gifts_per_channel() -> int:
    """Get max gifts to track per channel"""
    return edge_config.get('max_gifts_per_channel', 100)

def get_notification_settings() -> dict:
    """Get notification configuration"""
    return edge_config.get('notification_settings', {
        'enabled': True,
        'min_delay_seconds': 1,
        'max_delay_seconds': 5
    })
