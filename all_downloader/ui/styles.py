"""QSS Dark and Light design system stylesheets matching reference UI."""

DARK_THEME_QSS = """
QMainWindow {
    background-color: #000000;
    color: #f3f3f3;
}

QWidget {
    font-family: 'Segoe UI', system-ui, -apple-system, sans-serif;
    font-size: 13px;
    color: #e4dfdc;
}

/* Sidebar Navigation */
#NavSidebar {
    background-color: #000000;
    border-right: 1px solid #1f1f1f;
    min-width: 230px;
    max-width: 230px;
}

#BrandBox {
    padding: 16px 14px 12px 14px;
}

#BrandLogo {
    background: transparent;
    border-radius: 8px;
    min-width: 38px;
    max-width: 38px;
    min-height: 38px;
    max-height: 38px;
}

#BrandTitle {
    font-size: 16px;
    font-weight: 800;
    color: #f5f5f5;
    letter-spacing: -0.3px;
}

#BrandBadge {
    background-color: #1a0f0a;
    color: #f07044;
    border: 1px solid #523126;
    border-radius: 4px;
    font-size: 9px;
    font-weight: 800;
    padding: 1px 5px;
    letter-spacing: 0.5px;
}

QPushButton.NavBtn {
    background-color: #000000;
    color: #a39994;
    border: 1px solid transparent;
    text-align: left;
    padding: 10px 14px;
    font-size: 13px;
    font-weight: 600;
    border-radius: 10px;
    margin: 2px 10px;
}

QPushButton.NavBtn:hover {
    background-color: #141414;
    color: #f5f5f5;
}

QPushButton.NavBtn:checked, QPushButton.NavBtn.active {
    background: qlineargradient(x1:0, y1:0, x2:1, y2:0, stop:0 #291610, stop:1 #1e110c);
    color: #ffffff;
    font-weight: 700;
    border: 1px solid #6b3524;
}

/* Sidebar Engine Status Card */
#SidebarEngineCard {
    background-color: #000000;
    border: 1px solid #1f1f1f;
    border-radius: 12px;
    padding: 10px 12px;
    margin: 10px;
}

#EngineStatusDot {
    color: #22c55e;
    font-size: 14px;
}

#EngineStatusTitle {
    font-weight: 800;
    font-size: 13px;
    color: #f07044;
    letter-spacing: 0.5px;
}

#EngineStatusSub {
    font-size: 11px;
    font-weight: 500;
    color: #8c827c;
}

/* Header Bar */
#HeaderTopBar {
    background-color: #000000;
    padding: 12px 24px;
    border-bottom: 1px solid #1a1a1a;
}

#TopBadgeLocal {
    background-color: #000000;
    color: #eab308;
    border: 1px solid #423517;
    border-radius: 6px;
    font-weight: 700;
    font-size: 11px;
    padding: 4px 10px;
}

QPushButton.HeaderSettingsBtn {
    background-color: #000000;
    color: #a39994;
    border: 1px solid #262626;
    border-radius: 6px;
    font-size: 12px;
    font-weight: 600;
    padding: 5px 12px;
}

QPushButton.HeaderSettingsBtn:hover {
    color: #ffffff;
    background-color: #141414;
    border-color: #70c028;
}

/* Main Content Area */
#ContentArea {
    background-color: #000000;
}

/* Cards */
.CardWidget {
    background-color: #000000;
    border: 1px solid #1f1f1f;
    border-radius: 16px;
    padding: 20px;
}

.CardTitle {
    font-size: 16px;
    font-weight: 700;
    color: #ffffff;
}

/* Input Fields */
QLineEdit, QTextEdit {
    background-color: #000000;
    border: 1.5px solid #262626;
    border-radius: 10px;
    padding: 10px 14px;
    color: #f5f5f5;
    font-size: 13px;
    selection-background-color: #e0643a;
}

QLineEdit:focus, QTextEdit:focus {
    border-color: #e0643a;
}

/* Primary Copper/Orange Action Button */
QPushButton.PrimaryBtn {
    background: qlineargradient(x1:0, y1:0, x2:1, y2:0, stop:0 #e0643a, stop:1 #ca5027);
    color: #ffffff;
    font-weight: 700;
    font-size: 13px;
    padding: 11px 22px;
    border-radius: 10px;
    border: none;
}

QPushButton.PrimaryBtn:hover {
    background: qlineargradient(x1:0, y1:0, x2:1, y2:0, stop:0 #ee7146, stop:1 #d85a30);
}

QPushButton.PrimaryBtn:pressed {
    background: #b8431b;
}

/* Secondary Button */
QPushButton.SecondaryBtn {
    background-color: #000000;
    color: #e4dfdc;
    font-weight: 600;
    font-size: 13px;
    padding: 9px 18px;
    border-radius: 8px;
    border: 1px solid #262626;
}

QPushButton.SecondaryBtn:hover {
    background-color: #141414;
    color: #ffffff;
    border-color: #4a3a33;
}

/* Danger Button */
QPushButton.DangerBtn {
    background-color: #dc2626;
    color: #ffffff;
    font-weight: 600;
    padding: 8px 16px;
    border-radius: 8px;
    border: none;
}

QPushButton.DangerBtn:hover {
    background-color: #b91c1c;
}

/* Supported Platform Badges */
.PlatformBadge {
    background-color: #000000;
    color: #b5aaa3;
    border: 1px solid #262626;
    border-radius: 8px;
    padding: 4px 10px;
    font-size: 11px;
    font-weight: 600;
}

.PlatformBadge:hover {
    border-color: #70c028;
    color: #ffffff;
}

/* Quality Pills */
QPushButton.QualityPill {
    background-color: #000000;
    color: #a89c95;
    border: 1px solid #262626;
    border-radius: 8px;
    padding: 7px 14px;
    font-size: 12px;
    font-weight: 600;
}

QPushButton.QualityPill:hover {
    background-color: #141414;
    color: #ffffff;
    border-color: #70c028;
}

QPushButton.QualityPill:checked, QPushButton.QualityPill.active {
    background: qlineargradient(x1:0, y1:0, x2:1, y2:0, stop:0 #e0643a, stop:1 #cb5128);
    color: #ffffff;
    border: none;
    font-weight: 700;
}

/* Location Container Box */
.LocationBox {
    background-color: #000000;
    border: 1px solid #1f1f1f;
    border-radius: 10px;
    padding: 6px 12px;
}

QPushButton.BrowseBtn {
    background-color: #000000;
    color: #f07044;
    border: 1px solid #422f28;
    font-weight: 600;
    font-size: 12px;
    padding: 6px 14px;
    border-radius: 8px;
}

QPushButton.BrowseBtn:hover {
    background-color: #e0643a;
    color: #ffffff;
    border-color: #e0643a;
}

/* Tables */
QTableWidget {
    background-color: #000000;
    gridline-color: #1f1f1f;
    border: 1px solid #1f1f1f;
    border-radius: 10px;
    color: #e4dfdc;
}

QHeaderView::section {
    background-color: #000000;
    color: #8c827c;
    padding: 10px;
    font-weight: 600;
    border: none;
    border-bottom: 1px solid #1f1f1f;
}

QTableWidget::item:selected {
    background-color: #241610;
    color: #ffffff;
}

/* Progress Bar */
QProgressBar {
    border: none;
    background-color: #141414;
    border-radius: 4px;
    height: 8px;
    text-align: center;
}

QProgressBar::chunk {
    background: qlineargradient(x1:0, y1:0, x2:1, y2:0, stop:0 #e0643a, stop:1 #f07044);
    border-radius: 4px;
}

/* Toast Notification Overlay */
#ToastCard {
    background-color: #000000;
    border: 1px solid #14b8a6;
    border-radius: 12px;
    padding: 12px 16px;
}

#ToastIcon {
    color: #14b8a6;
    font-size: 18px;
}

#ToastTitle {
    font-size: 13px;
    font-weight: 700;
    color: #14b8a6;
}

#ToastSub {
    font-size: 11px;
    color: #b5aaa3;
}

/* Combo Box */
QComboBox {
    background-color: #000000;
    border: 1.5px solid #262626;
    border-radius: 8px;
    padding: 7px 12px;
    color: #f5f5f5;
    font-size: 12px;
}

QComboBox:focus {
    border-color: #e0643a;
}

QComboBox QAbstractItemView {
    background-color: #000000;
    color: #f5f5f5;
    selection-background-color: #e0643a;
    border: 1px solid #262626;
}

/* SpinBox */
QSpinBox {
    background-color: #000000;
    border: 1.5px solid #262626;
    border-radius: 8px;
    padding: 7px 12px;
    color: #f5f5f5;
    font-size: 12px;
}

QSpinBox:focus {
    border-color: #e0643a;
}

/* CheckBox */
QCheckBox {
    color: #f5f5f5;
    spacing: 10px;
    font-size: 13px;
    font-weight: 500;
}

QCheckBox::indicator {
    width: 18px;
    height: 18px;
    border-radius: 5px;
    border: 1.5px solid #362c27;
    background-color: #000000;
}

QCheckBox::indicator:checked {
    background-color: #e0643a;
    border-color: #e0643a;
}

QCheckBox::indicator:hover {
    border-color: #e0643a;
}

/* Tab Widget & Tab Bar */
QTabWidget::pane {
    border: 1px solid #1f1f1f;
    background-color: #000000;
    border-radius: 12px;
    padding: 12px;
}

QTabBar::tab {
    background-color: #000000;
    color: #8c827c;
    border: 1px solid #1f1f1f;
    border-bottom: none;
    border-top-left-radius: 8px;
    border-top-right-radius: 8px;
    padding: 10px 18px;
    font-size: 13px;
    font-weight: 600;
    margin-right: 4px;
}

QTabBar::tab:hover {
    background-color: #141414;
    color: #f07044;
}

QTabBar::tab:selected {
    background-color: #000000;
    color: #f07044;
    border: 1px solid #e0643a;
    border-bottom: 2px solid #000000;
}

/* Scroll Area */
QScrollArea {
    border: none;
    background-color: transparent;
}

/* Settings Cards */
.SettingsCard {
    background-color: #000000;
    border: 1px solid #1f1f1f;
    border-radius: 12px;
    padding: 18px;
}

.SettingsCardHeader {
    font-size: 16px;
    font-weight: 700;
    color: #f5f5f5;
}

.SettingsCardSub {
    font-size: 13px;
    color: #8c827c;
}

.SettingLabel {
    font-size: 14px;
    font-weight: 600;
    color: #f5f5f5;
}

.SettingDesc {
    font-size: 12px;
    color: #8c827c;
}

/* Tree Widget */
QTreeWidget {
    background-color: #000000;
    border: 1px solid #1f1f1f;
    border-radius: 8px;
    color: #e4dfdc;
    font-size: 13px;
    padding: 6px;
}

QTreeWidget::item {
    padding: 6px 8px;
    border-radius: 6px;
}

QTreeWidget::item:hover {
    background-color: #141414;
    color: #ffffff;
}

QTreeWidget::item:selected {
    background-color: #e0643a;
    color: #ffffff;
    font-weight: 600;
}

/* Active Queue Header Action Buttons */
QPushButton.QueueHeaderBtn {
    background-color: #000000;
    color: #c9c1bb;
    border: 1px solid #262626;
    border-radius: 8px;
    padding: 7px 14px;
    font-size: 12px;
    font-weight: 600;
}

QPushButton.QueueHeaderBtn:hover {
    background-color: #141414;
    color: #ffffff;
    border-color: #70c028;
}

QPushButton.QueueHeaderBtn:pressed {
    background-color: #241610;
}

/* Active Queue Download Card */
.QueueCard {
    background-color: #000000;
    border: 1px solid #1f1f1f;
    border-radius: 14px;
}

.QueueCard:hover {
    border-color: #70c028;
    background-color: #0a0a0a;
}

.ThumbnailFrame {
    background-color: #000000;
    border: 1px solid #1f1f1f;
    border-radius: 10px;
}

.TagPlatform {
    background-color: #3b1717;
    color: #f87171;
    border-radius: 4px;
    font-weight: 800;
    font-size: 10px;
    padding: 2px 6px;
    letter-spacing: 0.5px;
}

.TagStatus {
    background-color: #3d2315;
    color: #fb923c;
    border-radius: 4px;
    font-weight: 800;
    font-size: 10px;
    padding: 2px 6px;
    letter-spacing: 0.5px;
}

.TagCompleted {
    background-color: #143823;
    color: #4ade80;
    border-radius: 4px;
    font-weight: 800;
    font-size: 10px;
    padding: 2px 6px;
    letter-spacing: 0.5px;
}

.QueuePercent {
    font-size: 18px;
    font-weight: 800;
    color: #ffffff;
}

QPushButton.CardActionBtn {
    background-color: #000000;
    color: #a89c95;
    border: 1px solid #262626;
    border-radius: 8px;
    font-size: 13px;
    font-weight: 700;
    min-width: 32px;
    max-width: 32px;
    min-height: 32px;
    max-height: 32px;
}

QPushButton.CardActionBtn:hover {
    background-color: #141414;
    color: #ffffff;
    border-color: #70c028;
}

/* Dialogs & Message Boxes (Dark Mode Fix) */
QDialog, QMessageBox, QFileDialog, QInputDialog {
    background-color: #121212;
    color: #f5f5f5;
    border: 1px solid #262626;
    border-radius: 10px;
}

QDialog QLabel, QMessageBox QLabel, QFileDialog QLabel, QInputDialog QLabel {
    color: #f5f5f5;
    background-color: transparent;
    font-size: 13px;
}

QMessageBox QPushButton, QDialog QPushButton, QInputDialog QPushButton {
    background-color: #1f1f1f;
    color: #f5f5f5;
    border: 1px solid #363636;
    border-radius: 8px;
    padding: 7px 18px;
    min-width: 75px;
    font-size: 13px;
    font-weight: 600;
}

QMessageBox QPushButton:hover, QDialog QPushButton:hover, QInputDialog QPushButton:hover {
    background-color: #e0643a;
    color: #ffffff;
    border-color: #e0643a;
}

QMessageBox QPushButton:pressed, QDialog QPushButton:pressed, QInputDialog QPushButton:pressed {
    background-color: #ca5027;
}

QFileDialog QListView, QFileDialog QTreeView, QFileDialog QLineEdit {
    background-color: #000000;
    color: #f5f5f5;
    border: 1px solid #262626;
}

QFileDialog QComboBox {
    background-color: #000000;
    color: #f5f5f5;
    border: 1px solid #262626;
}
"""

LIGHT_THEME_QSS = DARK_THEME_QSS

