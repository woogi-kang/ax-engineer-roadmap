"""Run one gh or git command in a pseudo terminal and return what stays on screen.

Same idea as 11-gh-cli/tools/drive.py, but with Python's own pty module instead of pexpect,
so nothing has to be installed. gh prints tables only when it sees a terminal, so a pty matters.
    import drive; lines, rc = drive.run(cwd, cmd, env)
"""
import fcntl, os, pty, re, select, struct, termios

TOK = re.compile(rb"\x1b\[(\??)(\d*)(?:;(\d+))?([A-Za-z])|\x1b([78])|\r\n|\r|\n|[^\x1b\r\n]+", re.S)


def render(raw):
    """Replay cursor moves and erases so only the final screen text is left."""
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


def run(cwd, cmd, env, cols=200, rows=60, timeout=40):
    pid, fd = pty.fork()
    if pid == 0:
        fcntl.ioctl(0, termios.TIOCSWINSZ, struct.pack("HHHH", rows, cols, 0, 0))
        os.chdir(cwd)
        os.execve("/bin/bash", ["/bin/bash", "-c", cmd], env)
    raw = b""
    while True:
        r, _, _ = select.select([fd], [], [], timeout)
        if not r:
            break
        try:
            chunk = os.read(fd, 65536)
        except OSError:
            break
        if not chunk:
            break
        if b"\x1b[6n" in chunk:          # cursor position query: answer "row 1, col 1"
            os.write(fd, b"\x1b[1;1R")
            chunk = chunk.replace(b"\x1b[6n", b"")
        raw += chunk
    _, status = os.waitpid(pid, 0)
    os.close(fd)
    return render(raw), os.waitstatus_to_exitcode(status)
