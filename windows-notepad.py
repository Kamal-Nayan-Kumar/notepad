#!/usr/bin/env python3

import gi
gi.require_version('Gtk', '4.0')
gi.require_version('Adw', '1')

from gi.repository import Gtk, Adw, Gio, GLib, Pango, Gdk
import os
import json
from pathlib import Path
from datetime import datetime
import hashlib
import re

class MarkdownRenderer:
    """Notion-style markdown renderer"""
    def __init__(self, text_buffer):
        self.buffer = text_buffer
        self.create_tags()

    def create_tags(self):
        """Create formatting tags"""
        h1_tag = self.buffer.create_tag("h1")
        h1_tag.set_property("scale", 2.0)
        h1_tag.set_property("weight", Pango.Weight.BOLD)

        h2_tag = self.buffer.create_tag("h2")
        h2_tag.set_property("scale", 1.5)
        h2_tag.set_property("weight", Pango.Weight.BOLD)

        h3_tag = self.buffer.create_tag("h3")
        h3_tag.set_property("scale", 1.25)
        h3_tag.set_property("weight", Pango.Weight.BOLD)

        bold_tag = self.buffer.create_tag("bold")
        bold_tag.set_property("weight", Pango.Weight.BOLD)

        italic_tag = self.buffer.create_tag("italic")
        italic_tag.set_property("style", Pango.Style.ITALIC)

        bold_italic_tag = self.buffer.create_tag("bold_italic")
        bold_italic_tag.set_property("weight", Pango.Weight.BOLD)
        bold_italic_tag.set_property("style", Pango.Style.ITALIC)

        code_tag = self.buffer.create_tag("code")
        code_tag.set_property("family", "monospace")
        code_tag.set_property("background", "#f0f0f0")
        code_tag.set_property("foreground", "#d63031")

        code_block_tag = self.buffer.create_tag("code_block")
        code_block_tag.set_property("family", "monospace")
        code_block_tag.set_property("background", "#f5f5f5")

        link_tag = self.buffer.create_tag("link")
        link_tag.set_property("foreground", "#0066cc")
        link_tag.set_property("underline", Pango.Underline.SINGLE)

        quote_tag = self.buffer.create_tag("quote")
        quote_tag.set_property("foreground", "#666666")
        quote_tag.set_property("style", Pango.Style.ITALIC)
        quote_tag.set_property("left-margin", 20)

        list_tag = self.buffer.create_tag("list")
        list_tag.set_property("left-margin", 20)

        hidden_tag = self.buffer.create_tag("hidden")
        hidden_tag.set_property("invisible", True)
        hidden_tag.set_property("size", 1)

    def apply_markdown_formatting(self):
        """Apply formatting"""
        start = self.buffer.get_start_iter()
        end = self.buffer.get_end_iter()
        self.buffer.remove_all_tags(start, end)

        text = self.buffer.get_text(start, end, False)
        lines = text.split('\n')

        current_pos = 0
        in_code_block = False

        for line in lines:
            line_start = self.buffer.get_iter_at_offset(current_pos)
            line_end = self.buffer.get_iter_at_offset(current_pos + len(line))

            if line.startswith('```'):
                in_code_block = not in_code_block
                self.buffer.apply_tag_by_name("hidden", line_start, line_end)
                current_pos += len(line) + 1
                continue

            if in_code_block:
                self.buffer.apply_tag_by_name("code_block", line_start, line_end)
                current_pos += len(line) + 1
                continue

            if line.startswith('# '):
                symbol_end = self.buffer.get_iter_at_offset(current_pos + 2)
                self.buffer.apply_tag_by_name("hidden", line_start, symbol_end)
                self.buffer.apply_tag_by_name("h1", symbol_end, line_end)
            elif line.startswith('## '):
                symbol_end = self.buffer.get_iter_at_offset(current_pos + 3)
                self.buffer.apply_tag_by_name("hidden", line_start, symbol_end)
                self.buffer.apply_tag_by_name("h2", symbol_end, line_end)
            elif line.startswith('### '):
                symbol_end = self.buffer.get_iter_at_offset(current_pos + 4)
                self.buffer.apply_tag_by_name("hidden", line_start, symbol_end)
                self.buffer.apply_tag_by_name("h3", symbol_end, line_end)
            elif line.startswith('> '):
                symbol_end = self.buffer.get_iter_at_offset(current_pos + 2)
                self.buffer.apply_tag_by_name("hidden", line_start, symbol_end)
                self.buffer.apply_tag_by_name("quote", symbol_end, line_end)
            elif line.startswith(('- ', '* ', '+ ')):
                # 1) Replace leading marker with bullet in the plain text
                #    (so buffer content itself has "• " instead of "- ")
                new_line = '• ' + line[2:]          # from "- item" → "• item"

                # 2) Replace the line text in the buffer
                self.buffer.delete(line_start, line_end)
                self.buffer.insert(line_start, new_line)

                # 3) Recompute end iter for the new line and apply list tag
                new_end = self.buffer.get_iter_at_offset(
                    current_pos + len(new_line)
                )
                self.buffer.apply_tag_by_name("list", line_start, new_end)


            elif re.match(r'^\d+\. ', line):
                self.buffer.apply_tag_by_name("list", line_start, line_end)

            self.apply_inline_formatting(line, current_pos)
            current_pos += len(line) + 1

    def apply_inline_formatting(self, line, line_offset):
        """Apply inline formatting"""
        for match in re.finditer(r'\*\*\*(.+?)\*\*\*', line):
            start_symbol = self.buffer.get_iter_at_offset(line_offset + match.start())
            start_text = self.buffer.get_iter_at_offset(line_offset + match.start() + 3)
            self.buffer.apply_tag_by_name("hidden", start_symbol, start_text)
            end_text = self.buffer.get_iter_at_offset(line_offset + match.end() - 3)
            self.buffer.apply_tag_by_name("bold_italic", start_text, end_text)
            end_symbol = self.buffer.get_iter_at_offset(line_offset + match.end())
            self.buffer.apply_tag_by_name("hidden", end_text, end_symbol)

        for match in re.finditer(r'\*\*(.+?)\*\*', line):
            if line[max(0, match.start()-1):match.start()] == '*':
                continue
            start_symbol = self.buffer.get_iter_at_offset(line_offset + match.start())
            start_text = self.buffer.get_iter_at_offset(line_offset + match.start() + 2)
            self.buffer.apply_tag_by_name("hidden", start_symbol, start_text)
            end_text = self.buffer.get_iter_at_offset(line_offset + match.end() - 2)
            self.buffer.apply_tag_by_name("bold", start_text, end_text)
            end_symbol = self.buffer.get_iter_at_offset(line_offset + match.end())
            self.buffer.apply_tag_by_name("hidden", end_text, end_symbol)

        for match in re.finditer(r'(?<!\*)\*(?!\*)([^*]+?)(?<!\*)\*(?!\*)', line):
            start_symbol = self.buffer.get_iter_at_offset(line_offset + match.start())
            start_text = self.buffer.get_iter_at_offset(line_offset + match.start() + 1)
            self.buffer.apply_tag_by_name("hidden", start_symbol, start_text)
            end_text = self.buffer.get_iter_at_offset(line_offset + match.end() - 1)
            self.buffer.apply_tag_by_name("italic", start_text, end_text)
            end_symbol = self.buffer.get_iter_at_offset(line_offset + match.end())
            self.buffer.apply_tag_by_name("hidden", end_text, end_symbol)

        for match in re.finditer(r'`([^`]+)`', line):
            start_symbol = self.buffer.get_iter_at_offset(line_offset + match.start())
            start_text = self.buffer.get_iter_at_offset(line_offset + match.start() + 1)
            self.buffer.apply_tag_by_name("hidden", start_symbol, start_text)
            end_text = self.buffer.get_iter_at_offset(line_offset + match.end() - 1)
            self.buffer.apply_tag_by_name("code", start_text, end_text)
            end_symbol = self.buffer.get_iter_at_offset(line_offset + match.end())
            self.buffer.apply_tag_by_name("hidden", end_text, end_symbol)

        for match in re.finditer(r'\[([^\]]+)\]\(([^)]+)\)', line):
            start = self.buffer.get_iter_at_offset(line_offset + match.start())
            text_start = self.buffer.get_iter_at_offset(line_offset + match.start() + 1)
            bracket_pos = line_offset + match.start() + 1 + len(match.group(1))
            text_end = self.buffer.get_iter_at_offset(bracket_pos)
            end = self.buffer.get_iter_at_offset(line_offset + match.end())
            self.buffer.apply_tag_by_name("hidden", start, text_start)
            self.buffer.apply_tag_by_name("link", text_start, text_end)
            self.buffer.apply_tag_by_name("hidden", text_end, end)


