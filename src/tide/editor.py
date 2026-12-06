# SPDX-FileCopyrightText: 2026-present asergio.branco <asergio.branco@localhost.local>
#
# SPDX-License-Identifier: MIT
"""Code editor widget with tabbed file support."""

from __future__ import annotations

from pathlib import Path

from textual.widgets import TabbedContent, TabPane, TextArea

from .syntax_editor import SyntaxTextArea


class EditorTabs(TabbedContent):
    """Tabbed container holding one syntax-highlighted editor per open file."""

    DEFAULT_CSS = """
    EditorTabs {
        height: 1fr;
    }
    """

    def __init__(self, *args, **kwargs) -> None:
        super().__init__(*args, **kwargs)
        self._file_paths: dict[str, Path] = {}

    @property
    def current_editor(self) -> TextArea | None:
        pane = self.active_pane
        if pane is None:
            return None
        editors = pane.query(TextArea)
        return editors.first() if editors else None

    @property
    def current_file_path(self) -> Path | None:
        return self._file_paths.get(self.active)

    @staticmethod
    def _tab_id(path: Path) -> str:
        """Generate a valid Textual id from a file path."""
        return "tab-" + "".join(c if c.isalnum() or c in "-_" else "_" for c in str(path))

    def open_file(self, path: str | Path) -> None:
        path = Path(path).resolve()
        key = self._tab_id(path)
        if key in self._file_paths:
            self.active = key
            return

        try:
            content = path.read_text(encoding="utf-8")
        except (OSError, UnicodeDecodeError):
            content = ""

        language = self._detect_language(path)
        editor = SyntaxTextArea.code_editor(language=language)
        editor.load_text(content)

        pane = TabPane(path.name, editor, id=key)
        self._file_paths[key] = path
        self.add_pane(pane)
        self.active = key

    def save_current(self) -> bool:
        editor = self.current_editor
        file_path = self.current_file_path
        if editor is None or file_path is None:
            return False
        try:
            file_path.write_text(editor.text, encoding="utf-8")
            return True
        except OSError:
            return False

    def close_current(self) -> None:
        key = self.active
        if key in self._file_paths:
            self.remove_pane(key)
            del self._file_paths[key]

    @staticmethod
    def _detect_language(path: Path) -> str:
        ext_map = {
            ".py": "python",
            ".js": "javascript",
            ".ts": "typescript",
            ".html": "html",
            ".css": "css",
            ".json": "json",
            ".md": "markdown",
            ".sh": "bash",
            ".rs": "rust",
            ".go": "go",
            ".c": "c",
            ".cpp": "cpp",
            ".h": "c",
            ".java": "java",
            ".rb": "ruby",
            ".toml": "toml",
            ".yaml": "yaml",
            ".yml": "yaml",
            ".xml": "xml",
            ".sql": "sql",
        }
        return ext_map.get(path.suffix.lower(), "text")
