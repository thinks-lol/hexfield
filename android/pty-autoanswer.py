#!/usr/bin/env python3
"""Run a command under a pty, echo it, and answer its interactive prompts.

Bubblewrap has no --yes flag and its prompts need a real terminal. This drives
the pty, stripping ANSI control sequences before deciding what a prompt is, and
answers from a small table so the build is reproducible rather than hand-typed.

    python3 pty-autoanswer.py --log /tmp/out.log -- <command> [args...]
"""
import os
import pty
import re
import select
import sys
import time

ANSI = re.compile(r"\x1b\[[0-9;?]*[A-Za-z]|\x1b\][^\x07]*\x07|\r")

# (regex matched against the cleaned tail, reply). First match wins.
ANSWERS = [
    (r"versionName", "1.0.0\r"),
    (r"versionCode", "1\r"),
    (r"keystore password", "\x15"),          # let the env var win if ever asked
    (r"\(Y/n\)", "\r"),                       # confirm, default yes
    (r"\(y/N\)", "\r"),
    (r"would you like", "\r"),
    (r"do you want", "\r"),
    (r":\s*$", "\r"),                         # text prompt: accept the default
]


def clean(text):
    return ANSI.sub("", text)


def main():
    argv = sys.argv[1:]
    logfile = None
    if "--log" in argv:
        i = argv.index("--log")
        logfile = argv[i + 1]
        del argv[i:i + 2]
    if "--" in argv:
        argv = argv[argv.index("--") + 1:]

    log = open(logfile, "w") if logfile else None
    pid, fd = pty.fork()
    if pid == 0:
        os.execvp(argv[0], argv)

    raw_tail = ""
    answers = 0
    last_output = time.time()
    answered_at = 0.0
    deadline = time.time() + 2400

    while time.time() < deadline:
        readable, _, _ = select.select([fd], [], [], 0.3)
        if readable:
            try:
                chunk = os.read(fd, 4096)
            except OSError:
                break
            if not chunk:
                break
            text = chunk.decode("utf-8", "replace")
            sys.stdout.write(text)
            sys.stdout.flush()
            if log:
                log.write(text)
                log.flush()
            raw_tail = (raw_tail + text)[-600:]
            last_output = time.time()
            continue

        if time.time() - last_output > 1.0 and time.time() - answered_at > 1.5:
            tail = clean(raw_tail).strip()
            if tail:
                for pattern, reply in ANSWERS:
                    if re.search(pattern, tail, re.I):
                        os.write(fd, reply.encode())
                        answers += 1
                        answered_at = time.time()
                        raw_tail = ""
                        print(f"\n[autoanswer] #{answers} -> {pattern!r} reply={reply!r}", flush=True)
                        break

    try:
        _, status = os.waitpid(pid, 0)
    except ChildProcessError:
        status = 0
    code = status >> 8
    print(f"\n[autoanswer] prompts answered: {answers}; exit code: {code}")
    if log:
        log.close()
    sys.exit(code)


if __name__ == "__main__":
    main()
