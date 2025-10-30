#!/usr/bin/env python3
"""
Bot Health Monitor
Checks bot status and provides real-time statistics
"""

import os
import sys
import time
from datetime import datetime, timedelta
from pathlib import Path

sys.path.insert(0, os.path.dirname(__file__))

def clear_screen():
    """Clear terminal screen"""
    os.system('cls' if os.name == 'nt' else 'clear')

def print_header():
    """Print monitor header"""
    print("=" * 70)
    print("🤖 TELEGRAM GIFT HUNTER BOT - HEALTH MONITOR")
    print("=" * 70)
    print(f"Time: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    print("-" * 70)

def check_bot_running():
    """Check if bot process is running"""
    try:
        # Check for bot process
        result = os.popen("pgrep -f 'main_advanced.py'").read()
        if result.strip():
            print("✅ Bot Status: RUNNING")
            return True
        else:
            print("❌ Bot Status: STOPPED")
            return False
    except Exception as e:
        print(f"⚠️  Bot Status: UNKNOWN ({e})")
        return False

def check_database():
    """Check database statistics"""
    try:
        from database.models import init_db, Gift, MonitoredChannel
        from dotenv import load_dotenv
        load_dotenv()
        
        session, engine = init_db()
        
        # Gift statistics
        total_gifts = session.query(Gift).count()
        claimed_gifts = session.query(Gift).filter_by(claimed=True).count()
        unclaimed_gifts = total_gifts - claimed_gifts
        
        # Recent gifts (last 24 hours)
        yesterday = datetime.now() - timedelta(days=1)
        recent_gifts = session.query(Gift).filter(Gift.discovered_at >= yesterday).count()
        recent_claimed = session.query(Gift).filter(
            Gift.discovered_at >= yesterday,
            Gift.claimed == True
        ).count()
        
        # Channel statistics
        total_channels = session.query(MonitoredChannel).count()
        active_channels = session.query(MonitoredChannel).filter_by(active=True).count()
        
        print("\n📊 DATABASE STATISTICS")
        print(f"  • Total Gifts Found: {total_gifts}")
        print(f"  • Claimed: {claimed_gifts} ({(claimed_gifts/max(total_gifts,1)*100):.1f}%)")
        print(f"  • Unclaimed: {unclaimed_gifts}")
        print(f"\n  • Last 24h: {recent_gifts} found, {recent_claimed} claimed")
        print(f"\n  • Channels Monitored: {active_channels}/{total_channels}")
        
        session.close()
        return True
        
    except Exception as e:
        print(f"\n⚠️  Database Error: {e}")
        return False

def check_config():
    """Check configuration status"""
    try:
        import json
        
        print("\n⚙️  CONFIGURATION")
        
        # Check accounts
        if os.path.exists('config/accounts.json'):
            with open('config/accounts.json', 'r') as f:
                data = json.load(f)
                accounts = data.get('accounts', [])
                active = len([a for a in accounts if a.get('active')])
                print(f"  • Accounts: {active} active, {len(accounts)} total")
        else:
            print("  • Accounts: config/accounts.json not found")
        
        # Check channels
        if os.path.exists('config/channels.json'):
            with open('config/channels.json', 'r') as f:
                data = json.load(f)
                joined = len(data.get('joined', []))
                print(f"  • Channels: {joined} joined")
        else:
            print("  • Channels: config/channels.json not found")
        
        # Check logs
        if os.path.exists('logs'):
            log_files = list(Path('logs').glob('*.log'))
            print(f"  • Log Files: {len(log_files)}")
        
        return True
        
    except Exception as e:
        print(f"\n⚠️  Config Error: {e}")
        return False

def check_disk_space():
    """Check available disk space"""
    try:
        import shutil
        
        total, used, free = shutil.disk_usage("/")
        
        print("\n💾 DISK SPACE")
        print(f"  • Total: {total // (2**30)} GB")
        print(f"  • Used: {used // (2**30)} GB")
        print(f"  • Free: {free // (2**30)} GB ({free/total*100:.1f}%)")
        
        if free < 1 * (2**30):  # Less than 1 GB
            print("  ⚠️  WARNING: Low disk space!")
        
        return True
        
    except Exception as e:
        print(f"\n⚠️  Disk check failed: {e}")
        return False

def check_network():
    """Check network connectivity"""
    try:
        import urllib.request
        
        print("\n🌐 NETWORK")
        
        # Test connectivity to Telegram
        try:
            urllib.request.urlopen('https://api.telegram.org', timeout=5)
            print("  • Telegram API: ✅ Reachable")
        except:
            print("  • Telegram API: ❌ Unreachable")
        
        return True
        
    except Exception as e:
        print(f"\n⚠️  Network check failed: {e}")
        return False

def show_recent_activity():
    """Show recent bot activity"""
    try:
        from database.models import init_db, Gift
        from dotenv import load_dotenv
        load_dotenv()
        
        session, engine = init_db()
        
        # Get 5 most recent gifts
        recent = session.query(Gift).order_by(Gift.discovered_at.desc()).limit(5).all()
        
        if recent:
            print("\n🎁 RECENT ACTIVITY (Last 5 Gifts)")
            for gift in recent:
                status = "✅" if gift.claimed else "⏳"
                time_ago = datetime.now() - gift.discovered_at
                
                if time_ago.days > 0:
                    time_str = f"{time_ago.days}d ago"
                elif time_ago.seconds > 3600:
                    time_str = f"{time_ago.seconds // 3600}h ago"
                elif time_ago.seconds > 60:
                    time_str = f"{time_ago.seconds // 60}m ago"
                else:
                    time_str = "just now"
                
                print(f"  {status} {gift.gift_type} from {gift.source_chat_name or 'Unknown'} ({time_str})")
        else:
            print("\n🎁 RECENT ACTIVITY")
            print("  No gifts found yet")
        
        session.close()
        return True
        
    except Exception as e:
        print(f"\n⚠️  Activity check failed: {e}")
        return False

def run_monitor(continuous=False):
    """Run health monitor"""
    while True:
        clear_screen()
        print_header()
        
        checks = [
            check_bot_running,
            check_database,
            check_config,
            check_disk_space,
            check_network,
            show_recent_activity
        ]
        
        for check in checks:
            try:
                check()
            except Exception as e:
                print(f"Error in check: {e}")
        
        print("\n" + "-" * 70)
        
        if continuous:
            print("Press Ctrl+C to stop monitoring")
            print("Refreshing in 30 seconds...")
            try:
                time.sleep(30)
            except KeyboardInterrupt:
                print("\n\nMonitoring stopped.")
                break
        else:
            print("\nRun with --continuous for live monitoring")
            break

if __name__ == '__main__':
    continuous = '--continuous' in sys.argv or '-c' in sys.argv
    run_monitor(continuous)
