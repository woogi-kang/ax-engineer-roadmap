import os
import sys

key = os.environ.get("SHOP_API_KEY")
if not key:
    print("SHOP_API_KEY가 없어요", file=sys.stderr)
    sys.exit(1)
print("SHOP_API_KEY가 있어요")
