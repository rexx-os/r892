"""Colorful banner + terminal animation (owner branding)."""

import os
import sys
import time
from contextlib import contextmanager

from . import OWNER, TELEGRAM, INSTAGRAM

E = "\033"
BORDER = E + "[38;5;51m"
RESET = E + "[0m"
SUB = E + "[1;38;5;250m"
TITLE = E + "[1;38;5;226m"
OWNER_C = E + "[1;38;5;226m"
TG_C = E + "[1;38;5;45m"
IG_C = E + "[1;38;5;201m"
OK_C = E + "[1;38;5;42m"
ERR_C = E + "[1;38;5;196m"
GRAD = [45, 51, 87, 123, 159, 195]

ART = [
    '██████╗  █████╗     ████████╗ ██████╗  ██████╗ ██╗     ',
    '██╔══██╗██╔══██╗    ╚══██╔══╝██╔═══██╗██╔═══██╗██║     ',
    '██████╔╝╚█████╔╝       ██║   ██║   ██║██║   ██║██║     ',
    '██╔══██╗██╔══██╗       ██║   ██║   ██║██║   ██║██║     ',
    '██║  ██║╚█████╔╝       ██║   ╚██████╔╝╚██████╔╝███████╗',
    '╚═╝  ╚═╝ ╚════╝        ╚═╝    ╚═════╝  ╚═════╝ ╚══════╝',
]

SUBTITLE = "ANDROID SHRINKER  &  OBFUSCATOR"


def color_on():
    if os.environ.get("NO_COLOR"):
        return False
    return sys.stdout.isatty() or os.environ.get("FORCE_COLOR") == "1"


def paint(text, code, on=None):
    on = color_on() if on is None else on
    return (code + text + RESET) if on else text


def term_width(default=80):
    try:
        return int(os.environ.get("COLUMNS") or os.get_terminal_size().columns)
    except Exception:
        return default


def _rows(width, pad):
    pairs = (("OWNER", OWNER, OWNER_C), ("TELEGRAM", TELEGRAM, TG_C), ("INSTAGRAM", INSTAGRAM, IG_C))
    return [(" " * pad + "%-10s: %s" % (label, value)).ljust(width) for label, value, _ in pairs]


def _boxed(inner, body_lines, top_only=False):
    out = [BORDER + "\u2554" + "\u2550" * inner + "\u2557" + RESET]
    out += body_lines
    out.append(BORDER + "\u255a" + "\u2550" * inner + "\u255d" + RESET)
    return out


def banner_big():
    inner = max(len(ART[0]), len(SUBTITLE) + 6) + 2
    left = (inner - len(ART[0])) // 2
    body = [BORDER + "\u2551" + " " * inner + "\u2551" + RESET]
    for i, line in enumerate(ART):
        body.append(BORDER + "\u2551" + RESET + paint((" " * left + line).ljust(inner), E + "[38;5;%dm" % GRAD[i % 6]) + BORDER + "\u2551" + RESET)
    body.append(BORDER + "\u2551" + " " * inner + "\u2551" + RESET)
    body.append(BORDER + "\u2551" + RESET + paint(SUBTITLE.center(inner), SUB) + BORDER + "\u2551" + RESET)
    body.append(BORDER + "\u2560" + "\u2550" * inner + "\u2563" + RESET)
    for i, row in enumerate(_rows(inner, 2)):
        body.append(BORDER + "\u2551" + RESET + paint(row, (OWNER_C, TG_C, IG_C)[i]) + BORDER + "\u2551" + RESET)
    return _boxed(inner, body)


def banner_small():
    inner = 42
    body = [BORDER + "\u2551" + RESET + paint("R 8   T O O L".center(inner), TITLE) + BORDER + "\u2551" + RESET,
            BORDER + "\u2551" + RESET + paint("Android shrinker & obfuscator".center(inner), SUB) + BORDER + "\u2551" + RESET,
            BORDER + "\u2560" + "\u2550" * inner + "\u2563" + RESET]
    for i, row in enumerate(_rows(inner, 1)):
        body.append(BORDER + "\u2551" + RESET + paint(row, (OWNER_C, TG_C, IG_C)[i]) + BORDER + "\u2551" + RESET)
    return _boxed(inner, body)


def show_banner(force=False):
    if not force and (os.environ.get("R8S2_QUIET") or os.environ.get("R8TOOL_QUIET")):
        return
    lines = banner_big() if term_width() >= 60 else banner_small()
    sys.stdout.write("\n" + "\n".join(lines) + "\n\n")
    sys.stdout.flush()


FRAMES = "\u280b\u2819\u2839\u2838\u283c\u2834\u2826\u2827\u2807\u280f"


@contextmanager
def spinner(message, enabled=True):
    live = enabled and sys.stdout.isatty() and not os.environ.get("NO_COLOR")
    if not live:
        yield
        return
    import threading
    stop = {"v": False}

    def run():
        i = 0
        while not stop["v"]:
            sys.stdout.write("\r" + BORDER + FRAMES[i % len(FRAMES)] + RESET + " " + message)
            sys.stdout.flush()
            time.sleep(0.07)
            i += 1

    thread = threading.Thread(target=run, daemon=True)
    thread.start()
    try:
        yield
    finally:
        stop["v"] = True
        thread.join(timeout=0.4)
        sys.stdout.write("\r" + " " * (len(message) + 4) + "\r")
        sys.stdout.flush()


def step(message, ok=True):
    mark = "\u2714" if ok else "\u2718"
    sys.stdout.write("  " + paint(mark, OK_C if ok else ERR_C) + " " + message + "\n")
    sys.stdout.flush()
