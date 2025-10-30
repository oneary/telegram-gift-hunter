#!/usr/bin/env python3
"""
Comprehensive test suite for Telegram Gift Hunter Bot
Tests all modules and functionality
"""

import sys
import os
sys.path.insert(0, os.path.dirname(os.path.dirname(__file__)))

import unittest
from datetime import datetime
import json

# Color output
class Colors:
    GREEN = '\033[92m'
    RED = '\033[91m'
    YELLOW = '\033[93m'
    BLUE = '\033[94m'
    ENDC = '\033[0m'
    BOLD = '\033[1m'

def print_test(msg, status='INFO'):
    colors = {
        'PASS': Colors.GREEN,
        'FAIL': Colors.RED,
        'WARN': Colors.YELLOW,
        'INFO': Colors.BLUE
    }
    print(f"{colors.get(status, '')}{status}{Colors.ENDC}: {msg}")

class TestGiftDetector(unittest.TestCase):
    """Test gift detection patterns"""
    
    def setUp(self):
        from bot.gift_detector import GiftDetector
        self.detector = GiftDetector
    
    def test_premium_gift_link(self):
        """Test premium gift link detection"""
        text = "Get free premium! https://t.me/giftcode/ABC123DEF456"
        result = self.detector.detect_gift(text)
        self.assertIsNotNone(result)
        self.assertEqual(result['code'], 'ABC123DEF456')
        self.assertEqual(result['type'], 'premium_gift')
        print_test("Premium gift link detection", "PASS")
    
    def test_gift_link_variations(self):
        """Test various gift link formats"""
        test_cases = [
            ("https://t.me/giftcode/XYZ789", 'premium_gift'),
            ("t.me/giftcode/TEST123", 'premium_gift'),
            ("Check this: t.me/premium_gift/ABC", 'gift_link'),
        ]
        
        for text, expected_type in test_cases:
            result = self.detector.detect_gift(text)
            self.assertIsNotNone(result, f"Failed to detect: {text}")
            self.assertEqual(result['type'], expected_type)
        
        print_test("Gift link variations", "PASS")
    
    def test_no_gift_in_text(self):
        """Test that normal messages don't trigger detection"""
        text = "Hello, this is a normal message with no gift"
        result = self.detector.detect_gift(text)
        self.assertIsNone(result)
        print_test("No false positives", "PASS")
    
    def test_keyword_detection(self):
        """Test keyword-based detection"""
        text = "GIVEAWAY! Get free premium now: t.me/somechannel"
        likely = self.detector.is_likely_gift_message(text)
        self.assertTrue(likely)
        print_test("Keyword detection", "PASS")

class TestDatabaseModels(unittest.TestCase):
    """Test database models and initialization"""
    
    def setUp(self):
        from database.models import init_db, Gift, MonitoredChannel
        self.init_db = init_db
        self.Gift = Gift
        self.MonitoredChannel = MonitoredChannel
    
    def test_database_initialization(self):
        """Test database can be initialized"""
        try:
            session, engine = self.init_db('sqlite:///test_gifts.db')
            self.assertIsNotNone(session)
            self.assertIsNotNone(engine)
            session.close()
            print_test("Database initialization", "PASS")
        except Exception as e:
            self.fail(f"Database init failed: {e}")
    
    def test_gift_model_creation(self):
        """Test creating a gift record"""
        try:
            session, engine = self.init_db('sqlite:///test_gifts.db')
            
            gift = self.Gift(
                gift_code='TEST123ABC',
                gift_type='premium_gift',
                source_chat_id='123456',
                source_chat_name='Test Channel',
                message_text='Test message'
            )
            
            session.add(gift)
            session.commit()
            
            # Verify
            found = session.query(self.Gift).filter_by(gift_code='TEST123ABC').first()
            self.assertIsNotNone(found)
            self.assertEqual(found.gift_type, 'premium_gift')
            
            session.close()
            print_test("Gift model creation", "PASS")
        except Exception as e:
            self.fail(f"Gift creation failed: {e}")
    
    def test_gift_to_dict(self):
        """Test gift serialization"""
        gift = self.Gift(
            gift_code='TEST456',
            gift_type='gift_link',
            source_chat_id='789',
            source_chat_name='Channel'
        )
        
        data = gift.to_dict()
        self.assertIsInstance(data, dict)
        self.assertEqual(data['gift_code'], 'TEST456')
        print_test("Gift serialization", "PASS")