class EditorTab:
    """Tab with markdown"""
    def __init__(self, file_path=None, window=None, content=None):
        self.file_path = file_path
        self.is_modified = False
        self.autosave_timeout = None
        self.window = window
        self.original_content = ""
        self.temp_file = None
        self.markdown_mode = False

        self.main_box = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=0)
        self.create_editor()
        self.main_box.append(self.editor_scroll)

        if content is not None:
            self.buffer.set_text(content)
            self.original_content = content
        elif file_path and os.path.exists(file_path):
            self.load_file()
            if file_path.endswith(('.md', '.markdown')):
                self.markdown_mode = True
                self.apply_markdown_formatting()
        else:
            self.original_content = ""

        self.buffer.connect('changed', self.on_text_changed)
        self.markdown_renderer = MarkdownRenderer(self.buffer)

    def create_editor(self):
        self.editor_scroll = Gtk.ScrolledWindow()
        self.editor_scroll.set_vexpand(True)
        self.editor_scroll.set_hexpand(True)

        self.text_view = Gtk.TextView()
        self.buffer = self.text_view.get_buffer()

        self.text_view.set_wrap_mode(Gtk.WrapMode.WORD)
        self.text_view.set_left_margin(15)
        self.text_view.set_right_margin(15)
        self.text_view.set_top_margin(15)
        self.text_view.set_bottom_margin(15)

        scroll_controller = Gtk.EventControllerScroll.new(
            Gtk.EventControllerScrollFlags.VERTICAL
        )
        scroll_controller.connect('scroll', self.on_scroll_zoom)
        self.text_view.add_controller(scroll_controller)

        self.editor_scroll.set_child(self.text_view)

    def on_scroll_zoom(self, controller, dx, dy):
        state = controller.get_current_event_state()
        if state & Gdk.ModifierType.CONTROL_MASK:
            if dy < 0:
                self.window.zoom_in()
            else:
                self.window.zoom_out()
            return True
        return False

    def toggle_markdown_mode(self):
        self.markdown_mode = not self.markdown_mode
        if self.markdown_mode:
            self.apply_markdown_formatting()
        else:
            start = self.buffer.get_start_iter()
            end = self.buffer.get_end_iter()
            self.buffer.remove_all_tags(start, end)

    def apply_markdown_formatting(self):
        if self.markdown_mode:
            self.markdown_renderer.apply_markdown_formatting()

    def on_text_changed(self, buffer):
        current_content = self.get_text()
        if current_content != self.original_content:
            self.is_modified = True
            if self.window:
                self.window.update_tab_title(self)

            if self.markdown_mode:
                if hasattr(self, 'format_timeout'):
                    GLib.source_remove(self.format_timeout)
                self.format_timeout = GLib.timeout_add(300, self.apply_markdown_formatting)

            if self.autosave_timeout:
                GLib.source_remove(self.autosave_timeout)
            self.autosave_timeout = GLib.timeout_add_seconds(3, self.autosave)
        else:
            self.is_modified = False
            if self.window:
                self.window.update_tab_title(self)

    def autosave(self):
        if self.window and self.window.app.autosave_enabled:
            if self.file_path:
                print(f"✅ Autosaving to: {self.file_path}")
                self.save_file()
            else:
                print(f"💾 Saving to temp cache")
                self.save_to_temp()
        return False

    def save_to_temp(self):
        try:
            if not self.temp_file:
                temp_dir = Path.home() / '.cache' / 'windows-notepad'
                temp_dir.mkdir(parents=True, exist_ok=True)
                file_hash = hashlib.md5(str(datetime.now()).encode()).hexdigest()
                self.temp_file = str(temp_dir / f"unsaved_{file_hash}.txt")

            with open(self.temp_file, 'w', encoding='utf-8') as f:
                f.write(self.get_text())
            print(f"💾 Temp file: {self.temp_file}")
        except Exception as e:
            print(f"❌ Error saving to temp: {e}")

    def cleanup_temp(self):
        if self.temp_file and os.path.exists(self.temp_file):
            try:
                os.remove(self.temp_file)
                print(f"🗑️  Deleted: {self.temp_file}")
                self.temp_file = None
            except Exception as e:
                print(f"❌ Error removing temp: {e}")

    def load_file(self):
        try:
            with open(self.file_path, 'r', encoding='utf-8', errors='replace') as f:
                content = f.read()
            self.buffer.set_text(content)
            self.original_content = content
            self.is_modified = False
        except Exception as e:
            print(f"❌ Error loading: {e}")

    def save_file(self, file_path=None):
        if file_path:
            self.file_path = file_path
        if not self.file_path:
            return False
        try:
            content = self.get_text()
            with open(self.file_path, 'w', encoding='utf-8') as f:
                f.write(content)
            self.original_content = content
            self.is_modified = False
            self.cleanup_temp()
            if self.window:
                self.window.update_tab_title(self)
            return True
        except Exception as e:
            print(f"❌ Error saving: {e}")
            return False

    def get_text(self):
        start = self.buffer.get_start_iter()
        end = self.buffer.get_end_iter()
        return self.buffer.get_text(start, end, True)

    def apply_font(self, family, size):
        css_provider = Gtk.CssProvider()
        css = f"""
        textview {{
            font-family: "{family}";
            font-size: {size}pt;
        }}
        """
        css_provider.load_from_data(css.encode())
        self.text_view.get_style_context().add_provider(
            css_provider,
            Gtk.STYLE_PROVIDER_PRIORITY_APPLICATION
        )

    def get_session_data(self):
        return {
            'file_path': self.file_path,
            'temp_file': self.temp_file,
            'content': self.get_text() if not self.file_path else None,
            'is_modified': self.is_modified,
            'markdown_mode': self.markdown_mode
        }


