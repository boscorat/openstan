# AGENTS.md — Developer & Agent Guide for `openstan`

## Project Overview

`openstan` is a Python/PySide6 desktop application for bank statement analysis and
visualization. MVP architecture with SQLite backing via Qt's `QSqlDatabase` layer.

---

## Environment & Package Manager

- **Python ≥ 3.14** is required.
- **`uv`** is the sole package/build manager. Do **not** use `pip`, `poetry`, or `conda`.
- Install dependencies: `uv sync --group dev`
- Set up Git hooks: `python scripts/setup_precommit.py` (or run as part of setup below)
- Run the app: `uv run openstan`  or  `uv run python -m openstan`

### Quick Start

```bash
# Clone and set up (one-time)
git clone https://github.com/boscorat/openstan.git
cd openstan
uv sync --group dev
python scripts/setup_precommit.py

# Start developing
git checkout -b my-feature
git add .
git commit -m "..."  # ← hooks run automatically
```

---

## Build / Lint / Type-Check Commands

```bash
# Lint (Ruff — default E + F rules, 88-char line length)
uv run ruff check src/

# Auto-fix lint issues
uv run ruff check --fix src/

# Format code (Ruff formatter, 88-char lines, double quotes)
uv run ruff format src/

# Type-check (Meta's Pyrefly — NOT mypy)
uv run pyrefly check
```

---

## Pre-Commit Hooks

A suite of `pre-commit` hooks runs automatically before each commit to enforce code quality and
prevent out-of-sync auto-generated files.

### Setup

After cloning, install the hooks once:

```bash
uv sync --group dev
python scripts/setup_precommit.py
```

The setup script runs `pre-commit install` automatically, which installs the git hook that runs
on every commit. The script is idempotent (safe to run multiple times) and essential for
git worktrees — run it once per worktree.

### What Runs On Each Commit

| Hook | Purpose | Auto-fixes? |
|------|---------|------------|
| `generate-issue-template` | Syncs GitHub issue template bank dropdown from BSP configs | Yes (if BSP version changes) |
| `generate-bank-data` | Syncs supported banks documentation from BSP configs | Yes (if BSP version changes) |
| `ruff-check` | Lints Python code (safe fixes only) | Yes |
| `ruff-format` | Formats Python code | Yes |
| `pyrefly` | Type-checks Python code | No (must fix manually) |

### Workflow

```bash
# Make changes and stage them
git add .

# Commit — hooks run automatically
git commit -m "feat: add new feature"
# → Ruff auto-fixes lint + formatting issues
# → Generation scripts auto-update if BSP version changed
# → Pyrefly type-checks (may block if errors)
# → If all pass, commit succeeds
```

**Cost:** ~5–6 seconds per commit (negligible)

### Git Worktrees

If you use git worktrees, run the setup script once per worktree after creating it:

```bash
# Create a worktree
git worktree add ../openstan.worktrees/my-feature my-feature

# Install hooks in the new worktree
cd ../openstan.worktrees/my-feature
python scripts/setup_precommit.py
```

Each worktree maintains its own `.git/hooks/` directory, so the setup step is necessary.

### Bypassing Hooks (Emergency Only)

If you need to bypass hooks for a specific commit:

```bash
git commit --no-verify
```

**Use sparingly.** Commits that skip hooks may still fail CI.

---

## Pre-PR Checklist

**Always run all of the following before opening or updating a pull request.**
These mirror the steps in `.github/workflows/ci.yml` and will be enforced by GitHub Actions.

```bash
# 1. Lint
uv run ruff check .

# 2. Format check (do NOT skip — ruff format changes are required to pass CI)
uv run ruff format --check .
# Auto-fix if needed:
uv run ruff format .

# 3. Type check
uv run pyrefly check

# 4. Tests
uv run pytest tests/ -v
```

All four commands must exit cleanly (zero errors) before the PR is opened or force-pushed.

---

## Tests

Pytest is included in the `dev` dependency group and available after `uv sync --group dev`.

