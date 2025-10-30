#!/usr/bin/env python3
"""
Production Readiness Checker
Validates all requirements and configuration before running bot
"""

import os
import sys
import json
from pathlib import Path

# Colors for output
class Colors:
    GREEN = '\033[92m'
    RED = '\033[91m'
    YELLOW = '\033[93m'
    BLUE = '\033[94m'
    ENDC = '\033[0m'
    BOLD = '\033[1m'

def print_status(message, status='INFO'):
    """Print colored status message"""
    colors = {
        'PASS': Colors.GREEN + '✅',
        'FAIL': Colors.RED + '❌',
        'WARN': Colors.YELLOW + '⚠️ ',
        'INFO': Colors.BLUE + 'ℹ️ '
    }
    symbol = colors.get(status, Colors.BLUE + 'ℹ️ ')
    print(f"{symbol} {message}{Colors.ENDC}")

def check_python_version():
    """Check Python version"""
    version = sys.version_info
    if version.major >= 3 and version.minor >= 8:
        print_status(f"Python version {version.major}.{version.minor} ✓", "PASS")
        return True
    else:
        print_status(f"Python {version.major}.{version.minor} found, need 3.8+", "FAIL")
        return False

def check_dependencies():
    """Check if all dependencies are installed"""
    required = [
        'telegram',
        'telethon',
        'sqlalchemy',
        'flask',
        'aiohttp',
        'dotenv'
    ]
    
    missing = []
    for module in required:
        try:
            __import__(module)
        except ImportError:
            missing.append(module)
    
    if not missing:
        print_status(f"All {len(required)} dependencies installed ✓", "PASS")
        return True
    else:
        print_status(f"Missing dependencies: {', '.join(missing)}", "FAIL")
        print_status("Run: pip install -r requirements.txt", "INFO")
        return False

def check_env_file():
    """Check .env file configuration"""
    if not os.path.exists('.env'):
        print_status(".env file not found", "FAIL")
        return False
    
    required_vars = [
        'TELEGRAM_BOT_TOKEN',
        'TELEGRAM_API_ID',
        'TELEGRAM_API_HASH'
    ]
    
    from dotenv import load_dotenv
    load_dotenv()
    
    missing = []
    placeholder = []
    
    for var in required_vars:
        value = os.getenv(var)
        if not value:
            missing.append(var)
        elif 'YOUR_' in value.upper():
            placeholder.append(var)
    
    if missing:
        print_status(f"Missing env vars: {', '.join(missing)}", "FAIL")
        return False
    
    if placeholder:
        print_status(f"Placeholder values in: {', '.join(placeholder)}", "WARN")
        print_status("Update .env with real values", "INFO")
        return False
    
    print_status("Environment variables configured ✓", "PASS")
    return True

def check_directories():
    """Check required directories exist"""
    required_dirs = ['sessions', 'config', 'logs', 'bot', 'web', 'database']
    
    missing = []
    for dir_name in required_dirs:
        if not os.path.isdir(dir_name):
            missing.append(dir_name)
            os.makedirs(dir_name, exist_ok=True)
    
    if missing:
        print_status(f"Created missing directories: {', '.join(missing)}", "PASS")
    else:
        print_status("All directories exist ✓", "PASS")
    
    return True

def check_config_files():
    """Check configuration files"""
    issues = []
    
    # Check accounts.json
    if os.path.exists('config/accounts.json'):
        try:
            with open('config/accounts.json', 'r') as f:
                data = json.load(f)
                accounts = data.get('accounts', [])
                
                active_accounts = [a for a in accounts if a.get('active')]
                if not active_accounts:
                    issues.append("No active accounts in accounts.json")
                
                for acc in active_accounts:
                    if 'YOUR_API' in str(acc.get('api_id', '')) or 'YOUR_API' in str(acc.get('api_hash', '')):
                        issues.append(f"Account '{acc.get('name')}' has placeholder credentials")
        except Exception as e:
            issues.append(f"Error reading accounts.json: {e}")
    else:
        issues.append("accounts.json not found")
    
    # Check channels.json
    if os.path.exists('config/channels.json'):
        try:
            with open('config/channels.json', 'r') as f:
                data = json.load(f)
                if not data.get('joined'):
                    issues.append("No channels in channels.json (will auto-discover)")
        except Exception as e:
            issues.append(f"Error reading channels.json: {e}")
    
    if issues:
        for issue in issues:
            print_status(issue, "WARN")
        return True  # Warnings, not failures
    else:
        print_status("Configuration files valid ✓", "PASS")
        return True