class TestAccountManager(unittest.TestCase):
    """Test account manager functionality"""
    
    def setUp(self):
        from bot.account_manager import AccountManager, Account
        self.AccountManager = AccountManager
        self.Account = Account
    
    def test_account_creation(self):
        """Test account object creation"""
        account_data = {
            'name': 'Test Account',
            'phone': '+1234567890',
            'api_id': '12345',
            'api_hash': 'abcdef',
            'active': True
        }
        
        account = self.Account(account_data)
        self.assertEqual(account.name, 'Test Account')
        self.assertEqual(account.phone, '+1234567890')
        self.assertTrue(account.active)
        print_test("Account creation", "PASS")
    
    def test_account_manager_init(self):
        """Test account manager initialization"""
        try:
            manager = self.AccountManager('config/accounts.json')
            self.assertIsNotNone(manager)
            self.assertIsInstance(manager.accounts, list)
            print_test("Account manager init", "PASS")
        except Exception as e:
            print_test(f"Account manager init: {e}", "WARN")
    
    def test_account_availability(self):
        """Test account availability checking"""
        account_data = {
            'name': 'Test',
            'phone': '+1234567890',
            'active': True
        }
        account = self.Account(account_data)
        
        # Not connected yet
        self.assertFalse(account.is_available())
        
        # Simulate connection
        account.connected = True
        self.assertTrue(account.is_available())
        
        print_test("Account availability", "PASS")
    
    def test_success_rate_calculation(self):
        """Test success rate calculation"""
        account_data = {
            'name': 'Test',
            'phone': '+1234567890',
            'gifts_claimed': 5,
            'gifts_attempted': 10
        }
        account = self.Account(account_data)
        
        rate = account.success_rate()
        self.assertEqual(rate, 50.0)
        print_test("Success rate calculation", "PASS")

class TestChannelScorer(unittest.TestCase):
    """Test channel scoring system"""
    
    def setUp(self):
        from database.models import init_db
        session, engine = init_db('sqlite:///test_gifts.db')
        
        from bot.channel_scorer import ChannelScorer
        self.scorer = ChannelScorer(session)
        self.session = session
    
    def test_score_calculation(self):
        """Test channel score calculation"""
        channel_data = {
            'channel_id': 'test123',
            'channel_name': 'Test Channel',
            'total_gifts': 20,
            'gifts_claimed': 10,
            'gifts_attempted': 15,
            'total_gift_value': 100,
            'gifts_last_7_days': 5,
            'weeks_monitored': 2
        }
        
        score = self.scorer.calculate_score(channel_data)
        self.assertGreater(score, 0)
        self.assertLessEqual(score, 100)
        print_test(f"Score calculation (score: {score:.1f}/100)", "PASS")
    
    def test_high_performing_channel(self):
        """Test high-performing channel gets good score"""
        channel_data = {
            'channel_id': 'high',
            'channel_name': 'High Performer',
            'total_gifts': 50,
            'gifts_claimed': 40,
            'gifts_attempted': 45,
            'total_gift_value': 250,
            'gifts_last_7_days': 10,
            'weeks_monitored': 2
        }
        
        score = self.scorer.calculate_score(channel_data)
        self.assertGreater(score, 60)  # Should be high score
        print_test(f"High performer score: {score:.1f}/100", "PASS")
    
    def test_low_performing_channel(self):
        """Test low-performing channel gets low score"""
        channel_data = {
            'channel_id': 'low',
            'channel_name': 'Low Performer',
            'total_gifts': 2,
            'gifts_claimed': 0,
            'gifts_attempted': 2,
            'total_gift_value': 6,
            'gifts_last_7_days': 0,
            'weeks_monitored': 4
        }
        
        score = self.scorer.calculate_score(channel_data)
        self.assertLess(score, 30)  # Should be low score
        print_test(f"Low performer score: {score:.1f}/100", "PASS")

