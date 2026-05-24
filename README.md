# Prompt Library 🚀 >_

A minimal, terminal-themed Prompt Library application built with **Flask + SQLite** on the backend and **Vanilla JS + HTML/CSS** (no build step) on the frontend. It is designed to look at home right next to a terminal workspace.

---

## 🎨 Design & Theme
- **Retro Terminal Aesthetic**: Dark slate background with vibrant high-contrast green accents.
- **Monospace Typography**: Styled with `JetBrains Mono` and `Fira Code` fonts for that clean developer feel.
- **ASCI Art Welcome Screen**: An interactive cyber console dashboard welcoming the user with current status stats.
- **Responsive Master-Detail Grid**: Dual-pane layout on desktop and single-panel modal stack on mobile devices.

---

## ✨ Features
1. **Full CRUD Prompt Operations**: Add, read, update, and delete prompts smoothly without reloading.
2. **Dynamic Search & Tag Filtering**:
   - Filter prompts in real-time by typing keywords (queries both Title, Body, and Tags).
   - Click any tag badge to filter by that specific tag.
3. **One-Click Copy to Clipboard**: Copies the full prompt body immediately with clear, visual transition state and soundless desktop feedback.
4. **Developer-First Keyboard Shortcuts**:
   - `/` or `Ctrl + F` - Focus Search input
   - `Alt + N` - Open New Prompt editor form
   - `Esc` - Cancel active edits, return home, or clear search filters
   - `Ctrl + S` - Save changes inside the form

---

## 🛠️ Stack
- **Backend**: Python 3, Flask, standard SQLite3 DB (with dynamic seed-data provisioning on initialization).
- **Frontend**: Standard Vanilla CSS3 + HTML5 + Modern JS (ES6 fetch, async/await). No bundlers, compilers, or build steps required.

---

## 🚀 Getting Started

### 1. Clone the repository
```bash
git clone git@github.com:gtemple/prompt-library.git
cd prompt-library
```

### 2. Create and Activate Virtual Environment
```bash
# Create virtual environment
python3 -m venv venv

# Activate on macOS / Linux:
source venv/bin/activate

# Activate on Windows:
venv\Scripts\activate
```

### 3. Install Dependencies
```bash
pip install -r requirements.txt
```

### 4. Run the Server
```bash
python app.py
```

The application will automatically initialize the database `prompts.db`, pre-populate it with standard developer prompt examples, and start a web server at:
👉 **[http://127.0.0.1:5001](http://127.0.0.1:5001)**

---

## 🖥️ Screen Layout
- **Left Panel (Sidebar)**: Live Search bar, filtered active tag indicators, list of prompt items (title, body snippet, tags list).
- **Right Panel (Workspace)**: Viewing card with dedicated clipboard controller, raw text renderer, editor fields, interactive metadata.
- **Active Stats Tracker**: Keeps a live count of database prompt entries in the navigation bar.
