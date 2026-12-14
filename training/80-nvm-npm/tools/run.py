"""Runs one shell command in a real pseudo-terminal, answering prompts, and saves what the terminal showed.
Used by demo.py. run(cmd, cwd, answers=[(pattern, text)], node=None) -> raw output with colors."""
import os, pty, re, select, time

NVM_DIR = "/Users/haneul/.nvm"


def run(cmd, cwd, answers=(), node=None, timeout=120, nvm=True, cols=100):
    pre = f'export NVM_DIR={NVM_DIR}; . "$NVM_DIR/nvm.sh"; ' if nvm else ""
    if node:
        pre += f"nvm use {node} >/dev/null; "
    pid, fd = pty.fork()
    if pid == 0:
        os.chdir(cwd)
        os.environ.update({"TERM": "xterm-256color", "COLUMNS": str(cols), "LINES": "40", "FORCE_COLOR": "1", "npm_config_cache": "/Users/haneul/.npm", "npm_config_update_notifier": "false", "PATH": "/usr/local/bin:/usr/bin:/bin"})
        os.execvp("bash", ["bash", "--norc", "--noprofile", "-c", f"stty cols {cols} rows 40; " + pre + cmd])
    out, ans, t0, pos = b"", list(answers), time.time(), 0
    while True:
        r, _, _ = select.select([fd], [], [], 0.2)
        if r:
            try:
                d = os.read(fd, 65536)
            except OSError:
                break
            if not d:
                break
            out += d
        txt = re.sub(r"\x1b\[[0-9;?]*[A-Za-z]", "", out.decode("utf8", "replace"))
        if ans and re.search(ans[0][0], txt[pos:]):
            pat, text = ans.pop(0)
            time.sleep(0.4)
            os.write(fd, text.encode())
            pos = len(txt)
        if time.time() - t0 > timeout:
            os.kill(pid, 9)
            break
    try:
        os.waitpid(pid, 0)
    except ChildProcessError:
        pass
    return out.decode("utf8", "replace")
