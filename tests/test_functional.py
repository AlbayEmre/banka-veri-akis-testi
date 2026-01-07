import unittest
import os
import sys
import sqlite3

# Add parent directory to path so we can import db_helper
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import db_helper

class TestBankOperations(unittest.TestCase):
    def setUp(self):
        # Use a temporary database for testing
        self.test_db = "test_banka.db"
        # We need to monkeypatch the global DB_NAME in db_helper
        # However, since init_db uses the global variable, we need to ensure we set it before init_db
        self.original_db_name = db_helper.DB_NAME
        db_helper.DB_NAME = self.test_db
        db_helper.init_db()

    def tearDown(self):
        # Restore DB name
        db_helper.DB_NAME = self.original_db_name
        # Clean up the test database
        if os.path.exists(self.test_db):
            os.remove(self.test_db)

    def test_initial_balance(self):
        balance = db_helper.get_balance("admin")
        self.assertEqual(balance, 5000)

    def test_deposit(self):
        db_helper.deposit_money("admin", 100)
        balance = db_helper.get_balance("admin")
        self.assertEqual(balance, 5100)

    def test_withdraw_safe_success(self):
        success = db_helper.withdraw_safe("admin", 100)
        self.assertTrue(success)
        balance = db_helper.get_balance("admin")
        self.assertEqual(balance, 4900)

    def test_withdraw_safe_insufficient_funds(self):
        success = db_helper.withdraw_safe("admin", 10000)
        self.assertFalse(success)
        balance = db_helper.get_balance("admin")
        self.assertEqual(balance, 5000)

    def test_withdraw_vulnerable(self):
        db_helper.withdraw_vulnerable("admin", 100)
        balance = db_helper.get_balance("admin")
        self.assertEqual(balance, 4900)

    def test_transaction_logging(self):
        import time
        # Deposit
        db_helper.deposit_money("admin", 500)
        time.sleep(1.1) # Ensure timestamp difference (SQLite CURRENT_TIMESTAMP resolution is 1 sec)
        # Withdraw Safe
        db_helper.withdraw_safe("admin", 200)

        transactions = db_helper.get_transactions("admin")
        self.assertEqual(len(transactions), 2)

        # Check most recent first (ORDER BY timestamp DESC)
        self.assertEqual(transactions[0][0], "WITHDRAW")
        self.assertEqual(transactions[0][1], 200)

        self.assertEqual(transactions[1][0], "DEPOSIT")
        self.assertEqual(transactions[1][1], 500)

if __name__ == '__main__':
    unittest.main()
