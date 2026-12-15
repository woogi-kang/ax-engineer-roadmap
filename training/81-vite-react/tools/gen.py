import os, sys
HERE_ = os.path.dirname(os.path.abspath(__file__))
for _f in ("lib.py", "draw.py", "s1.py", "s2.py", "s3.py"):
    exec(compile(open(os.path.join(HERE_, _f)).read(), _f, "exec"))
