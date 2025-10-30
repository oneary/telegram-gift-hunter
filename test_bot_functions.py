#!/usr/bin/env python3
"""
Comprehensive Test Suite for Telegram Gift Bot
Tests all bot functions and components
"""
import os
import sys
sys.path.append(os.path.dirname(__file__))

from bot.gift_detector import GiftDetector
from database.models import init_db, Gift, MonitoredChannel
from datetime import datetime

def test_gift_detector():
    """Test gift detection patterns"""
    print("=" * 60)
    print("TEST 1: Gift Detector")
    print("=" * 60)
    
    test_messages = [
        {
            'text': 'Free premium gift! t.me/giftcode/ABCD1234EFGH5678',
            'expected': True,
            'type': 'premium_gift'
        },
        {
            'text': 'Check this premium gift: t.me/premium_gift/XYZ789ABC123',
            'expected': True,
            'type': 'gift_link'
        },
        {
            'text': 'Giveaway! Use this: ABCD1234EFGH5678IJKL',
            'expected': True,
            'type': 'raw_code'
        },
        {
            'text': 'Regular message without gifts',
            'expected': False,
            'type': None
        },
        {
            'text': 'هدیه رایگان t.me/giftcode/TEST12345678',
            'expected': True,
            'type': 'premium_gift'
        }
    ]
    
    passed = 0
    failed = 0
    
    for i, test in enumerate(test_messages, 1):
        result = GiftDetector.detect_gift(test['text'])
        is_detected = result is not None
        
        if is_detected == test['expected']:
            status = "✅ PASS"
            passed += 1
            if result:
                print(f"{status} Test {i}: Detected {result['type']} - Code: {result['code'][:30]}")
            else:
                print(f"{status} Test {i}: Correctly identified no gift")
        else:
            status = "❌ FAIL"
            failed += 1
            print(f"{status} Test {i}: Expected {test['expected']}, got {is_detected}")
    
    print(f"\n📊 Results: {passed} passed, {failed} failed\n")
    return failed == 0

def test_database():
    """Test database operations"""
    print("=" * 60)
    print("TEST 2: Database Operations")
    print("=" * 60)
    
    try:
        session, engine = init_db()
        print("✅ Database connection successful")
        
        # Test Gift table
        gift_count = session.query(Gift).count()
        print(f"✅ Gift table accessible - {gift_count} gifts in database")
        
        # Test MonitoredChannel table
        channel_count = session.query(MonitoredChannel).count()
        print(f"✅ MonitoredChannel table accessible - {channel_count} channels monitored")
        
        # Test inserting a test gift
        test_gift = Gift(
            gift_code='TEST_GIFT_CODE_12345678',
            gift_type='test_gift',
            source_chat_id='test_chat',
            source_chat_name='Test Chat',
            message_id=1,
            message_text='Test gift message'
        )
        session.add(test_gift)
        session.commit()
        print("✅ Test gift inserted successfully")
        
        # Verify retrieval
        retrieved = session.query(Gift).filter_by(gift_code='TEST_GIFT_CODE_12345678').first()
        if retrieved:
            print(f"✅ Test gift retrieved - Type: {retrieved.gift_type}")
            session.delete(retrieved)
            session.commit()
            print("✅ Test gift cleaned up")
        else:
            print("❌ Failed to retrieve test gift")
            return False
        
        print("\n📊 All database tests passed!\n")
        return True
        
    except Exception as e:
        print(f"❌ Database test failed: {e}")
        return False

def test_bot_info():
    """Display bot information and current status"""
    print("=" * 60)
    print("TEST 3: Bot Status & Information")
    print("=" * 60)
    
    try:
        session, engine = init_db()
        
        total_gifts = session.query(Gift).count()
        claimed_gifts = session.query(Gift).filter_by(claimed=True).count()
        unclaimed_gifts = total_gifts - claimed_gifts
        active_channels = session.query(MonitoredChannel).filter_by(active=True).count()
        total_channels = session.query(MonitoredChannel).count()
        
        print(f"🎁 Total Gifts Found: {total_gifts}")
        print(f"✅ Claimed Gifts: {claimed_gifts}")
        print(f"⏳ Unclaimed Gifts: {unclaimed_gifts}")
        print(f"📺 Active Channels: {active_channels} / {total_channels}")
        
        # Show recent gifts
        recent_gifts = session.query(Gift).order_by(Gift.discovered_at.desc()).limit(5).all()
        if recent_gifts:
            print(f"\n🎁 Recent Gifts:")
            for gift in recent_gifts:
                status = "✅" if gift.claimed else "⏳"
                print(f"  {status} {gift.gift_type} - {gift.source_chat_name} - {gift.discovered_at.strftime('%Y-%m-%d %H:%M')}")
        else:
            print("\n⚠️  No gifts in database yet")
        
        # Show monitored channels
        channels = session.query(MonitoredChannel).all()
        if channels:
            print(f"\n📺 Monitored Channels:")
            for channel in channels:
                status = "✅ Active" if channel.active else "⏹ Inactive"
                print(f"  {status} - {channel.chat_name} (ID: {channel.chat_id}) - {channel.gifts_found} gifts")
        else:
            print("\n⚠️  No channels monitored yet")
        
        print("\n📊 Bot status check complete!\n")
        return True
        
    except Exception as e:
        print(f"❌ Status check failed: {e}")
        return False

