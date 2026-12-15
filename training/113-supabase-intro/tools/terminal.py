"""Runs every terminal command the deck (113) shows and saves what the student sees.

No browser is needed. Usage (chapter folder): python3 tools/terminal.py
1. PROJ is next-cafe as 99 left it: `npx create-next-app@16.5.1 next-cafe --yes` (recommended defaults), then the
   files of 99's last state (tools/pages/route in 99) copied in and committed, so `git status` starts clean.
2. SB is a local Supabase stack (`npx supabase init` and `npx supabase start`, CLI 3.6.0). The class uses a cloud
   project; the local stack stands in for it here, so the URL and key in .env.local are the local ones.
   Nothing is created in it: the script only reads `supabase status` and sends one GET.
3. Saves tools/out/term.json: each step's command and its output (ANSI colors stripped).
"""
import json, os, re, shutil, signal, subprocess, tempfile, threading, time
from pathlib import Path

HERE = Path(__file__).resolve().parent
PROJ = Path(os.environ.get('PROJ', '/home/claude/w113/next-cafe'))
SB = Path(os.environ.get('SB', '/home/claude/sbtest'))
NODEBIN = os.environ.get('NODEBIN', '/tmp/n26/node_modules/node/bin')   # Node.js 26.14.0, the class version
ENV = {**os.environ, 'PATH': NODEBIN + ':' + os.environ['PATH'], 'NEXT_TELEMETRY_DISABLED': '1', 'DO_NOT_TRACK': '1'}
strip = lambda s: re.sub(r'\x1b\[[0-9;?]*[A-Za-z]', '', s)
res = {'steps': {}}


def run(key, cmd, cwd=PROJ, show=None):
    p = subprocess.run(cmd, cwd=cwd, shell=True, capture_output=True, text=True, env=ENV)
    out = strip(p.stdout + p.stderr).rstrip('\n')
    res['steps'][key] = {'cmd': show or cmd, 'out': out, 'code': p.returncode}
    return out


# `npm run dev` runs in its own network namespace with only loopback up, so it gets port 3000 even when other
# projects on this machine hold it. The banner's "Network:" line (the LAN address) is missing for that reason.
LO_UP = """import fcntl, os, socket, struct, sys
s = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
f = struct.unpack('16sH14s', fcntl.ioctl(s, 0x8913, struct.pack('16sH14s', b'lo', 0, b'')))[1]
fcntl.ioctl(s, 0x8914, struct.pack('16sH14s', b'lo', f | 1, b''))
os.execvp(sys.argv[1], sys.argv[1:])"""


def dev(key, cwd):
    """`npm run dev` until Ready, then stop it. Returns the banner."""
    shutil.rmtree(cwd / '.next', ignore_errors=True)
    p = subprocess.Popen(['unshare', '-n', 'python3', '-c', LO_UP, 'npm', 'run', 'dev'], cwd=cwd, env=ENV, stdout=subprocess.PIPE,
                         stderr=subprocess.STDOUT, text=True, start_new_session=True)
    buf = []
    threading.Thread(target=lambda: [buf.append(l) for l in p.stdout], daemon=True).start()
    for _ in range(300):
        if 'Ready' in strip(''.join(buf)):
            break
        time.sleep(0.2)
    time.sleep(0.8)
    os.killpg(p.pid, signal.SIGTERM)
    p.wait()
    log = ''.join(buf)
    res['steps'][key] = {'cmd': 'npm run dev', 'out': strip(log).rstrip('\n'), 'code': 0}


status = json.loads(subprocess.run('npx supabase status -o json', cwd=SB, shell=True, capture_output=True,
                                   text=True, env=ENV).stdout)
URL, KEY = status['API_URL'], status['PUBLISHABLE_KEY']
res['versions'] = {
    'node': subprocess.run([NODEBIN + '/node', '-v'], capture_output=True, text=True).stdout.strip(),
    'next': json.loads((PROJ / 'node_modules/next/package.json').read_text())['version'],
    'git': subprocess.run(['git', '--version'], capture_output=True, text=True).stdout.strip(),
    'supabase_cli': strip(subprocess.run('npx supabase --version', cwd=SB, shell=True, capture_output=True,
                                         text=True, env=ENV).stdout).strip(),
}

# 1. before: clean working tree, then .env.local written, still clean
(PROJ / '.env.local').unlink(missing_ok=True)
run('status_before', 'git status')
(PROJ / '.env.local').write_text(f'NEXT_PUBLIC_SUPABASE_URL={URL}\nNEXT_PUBLIC_SUPABASE_PUBLISHABLE_KEY={KEY}\n')
run('ls_env', 'ls -a')
run('status_after', 'git status')
run('check_ignore', 'git check-ignore -v .env.local')
run('status_ignored', 'git status --ignored')
run('gitignore_env', "grep -n -B1 'env' .gitignore")
dev('dev_env', PROJ)