def check_database():
    """Check database can be initialized"""
    try:
        sys.path.insert(0, os.path.dirname(__file__))
        from database.models import init_db
        
        session, engine = init_db('sqlite:///test_check.db')
        session.close()
        
        if os.path.exists('test_check.db'):
            os.remove('test_check.db')
        
        print_status("Database initialization works ✓", "PASS")
        return True
    except Exception as e:
        print_status(f"Database check failed: {e}", "FAIL")
        return False

def check_bot_modules():
    """Check all bot modules can be imported"""
    modules = [
        'bot.gift_detector',
        'bot.account_manager',
        'bot.auto_claimer',
        'bot.channel_discovery',
        'bot.notifier',
        'bot.channel_scorer',
        'database.models'
    ]
    
    failed = []
    for module in modules:
        try:
            __import__(module)
        except Exception as e:
            failed.append(f"{module}: {str(e)[:50]}")
    
    if failed:
        print_status("Some modules failed to import:", "FAIL")
        for error in failed:
            print(f"  - {error}")
        return False
    else:
        print_status(f"All {len(modules)} modules import successfully ✓", "PASS")
        return True

def check_bot_token():
    """Validate bot token format"""
    from dotenv import load_dotenv
    load_dotenv()
    
    token = os.getenv('TELEGRAM_BOT_TOKEN')
    if not token:
        print_status("Bot token not set", "FAIL")
        return False
    
    # Basic format validation: should be like "123456:ABC-DEF..."
    if ':' in token and len(token) > 20:
        print_status("Bot token format looks valid ✓", "PASS")
        return True
    else:
        print_status("Bot token format looks invalid", "FAIL")
        return False

def check_permissions():
    """Check file permissions"""
    issues = []
    
    # Check if scripts are executable
    scripts = ['start_advanced.sh', 'start_all.sh', 'setup.sh']
    for script in scripts:
        if os.path.exists(script):
            if not os.access(script, os.X_OK):
                issues.append(f"{script} not executable")
    
    if issues:
        print_status(f"Permission issues: {', '.join(issues)}", "WARN")
        print_status("Run: chmod +x *.sh", "INFO")
    else:
        print_status("Script permissions OK ✓", "PASS")
    
    return True

def estimate_resources():
    """Estimate resource requirements"""
    print_status("Resource Estimates:", "INFO")
    print(f"  • RAM: ~200-500 MB per bot instance")
    print(f"  • CPU: 1-2 cores recommended")
    print(f"  • Storage: ~100 MB + database growth")
    print(f"  • Network: ~50-200 MB/day")
    return True

def run_all_checks():
    """Run all checks and return overall status"""
    print(f"\n{Colors.BOLD}{'='*60}{Colors.ENDC}")
    print(f"{Colors.BOLD}🔍 PRODUCTION READINESS CHECK{Colors.ENDC}")
    print(f"{Colors.BOLD}{'='*60}{Colors.ENDC}\n")
    
    checks = [
        ("Python Version", check_python_version),
        ("Dependencies", check_dependencies),
        ("Environment Variables", check_env_file),
        ("Directories", check_directories),
        ("Configuration Files", check_config_files),
        ("Database", check_database),
        ("Bot Modules", check_bot_modules),
        ("Bot Token", check_bot_token),
        ("Permissions", check_permissions),
    ]
    
    results = []
    for name, check_func in checks:
        print(f"\n{Colors.BOLD}Checking {name}...{Colors.ENDC}")
        try:
            result = check_func()
            results.append(result)
        except Exception as e:
            print_status(f"Check failed with error: {e}", "FAIL")
            results.append(False)
    
    # Resource estimates (informational only)
    print(f"\n{Colors.BOLD}Resource Requirements:{Colors.ENDC}")
    estimate_resources()
    
    # Summary
    print(f"\n{Colors.BOLD}{'='*60}{Colors.ENDC}")
    print(f"{Colors.BOLD}SUMMARY{Colors.ENDC}")
    print(f"{Colors.BOLD}{'='*60}{Colors.ENDC}")
    
    passed = sum(results)
    total = len(results)
    
    print(f"Checks passed: {passed}/{total}")
    
    if all(results):
        print(f"\n{Colors.GREEN}{Colors.BOLD}✅ ALL CHECKS PASSED!{Colors.ENDC}")
        print(f"\n{Colors.GREEN}Bot is ready to run!{Colors.ENDC}")
        print(f"Start with: {Colors.BOLD}bash start_advanced.sh{Colors.ENDC}\n")
        return True
    else:
        print(f"\n{Colors.RED}{Colors.BOLD}❌ SOME CHECKS FAILED{Colors.ENDC}")
        print(f"\n{Colors.RED}Please fix the issues above before running the bot.{Colors.ENDC}\n")
        return False

if __name__ == '__main__':
    success = run_all_checks()
    sys.exit(0 if success else 1)
