# tide (text-ide)

![tide icon](assets/icon.png)

A terminal-based IDE built with [Textual](https://github.com/textualize/textual/), designed for developers who work in terminal-only environments or on low-end machines.

## Features

- **Code editor** with syntax highlighting (powered by Pygments) and line numbers
- **File tree** panel for browsing and opening files in any directory
- **Tabbed editing** — open multiple files, switch between them with tabs
- **Integrated PTY terminal** — run shell commands without leaving the IDE
- **Lightweight** — runs entirely in the terminal, no GUI required

## Screenshot / Layout

![tide screenshot Main Window](assets/screenshots/tide_screenshot_main_window.png)

```
+------------------------------------------+------------------+
|                                          |   File Tree      |
|         Code Editor (tabs)               |                  |
|                                          +------------------+
|                                          |   Terminal       |
+------------------------------------------+------------------+
```

- **Left panel**: code editor with syntax-highlighted tabs
- **Right panel (top)**: file tree of the opened folder
- **Right panel (bottom)**: PTY terminal running your shell

## Installation

### From source (with uv)

```console
git clone <repository-url>
cd text-ide
uv sync
```

### Requirements

- Python >= 3.8
- Dependencies: `textual>=0.73.0`, `pyte>=0.8.2`

## Usage

Open a folder:

```console
uv run tide myfolder
```

Open a specific file:

```console
uv run tide path/to/myfile.py
```

Open the current directory:

```console
uv run tide
```

You can also run it as a module:

```console
uv run python -m text_ide myfolder
```

## Keybindings

| Key       | Action                          |
|-----------|---------------------------------|
| `ctrl+s`  | Save the current file           |
| `ctrl+w`  | Close the current editor tab    |
| `ctrl+t`  | Show / hide the terminal panel  |

## Supported Languages

Syntax highlighting is available for the following file types:

| Extension       | Language   |
|-----------------|------------|
| `.py`           | Python     |
| `.js`           | JavaScript |
| `.ts`           | TypeScript |
| `.html`         | HTML       |
| `.css`          | CSS        |
| `.json`         | JSON       |
| `.md`           | Markdown   |
| `.sh`           | Bash       |
| `.rs`           | Rust       |
| `.go`           | Go         |
| `.c`, `.h`      | C          |
| `.cpp`          | C++        |
| `.java`         | Java       |
| `.rb`           | Ruby       |
| `.toml`         | TOML       |
| `.yaml`, `.yml` | YAML       |
| `.xml`          | XML        |
| `.sql`          | SQL        |

Files with unknown extensions are opened as plain text.


## License

`text-ide` is distributed under the terms of the [MIT](https://spdx.org/licenses/MIT.html) license.
