"""Runs every terminal command deck 113 shows, takes its browser captures, and saves what the student sees.

113 changes no code: next-cafe stays as 112 left it (tag s112 of /home/claude/w/next-cafe).
Usage (chapter folder): python3 tools/terminal.py
1. PROJ (/home/claude/w/r113) is set to s112 with /home/claude/w/use.sh. Its .env.local is 112's
   (MENU_API_URL, NEXT_PUBLIC_SHOP_PHONE); the notice server of 112 answers on 127.0.0.1:8000.
2. `npm run dev -- -p 3113` serves it (the class uses port 3000; nothing printed here shows the port).
   tools/demo.js app places an order from /menu and /cart and takes /orders and /admin. Then git status shows where
   the order went, and grep shows the fixed photo path of addMenu. data/orders.json is put back afterwards.
3. SB (/home/claude/sb113) is a local Supabase stack (CLI 3.6.0). The class uses a cloud project; the local stack
   stands in for it. URL and KEY in the shell hold its project URL and publishable key, SECRET its secret key.
   First one GET to the Data API with no table (PGRST205) and one to Auth's health. Then, only to check what 114
   will show, db/menus.sql of tag s114 (RLS on, no policy) goes in with psql, the two keys ask again, and
   `supabase db reset` empties the database. tools/demo.js studio takes the Studio screens before that.
4. Saves tools/out/term.json (commands and output, ANSI colors stripped, keys and passwords masked) and copies the
   raw logs to /home/claude/w/r113/captures/.
"""
import json, os, re, shutil, signal, subprocess, threading, time
from pathlib import Path

HERE = Path(__file__).resolve().parent
PROJ = Path(os.environ.get('PROJ', '/home/claude/w/r113'))
SB = Path(os.environ.get('SB', '/home/claude/sb113'))
CAPS = PROJ / 'captures'
NODEBIN = os.environ.get('NODEBIN', '/tmp/n26/node_modules/node/bin')   # Node.js 26.14.0, the class version
CLI = '/home/claude/sb/node_modules/.bin/supabase'
ENV = {**os.environ, 'PATH': NODEBIN + ':' + os.environ['PATH'], 'NEXT_TELEMETRY_DISABLED': '1', 'DO_NOT_TRACK': '1',
       'SUPABASE_TELEMETRY_DISABLED': '1', 'PLAYWRIGHT_BROWSERS_PATH': '/opt/pw-browsers',
       'NEXT_FONT_GOOGLE_MOCKED_RESPONSES': '/home/claude/w/fontmock/fontmock.js'}
strip = lambda s: re.sub(r'\x1b\[[0-9;?]*[A-Za-z]', '', s)
res = {'steps': {}}


def run(key, cmd, cwd=PROJ, show=None, env=None):
    p = subprocess.run(cmd, cwd=cwd, shell=True, capture_output=True, text=True, env=env or ENV)
    out = strip(p.stdout + p.stderr).rstrip('\n')
    res['steps'][key] = {'cmd': show or cmd, 'out': out, 'code': p.returncode}
    print('--', key, p.returncode)
    return out


CAPS.mkdir(exist_ok=True)
subprocess.run(['/home/claude/w/use.sh', 's112', str(PROJ)], check=True)
# the student's next-cafe is on branch main; the work folder's own leftovers stay out of git status
subprocess.run(['git', 'checkout', '-q', '-B', 'main'], cwd=PROJ, check=True)
subprocess.run(['git', 'branch', '-q', '--unset-upstream'], cwd=PROJ, stderr=subprocess.DEVNULL)
excl = PROJ / '.git' / 'info' / 'exclude'
if 'captures/' not in excl.read_text():
    excl.write_text(excl.read_text() + '\ncaptures/\ntools/\n')
status = json.loads(subprocess.run([CLI, 'status', '-o', 'json'], cwd=SB, capture_output=True, text=True, env=ENV).stdout)
URL, KEY, SECRET = status['API_URL'], status['PUBLISHABLE_KEY'], status['SECRET_KEY']
res['versions'] = {
    'node': subprocess.run([NODEBIN + '/node', '-v'], capture_output=True, text=True).stdout.strip(),
    'next': json.loads((PROJ / 'node_modules/next/package.json').read_text())['version'],
    'git': subprocess.run(['git', '--version'], capture_output=True, text=True).stdout.strip(),
    'supabase_cli': subprocess.run([CLI, '--version'], capture_output=True, text=True, env=ENV).stdout.strip(),
    'postgres': strip(subprocess.run(['psql', status['DB_URL'], '-Atc', 'show server_version'], capture_output=True, text=True).stdout).strip(),
}

