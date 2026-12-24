"""Centralized Qt stylesheet. All UI colours live here or in the catalog."""

STYLESHEET = """
QWidget {
    background: #0b1120;
    color: #e5edf8;
    font-family: 'Segoe UI', sans-serif;
    font-size: 13px;
}
QMainWindow { background: #0b1120; }
QLabel { background: transparent; }
QFrame#sidebar { background: #101827; border-right: 1px solid #253249; }
QFrame#panel, QFrame#featureCard {
    background: #151f30;
    border: 1px solid #2a384e;
    border-radius: 12px;
}
QFrame#preview {
    background: #080e19;
    border: 1px dashed #34445e;
    border-radius: 10px;
}
QFrame#divider { background: #29374c; border: none; }
QLabel#brand { font-size: 25px; font-weight: 700; color: #f8fafc; }
QLabel#eyebrow { color: #8fa5c3; font-size: 11px; font-weight: 600; }
QLabel#pageTitle { font-size: 31px; font-weight: 700; color: #f8fafc; }
QLabel#sectionTitle { font-size: 17px; font-weight: 600; color: #f1f5f9; }
QLabel#cardTitle { font-size: 19px; font-weight: 600; color: #f1f5f9; }
QLabel#muted { color: #a8b8ce; }
QLabel#value { color: #f1f5f9; font-size: 20px; font-weight: 600; }
QLabel#status { color: #9fb2cf; font-size: 12px; }
QPushButton {
    background: #1c2a40;
    color: #e5edf8;
    border: 1px solid #34445e;
    border-radius: 7px;
    padding: 9px 15px;
    font-weight: 600;
}
QPushButton:hover { background: #263951; border-color: #60a5fa; }
QPushButton:pressed { background: #17263b; }
QPushButton:focus { border: 1px solid #93c5fd; }
QPushButton:disabled { background: #182335; color: #7b8da8; border-color: #2b3a50; }
QPushButton#primary { background: #2563eb; border: 1px solid #3b82f6; color: white; }
QPushButton#primary:hover { background: #3b82f6; }
QPushButton#primary:disabled { background: #1c2a40; color: #7b8da8; border-color: #34445e; }
QPushButton#nav {
    background: transparent;
    border: 1px solid transparent;
    color: #b5c4d9;
    text-align: left;
    padding: 12px 10px;
}
QPushButton#nav:hover { background: #1a2940; color: #f1f5f9; }
QPushButton#nav:checked { background: #203757; border-color: #345784; color: #bfdbfe; }
QScrollArea { border: none; background: transparent; }
QScrollBar:vertical { width: 9px; background: #0b1120; margin: 3px 0; }
QScrollBar::handle:vertical { background: #34445e; border-radius: 4px; min-height: 32px; }
QScrollBar::add-line:vertical, QScrollBar::sub-line:vertical { height: 0; }
QScrollBar::add-page:vertical, QScrollBar::sub-page:vertical { background: transparent; }
QComboBox { background: #1c2a40; color: #e5edf8; border: 1px solid #34445e; border-radius: 7px; padding: 8px; }
QComboBox:disabled { color: #7b8da8; }
QComboBox QAbstractItemView { background: #151f30; color: #e5edf8; selection-background-color: #2563eb; }
QSpinBox { background: #1c2a40; border: 1px solid #34445e; border-radius: 7px; padding: 6px; }
QSpinBox:disabled { color: #7b8da8; }
"""
