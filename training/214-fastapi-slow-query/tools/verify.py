"""Checks slides, README, quiz, practice and the handed-out files without a browser.
Usage: python3 tools/verify.py [~/cafe-api]   (a project folder after the README is compared with s214)"""
import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "tools"))
from lessoncheck import verify

verify(__file__, end="s214", files=("load.py", "many_orders.sql", "test_order_pages.py"), ports=(8064, 55414, 56414),
       extra_code=("ALTER SYSTEM SET log_statement = 'all';", "ALTER SYSTEM RESET log_statement;", "SELECT pg_reload_conf();"))
