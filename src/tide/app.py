# SPDX-FileCopyrightText: 2026-present asergio.branco <asergio.branco@localhost.local>
#
# SPDX-License-Identifier: MIT
"""Main Textual IDE application."""

from __future__ import annotations

from pathlib import Path

from textual.app import App, ComposeResult
from textual.binding import Binding
from textual.containers import Horizontal, Vertical
from textual.widgets import DirectoryTree, Footer, Header, TabbedContent
from textual.widgets.tree import TreeNode

from .editor import EditorTabs
from .terminal import PtyTerminal


class TextIDE(App):
    """A terminal-based IDE built with Textual."""

    TITLE = "tide"

    CSS = """
    Screen {
        layout: horizontal;
    }

    #editor-pane {
        width: 1fr;
        height: 1fr;
    }

    #right-pane {
        width: 35;
        height: 1fr;
        dock: right;
    }

    #file-tree {
        height: 1fr;
        border-bottom: solid $primary;
    }

    #terminal {
        height: 12;
        dock: bottom;
    }

    #terminal.hidden {
        display: none;
    }

    EditorTabs {
        height: 1fr;
    }
    """

    BINDINGS = [
        Binding("ctrl+s", "save_file", "Save"),
        Binding("ctrl+w", "close_file", "Close"),
        Binding("ctrl+t", "toggle_terminal", "Terminal"),
    ]

    def __init__(self, path: str | Path | None = None) -> None:
        super().__init__()
        self._root_path = Path(path).resolve() if path else Path.cwd()
        if self._root_path.is_file():
            self._root_dir = self._root_path.parent
            self._initial_file = self._root_path
        else:
            self._root_dir = self._root_path
            self._initial_file = None

    def compose(self) -> ComposeResult:
        yield Header()
        with Horizontal():
            yield EditorTabs(id="editor-pane")
            with Vertical(id="right-pane"):
                yield DirectoryTree(str(self._root_dir), id="file-tree")
                yield PtyTerminal(working_dir=str(self._root_dir), id="terminal")
        yield Footer()

    def on_mount(self) -> None:
        self.title = f"tide — {self._root_dir}"
        if self._initial_file is not None:
            self.query_one(EditorTabs).open_file(self._initial_file)

    def on_directory_tree_file_selected(
        self, event: DirectoryTree.FileSelected
    ) -> None:
        self.query_one(EditorTabs).open_file(event.path)

    def action_save_file(self) -> None:
        editor_tabs = self.query_one(EditorTabs)
        if editor_tabs.save_current():
            self.notify("File saved", severity="information")
        else:
            self.notify("No file to save", severity="warning")

    def action_close_file(self) -> None:
        self.query_one(EditorTabs).close_current()

    def action_toggle_terminal(self) -> None:
        terminal = self.query_one("#terminal", PtyTerminal)
        terminal.toggle_class("hidden")
        if not terminal.has_class("hidden"):
            terminal.focus()
