"""Runs examples/check.sh and the small shell examples of this deck, and saves what they printed to tools/out/NAME.txt.
Nothing is installed and the real home folder is never touched: every case gets its own empty HOME and a PATH that
holds only /usr/bin, /bin and a folder of links to the programs that case is allowed to see.
Stand-ins: this computer has no Git Credential Manager and no JDK 25, so the `ready` cases use two tiny scripts that
only answer the version question (GCM 3.0.2, JDK 25.0.5.1, the versions in the official releases on 2026-12-23).
`no-git` uses a stand-in `xcode-select` that fails, the way a new Mac answers. Every other line comes from the real program.
Usage (this folder): python3 tools/demo.py [work folder]"""
import fcntl, http.server, os, pty, re, select, shutil, struct, subprocess, sys, tempfile, termios, threading, time

HERE = os.path.dirname(os.path.abspath(__file__))
CHECK = os.path.join(HERE, "..", "examples", "check.sh")
OUT = os.path.join(HERE, "out")
WORK = os.path.abspath(sys.argv[1]) if len(sys.argv) > 1 else tempfile.mkdtemp()
BASE = "/usr/bin:/bin:/usr/sbin:/sbin"
STUBS = {
    "git-credential-manager": "#!/bin/sh\necho 3.0.2\n",
    "java": "#!/bin/sh\necho 'openjdk version \"25.0.5.1\"' >&2\n",
    "xcode-select": "#!/bin/sh\nexit 2\n",
    "uname": "#!/bin/sh\necho MINGW64_NT-10.0\n",
    "nvm": "#!/bin/sh\necho nvm\n",
}
shutil.rmtree(OUT, ignore_errors=True)
os.makedirs(OUT)


def box(name, links=(), stubs=(), config=False, nvm=None):
    """A fresh HOME and PATH for one case."""
    top = os.path.join(WORK, name)
    shutil.rmtree(top, ignore_errors=True)
    home, bin_ = top + "/home", top + "/bin"
    os.makedirs(home)
    os.makedirs(bin_)
    for tool in links:
        os.symlink(shutil.which(tool), f"{bin_}/{tool}")
    for tool in stubs:
        with open(f"{bin_}/{tool}", "w") as f:
            f.write(STUBS[tool])
        os.chmod(f"{bin_}/{tool}", 0o755)
    if config:
        with open(home + "/.gitconfig", "w") as f:
            f.write("[user]\n\tname = 홍길동\n\temail = gildong@example.com\n")
    if nvm is not None:
        os.makedirs(home + "/.nvm")
        with open(home + "/.nvm/nvm.sh", "w") as f:
            f.write("# nvm\n")
        with open(home + "/.zshrc", "w") as f:
            f.write(nvm)
    return {"HOME": home, "PATH": f"{bin_}:{BASE}", "LANG": "ko_KR.UTF-8", "TERM": "xterm"}


def snapshot(home):
    return sorted((os.path.join(d, f), os.stat(os.path.join(d, f)).st_mtime_ns) for d, _, fs in os.walk(home) for f in fs)


def save(name, text):
    text = text.replace("\r\n", "\n").replace(WORK, "")
    for secret in {os.path.expanduser("~"), os.environ.get("USER", "")} - {""}:
        assert secret not in text, f"{name}: personal value in the output"
    with open(f"{OUT}/{name}.txt", "w") as f:
        f.write(text)
    print(f"===== {name}\n{text}", end="")


def check(name, **kw):
    """check.sh must print the same text in bash 3.2 and zsh, and leave HOME as it was."""
    env = box(name, **kw)
    before = snapshot(env["HOME"])
    runs = [subprocess.run([*sh, CHECK], env=env, cwd=env["HOME"], capture_output=True, text=True) for sh in (["/bin/bash"], ["/bin/zsh", "-f"])]
    assert runs[0].stdout == runs[1].stdout, f"{name}: bash and zsh differ"
    assert all(r.returncode == 0 and not r.stderr for r in runs), (name, [r.stderr for r in runs])
    assert snapshot(env["HOME"]) == before, f"{name}: check.sh changed a file"
    save(name, runs[0].stdout)


def session(env, steps, shell=("/bin/zsh", "-d", "-i")):
    """Types each line into a real interactive shell, the way a terminal window does, and returns the screen.
    -d skips /etc/zshrc, whose prompt prints the user name. ~/.zshrc is still read."""
    pid, fd = pty.fork()
    if pid == 0:
        os.chdir(env["HOME"])
        os.execve(shell[0], list(shell), env)
    fcntl.ioctl(fd, termios.TIOCSWINSZ, struct.pack("HHHH", 40, 160, 0, 0))
    screen = b""

    def read(quiet=0.6):
        nonlocal screen
        end = time.time() + quiet
        while time.time() < end:
            if select.select([fd], [], [], 0.1)[0]:
                try:
                    chunk = os.read(fd, 4096)
                except OSError:
                    return
                if not chunk:
                    return
                screen += chunk
                end = time.time() + quiet

    read(1.2)
    for line in steps:
        os.write(fd, line.encode() + b"\n")
        read()
    os.write(fd, b"exit\n")
    read()
    os.close(fd)
    os.waitpid(pid, 0)
    text = re.sub(r"\x1b\[[0-9;?]*[ -/]*[@-~]|\x1b[=>]", "", screen.decode("utf-8", "replace"))
    text = re.sub(r"[^\n]\x08", "", re.sub(r"\r+\n", "\n", text)).replace("\r", "")
    # zsh prints "%" and a row of spaces before each prompt; the terminal erases it, so the saved text drops it too.
    text = re.sub(r"%[ \n]{60,}", "", text)
    return re.sub(r"[^\n]* % exit\n$", "", text).replace(env["HOME"], "/Users/kim")


