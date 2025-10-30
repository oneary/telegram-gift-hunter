"""
Vercel Integration Module
Provides utilities for using Vercel services in the telegram bot
"""
import os
from typing import Optional

def get_database_url() -> str:
    """
    Get database URL with fallback logic
    Priority: Vercel Postgres > Custom DB > SQLite
    """
    # Check for Vercel Postgres (via Neon)
    postgres_url = os.getenv('POSTGRES_URL')
    if postgres_url:
        return postgres_url
    
    # Check for custom DATABASE_URL
    custom_url = os.getenv('DATABASE_URL')
    if custom_url:
        return custom_url
    
    # Fallback to SQLite for local development
    return 'sqlite:///gifts.db'


def is_vercel_environment() -> bool:
    """Check if running on Vercel"""
    return os.getenv('VERCEL') == '1'


def get_vercel_url() -> Optional[str]:
    """Get the Vercel deployment URL"""
    return os.getenv('VERCEL_URL')


def get_environment() -> str:
    """Get current environment (production/preview/development)"""
    if is_vercel_environment():
        env = os.getenv('VERCEL_ENV', 'production')
        return env
    return 'development'