class SettingsWindow(Adw.PreferencesWindow):
    """Settings"""
    def __init__(self, parent, app):
        super().__init__()
        self.parent_window = parent
        self.app = app

        self.set_title("Settings")
        self.set_modal(True)
        self.set_transient_for(parent)
        self.set_default_size(550, 500)

        page = Adw.PreferencesPage()
        self.add(page)

        appearance_group = Adw.PreferencesGroup()
        appearance_group.set_title("Appearance")
        page.add(appearance_group)

        theme_row = Adw.ComboRow()
        theme_row.set_title("App theme")
        theme_model = Gtk.StringList.new(["Light", "Dark", "Use system setting"])
        theme_row.set_model(theme_model)
        theme_row.set_selected(self.app.theme_mode)
        theme_row.connect('notify::selected', lambda r, *_: self.app.set_theme(r.get_selected()))
        appearance_group.add(theme_row)

        font_group = Adw.PreferencesGroup()
        font_group.set_title("Font")
        page.add(font_group)

        font_row = Adw.ActionRow()
        font_row.set_title("Font")
        font_button = Gtk.FontButton()
        font_button.set_font(f"{self.app.font_family} {self.app.font_size}")
        font_button.connect('font-set', self.on_font_changed)
        font_button.set_valign(Gtk.Align.CENTER)
        font_row.add_suffix(font_button)
        font_group.add(font_row)

        editor_group = Adw.PreferencesGroup()
        editor_group.set_title("Editor")
        page.add(editor_group)

        wrap_row = Adw.ActionRow()
        wrap_row.set_title("Word wrap")
        wrap_switch = Gtk.Switch()
        wrap_switch.set_active(self.app.word_wrap)
        wrap_switch.connect('notify::active', lambda s, *_: self.app.set_word_wrap(s.get_active()))
        wrap_switch.set_valign(Gtk.Align.CENTER)
        wrap_row.add_suffix(wrap_switch)
        editor_group.add(wrap_row)

        autosave_row = Adw.ActionRow()
        autosave_row.set_title("Auto-save")
        autosave_switch = Gtk.Switch()
        autosave_switch.set_active(self.app.autosave_enabled)
        autosave_switch.connect('notify::active', lambda s, *_: self.app.set_autosave(s.get_active()))
        autosave_switch.set_valign(Gtk.Align.CENTER)
        autosave_row.add_suffix(autosave_switch)
        editor_group.add(autosave_row)

        restore_row = Adw.ActionRow()
        restore_row.set_title("Restore session")
        restore_switch = Gtk.Switch()
        restore_switch.set_active(self.app.restore_session)
        restore_switch.connect('notify::active', lambda s, *_: self.app.set_restore_session(s.get_active()))
        restore_switch.set_valign(Gtk.Align.CENTER)
        restore_row.add_suffix(restore_switch)
        editor_group.add(restore_row)

    def on_font_changed(self, font_button):
        font_desc = font_button.get_font_desc()
        if font_desc:
            family = font_desc.get_family()
            size = font_desc.get_size() // Pango.SCALE
            self.app.set_font(family, size)


