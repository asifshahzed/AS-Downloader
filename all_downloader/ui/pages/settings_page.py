"""Settings Page View with advanced card-based layout and dark/light styling."""

from PySide6.QtCore import Signal, Qt
from PySide6.QtWidgets import (
    QWidget,
    QVBoxLayout,
    QHBoxLayout,
    QLabel,
    QLineEdit,
    QPushButton,
    QComboBox,
    QCheckBox,
    QSpinBox,
    QTabWidget,
    QFileDialog,
    QFrame,
    QMessageBox,
    QScrollArea,
)
from all_downloader.core.models import AppSettingsModel
from all_downloader.app.constants import QUALITY_OPTIONS, APP_VERSION, UPDATE_CHANNELS, UPDATE_FREQUENCIES


class SettingsPage(QWidget):
    """Advanced Settings Page containing organized, card-styled configuration tabs."""

    settings_saved = Signal(AppSettingsModel)
    check_updates_now_requested = Signal()

    def __init__(self, parent=None):
        super().__init__(parent)
        self.current_settings = AppSettingsModel()
        self._init_ui()

    def _init_ui(self):
        main_layout = QVBoxLayout(self)
        main_layout.setContentsMargins(24, 24, 24, 24)
        main_layout.setSpacing(18)

        # Header Section
        header_box = QVBoxLayout()
        header_box.setSpacing(4)

        title = QLabel("⚙️ Settings & Configuration")
        title.setStyleSheet("font-size: 24px; font-weight: 800; color: #f8fafc;")

        subtitle = QLabel(
            "Customize application appearance, default download directories, resolution preferences, network limits, and automatic update system."
        )
        subtitle.setStyleSheet("font-size: 14px; color: #94a3b8;")

        header_box.addWidget(title)
        header_box.addWidget(subtitle)
        main_layout.addLayout(header_box)

        # Tab Widget
        self.tabs = QTabWidget()

        # Build tabs
        self.tabs.addTab(self._build_general_tab(), "🎨 General")
        self.tabs.addTab(self._build_downloads_tab(), "📥 Downloads")
        self.tabs.addTab(self._build_naming_tab(), "📁 Naming & Folders")
        self.tabs.addTab(self._build_network_tab(), "⚡ Network & Speed")
        self.tabs.addTab(self._build_updates_tab(), "🚀 Updates & About")
        self.tabs.addTab(self._build_advanced_tab(), "🔧 Advanced & Engine")

        main_layout.addWidget(self.tabs, stretch=1)

        # Save Button Footer Bar
        footer = QFrame()
        footer.setProperty("class", "SettingsCard")
        footer_layout = QHBoxLayout(footer)
        footer_layout.setContentsMargins(16, 10, 16, 10)

        info_lbl = QLabel("💡 Settings take effect immediately after saving.")
        info_lbl.setStyleSheet("font-size: 13px; color: #94a3b8; font-style: italic;")
        footer_layout.addWidget(info_lbl)

        footer_layout.addStretch()

        self.btn_save = QPushButton("💾 Save Settings")
        self.btn_save.setProperty("class", "PrimaryBtn")
        self.btn_save.setCursor(Qt.CursorShape.PointingHandCursor)
        self.btn_save.clicked.connect(self._on_save)
        footer_layout.addWidget(self.btn_save)

        main_layout.addWidget(footer)

    def _create_scroll_tab(self, layout_fn):
        """Helper to create a scrollable tab page containing cards."""
        scroll = QScrollArea()
        scroll.setWidgetResizable(True)
        scroll.setFrameShape(QFrame.Shape.NoFrame)

        container = QWidget()
        layout = QVBoxLayout(container)
        layout.setContentsMargins(10, 14, 10, 14)
        layout.setSpacing(14)

        layout_fn(layout)

        layout.addStretch()
        scroll.setWidget(container)
        return scroll

    def _create_card(self, title: str, subtitle: str) -> tuple[QFrame, QVBoxLayout]:
        card = QFrame()
        card.setProperty("class", "SettingsCard")
        card_layout = QVBoxLayout(card)
        card_layout.setContentsMargins(18, 16, 18, 16)
        card_layout.setSpacing(12)

        if title:
            h_lbl = QLabel(title)
            h_lbl.setProperty("class", "SettingsCardHeader")
            card_layout.addWidget(h_lbl)

        if subtitle:
            s_lbl = QLabel(subtitle)
            s_lbl.setProperty("class", "SettingsCardSub")
            card_layout.addWidget(s_lbl)

        return card, card_layout

    def _add_setting_row(self, card_layout: QVBoxLayout, label_text: str, desc_text: str, control_widget: QWidget):
        row = QHBoxLayout()
        row.setSpacing(16)

        text_vbox = QVBoxLayout()
        text_vbox.setSpacing(2)

        lbl = QLabel(label_text)
        lbl.setProperty("class", "SettingLabel")
        text_vbox.addWidget(lbl)

        if desc_text:
            desc = QLabel(desc_text)
            desc.setProperty("class", "SettingDesc")
            desc.setWordWrap(True)
            text_vbox.addWidget(desc)

        row.addLayout(text_vbox, stretch=1)
        row.addWidget(control_widget, alignment=Qt.AlignmentFlag.AlignRight | Qt.AlignmentFlag.AlignVCenter)

        card_layout.addLayout(row)

    # --- TAB 1: General ---
    def _build_general_tab(self) -> QWidget:
        def setup(layout: QVBoxLayout):
            card, c_layout = self._create_card(
                "🎨 Appearance & Visual Theme",
                "Select color theme and interface style."
            )
            self.combo_theme = QComboBox()
            self.combo_theme.addItems(["Dark", "Light"])
            self.combo_theme.setFixedWidth(160)
            self._add_setting_row(
                c_layout,
                "Application Theme",
                "Choose between sleek dark theme and light theme.",
                self.combo_theme
            )
            layout.addWidget(card)

            card2, c_layout2 = self._create_card(
                "🔔 System & Background Tasks",
                "Configure clipboard detection and system notifications."
            )
            self.check_clipboard = QCheckBox("Enable Clipboard URL Monitoring")
            c_layout2.addWidget(self.check_clipboard)

            self.check_notify = QCheckBox("Enable Desktop Notifications")
            c_layout2.addWidget(self.check_notify)

            layout.addWidget(card2)

        return self._create_scroll_tab(setup)

    # --- TAB 2: Downloads ---
    def _build_downloads_tab(self) -> QWidget:
        def setup(layout: QVBoxLayout):
            card, c_layout = self._create_card(
                "📂 Default Save Location",
                "Set default folder path for downloaded files."
            )
            dir_box = QHBoxLayout()
            dir_box.setSpacing(10)

            self.input_dir = QLineEdit()
            self.input_dir.setPlaceholderText("Select folder path...")
            dir_box.addWidget(self.input_dir, stretch=1)

            btn_browse = QPushButton("📂 Browse...")
            btn_browse.setProperty("class", "BrowseBtn")
            btn_browse.setCursor(Qt.CursorShape.PointingHandCursor)
            btn_browse.clicked.connect(self._browse_dir)
            dir_box.addWidget(btn_browse)

            c_layout.addLayout(dir_box)

            self.check_ask_location = QCheckBox("Always prompt where to save file before starting download")
            c_layout.addWidget(self.check_ask_location)

            layout.addWidget(card)

            card2, c_layout2 = self._create_card(
                "🎯 Quality & Performance Defaults",
                "Set default quality resolution and format preferences."
            )

            self.combo_qual = QComboBox()
            self.combo_qual.addItems(QUALITY_OPTIONS)
            self.combo_qual.setFixedWidth(160)
            self._add_setting_row(
                c_layout2,
                "Preferred Resolution Quality",
                "Best available stream quality will be selected automatically.",
                self.combo_qual
            )

            self.combo_fmt = QComboBox()
            self.combo_fmt.addItems(["mp4", "mkv", "webm", "mp3", "m4a", "wav"])
            self.combo_fmt.setFixedWidth(160)
            self._add_setting_row(
                c_layout2,
                "Preferred Output Container Format",
                "Default media container for downloads.",
                self.combo_fmt
            )

            self.spin_conc = QSpinBox()
            self.spin_conc.setRange(1, 10)
            self.spin_conc.setFixedWidth(120)
            self._add_setting_row(
                c_layout2,
                "Maximum Concurrent Downloads",
                "Number of parallel downloads allowed simultaneously (1-10).",
                self.spin_conc
            )

            layout.addWidget(card2)

        return self._create_scroll_tab(setup)

    # --- TAB 3: Naming & Folders ---
    def _build_naming_tab(self) -> QWidget:
        def setup(layout: QVBoxLayout):
            card, c_layout = self._create_card(
                "🏷️ Output Naming Templates",
                "Use dynamic placeholders to format output filenames and subfolders."
            )

            self.input_filename_tpl = QLineEdit("{title}")
            self.input_filename_tpl.setFixedWidth(260)
            self._add_setting_row(
                c_layout,
                "Filename Template",
                "Placeholders: {title}, {creator}, {platform}, {resolution}, {id}",
                self.input_filename_tpl
            )

            self.input_folder_tpl = QLineEdit("{platform}")
            self.input_folder_tpl.setFixedWidth(260)
            self._add_setting_row(
                c_layout,
                "Subfolder Template",
                "Categorize downloads into dynamic subfolders per platform or creator.",
                self.input_folder_tpl
            )

            layout.addWidget(card)

            card2, c_layout2 = self._create_card(
                "⚠️ Duplicate File Conflict Handling",
                "Action taken when a file with the same name already exists in destination folder."
            )

            self.combo_dup = QComboBox()
            self.combo_dup.addItems(["Rename", "Skip", "Replace", "Ask"])
            self.combo_dup.setFixedWidth(160)
            self._add_setting_row(
                c_layout2,
                "Duplicate Behavior",
                "Select default resolution policy for duplicate filenames.",
                self.combo_dup
            )

            layout.addWidget(card2)

        return self._create_scroll_tab(setup)

    # --- TAB 4: Network & Speed ---
    def _build_network_tab(self) -> QWidget:
        def setup(layout: QVBoxLayout):
            card, c_layout = self._create_card(
                "⚡ Bandwidth & Download Speed",
                "Limit download speed to preserve network bandwidth."
            )

            self.spin_speed = QSpinBox()
            self.spin_speed.setRange(0, 1000000)
            self.spin_speed.setSingleStep(500)
            self.spin_speed.setFixedWidth(160)

            self._add_setting_row(
                c_layout,
                "Download Speed Limit (KB/s)",
                "Set to 0 for unlimited max speed.",
                self.spin_speed
            )

            presets_row = QHBoxLayout()
            presets_row.setSpacing(8)
            presets_row.addWidget(QLabel("Quick Speed Limits:"))

            for label, val in [("Unlimited", 0), ("1 MB/s", 1024), ("5 MB/s", 5120), ("10 MB/s", 10240)]:
                btn = QPushButton(label)
                btn.setProperty("class", "SecondaryBtn")
                btn.setCursor(Qt.CursorShape.PointingHandCursor)
                btn.clicked.connect(lambda _, v=val: self.spin_speed.setValue(v))
                presets_row.addWidget(btn)

            presets_row.addStretch()
            c_layout.addLayout(presets_row)

            layout.addWidget(card)

        return self._create_scroll_tab(setup)

    # --- TAB 5: Updates & About ---
    def _build_updates_tab(self) -> QWidget:
        def setup(layout: QVBoxLayout):
            card, c_layout = self._create_card(
                "🚀 Automatic Updates System",
                "Configure update channels, automatic update check schedule, and GitHub Releases API."
            )

            ver_box = QHBoxLayout()
            ver_box.setSpacing(12)
            self.lbl_app_ver = QLabel(f"Current Application Version: <b>AS Downloader v{APP_VERSION}</b>")
            self.lbl_app_ver.setStyleSheet("font-size: 13px; color: #70c028; font-weight: 700;")
            ver_box.addWidget(self.lbl_app_ver)

            ver_box.addStretch()

            self.btn_check_now = QPushButton("🔄 Check for Updates Now")
            self.btn_check_now.setProperty("class", "PrimaryBtn")
            self.btn_check_now.setCursor(Qt.CursorShape.PointingHandCursor)
            self.btn_check_now.clicked.connect(lambda: self.check_updates_now_requested.emit())
            ver_box.addWidget(self.btn_check_now)

            c_layout.addLayout(ver_box)

            self.check_auto_update = QCheckBox("Automatically check for new releases")
            c_layout.addWidget(self.check_auto_update)

            self.combo_update_channel = QComboBox()
            self.combo_update_channel.addItems(UPDATE_CHANNELS)
            self.combo_update_channel.setFixedWidth(160)
            self._add_setting_row(
                c_layout,
                "Release Update Channel",
                "Stable receives tested releases; Beta receives early pre-release builds.",
                self.combo_update_channel
            )

            self.combo_update_freq = QComboBox()
            self.combo_update_freq.addItems(UPDATE_FREQUENCIES)
            self.combo_update_freq.setFixedWidth(160)
            self._add_setting_row(
                c_layout,
                "Check Schedule Frequency",
                "How often AS Downloader queries GitHub for new updates.",
                self.combo_update_freq
            )

            self.lbl_last_check = QLabel("Last checked for updates: Never")
            self.lbl_last_check.setStyleSheet("font-size: 12px; color: #8c827c; font-style: italic;")
            c_layout.addWidget(self.lbl_last_check)

            layout.addWidget(card)

            card2, c_layout2 = self._create_card(
                "🌐 GitHub Release Repository Configuration",
                "Configure public GitHub repository owner and repository name for release updates."
            )

            self.input_gh_owner = QLineEdit("asifshahzed")
            self.input_gh_owner.setFixedWidth(240)
            self._add_setting_row(
                c_layout2,
                "GitHub Username / Owner",
                "Owner or organization publishing official AS Downloader releases.",
                self.input_gh_owner
            )

            self.input_gh_repo = QLineEdit("AS-Downloader")
            self.input_gh_repo.setFixedWidth(240)
            self._add_setting_row(
                c_layout2,
                "GitHub Repository Name",
                "Repository name hosting GitHub Releases assets.",
                self.input_gh_repo
            )

            layout.addWidget(card2)

        return self._create_scroll_tab(setup)

    # --- TAB 6: Advanced & Engine ---
    def _build_advanced_tab(self) -> QWidget:
        def setup(layout: QVBoxLayout):
            card, c_layout = self._create_card(
                "🔧 FFmpeg Converter Binary",
                "Custom path to FFmpeg executable binary for audio extraction, merging, and trimming."
            )

            ff_box = QHBoxLayout()
            ff_box.setSpacing(10)

            self.input_ffmpeg = QLineEdit()
            self.input_ffmpeg.setPlaceholderText("System default or custom FFmpeg path...")
            ff_box.addWidget(self.input_ffmpeg, stretch=1)

            btn_ff_browse = QPushButton("📂 Browse...")
            btn_ff_browse.setProperty("class", "BrowseBtn")
            btn_ff_browse.setCursor(Qt.CursorShape.PointingHandCursor)
            btn_ff_browse.clicked.connect(self._browse_ffmpeg)
            ff_box.addWidget(btn_ff_browse)

            c_layout.addLayout(ff_box)

            layout.addWidget(card)

        return self._create_scroll_tab(setup)

    def load_settings(self, settings: AppSettingsModel):
        self.current_settings = settings
        self.combo_theme.setCurrentText(settings.theme)
        self.check_clipboard.setChecked(settings.clipboard_monitoring)
        self.check_notify.setChecked(settings.notifications_enabled)
        self.input_dir.setText(settings.default_download_dir)
        self.check_ask_location.setChecked(settings.always_ask_download_location)
        self.combo_qual.setCurrentText(settings.default_quality)
        self.combo_fmt.setCurrentText(settings.default_format)
        self.spin_conc.setValue(settings.max_concurrent_downloads)
        self.input_filename_tpl.setText(settings.filename_template)
        self.input_folder_tpl.setText(settings.folder_template)
        self.combo_dup.setCurrentText(settings.duplicate_behavior)
        self.spin_speed.setValue(settings.speed_limit_kbps)
        self.input_ffmpeg.setText(settings.ffmpeg_path)

        # Updates settings
        self.check_auto_update.setChecked(settings.auto_check_updates)
        self.combo_update_channel.setCurrentText(settings.update_channel)
        self.combo_update_freq.setCurrentText(settings.update_frequency)
        self.input_gh_owner.setText(settings.github_owner)
        self.input_gh_repo.setText(settings.github_repo)
        
        last_str = settings.last_update_check_iso[:19].replace("T", " ") if settings.last_update_check_iso else "Never"
        self.lbl_last_check.setText(f"Last checked for updates: {last_str}")

    def _browse_dir(self):
        d = QFileDialog.getExistingDirectory(self, "Select Default Download Directory", self.input_dir.text())
        if d:
            self.input_dir.setText(d)

    def _browse_ffmpeg(self):
        f, _ = QFileDialog.getOpenFileName(self, "Select FFmpeg Executable", "", "Executable Files (*.exe);;All Files (*)")
        if f:
            self.input_ffmpeg.setText(f)

    def _on_save(self):
        s = AppSettingsModel(
            theme=self.combo_theme.currentText(),
            clipboard_monitoring=self.check_clipboard.isChecked(),
            notifications_enabled=self.check_notify.isChecked(),
            default_download_dir=self.input_dir.text().strip(),
            always_ask_download_location=self.check_ask_location.isChecked(),
            default_quality=self.combo_qual.currentText(),
            default_format=self.combo_fmt.currentText(),
            max_concurrent_downloads=self.spin_conc.value(),
            filename_template=self.input_filename_tpl.text().strip(),
            folder_template=self.input_folder_tpl.text().strip(),
            duplicate_behavior=self.combo_dup.currentText(),
            speed_limit_kbps=self.spin_speed.value(),
            ffmpeg_path=self.input_ffmpeg.text().strip(),
            auto_check_updates=self.check_auto_update.isChecked(),
            update_channel=self.combo_update_channel.currentText(),
            update_frequency=self.combo_update_freq.currentText(),
            github_owner=self.input_gh_owner.text().strip(),
            github_repo=self.input_gh_repo.text().strip(),
            last_update_check_iso=self.current_settings.last_update_check_iso,
            skipped_version=self.current_settings.skipped_version,
            last_installed_version_notified=self.current_settings.last_installed_version_notified,
        )
        self.settings_saved.emit(s)
        QMessageBox.information(self, "Settings Saved", "Your settings have been saved successfully.")