def test_bot_configuration():
    """Test bot configuration and environment"""
    print("=" * 60)
    print("TEST 4: Configuration & Environment")
    print("=" * 60)
    
    from dotenv import load_dotenv
    load_dotenv()
    
    checks = []
    
    # Check bot token
    bot_token = os.getenv('TELEGRAM_BOT_TOKEN')
    if bot_token and len(bot_token) > 20:
        print(f"✅ TELEGRAM_BOT_TOKEN configured (length: {len(bot_token)})")
        checks.append(True)
    else:
        print("❌ TELEGRAM_BOT_TOKEN missing or invalid")
        checks.append(False)
    
    # Check database URL
    db_url = os.getenv('DATABASE_URL', 'sqlite:///gifts.db')
    print(f"✅ DATABASE_URL: {db_url}")
    checks.append(True)
    
    # Check optional settings
    auto_claim = os.getenv('AUTO_CLAIM', 'false')
    auto_discover = os.getenv('AUTO_DISCOVER_CHANNELS', 'false')
    print(f"ℹ️  AUTO_CLAIM: {auto_claim}")
    print(f"ℹ️  AUTO_DISCOVER_CHANNELS: {auto_discover}")
    
    # Check if bot is running
    try:
        with open('/home/zarnikhiaryan78/web_app.pid', 'r') as f:
            pid = f.read().strip()
            print(f"✅ Bot running with PID: {pid}")
            checks.append(True)
    except:
        print("❌ Bot PID file not found")
        checks.append(False)
    
    print(f"\n📊 Configuration: {sum(checks)}/{len(checks)} checks passed\n")
    return all(checks)

def manual_test_instructions():
    """Print manual testing instructions"""
    print("=" * 60)
    print("MANUAL TESTING INSTRUCTIONS")
    print("=" * 60)
    print("""
To manually test the bot in Telegram:

1️⃣  Find your bot: @YourBotUsername

2️⃣  Test commands:
   • Send: /start
     Expected: Welcome message with command list
   
   • Send: /stats
     Expected: Statistics (gifts found, channels monitored)
   
   • Send: /list_gifts
     Expected: List of recent gifts (or "No gifts found")
   
   • Send: /channels
     Expected: List of monitored channels

3️⃣  Test gift detection:
   • Send a message with a gift code pattern:
     "Check this gift: t.me/giftcode/ABCD1234EFGH5678"
   • Expected: Bot should detect and save the gift

4️⃣  Test channel monitoring:
   • Add bot to a channel/group
   • Send: /monitor
     Expected: Confirmation message
   • Send a gift code in the channel
     Expected: Bot detects and saves it

5️⃣  Check logs for any errors:
   • View logs at: telegram_gift_bot/logs/bot.log
   • Look for ERROR or WARNING messages
""")

def run_all_tests():
    """Run all automated tests"""
    print("\n🚀 Starting Telegram Gift Bot Test Suite\n")
    
    results = {
        'Gift Detector': test_gift_detector(),
        'Database': test_database(),
        'Bot Status': test_bot_info(),
        'Configuration': test_bot_configuration()
    }
    
    print("=" * 60)
    print("FINAL TEST RESULTS")
    print("=" * 60)
    
    for test_name, passed in results.items():
        status = "✅ PASSED" if passed else "❌ FAILED"
        print(f"{status} - {test_name}")
    
    total_passed = sum(results.values())
    total_tests = len(results)
    
    print(f"\n📊 Overall: {total_passed}/{total_tests} test suites passed")
    
    if all(results.values()):
        print("✅ All tests passed! Bot is ready to use.\n")
    else:
        print("⚠️  Some tests failed. Please check the details above.\n")
    
    manual_test_instructions()

if __name__ == '__main__':
    run_all_tests()
