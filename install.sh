#!/bin/bash

# Installation script for Windows 11 Notepad Clone with Session Restore

echo "=========================================="
echo "  Windows 11 Notepad - Installation"
echo "=========================================="
echo ""

# Check if running on Ubuntu/Debian
if ! command -v apt &> /dev/null; then
    echo "⚠ This script is designed for Ubuntu/Debian systems"
    exit 1
fi

# Install system dependencies
echo "📦 Step 1: Installing system dependencies..."
sudo apt update
sudo apt install -y \
    python3 \
    python3-gi \
    gir1.2-gtk-4.0 \
    gir1.2-adw-1 \
    libadwaita-1-0

if [ $? -ne 0 ]; then
    echo "❌ Failed to install dependencies"
    exit 1
fi

echo "✅ Dependencies installed!"
echo ""

# Create config and cache directories
echo "📁 Step 2: Creating config directories..."
mkdir -p "$HOME/.config/windows-notepad"
mkdir -p "$HOME/.cache/windows-notepad"
echo "✅ Directories created!"
echo ""

# Install application
echo "📝 Step 3: Installing application..."

# Make executable
chmod +x windows-notepad.py

# Copy to system location
sudo cp windows-notepad.py /usr/local/bin/windows-notepad

# Create desktop entry
cat > windows-notepad.desktop << 'EOF'
[Desktop Entry]
Name=Notepad
Comment=Windows 11 style text editor with session restore
Exec=/usr/local/bin/windows-notepad
Icon=text-editor
Terminal=false
Type=Application
Categories=Utility;TextEditor;GTK;
Keywords=text;editor;notepad;windows;
MimeType=text/plain;text/markdown;
StartupNotify=true
EOF

sudo cp windows-notepad.desktop /usr/share/applications/
sudo update-desktop-database

echo "✅ Application installed!"
echo ""

# Verify installation
echo "🔍 Step 4: Verifying installation..."
if [ -f "/usr/local/bin/windows-notepad" ]; then
    echo "   ✓ Application file: /usr/local/bin/windows-notepad"
else
    echo "   ✗ Application file not found!"
fi

if [ -f "/usr/share/applications/windows-notepad.desktop" ]; then
    echo "   ✓ Desktop entry: /usr/share/applications/windows-notepad.desktop"
else
    echo "   ✗ Desktop entry not found!"
fi

if [ -d "$HOME/.config/windows-notepad" ]; then
    echo "   ✓ Config directory: $HOME/.config/windows-notepad"
else
    echo "   ✗ Config directory not found!"
fi

if [ -d "$HOME/.cache/windows-notepad" ]; then
    echo "   ✓ Cache directory: $HOME/.cache/windows-notepad"
else
    echo "   ✗ Cache directory not found!"
fi

echo ""
echo "✅ Installation complete!"
echo ""
echo "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"
echo "📝 How to Launch:"
echo "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"
echo ""
echo "  Method 1: From Terminal"
echo "    $ windows-notepad"
echo ""
echo "  Method 2: From Applications Menu"
echo "    Press Super key → Search 'Notepad'"
echo ""
echo "  Method 3: Create Alias (Optional)"
echo "    $ echo 'alias notepad=\"windows-notepad\"' >> ~/.bashrc"
echo "    $ source ~/.bashrc"
echo "    $ notepad"
echo ""
echo "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"
echo "🎯 Testing Session Restore:"
echo "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"
echo ""
echo "  1. Run: windows-notepad"
echo "  2. Open multiple tabs (Ctrl+N)"
echo "  3. Type something in each tab"
echo "  4. Close the app (Ctrl+Q)"
echo "  5. Reopen: windows-notepad"
echo "  6. All tabs should restore automatically!"
echo ""
echo "  Check session status:"
echo "    $ cat ~/.config/windows-notepad/session.json"
echo ""
echo "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"
