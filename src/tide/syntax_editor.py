# SPDX-FileCopyrightText: 2026-present asergio.branco <asergio.branco@localhost.local>
#
# SPDX-License-Identifier: MIT
"""TextArea subclass with Pygments-based syntax highlighting.

Textual's built-in TextArea uses tree-sitter for syntax highlighting, which
requires optional dependencies. This subclass instead uses Pygments (already
a Textual dependency) to tokenize code and populate the internal ``_highlights``
map with tree-sitter-compatible highlight names, so the built-in editor themes
apply correctly.
"""

from __future__ import annotations

from pygments.lexers import get_lexer_by_name, guess_lexer_for_filename
from pygments.token import Token, _TokenType
from pygments.util import ClassNotFound
from textual.widgets import TextArea

# Map Pygments token types to tree-sitter highlight names understood by
# Textual's built-in TextArea themes.
_TOKEN_TO_HIGHLIGHT: list[tuple[_TokenType, str]] = [
    (Token.Keyword, "keyword"),
    (Token.Name.Function, "function"),
    (Token.Name.Method, "method"),
    (Token.Name.Class, "class"),
    (Token.Name.Builtin, "type.builtin"),
    (Token.Name.Builtin.Pseudo, "variable.builtin"),
    (Token.Name.Decorator, "function"),
    (Token.Name.Namespace, "keyword"),
    (Token.Literal.String, "string"),
    (Token.Literal.Number, "number"),
    (Token.Comment, "comment"),
    (Token.Operator, "operator"),
    (Token.Punctuation, "punctuation.bracket"),
    (Token.Name.Attribute, "variable"),
    (Token.Name.Tag, "tag"),
    (Token.Name.Label, "json.label"),
    (Token.Keyword.Type, "type"),
    (Token.Name.Constant, "constant.builtin"),
]


def _pygments_to_highlight_name(token_type: _TokenType) -> str | None:
    """Map a Pygments token type to a tree-sitter highlight name."""
    for prefix, name in _TOKEN_TO_HIGHLIGHT:
        if token_type in prefix:
            return name
    return None


class SyntaxTextArea(TextArea):
    """A TextArea that highlights code using Pygments instead of tree-sitter."""

    def __init__(self, *args, **kwargs) -> None:
        self._lexer = None
        super().__init__(*args, **kwargs)

    def _set_lexer_for_language(self, language: str | None) -> None:
        if language and language != "text":
            try:
                self._lexer = get_lexer_by_name(language)
            except ClassNotFound:
                self._lexer = None
        else:
            self._lexer = None

    @classmethod
    def code_editor(cls, *args, **kwargs) -> "SyntaxTextArea":
        """Create a code editor instance, like TextArea.code_editor but with
        Pygments-based highlighting."""
        kwargs.setdefault("theme", "monokai")
        kwargs.setdefault("show_line_numbers", True)
        kwargs.setdefault("soft_wrap", False)
        kwargs.setdefault("tab_behavior", "indent")
        instance = cls(*args, **kwargs)
        instance._set_lexer_for_language(kwargs.get("language"))
        return instance

    def _build_highlight_map(self) -> None:
        """Build the highlight map using Pygments instead of tree-sitter."""
        self._line_cache.clear()
        highlights = self._highlights
        highlights.clear()

        lexer = getattr(self, "_lexer", None)
        if lexer is None:
            # Try to set the lexer from the current language
            self._set_lexer_for_language(getattr(self, "language", None))
            lexer = getattr(self, "_lexer", None)
            if lexer is None:
                return

        text = self.document.text if hasattr(self.document, "text") else str(self.document)
        if not text:
            return

        # Tokenize the full text and compute byte offsets per line
        lines = text.split("\n")
        # Build a mapping from absolute byte offset to (line_index, byte_offset_in_line)
        line_start_offsets: list[int] = []
        offset = 0
        for line in lines:
            line_start_offsets.append(offset)
            offset += len(line.encode("utf-8")) + 1  # +1 for the newline

        pos = 0
        for tok_type, tok_val in lexer.get_tokens(text):
            if not tok_val:
                continue
            val_bytes = tok_val.encode("utf-8")
            val_len = len(val_bytes)
            name = _pygments_to_highlight_name(tok_type)
            if name is None:
                pos += val_len
                continue

            # Distribute the token across lines if it spans multiple lines
            start = pos
            end = pos + val_len
            for line_idx, line_start in enumerate(line_start_offsets):
                line_end = line_start + len(lines[line_idx].encode("utf-8"))
                tok_start_in_line = max(start, line_start) - line_start
                tok_end_in_line = min(end, line_end) - line_start
                if tok_end_in_line > tok_start_in_line:
                    if start >= line_start and end <= line_end:
                        # Token fits entirely in this line
                        highlights[line_idx].append((tok_start_in_line, tok_end_in_line, name))
                    elif start < line_end and end > line_start:
                        # Token spans this line
                        highlights[line_idx].append(
                            (tok_start_in_line, tok_end_in_line if end <= line_end else None, name)
                        )
            pos = end

        # Sort highlights by start position for each line
        for line_idx in highlights:
            highlights[line_idx].sort(key=lambda h: h[0])

    def _watch_language(self, language: str | None) -> None:
        """Update the lexer when the language changes."""
        self._set_lexer_for_language(language)
        self._build_highlight_map()
