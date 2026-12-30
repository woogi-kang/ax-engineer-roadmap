"""Checks slides, README, quiz, practice and the handed-out files without a browser.
Usage: python3 tools/verify.py [~/cafe-api]   (a project folder after the README is compared with s217)"""
import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "tools"))
from lessoncheck import verify

verify(__file__, end="s217", files=("Dockerfile", "dockerignore.txt", "compose.yml", "test.yml"), ports=(8067, 55416, 56416, 55500))
