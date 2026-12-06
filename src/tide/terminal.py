# SPDX-FileCopyrightText: 2026-present asergio.branco <asergio.branco@localhost.local>
#
# SPDX-License-Identifier: MIT
"""PTY terminal widget backed by pyte for escape-sequence rendering."""

from __future__ import annotations

import os
import pty
import select
import signal
import struct
import fcntl
import termios
from pathlib import Path

import pyte
from rich.text import Text
from textual.widgets import RichLog


class PtyTerminal(RichLog):
    """A terminal emulator widget that runs a shell in a pseudo-terminal."""

    DEFAULT_CSS = """
    PtyTerminal {
        background: $surface;
        color: $text;
        padding: 0 1;
        border-top: solid $primary;
    }
    """

    can_focus = True

    def __init__(self, working_dir: str | Path | None = None, *args, **kwargs) -> None:
        super().__init__(max_lines=5000, markup=False, highlight=False, *args, **kwargs)
        self._working_dir = str(working_dir) if working_dir else os.getcwd()
        self._pid: int | None = None
        self._fd: int | None = None
        self._screen: pyte.Screen | None = None
        self._stream: pyte.ByteStream | None = None
        self._running = False
        self._last_rendered_line_count = 0

    def on_mount(self) -> None:
        self._start_shell()
        self.set_interval(0.05, self._poll_pty)

    def on_unmount(self) -> None:
        self._stop_shell()

    def _start_shell(self) -> None:
        pid, fd = pty.fork()
        if pid == 0:
            os.chdir(self._working_dir)
            shell = os.environ.get("SHELL", "/bin/bash")
            os.execvp(shell, [shell, "-l"])
            os._exit(1)
        else:
            self._pid = pid
            self._fd = fd
            self._running = True
            cols, rows = self._default_size()
            self._screen = pyte.Screen(cols, rows)
            self._screen.set_mode(pyte.modes.LNM)
            self._stream = pyte.ByteStream(self._screen)
            self._set_winsize(cols, rows)

    def _stop_shell(self) -> None:
        self._running = False
        if self._pid is not None:
            try:
                os.kill(self._pid, signal.SIGTERM)
            except ProcessLookupError:
                pass
            try:
                os.waitpid(self._pid, 0)
            except ChildProcessError:
                pass
            self._pid = None
        if self._fd is not None:
            try:
                os.close(self._fd)
            except OSError:
                pass
            self._fd = None

    def _default_size(self) -> tuple[int, int]:
        try:
            size = os.get_terminal_size()
            return size.columns, size.lines
        except OSError:
            return 80, 24

    def _set_winsize(self, cols: int, rows: int) -> None:
        if self._fd is not None:
            winsize = struct.pack("HHHH", rows, cols, 0, 0)
            fcntl.ioctl(self._fd, termios.TIOCSWINSZ, winsize)

    def _poll_pty(self) -> None:
        """Called on a timer to read available data from the PTY."""
        if not self._running or self._fd is None:
            return
        try:
            r, _, _ = select.select([self._fd], [], [], 0)
            if r:
                data = os.read(self._fd, 65536)
                if not data:
                    self._running = False
                    return
                if self._stream is not None:
                    self._stream.feed(data)
                self._render_screen()
        except OSError:
            self._running = False

    def _render_screen(self) -> None:
        if self._screen is None:
            return
        lines = self._screen.display
        # Only re-render if something changed since last render
        current = "\n".join(lines)
        if current != getattr(self, "_last_rendered", ""):
            self._last_rendered = current
            self.clear()
            for line in lines:
                stripped = line.rstrip()
                self.write(Text(stripped) if stripped else Text(""))

    def on_resize(self) -> None:
        if self._fd is not None and self._screen is not None:
            cols = max(self.size.width - 2, 20)
            rows = max(self.size.height - 1, 5)
            self._set_winsize(cols, rows)
            self._screen.resize(rows, cols)
            if self._pid is not None:
                try:
                    os.kill(self._pid, signal.SIGWINCH)
                except ProcessLookupError:
                    pass

    def on_key(self, event) -> None:
        if self._fd is None:
            return
        key = event.key
        char = event.character
        data: bytes | None = None

        if char and not key.startswith("ctrl+"):
            data = char.encode("utf-8")
        elif key == "enter":
            data = b"\r"
        elif key == "backspace":
            data = b"\x7f"
        elif key == "tab":
            data = b"\t"
        elif key == "escape":
            data = b"\x1b"
        elif key == "up":
            data = b"\x1b[A"
        elif key == "down":
            data = b"\x1b[B"
        elif key == "right":
            data = b"\x1b[C"
        elif key == "left":
            data = b"\x1b[D"
        elif key == "home":
            data = b"\x1b[H"
        elif key == "end":
            data = b"\x1b[F"
        elif key == "delete":
            data = b"\x1b[3~"
        elif key == "pageup":
            data = b"\x1b[5~"
        elif key == "pagedown":
            data = b"\x1b[6~"
        elif key.startswith("ctrl+") and len(key) == 6 and key[-1].isalpha():
            ctrl_char = chr(ord(key[-1]) - ord("a") + 1)
            data = ctrl_char.encode("utf-8")

        if data is not None:
            try:
                os.write(self._fd, data)
            except OSError:
                pass
            event.stop()