class NotepadWindow(Adw.ApplicationWindow):
    """Main window"""
    def __init__(self, app):
        super().__init__(application=app)
        self.app = app
        self.tabs = []
        self.current_tab_index = -1
        self.zoom_level = 100

        self.set_title("Notepad")
        self.set_default_size(900, 650)

        # CRITICAL: Set icon name to match desktop file
        self.set_icon_name("windows-notepad")

        self.app.load_settings()
        self.setup_ui()

        if self.app.restore_session:
            if not self.restore_session():
                self.new_tab()
        else:
            self.new_tab()

        self.connect('close-request', self.on_close_request)

    def setup_ui(self):
        self.toolbar_view = Adw.ToolbarView()
        self.create_header_bar()
        self.notebook = Gtk.Notebook()
        self.notebook.set_scrollable(True)
        self.notebook.set_show_border(False)
        self.notebook.connect('switch-page', self.on_tab_switched)
        self.toolbar_view.set_content(self.notebook)
        self.set_content(self.toolbar_view)

    def create_header_bar(self):
        header_bar = Adw.HeaderBar()

        new_btn = Gtk.Button()
        new_btn.set_icon_name("tab-new-symbolic")
        new_btn.set_tooltip_text("New Tab (Ctrl+N)")
        new_btn.connect('clicked', lambda b: self.new_tab())
        header_bar.pack_start(new_btn)

        open_btn = Gtk.Button()
        open_btn.set_icon_name("document-open-symbolic")
        open_btn.set_tooltip_text("Open (Ctrl+O)")
        open_btn.connect('clicked', lambda b: self.open_file())
        header_bar.pack_start(open_btn)

        save_btn = Gtk.Button()
        save_btn.set_icon_name("document-save-symbolic")
        save_btn.set_tooltip_text("Save (Ctrl+S)")
        save_btn.connect('clicked', lambda b: self.save_file())
        header_bar.pack_start(save_btn)

        self.markdown_btn = Gtk.ToggleButton()
        self.markdown_btn.set_icon_name("text-x-generic-symbolic")
        self.markdown_btn.set_tooltip_text("Toggle Markdown")
        self.markdown_btn.connect('toggled', self.on_markdown_toggled)
        header_bar.pack_end(self.markdown_btn)

        settings_btn = Gtk.Button()
        settings_btn.set_icon_name("emblem-system-symbolic")
        settings_btn.set_tooltip_text("Settings")
        settings_btn.connect('clicked', lambda b: SettingsWindow(self, self.app).present())
        header_bar.pack_end(settings_btn)

        menu_btn = Gtk.MenuButton()
        menu_btn.set_icon_name("open-menu-symbolic")
        menu = Gio.Menu()

        file_section = Gio.Menu()
        file_section.append("New Window", "app.new_window")
        file_section.append("Save As...", "app.save_as")
        file_section.append("Close Tab", "app.close_tab")
        menu.append_section(None, file_section)

        edit_section = Gio.Menu()
        edit_section.append("Undo", "app.undo")
        edit_section.append("Select All", "app.select_all")
        menu.append_section(None, edit_section)

        view_section = Gio.Menu()
        view_section.append("Zoom In", "app.zoom_in")
        view_section.append("Zoom Out", "app.zoom_out")
        view_section.append("Reset Zoom", "app.zoom_reset")
        menu.append_section(None, view_section)

        menu_btn.set_menu_model(menu)
        header_bar.pack_end(menu_btn)

        self.toolbar_view.add_top_bar(header_bar)

    def on_markdown_toggled(self, button):
        tab = self.get_current_tab()
        if tab:
            tab.toggle_markdown_mode()

    def new_tab(self, file_path=None):
        tab = EditorTab(file_path, self)
        self.apply_settings_to_tab(tab)

        tab_box = Gtk.Box(orientation=Gtk.Orientation.HORIZONTAL, spacing=8)
        label = Gtk.Label(label=os.path.basename(file_path) if file_path else f"Untitled-{len(self.tabs) + 1}")
        tab_box.append(label)

        close_btn = Gtk.Button()
        close_btn.set_icon_name("window-close-symbolic")
        close_btn.add_css_class("flat")
        close_btn.connect('clicked', lambda b: self.close_tab(tab))
        tab_box.append(close_btn)

        self.notebook.append_page(tab.main_box, tab_box)
        self.notebook.set_current_page(self.notebook.get_n_pages() - 1)

        self.tabs.append(tab)
        self.current_tab_index = len(self.tabs) - 1

        tab.tab_label = label
        tab.text_view.grab_focus()

        self.markdown_btn.set_active(tab.markdown_mode)

        return tab

    def close_tab(self, tab):
        if tab in self.tabs:
            if tab.is_modified:
                dialog = Adw.MessageDialog.new(self)
                dialog.set_heading("Save changes?")
                dialog.add_response("cancel", "Cancel")
                dialog.add_response("discard", "Don't Save")
                dialog.add_response("save", "Save")
                dialog.set_response_appearance("discard", Adw.ResponseAppearance.DESTRUCTIVE)
                dialog.set_response_appearance("save", Adw.ResponseAppearance.SUGGESTED)
                dialog.connect('response', lambda d, r: self.on_close_tab_response(d, r, tab))
                dialog.present()
                return
            self.close_tab_force(tab)

    def on_close_tab_response(self, dialog, response, tab):
        dialog.close()
        if response == "save":
            if tab.file_path:
                tab.save_file()
            else:
                self.save_as(tab)
            self.close_tab_force(tab)
        elif response == "discard":
            self.close_tab_force(tab)

    def close_tab_force(self, tab):
        if tab in self.tabs:
            tab.cleanup_temp()
            index = self.tabs.index(tab)
            self.notebook.remove_page(index)
            self.tabs.remove(tab)
            if len(self.tabs) == 0:
                self.new_tab()

    def update_tab_title(self, tab):
        if hasattr(tab, 'tab_label'):
            base_name = os.path.basename(tab.file_path) if tab.file_path else "Untitled"
            tab.tab_label.set_text(f"● {base_name}" if tab.is_modified else base_name)

    def on_tab_switched(self, notebook, page, page_num):
        if page_num < len(self.tabs):
            self.current_tab_index = page_num
            tab = self.tabs[page_num]
            tab.text_view.grab_focus()
            self.markdown_btn.set_active(tab.markdown_mode)

    def get_current_tab(self):
        if 0 <= self.current_tab_index < len(self.tabs):
            return self.tabs[self.current_tab_index]
        return None

    def open_file(self):
        dialog = Gtk.FileChooserDialog(title="Open", transient_for=self, action=Gtk.FileChooserAction.OPEN)
        dialog.add_buttons("_Cancel", Gtk.ResponseType.CANCEL, "_Open", Gtk.ResponseType.ACCEPT)
        dialog.connect('response', self.on_open_response)
        dialog.show()

    def on_open_response(self, dialog, response):
        if response == Gtk.ResponseType.ACCEPT:
            file = dialog.get_file()
            if file:
                self.new_tab(file.get_path())
        dialog.destroy()

    def save_file(self):
        tab = self.get_current_tab()
        if tab:
            if tab.file_path:
                tab.save_file()
            else:
                self.save_as(tab)

    def save_as(self, tab=None):
        if not tab:
            tab = self.get_current_tab()
        if not tab:
            return
        dialog = Gtk.FileChooserDialog(title="Save As", transient_for=self, action=Gtk.FileChooserAction.SAVE)
        dialog.add_buttons("_Cancel", Gtk.ResponseType.CANCEL, "_Save", Gtk.ResponseType.ACCEPT)
        dialog.set_current_name("Untitled.txt")
        dialog.connect('response', lambda d, r: self.on_save_as_response(d, r, tab))
        dialog.show()

    def on_save_as_response(self, dialog, response, tab):
        if response == Gtk.ResponseType.ACCEPT:
            file = dialog.get_file()
            if file:
                tab.save_file(file.get_path())
                if hasattr(tab, 'tab_label'):
                    tab.tab_label.set_text(os.path.basename(file.get_path()))
        dialog.destroy()

    def zoom_in(self):
        self.zoom_level = min(500, self.zoom_level + 10)
        tab = self.get_current_tab()
        if tab:
            tab.apply_font(self.app.font_family, int(self.app.font_size * self.zoom_level / 100))

    def zoom_out(self):
        self.zoom_level = max(10, self.zoom_level - 10)
        tab = self.get_current_tab()
        if tab:
            tab.apply_font(self.app.font_family, int(self.app.font_size * self.zoom_level / 100))

    def zoom_reset(self):
        self.zoom_level = 100
        tab = self.get_current_tab()
        if tab:
            tab.apply_font(self.app.font_family, self.app.font_size)

    def apply_settings_to_tab(self, tab):
        tab.apply_font(self.app.font_family, self.app.font_size)
        wrap_mode = Gtk.WrapMode.WORD if self.app.word_wrap else Gtk.WrapMode.NONE
        tab.text_view.set_wrap_mode(wrap_mode)

    def apply_settings_to_all_tabs(self):
        for tab in self.tabs:
            self.apply_settings_to_tab(tab)

    def on_close_request(self, window):
        if self.app.restore_session:
            self.save_session()
        else:
            for tab in self.tabs:
                tab.cleanup_temp()
            self.app.clear_session()
        return False

    def save_session(self):
        session_data = {'tabs': [tab.get_session_data() for tab in self.tabs], 'current_tab': self.current_tab_index}
        try:
            with open(self.app.config_dir / 'session.json', 'w') as f:
                json.dump(session_data, f, indent=2)
        except:
            pass

    def restore_session(self):
        try:
            with open(self.app.config_dir / 'session.json', 'r') as f:
                session_data = json.load(f)
            for tab_data in session_data.get('tabs', []):
                if tab_data.get('file_path'):
                    tab = self.new_tab(tab_data['file_path'])
                elif tab_data.get('content'):
                    tab = self.new_tab()
                    tab.buffer.set_text(tab_data['content'])
                if tab and tab_data.get('markdown_mode'):
                    tab.markdown_mode = True
                    tab.apply_markdown_formatting()
            return True
        except:
            return False