```bash
# Run all tests
uv run pytest

# Run a single test file
uv run pytest tests/path/to/test_file.py

# Run a single test function
uv run pytest tests/path/to/test_file.py::test_function_name

# Run a single test class method
uv run pytest tests/path/to/test_file.py::TestClass::test_method

# Run unit tests only (fastest path)
uv run pytest tests/unit/ -v

# Run with integration tests (requires anonymised PDFs from bank-statement-data repo)
uv run pytest tests/ -v

# Run with helper script
uv run python scripts/test_runner.py unit
```

Tests that need anonymised PDF fixtures skip gracefully when unavailable. See `TESTING.md` for details.

---

## Code Style

### Formatter & Linter

- **Ruff** handles both linting and formatting. No Black, no isort, no Flake8.
- Line length: **88 characters**.
- Indent: **4 spaces**.
- Quote style: **double quotes** (Ruff formatter default).
- Always run `uv run ruff format src/` before committing.

### Type Checking

- Use **Pyrefly** (`uv run pyrefly check`), not mypy.
- Annotate all function return types (`-> None`, `-> bool`, `-> tuple[bool, str, str]`).
- Annotate local variables where it improves clarity.
- Keep `__all__: list[str]` in every `__init__.py`.

### Multi-exception syntax

Both forms below are **valid Python 3.14** and semantically identical:

```python
except ValueError, TypeError:     # valid — bare-comma form, preferred by ruff format
except (ValueError, TypeError):   # valid — parenthesised form, also acceptable
```

**`ruff format` actively removes the parentheses**, converting the parenthesised form
to the bare-comma form on save. Do not "fix" bare-comma except clauses — they are correct
and Ruff-idiomatic. Do not flag `except A, B:` as Python 2 syntax; in Python 3.14 it
parses as a tuple of exception types, equivalent to `except (A, B):`.

### Commit Messages

