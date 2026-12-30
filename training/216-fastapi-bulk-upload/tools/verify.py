"""Checks slides, README, quiz, practice and the handed-out files without a browser.
Usage: python3 tools/verify.py [~/cafe-api]   (a project folder after the README is compared with s216)"""
import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "tools"))
from lessoncheck import verify

verify(__file__, end="s216", files=("make_photos.py", "send_photos.py", "compare_shrink.py", "upload.html", "photos_status.sql", "sweep.py", "test_photos.py", "conftest.py"), ports=(8066, 55414, 56414, 55415, 56415))
