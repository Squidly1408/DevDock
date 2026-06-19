# DevDock 🐳

An all-in-one developer utility hub — a toolbox for coding, AI, files, packages, learning, and project setup.

## Features

- **AI Tools** — Prompt generator, code explainer, refactor helper, README generator, commit message generator, regex generator, API playground
- **Code Tools** — Formatter, minifier, JSON/YAML/XML/CSV converter, gitignore & license generator, line counter, find & replace, folder structures
- **Package Tools** — requirements.txt generator, package detector, venv creator, package search
- **Learning** — Notes, flashcards, resource tracker
- **Templates** — Download and reuse starter project templates (Python CLI, Flask, FastAPI, Discord bot, etc.)
- **File Tools** — Bulk file renamer, duplicate finder, folder tree visualiser, ZIP helper
- **Git & GitHub Tools** — Repo init, commit helper, changelog generator
- **Developer Calculators** — Base64 encoder/decoder, hash generator, UUID generator, timestamp converter, hourly rate calculator
- **Web / URL Tools** — Link extractor, page metadata reader
- **Settings** — Theme selector, API key storage, export/import settings

## Setup

### Requirements

- Python 3.10+
- pip

### Installation

```bash
# Clone or download the project
cd DevDock

# Install dependencies
pip install -r requirements.txt

# Run the app
python main.py
```

### Optional API Keys

For AI tools (Code Explainer, README Generator, etc.), configure your API keys in **Settings → API Keys**:

- **Anthropic** — Get a key at https://console.anthropic.com
- **OpenAI** — Get a key at https://platform.openai.com

## Project Structure

```
DevDock/
├── main.py              # Entry point
├── requirements.txt
├── app/
│   ├── app.py           # Main application controller
│   ├── database.py      # SQLite storage (history, notes, flashcards)
│   ├── settings.py      # Settings manager (JSON)
│   ├── plugin_manager.py# Plugin discovery system
│   └── ui/
│       ├── main_window.py
│       ├── sidebar.py
│       └── dashboard.py
├── tools/
│   ├── base_tool.py     # Abstract base for all tools
│   ├── registry.py      # Tool registration
│   ├── ai_tools/
│   ├── code_tools/
│   ├── package_tools/
│   ├── learning/
│   ├── templates/
│   ├── file_tools/
│   ├── git_tools/
│   ├── calculators/
│   ├── web_tools/
│   └── settings_tools/
├── templates/           # Starter project templates
└── data/                # SQLite database & exports
```

## Adding a Plugin

Create a file in `tools/` (or a subdirectory) that contains a class inheriting from `BaseTool`:

```python
from tools.base_tool import BaseTool
import customtkinter as ctk

class MyTool(BaseTool):
    name = "My Tool"
    description = "Does something cool"
    category = "code_tools"
    icon = "🔧"
    tags = ["utility", "cool"]

    def build(self, parent):
        frame = ctk.CTkFrame(parent, fg_color="transparent")
        ctk.CTkLabel(frame, text="Hello from My Tool!").pack(pady=20)
        return frame
```

DevDock auto-discovers all `BaseTool` subclasses on startup.

## License

MIT License — see [LICENSE](LICENSE)