This project uses [Conventional Commits](https://www.conventionalcommits.org/).
All commit messages must follow the format:

```
<type>(<scope>): <description>
```

Allowed types: `feat`, `fix`, `docs`, `build`, `ci`, `refactor`, `test`, `chore`.

Examples:
- `feat: add Monzo bank parser support`
- `fix: prevent crash when importing empty PDF`
- `docs: update installation instructions`
- `ci: add changelog generation to release workflow`

The changelog is auto-generated from commit messages on each release.

---

## Widget Library

All Qt widgets **must** use the `Stan`-prefixed subclasses from
`src/openstan/components.py` rather than the raw PySide6 originals.
These subclasses set `setAutoFillBackground(True)` and apply app-wide defaults
(alternating row colours, selection behaviour, etc.) for correct appearance on
both light and dark themes.

### Quick reference — Stan subclass → Qt base

| Stan class | Qt base | Notes |
|---|---|---|
| `StanWidget` | `QWidget` | Base for all custom panels/panes |
| `StanLabel` | `QLabel` | Markdown text format enabled |
| `StanMutedLabel` | `StanLabel` | De-emphasised colour, theme-aware |
| `StanHeaderLabel` | `StanLabel` | Bold font weight |
| `StanThemedPixmapLabel` | `StanLabel` | SVG icon that reloads on theme change |
| `StanButton` | `QPushButton` | `min_width=200`; use `set_themed_icon()` for SVG icons |
| `StanHelpIcon` | `QPushButton` | Focusable info-icon with tooltip |
| `StanToolButton` | `QToolButton` | |
| `StanCheckBox` | `QCheckBox` | |
| `StanRadioButton` | `QRadioButton` | |
| `StanComboBox` | `QComboBox` | |
| `StanLineEdit` | `QLineEdit` | |
| `StanDateEdit` | `QDateEdit` | Calendar popup enabled |
| `StanListWidget` | `QListWidget` | Alternating row colours |
| `StanTableView` | `QTableView` | No grid, no vertical header, ResizeToContents |
| `StanTableWidget` | `QTableWidget` | No edit triggers, stretch last section |
| `StanTreeView` | `QTreeView` | Alternating row colours, uniform row heights |
| `StanGroupBox` | `QGroupBox` | |
| `StanScrollArea` | `QScrollArea` | |
| `StanScrollAreaLabel` | `StanScrollArea` | Word-wrapped label with scrollbars on overflow; delegates all `QLabel` methods |
| `StanFrame` | `QFrame` | Panel/Sunken/StyledPanel — **not** for line separators |
| `StanTabWidget` | `QTabWidget` | |
| `StanForm` | `QFormLayout` | Right-aligned labels, 15 px spacing |
| `StanDialog` | `QDialog` | Modal, auto-fill |
| `StanWizard` | `QWizard` | Modal, auto-fill |
| `StanWizardPage` | `QWizardPage` | |
| `StanErrorMessage` | `QDialog` | Modal error dialog — call `.showMessage(str)` |
| `StanInfoMessage` | `QMessageBox` | For Yes/Cancel confirmations before destructive actions |
| `StanPolarsModel` | `QAbstractTableModel` | Polars DataFrame table model |
| `StanProgressBar` | `QProgressBar` | |

### Scrollable dialogs

`StanDialog` subclasses can call `self.make_scrollable()` in `__init__` to enable automatic scroll wrapping:

```python
def __init__(self, parent=None) -> None:
    super().__init__(parent)
    self.make_scrollable()  # Enable scrollable content
    # ... rest of setup ...
    outer = QVBoxLayout()
    # ... populate layout ...
    self.setLayout(outer)  # Automatically wrapped in scroll area
```

When `make_scrollable()` is called before `setLayout()`, the dialog transparently wraps the
layout in a `StanScrollArea` so scrollbars appear only when content exceeds the visible area.

### Permitted raw Qt usage

- **`QFrame` as a line separator** — `StanFrame` has full panel styling;
  for a `VLine`/`HLine` divider use `QFrame` directly and set shape/shadow manually.
- **`QWidget.setTabOrder(a, b)`** — static utility call; not a widget instantiation.
- **`QMessageBox.information / .warning / .critical` (static)** — one-shot
  non-interactive notifications. Use `StanInfoMessage` for confirmations
  that require a Yes / Cancel choice.
- Layout classes (`QHBoxLayout`, `QVBoxLayout`, `QSortFilterProxyModel`,
  `QStackedWidget`, `QSplitter`, `QSizePolicy`, `QHeaderView`, etc.) — no
  `Stan` equivalents; use the Qt originals.

---

## Naming Conventions

### Files
- All module files: `snake_case.py`
- Follow the `<domain>_<layer>.py` pattern:
  `project_model.py`, `project_view.py`, `project_presenter.py`

### Classes
- Application-specific Qt widgets: `Stan` prefix + `PascalCase`
  (`StanButton`, `StanLabel`, `StanFrame`, `StanTreeView`, `StanErrorMessage`)
- Domain classes: `PascalCase` with layer suffix
  (`ProjectModel`, `StatementQueueView`, `AdminPresenter`)
- Worker threads: `PascalCase` + `Worker` suffix (`SQWorker`)
- Signal containers: `PascalCase` + `Signals` suffix (`WorkerSignals`)
- Main window: `Stan` (no suffix)

### Functions & Methods
- **`snake_case`** for all Python-defined methods.
- Qt-mandated overrides that Qt expects in `camelCase` (e.g. `rowCount`,
  `closeEvent`) are written in `camelCase` with `# noqa: N802` if needed.
- Event handler slots: `on_<event>` or descriptive verb phrases
  (`on_model_updated`, `run_import`, `update_progress`).
- Model CRUD methods: `add_record`, `delete_record_by_id`, `delete_records`,
  `clear_records`.

### Variables & Constants
- Local variables and instance attributes: **`snake_case`**.
- Module-level constants: `UPPER_SNAKE_CASE` (e.g. `NEW_RECORD_STATUS = 8`).
- Private module-level DDL strings: `_UPPER_SNAKE_CASE`
  (e.g. `_DDL_TABLES`, `_DDL_VIEW`, `_STATUS_ROWS`).
- Prefer `project_id`, `session_id`, `user_id` (snake_case) for ID variables;
  legacy `sessionID`/`userID` camelCase exists in older code — do not extend it.

### Signals
- `Signal` class attributes: **`snake_case`**
  (`db_updated`, `model_updated`, `import_finished`, `path_or_name_changed`).
- Import `Signal` directly from `PySide6.QtCore`; do not alias it.

---

## Import Style

### Ordering (PEP 8; isort not enforced but follow this order)
1. Standard library (`os`, `sys`, `pathlib`, `datetime`, `uuid`, `typing`)
2. Third-party (`bank_statement_parser`, `PySide6.*`)
3. First-party (`openstan.*`)

Separate each group with a blank line.

### Named Imports Only
- Always import Qt classes by name:
  `from PySide6.QtCore import QObject, Signal, Slot`
- No wildcard imports (`from PySide6.QtWidgets import *` is forbidden).
- No default imports from internal modules.

### Absolute Internal Imports
- Always use **absolute** package paths for internal imports:
  `from openstan.models.project_model import ProjectModel`
- **No relative imports** (`from .project_model import ...`).

### `TYPE_CHECKING` Guard (required in all presenters)
Use this pattern to break circular imports at runtime while preserving static analysis:

```python
from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from openstan.models.project_model import ProjectModel
    from openstan.views.project_view import ProjectView
```

Annotate constructor parameters with string literals:
```python
def __init__(self, model: "ProjectModel", view: "ProjectView") -> None:
```

---

## Architecture

### MVP Layers (strict separation)
| Layer | Location | Responsibility |
|---|---|---|
| **Model** | `src/openstan/models/` | Qt SQL models (`QSqlTableModel`), CRUD, signals |
| **View** | `src/openstan/views/` | Widget layout only — **zero business logic** |
| **Presenter** | `src/openstan/presenters/` | All signal/slot wiring, business logic |

- Views expose widget references publicly; they never connect their own signals.
- Presenters receive model and view at `__init__` and own all connections.
- `StanPresenter` is the top-level coordinator for cross-presenter signals and
  application-level startup (user setup, session init, project sync).

### Database Access Rules
- `gui.db` (SQLite): accessed **only** via `QSqlDatabase` / `QSqlTableModel`
  subclasses at runtime. Raw `sqlite3` is used only in `create_gui_db.py`
  for initial schema bootstrap.
- `project.db` (data mart): **never** accessed directly from `openstan`.
  All mart interactions must go through the `bank_statement_parser` API (D001).
- The `event_log` table is populated exclusively by SQLite-level triggers —
  presenters and models must **never** write to it directly (NFR-4).

### Worker Thread Pattern
```python
class WorkerSignals(QObject):
    finished = Signal()
    progress = Signal(int)


class SQWorker(QRunnable):
    def __init__(self) -> None:
        super().__init__()
        self.signals = WorkerSignals()

    def run(self) -> None:
        # background work here
        self.signals.progress.emit(50)
        self.signals.finished.emit()


QThreadPool.globalInstance().start(worker)
```

### Model Return Convention
All model mutation methods return a **3-tuple**:
```python
(success: bool, record_id: str, message: str)
```
Callers must check `result[0]` and handle the `False` case.

---

## Error Handling

- Use `StanErrorMessage` for database errors and unrecoverable failures — always modal,
  shown via `.showMessage(str, context_object=None)`.
  - Users can copy error messages to clipboard via the "Copy" button
  - Users can open a GitHub issue with pre-filled error details via "Open GitHub Issue" button
  - Optional `context_object` parameter: pass a string describing the object/context that
    triggered the error (e.g., `"ProjectModel.delete_record(project_id=123)"`). This will be
    included in the GitHub issue if the user chooses to open one. **Do not include sensitive
    personal data in context_object.**
  
  **Example without context:**
  ```python
  StanErrorMessage(parent=self.view).showMessage("Database connection failed")
  ```

  **Example with context (optional):**
  ```python
  StanErrorMessage(parent=self.view).showMessage(
      "Failed to delete project",
      context_object="AdminPresenter.delete_project(project_id=42)",
  )
  ```

- Use `StanInfoMessage` (subclass of `QMessageBox`) for confirmations before
  destructive actions, using `Yes | Cancel` with `Cancel` as default.
- Catch-all in presenters: `except Exception as e:` — use for Qt slot callbacks.
- For disk-operation failures, use `traceback.print_exc()` and surface the error
  to the user via a dialog. Do not silently swallow exceptions.
- Partial side-effects (e.g. folder creation) must be rolled back in `except`
  blocks before re-surfacing the error.
- No structured logging framework — use `print()` for debug output.

---

## Logging Standards

All application events and diagnostics are logged using Python's `logging` module. Logs help users and support troubleshoot issues.

### When to Log

Log significant events that help diagnose problems or understand what the app is doing:

- **Milestones:** "Project selected (project_id=42)", "Batch 5 started", "Export complete"
- **Errors:** Parse failures, I/O errors, database errors (always with `exc_info=True`)
- **Diagnostics:** Unusual patterns, validation failures, anomalies
- **User actions:** Destructive operations (delete, reset, anonymise)

Do NOT log:

- Routine loops or iterations (creates noise)
- Every single variable assignment
- Personally identifiable information (names, account numbers, dates of birth)

### Logging Conventions

**Import and setup:**

```python
import logging

logger = logging.getLogger(__name__)  # Always use __name__, never hardcode
```

**Logging levels:**

| Level | When to Use | Example |
|-------|---|---|
| `DEBUG` | Detailed diagnostics, per-field extraction, DB operations | `logger.debug("Processing field: %s", field_name)` |
| `INFO` | Milestones, important user actions, success messages | `logger.info("Project selected: project_id=%s", project_id)` |
| `WARNING` | Unusual patterns, recoverable errors, data anomalies | `logger.warning("Duplicate transaction detected: %s", txn_id)` |
| `ERROR` | Parse failures, I/O errors, unrecoverable failures | `logger.error("Failed to delete project folder", exc_info=True)` |

**Error logging (always use `exc_info=True` or `.exception()`):**

```python
try:
    # ... do something ...
except ValueError as e:
    logger.error("Parse failed for field: %s", field_name, exc_info=True)
    # OR:
    logger.exception("Parse failed for field: %s", field_name)
```

### Verbosity Cascade

The application has a single verbosity setting (normal/verbose) that cascades to:

- `openstan.*` loggers (app code)
- `bank_statement_parser` loggers (import diagnostics)
- `uk_bank_statement_anonymiser` loggers (anonymise diagnostics)

When a user enables "verbose mode" in Admin Settings:
- All DEBUG-level messages become visible (in addition to INFO/WARNING/ERROR)
- This happens immediately, no restart needed
- Log files grow 3–5× larger

### Replacing `print()` Calls

Never use `print()` in presenters or models. Replace with logging:

```python
# ❌ Don't do this:
print("Batch 5 started")

# ✅ Do this:
logger.info("Batch 5 started")
```

### Example: Logging in a Presenter

```python
import logging
from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from openstan.models.project_model import ProjectModel

logger = logging.getLogger(__name__)


class MyPresenter(QObject):
    def __init__(self, model: "ProjectModel", view) -> None:
        super().__init__()
        self.model = model
        self.view = view

        # Wire signals
        self.model.data_changed.connect(self.on_data_changed)
        self.view.button_process.clicked.connect(self.process_data)

    def on_data_changed(self) -> None:
        """Log when model changes."""
        logger.info("Model data changed")

    @Slot()
    def process_data(self) -> None:
        """Process data with error handling and diagnostics."""
        try:
            logger.info("Processing data started")
            result = self.model.process()
            if result[0]:  # success bool
                logger.info("Processing completed: %d records", result[1])
            else:
                logger.warning("Processing completed with issues: %s", result[2])
        except Exception:
            logger.error("Processing failed", exc_info=True)
            show_error_dialog("Processing failed. Check logs for details.")
```

### Log Files & User Access

Users access logs via:
- **Admin dialog** → View Application Log or View Project Log
- **Manual file browsing** → `~/.local/share/openstan/` (Linux), `%APPDATA%\openstan` (Windows), etc.

For detailed user documentation, see the [Logging & Debugging Guide](https://openstan.org/guides/logging/) on the docs site.

---

| Use | Avoid |
|---|---|
| `polars` (via `bsp`) for tabular data | `pandas` (D003) |
| `pathlib.Path` for all paths | `os.path` string concatenation |
| `uuid.uuid4().hex` for primary keys | auto-increment integers |
| `QSqlTableModel` for GUI DB access | raw `sqlite3` at runtime |
| `uv` for package management | `pip`, `poetry`, `conda` |
| `bank_statement_parser` API for mart | direct mart DB access |

---

## Docs Site — Logo & Image Theme Switching

The docs site (`docs/`) uses [Zensical](https://github.com/zensical/zensical) (a
MkDocs Material fork). Two independent mechanisms handle theme-aware assets:

### Nav-bar logo

- `docs/overrides/partials/logo.html` overrides the theme's built-in `logo.html`
  partial. It unconditionally renders **two `<img>` elements** (`.stan-logo-light`
  and `.stan-logo-dark`). This produces **4 `<img>` elements** on the page — 2 per
  location (header + mobile nav). This is intentional; do not try to "fix" it.
- `docs/assets/stylesheets/extra.css` shows exactly one per location via
  `[data-md-color-scheme]` selectors. `!important` is required.
  - Light scheme: `.stan-logo-dark { display: none !important }`
  - Dark scheme: `.stan-logo-light { display: none !important }`

**Critical rule — do NOT set `theme.logo` in `mkdocs.yml`:**

If `theme.logo` is set, Zensical's built-in `logo.html` would normally render
`<img src="{{ config.theme.logo }}">`. Our partial override replaces that built-in
entirely, so `theme.logo` has no effect on rendering — but some Zensical versions
also use `config.theme.logo` in *other* template locations (e.g. the nav title
label), which can inject a plain `<img>` alongside our partial's output, producing a
visible duplicate. Keep `theme.logo` absent from `mkdocs.yml` at all times.

The partial is **unconditional** (no `{% if config.theme.logo %}` guard) precisely
because we never want it to fall through to the built-in icon-SVG fallback.

**Logo source files:**

`docs/assets/logo-light.svg` and `docs/assets/logo-dark.svg` are copies of the
canonical sources at `src/openstan/icons/logo-light.svg` and `logo-dark.svg`. If
the icon or wordmark changes, update both locations.

---

### Page screenshots (`#only-light` / `#only-dark`)

All screenshots in `docs/` follow this pattern:

```markdown
![Alt text — light](assets/screenshots/foo.png#only-light)
![Alt text — dark](assets/screenshots/dark/foo.png#only-dark)
```

- Light variants live at `assets/screenshots/<name>.png`
- Dark variants live at `assets/screenshots/dark/<name>.png`
- Zensical's palette CSS hides `#only-light` images in dark mode automatically.
- `extra.css` adds the complementary rule to hide `#only-dark` images in light mode
  (Zensical omits this direction).

Do not use inline `style` attributes or JavaScript for theme-conditional images —
the fragment + CSS approach is sufficient and consistent across all pages.

---

## Documentation Contribution Guidelines

**All documentation contributions must follow the standards in `docs/CONTRIBUTING.md`.**

This includes:
- Frontmatter `description` field requirements (150–160 characters, unique, search-optimized)
- Page structure (H1, H2, H3 hierarchy)
- Internal linking (3–5 links per ~1,000 words)
- Image alt-text and theme-variant conventions
- SEO best practices for discoverability

**Key rule:** Every `.md` file in `docs/` (except drafts and includes) must include a `description:` field in frontmatter. This field powers:
- Google Search result snippets (SERP)
- Open Graph meta tags (social media previews)
- Twitter Card summaries

**Quick reference:** Run `uv run zensical build` locally and inspect `site/your-page/index.html` to verify the `<meta property="og:description">` tag contains your custom description, not the generic site description.

See `docs/CONTRIBUTING.md` for the complete contribution guide, SEO checklist, and examples.