# ---- 1. next-cafe as 112 left it --------------------------------------------------------------------------------
run('status_before', 'git status')
shutil.rmtree(PROJ / '.next', ignore_errors=True)
dev = subprocess.Popen('npm run dev -- -p 3113', cwd=PROJ, shell=True, env=ENV, stdout=subprocess.PIPE,
                       stderr=subprocess.STDOUT, text=True, start_new_session=True)
buf = []
threading.Thread(target=lambda: [buf.append(l) for l in dev.stdout], daemon=True).start()
for _ in range(300):
    if 'Ready' in strip(''.join(buf)):
        break
    time.sleep(0.2)
try:
    subprocess.run([NODEBIN + '/node', str(HERE / 'demo.js'), 'app'], env=ENV, check=True)
    run('status_order', 'git status')
    run('cat_orders', 'cat data/orders.json')
    run('grep_newjpg', 'grep -n "new.jpg" data/menus.ts')
finally:
    os.killpg(dev.pid, signal.SIGTERM)
    dev.wait()
    (CAPS / 'dev.log').write_text(strip(''.join(buf)))
    subprocess.run(['git', 'checkout', '--', 'data/orders.json'], cwd=PROJ)

# ---- 2. the Supabase project: Studio screens, Data API and Auth -------------------------------------------------
subprocess.run([NODEBIN + '/node', str(HERE / 'demo.js'), 'studio'], env=ENV, check=True)
SENV = {**ENV, 'URL': URL, 'KEY': KEY, 'SECRET': SECRET}
run('curl_menus', 'curl -s "$URL/rest/v1/menus" -H "apikey: $KEY"', env=SENV)
run('curl_auth', 'curl -s "$URL/auth/v1/health" -H "apikey: $KEY"', env=SENV)

# what 114 will show (instructor check, and the preview on the keys slide): menus with RLS on and no policy
sql = subprocess.run(['git', '-C', '/home/claude/w/next-cafe', 'show', 's114:db/menus.sql'], capture_output=True, text=True).stdout
(CAPS / 'menus-s114.sql').write_text(sql)
run('psql_menus', f"psql '{status['DB_URL']}' -f {CAPS / 'menus-s114.sql'}")
time.sleep(4)   # PostgREST reloads its schema cache after the DDL
run('curl_pub', 'curl -s "$URL/rest/v1/menus?select=id,name,price" -H "apikey: $KEY"', env=SENV)
run('curl_secret', 'curl -s "$URL/rest/v1/menus?select=id,name,price" -H "apikey: $SECRET"', env=SENV)
run('psql_select', f"psql '{status['DB_URL']}' -c 'select id, name, price from menus'")
# connection strings: a special character left as it is, and the password placeholder left in (local DB port 55322)
run('url_at', 'psql "postgresql://postgres:ab@cd@127.0.0.1:55322/postgres" -c "select 1"')
run('url_enc', 'psql "postgresql://postgres:ab%40cd@127.0.0.1:55322/postgres" -c "select 1"')
run('url_placeholder', 'psql "postgresql://postgres:[YOUR-DATABASE-PASSWORD]@127.0.0.1:55322/postgres" -c "select 1"')
run('db_reset', f'{CLI} db reset', cwd=SB)

# ---- 3. mask and save -------------------------------------------------------------------------------------------
def keep(h):
    return h.rfind('_') + 1 if h.startswith('sb_') else 10


hide = [status[k] for k in ('PUBLISHABLE_KEY', 'SECRET_KEY', 'ANON_KEY', 'SERVICE_ROLE_KEY', 'JWT_SECRET') if status.get(k)]
for v in res['steps'].values():
    for f in ('cmd', 'out'):
        v[f] = v[f].replace(status['DB_URL'], 'postgresql://postgres:••••••••@127.0.0.1:55322/postgres')
        for h in hide:
            v[f] = v[f].replace(h, h[:keep(h)] + '•' * 12)
(HERE / 'out').mkdir(exist_ok=True)
(HERE / 'out' / 'term.json').write_text(json.dumps(res, ensure_ascii=False, indent=1) + '\n')
shutil.copy(HERE / 'out' / 'term.json', CAPS / 'term.json')
print('saved', HERE / 'out' / 'term.json', len(res['steps']), 'steps')
