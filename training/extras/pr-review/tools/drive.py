"""Run one command in a pseudo terminal and return what stays on screen.
Like 11-gh-cli/tools/drive.py, but with the standard library only (pty, no pexpect), so gh prints its
terminal layout (not the tab-separated layout it uses in a pipe). render() is the same as in 11.
import drive; lines, rc = drive.run(cwd, cmd, env)"""
import fcntl, os, re, select, struct, subprocess, termios

TOK = re.compile(rb"\x1b\[(\??)(\d*)(?:;(\d+))?([A-Za-z])|\x1b([78])|\r\n|\r|\n|[^\x1b\r\n]+", re.S)


def render(raw):
    lines, y, x, sv = [""], 0, 0, (0, 0)
    for m in TOK.finditer(raw):
        t = m.group(0)
        if m.group(4):
            q, n, cmd = m.group(1), int(m.group(2) or 1), m.group(4).decode()
            if q:
                continue
            if cmd == "A":
                y = max(0, y - n)
            elif cmd == "B":
                y += n
            elif cmd == "G":
                x = 0
            elif cmd == "D":
                x = max(0, x - n)
            elif cmd in "fHm":
                continue
            elif cmd == "K":
                while len(lines) <= y:
                    lines.append("")
                lines[y] = "" if m.group(2) == b"2" else lines[y][:x]
            while len(lines) <= y:
                lines.append("")
            continue
        if m.group(5):
            if m.group(5) == b"7":
                sv = (y, x)
            else:
                y, x = sv
            continue
        if t in (b"\r\n", b"\n"):
            y += 1
            x = 0
        elif t == b"\r":
            x = 0
        else:
            s = t.decode("utf-8", "replace")
            while len(lines) <= y:
                lines.append("")
            ln = lines[y].ljust(x)
            lines[y] = ln[:x] + s + ln[x + len(s):]
            x += len(s)
        while len(lines) <= y:
            lines.append("")
    while lines and not lines[-1].strip():
        lines.pop()
    return [l.rstrip() for l in lines]


def run(cwd, cmd, env, cols=200, rows=60, timeout=60):
    master, slave = os.openpty()
    fcntl.ioctl(slave, termios.TIOCSWINSZ, struct.pack("HHHH", rows, cols, 0, 0))
    proc = subprocess.Popen(["/bin/bash", "-c", cmd], cwd=cwd, env=env, stdin=slave, stdout=slave, stderr=slave,
                            start_new_session=True, close_fds=True)
    os.close(slave)
    raw = b""
    while True:
        r, _, _ = select.select([master], [], [], timeout)
        if not r:
            proc.kill()
            break
        try:
            chunk = os.read(master, 65536)
        except OSError:
            break
        if not chunk:
            break
        if b"\x1b[6n" in chunk:             # a cursor position question; answer like a terminal would
            os.write(master, b"\x1b[1;1R")
            chunk = chunk.replace(b"\x1b[6n", b"")
        raw += chunk
    proc.wait()
    os.close(master)
    return render(raw), proc.returncode