ALL = dict(links=("node", "uv", "gh", "code"), stubs=("git-credential-manager", "java"), config=True)
LINES = '\nexport NVM_DIR="$HOME/.nvm"\n[ -s "$NVM_DIR/nvm.sh" ] && \\. "$NVM_DIR/nvm.sh"  # This loads nvm\n'
check("missing")
check("no-git", stubs=("xcode-select",))
check("push-ready", stubs=("git-credential-manager",), links=("code",), config=True)
check("nvm-noline", stubs=("git-credential-manager",), links=("code", "node"), config=True, nvm="")
check("ready", nvm=LINES, **ALL)
check("windows", links=("node", "uv", "gh", "code"), stubs=("git-credential-manager", "java", "uname", "nvm"), config=True)

env = box("hello")
with open(env["HOME"] + "/hello.sh", "w") as f:
    f.write("echo 안녕하세요\ngit --version\n")
save("hello", subprocess.run(["/bin/bash", "hello.sh"], env=env, cwd=env["HOME"], capture_output=True, text=True).stdout)

env = box("zshrc")
env["PS1"] = "%~ %# "
save("zshrc-old", session(env, ["touch ~/.zshrc", 'echo "echo 안녕하세요" >> ~/.zshrc', "cat ~/.zshrc"]))
save("zshrc-new", session(env, []))
env = box("notfound")
env["PS1"] = "%~ %# "
save("notfound", session(env, ["nvm -v"]))

# First push. GitHub is a bare folder on this computer, shown under the address the learner types. The system Git
# settings are off so that the Mac keychain is never asked or changed.
env = {**box("push", config=True), "GIT_CONFIG_NOSYSTEM": "1", "GIT_AUTHOR_DATE": "2026-12-23T10:00:00+0900", "GIT_COMMITTER_DATE": "2026-12-23T10:00:00+0900", "PS1": "%~ %# "}
GH = "https://github.com/kim/first-push.git"
github = os.path.join(WORK, "push", "github.git")
subprocess.run(["git", "init", "-q", "--bare", "-b", "main", github], env=env, check=True)
save("push", session(env, ["git config --global init.defaultBranch main", "mkdir -p practice/first-push", "cd practice/first-push", "git init",
                           'echo "hello" > hello.md', "git add hello.md", 'git commit -m "feat: 인사 파일 추가"', f"git remote add origin {GH}"]))
subprocess.run(["git", "config", "--global", f"url.{github}.insteadOf", GH], env=env, check=True)
first = env["HOME"] + "/practice/first-push"
r = subprocess.run(["git", "push", "origin", "main"], env=env, cwd=first, capture_output=True, text=True)
save("push-ok", "~/practice/first-push % git push origin main\n" + r.stderr.replace(github, GH))
save("log", subprocess.run(["git", "log"], env=env, cwd=first, capture_output=True, text=True).stdout)


# The same push without a browser login: a server on this computer answers 401 the way GitHub does.
# The `remote:` sentence is GitHub's own, sent by this server; the prompts and the `fatal:` line are Git's.
class No(http.server.BaseHTTPRequestHandler):
    def do_GET(self):
        body = b"Invalid username or token. Password authentication is not supported for Git operations.\n" if self.headers.get("Authorization") else b""
        self.send_response(401)
        self.send_header("WWW-Authenticate", 'Basic realm="GitHub"')
        self.send_header("Content-Type", "text/plain")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def log_message(self, *a):
        pass


server = http.server.HTTPServer(("127.0.0.1", 0), No)
threading.Thread(target=server.serve_forever, daemon=True).start()
port = server.server_port
subprocess.run(["git", "config", "--global", "--remove-section", f"url.{github}"], env=env, check=True)
subprocess.run(["git", "remote", "set-url", "origin", f"http://127.0.0.1:{port}/kim/first-push.git"], env=env, cwd=first, check=True)
text = session(env, ["cd practice/first-push", "git push origin main", "kim", "my-password"])
server.shutdown()
save("push-denied", text.replace(f"http://kim@127.0.0.1:{port}", "https://kim@github.com").replace(f"http://127.0.0.1:{port}", "https://github.com"))

# Reading check.sh before running it: the two words a read-only script must not have.
env = box("check-read")
shutil.copy(CHECK, env["HOME"] + "/check.sh")
save("check-read", session(env | {"PS1": "%~ %# "}, ["grep -c sudo check.sh", "grep -c install check.sh"]))
env = box("arch")
save("arch", session(env | {"PS1": "%~ %# "}, ["uname -m", "command -v git"]))

# The nvm installer is only read here, never installed: NVM_ENV=testing loads its functions and stops before the install.
URL = "https://raw.githubusercontent.com/nvm-sh/nvm/v0.42.0/install.sh"
env = {**box("nvm-read"), "SHELL": "/bin/zsh"}


def sh(cmd):
    r = subprocess.run(["/bin/bash", "-c", cmd], env=env, cwd=env["HOME"], capture_output=True, text=True)
    return f"$ {cmd}\n{r.stdout.replace(env['HOME'], '~')}"


subprocess.run(["curl", "-fsSL", "-o", "nvm-install.sh", URL], env=env, cwd=env["HOME"], check=True)
where = "NVM_ENV=testing; . ./nvm-install.sh; nvm_detect_profile"
save("nvm-read", sh("wc -l nvm-install.sh") + sh("grep -c sudo nvm-install.sh") + sh('grep -n "Appending nvm" nvm-install.sh')
     + sh('grep -n "Profile not found" nvm-install.sh') + "\n# no ~/.zshrc: which file would it write to?\n" + sh(where)
     + "\n# after touch ~/.zshrc\n" + sh("touch ~/.zshrc") + sh(where))
print(f"\nwork folder: {WORK}")