# 2. mistakes, each in a throwaway copy (node_modules hard-linked) so next-cafe itself stays as it is
def clone():
    d = Path(tempfile.mkdtemp(prefix='cafe-'))
    shutil.copytree(PROJ, d / 'next-cafe', symlinks=True, ignore=shutil.ignore_patterns('node_modules', '.next', '.env*'))
    subprocess.run(['cp', '-al', str(PROJ / 'node_modules'), str(d / 'next-cafe' / 'node_modules')], check=True)
    return d / 'next-cafe'

c = clone()   # the dot is missing: env.local
(c / 'env.local').write_text((PROJ / '.env.local').read_text())
run('err_nodot_status', 'git status', cwd=c)
dev('err_nodot_dev', c)
time.sleep(1); shutil.rmtree(c.parent, ignore_errors=True)

c = clone()   # .env* taken out of .gitignore
g = c / '.gitignore'
g.write_text(g.read_text().replace('.env*\n', ''))
(c / '.env.local').write_text((PROJ / '.env.local').read_text())
run('err_noignore_status', 'git status', cwd=c)
time.sleep(1); shutil.rmtree(c.parent, ignore_errors=True)

c = clone()   # a team shares the names, not the values: .env.example is caught by .env* until it gets its own line
(c / '.env.local').write_text((PROJ / '.env.local').read_text())
(c / '.env.example').write_text('NEXT_PUBLIC_SUPABASE_URL=\nNEXT_PUBLIC_SUPABASE_PUBLISHABLE_KEY=\n')
run('ex_status', 'git status', cwd=c)
run('ex_check', 'git check-ignore -v .env.example', cwd=c)
with open(c / '.gitignore', 'a') as f:
    f.write('!.env.example\n')
run('ex_tail', 'tail -n 3 .gitignore', cwd=c)
run('ex_status2', 'git status', cwd=c)
time.sleep(1); shutil.rmtree(c.parent, ignore_errors=True)

# 3. the local stack (instructor notes) and one GET to the auto API: there is no table yet
run('sb_status', 'npx supabase status -o pretty', cwd=SB)
# in next-cafe, with the two values of .env.local read into the shell (bash's `source`, here `.`)
run('curl_menus', '. ./.env.local && curl -s "$NEXT_PUBLIC_SUPABASE_URL/rest/v1/menus" -H "apikey: $NEXT_PUBLIC_SUPABASE_PUBLISHABLE_KEY"',
    show='curl -s "$NEXT_PUBLIC_SUPABASE_URL/rest/v1/menus" -H "apikey: $NEXT_PUBLIC_SUPABASE_PUBLISHABLE_KEY"')
run('curl_auth', '. ./.env.local && curl -s "$NEXT_PUBLIC_SUPABASE_URL/auth/v1/health" -H "apikey: $NEXT_PUBLIC_SUPABASE_PUBLISHABLE_KEY"',
    show='curl -s "$NEXT_PUBLIC_SUPABASE_URL/auth/v1/health" -H "apikey: $NEXT_PUBLIC_SUPABASE_PUBLISHABLE_KEY"')

# Keys never go into the repo, even the local stack's well-known defaults (the publishable one included, so nobody
# copies it as if it were theirs): keep the sb_..._ prefix or the first 10 characters, hide the rest.
def keep(h):
    return h.rfind('_') + 1 if h.startswith('sb_') else 10


hide = [status[k] for k in ('PUBLISHABLE_KEY', 'SECRET_KEY', 'ANON_KEY', 'SERVICE_ROLE_KEY', 'JWT_SECRET') if status.get(k)] + [status['S3_PROTOCOL_ACCESS_KEY_ID'], status['S3_PROTOCOL_ACCESS_KEY_SECRET']]
dbpw = status['DB_URL'].split('//', 1)[1].split('@', 1)[0].split(':', 1)[1]
for v in res['steps'].values():
    v['out'] = v['out'].replace(':' + dbpw + '@', ':' + '•' * len(dbpw) + '@')
    for h in hide:
        v['out'] = v['out'].replace(h, h[:keep(h)] + '•' * (len(h) - keep(h)))

(HERE / 'out').mkdir(exist_ok=True)
(HERE / 'out' / 'term.json').write_text(json.dumps(res, ensure_ascii=False, indent=1) + '\n')
print('saved', HERE / 'out' / 'term.json', len(res['steps']), 'steps')