class NotepadApp(Adw.Application):
    """App - FIXED APPLICATION ID"""
    def __init__(self):
        # CRITICAL: Application ID must match desktop file name
        # Desktop file: windows-notepad.desktop
        # So we use: io.github.windows-notepad or just windows-notepad
        super().__init__(
            application_id='io.github.windowsnotepad',  # Changed to valid format
            flags=Gio.ApplicationFlags.FLAGS_NONE
        )

        self.theme_mode = 2
        self.font_family = "Cantarell"
        self.font_size = 11
        self.word_wrap = True
        self.autosave_enabled = True
        self.restore_session = True

        self.config_dir = Path.home() / '.config' / 'windows-notepad'
        self.config_file = self.config_dir / 'settings.json'

    def do_activate(self):
        win = self.props.active_window
        if not win:
            win = NotepadWindow(self)
        self.setup_actions()
        self.apply_theme()
        win.present()

    def setup_actions(self):
        actions = {
            'new_tab': lambda *_: self.props.active_window.new_tab(),
            'new_window': lambda *_: NotepadWindow(self).present(),
            'open': lambda *_: self.props.active_window.open_file(),
            'save': lambda *_: self.props.active_window.save_file(),
            'save_as': lambda *_: self.props.active_window.save_as(),
            'close_tab': lambda *_: self.props.active_window.close_tab(
                self.props.active_window.get_current_tab()
            ),
            'quit': lambda *_: self.quit(),
            'undo': lambda *_: self.do_undo(),
            'select_all': lambda *_: self.do_select_all(),
            'zoom_in': lambda *_: self.props.active_window.zoom_in(),
            'zoom_out': lambda *_: self.props.active_window.zoom_out(),
            'zoom_reset': lambda *_: self.props.active_window.zoom_reset(),
        }

        for name, callback in actions.items():
            action = Gio.SimpleAction.new(name, None)
            action.connect("activate", callback)
            self.add_action(action)

        self.set_accels_for_action("app.new_tab", ["<Ctrl>N"])
        self.set_accels_for_action("app.open", ["<Ctrl>O"])
        self.set_accels_for_action("app.save", ["<Ctrl>S"])
        self.set_accels_for_action("app.save_as", ["<Ctrl><Shift>S"])
        self.set_accels_for_action("app.close_tab", ["<Ctrl>W"])
        self.set_accels_for_action("app.quit", ["<Ctrl>Q"])
        self.set_accels_for_action("app.undo", ["<Ctrl>Z"])
        self.set_accels_for_action("app.select_all", ["<Ctrl>A"])
        self.set_accels_for_action("app.zoom_in", ["<Ctrl>plus"])
        self.set_accels_for_action("app.zoom_out", ["<Ctrl>minus"])
        self.set_accels_for_action("app.zoom_reset", ["<Ctrl>0"])

    def do_undo(self):
        win = self.props.active_window
        if win:
            tab = win.get_current_tab()
            if tab and tab.buffer.get_can_undo():
                tab.buffer.undo()

    def do_select_all(self):
        win = self.props.active_window
        if win:
            tab = win.get_current_tab()
            if tab:
                start = tab.buffer.get_start_iter()
                end = tab.buffer.get_end_iter()
                tab.buffer.select_range(start, end)

    def load_settings(self):
        if self.config_file.exists():
            try:
                with open(self.config_file, 'r') as f:
                    s = json.load(f)
                    self.theme_mode = s.get('theme_mode', 2)
                    self.font_family = s.get('font_family', 'Cantarell')
                    self.font_size = s.get('font_size', 11)
                    self.word_wrap = s.get('word_wrap', True)
                    self.autosave_enabled = s.get('autosave', True)
                    self.restore_session = s.get('restore_session', True)
            except:
                pass

    def save_settings(self):
        self.config_dir.mkdir(parents=True, exist_ok=True)
        try:
            with open(self.config_file, 'w') as f:
                json.dump({
                    'theme_mode': self.theme_mode,
                    'font_family': self.font_family,
                    'font_size': self.font_size,
                    'word_wrap': self.word_wrap,
                    'autosave': self.autosave_enabled,
                    'restore_session': self.restore_session
                }, f, indent=2)
        except:
            pass

    def clear_session(self):
        session_file = self.config_dir / 'session.json'
        if session_file.exists():
            try:
                os.remove(session_file)
            except:
                pass

    def set_theme(self, mode):
        self.theme_mode = mode
        self.apply_theme()
        self.save_settings()

    def apply_theme(self):
        style_manager = Adw.StyleManager.get_default()
        if self.theme_mode == 0:
            style_manager.set_color_scheme(Adw.ColorScheme.FORCE_LIGHT)
        elif self.theme_mode == 1:
            style_manager.set_color_scheme(Adw.ColorScheme.FORCE_DARK)
        else:
            style_manager.set_color_scheme(Adw.ColorScheme.DEFAULT)

    def set_font(self, family, size):
        self.font_family = family
        self.font_size = size
        win = self.props.active_window
        if win:
            win.apply_settings_to_all_tabs()
        self.save_settings()

    def set_word_wrap(self, enabled):
        self.word_wrap = enabled
        win = self.props.active_window
        if win:
            win.apply_settings_to_all_tabs()
        self.save_settings()

    def set_autosave(self, enabled):
        self.autosave_enabled = enabled
        self.save_settings()

    def set_restore_session(self, enabled):
        self.restore_session = enabled
        if not enabled:
            self.clear_session()
        self.save_settings()


def main():
    app = NotepadApp()
    return app.run(None)


if __name__ == '__main__':
    main()
