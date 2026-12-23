import os
import sys

key = os.environ.get("CAFE_API_KEY")
if not key:
    print("CAFE_API_KEY가 없어요", file=sys.stderr)
    sys.exit(1)
print("CAFE_API_KEY가 있어요")