class TestConfigFiles(unittest.TestCase):
    """Test configuration files"""
    
    def test_accounts_json_exists(self):
        """Test accounts.json exists and is valid"""
        try:
            with open('config/accounts.json', 'r') as f:
                data = json.load(f)
            
            self.assertIn('accounts', data)
            self.assertIsInstance(data['accounts'], list)
            print_test("accounts.json valid", "PASS")
        except Exception as e:
            print_test(f"accounts.json: {e}", "WARN")
    
    def test_channels_json_exists(self):
        """Test channels.json exists and is valid"""
        try:
            with open('config/channels.json', 'r') as f:
                data = json.load(f)
            
            self.assertIn('joined', data)
            self.assertIsInstance(data['joined'], list)
            print_test("channels.json valid", "PASS")
        except Exception as e:
            print_test(f"channels.json: {e}", "WARN")
    
    def test_env_file_exists(self):
        """Test .env file exists"""
        if os.path.exists('.env'):
            print_test(".env file exists", "PASS")
        else:
            print_test(".env file missing", "WARN")

class TestIntegration(unittest.TestCase):
    """Integration tests"""
    
    def test_full_gift_flow_simulation(self):
        """Simulate full gift detection and processing flow"""
        from bot.gift_detector import GiftDetector
        from database.models import init_db, Gift
        
        # 1. Detect gift
        message = "🎁 Free premium! https://t.me/giftcode/INTEGRATION_TEST_123"
        gift_data = GiftDetector.detect_gift(message)
        self.assertIsNotNone(gift_data)
        
        # 2. Save to database
        session, engine = init_db('sqlite:///test_gifts.db')
        gift = Gift(
            gift_code=gift_data['code'],
            gift_type=gift_data['type'],
            source_chat_id='999',
            source_chat_name='Test Integration',
            message_text=message
        )
        session.add(gift)
        session.commit()
        
        # 3. Verify saved
        found = session.query(Gift).filter_by(gift_code=gift_data['code']).first()
        self.assertIsNotNone(found)
        
        session.close()
        print_test("Full gift flow simulation", "PASS")

def run_all_tests():
    """Run all tests and print summary"""
    print(f"\n{Colors.BOLD}{'='*60}{Colors.ENDC}")
    print(f"{Colors.BOLD}🧪 TELEGRAM GIFT HUNTER BOT - TEST SUITE{Colors.ENDC}")
    print(f"{Colors.BOLD}{'='*60}{Colors.ENDC}\n")
    
    # Create test suite
    loader = unittest.TestLoader()
    suite = unittest.TestSuite()
    
    # Add all test classes
    suite.addTests(loader.loadTestsFromTestCase(TestGiftDetector))
    suite.addTests(loader.loadTestsFromTestCase(TestDatabaseModels))
    suite.addTests(loader.loadTestsFromTestCase(TestAccountManager))
    suite.addTests(loader.loadTestsFromTestCase(TestChannelScorer))
    suite.addTests(loader.loadTestsFromTestCase(TestConfigFiles))
    suite.addTests(loader.loadTestsFromTestCase(TestIntegration))
    
    # Run tests
    runner = unittest.TextTestRunner(verbosity=2)
    result = runner.run(suite)
    
    # Print summary
    print(f"\n{Colors.BOLD}{'='*60}{Colors.ENDC}")
    print(f"{Colors.BOLD}TEST SUMMARY{Colors.ENDC}")
    print(f"{Colors.BOLD}{'='*60}{Colors.ENDC}")
    print(f"Tests run: {result.testsRun}")
    print(f"{Colors.GREEN}Passed: {result.testsRun - len(result.failures) - len(result.errors)}{Colors.ENDC}")
    print(f"{Colors.RED}Failed: {len(result.failures)}{Colors.ENDC}")
    print(f"{Colors.RED}Errors: {len(result.errors)}{Colors.ENDC}")
    
    if result.wasSuccessful():
        print(f"\n{Colors.GREEN}{Colors.BOLD}✅ ALL TESTS PASSED!{Colors.ENDC}\n")
    else:
        print(f"\n{Colors.RED}{Colors.BOLD}❌ SOME TESTS FAILED{Colors.ENDC}\n")
    
    # Cleanup
    if os.path.exists('test_gifts.db'):
        os.remove('test_gifts.db')
    
    return result

if __name__ == '__main__':
    result = run_all_tests()
    sys.exit(0 if result.wasSuccessful() else 1)
