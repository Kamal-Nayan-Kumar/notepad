# Notepad for Linux

A beautiful text editor for Linux with Windows 11 aesthetics and Notion-style live markdown rendering.


## ✨ Features

- **Notion-Style Markdown** - Live rendering as you type, symbols hidden automatically
- **Auto-save** - Saves every 3 seconds automatically
- **Session Restore** - Reopens all tabs from last session
- **Multiple Tabs** - Work on multiple files simultaneously
- **Ctrl+Scroll Zoom** - Zoom in/out with mouse wheel
- **Dark/Light Theme** - Adaptive theme support
- **Smart Cache** - Auto-cleanup of temp files
- **File Support** - Opens `.txt`, `.md`, `.py`, `.js`, `.html`, `.css`, `.json`, and more

## 🚀 Installation

### Quick Install

```bash
# Clone repository
git clone https://github.com/Kamal-Nayan-Kumar/notepad.git

cd notepad

# Run installer
chmod +x install.sh
./install.sh

# Reload shell
source ~/.bashrc

# Launch
windows-notepad
```

### Requirements

- Ubuntu 20.04+ or Debian-based Linux
- Python 3.8+
- GTK 4.0+
- Libadwaita 1.0+

### Dependencies (auto-installed)

```bash
sudo apt install python3 python3-gi gir1.2-gtk-4.0 gir1.2-adw-1 libadwaita-1-0
```

## 💻 Usage

**Launch from terminal:**
```
windows-notepad
```

**Keyboard shortcuts:**
- `Ctrl+N` - New tab
- `Ctrl+O` - Open file
- `Ctrl+S` - Save
- `Ctrl+W` - Close tab
- `Ctrl+Scroll` - Zoom

**Enable Markdown Mode:**
- Click the 📄 button in header
- Type `# Heading` or `**bold**` 
- Watch it render instantly!
