"""Home screen and feature cards."""
from PySide6.QtCore import Signal, Qt
from PySide6.QtWidgets import (
    QFrame, QGridLayout, QHBoxLayout, QLabel, QPushButton,
    QScrollArea, QVBoxLayout, QWidget,
)

from .catalog import FEATURES


def label(text, name=None, wrap=False):
    widget = QLabel(text)
    if name:
        widget.setObjectName(name)
    widget.setWordWrap(wrap)
    return widget


class Dashboard(QScrollArea):
    feature_requested = Signal(str)

    def __init__(self, parent=None):
        super().__init__(parent)
        self.setWidgetResizable(True)
        self.setHorizontalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAlwaysOff)

        content = QWidget()
        layout = QVBoxLayout(content)
        layout.setContentsMargins(28, 24, 28, 24)
        layout.setSpacing(14)

        layout.addWidget(label("WORKSPACE  /  OVERVIEW", "eyebrow"))
        layout.addWidget(label("Computer Vision Studio", "pageTitle"))
        layout.addWidget(label(
            "Explore five computer vision and deep learning tools in one workspace.",
            "muted", True,
        ))

        summary = QFrame()
        summary.setObjectName("panel")
        summary_layout = QHBoxLayout(summary)
        summary_layout.setContentsMargins(18, 12, 18, 12)
        for title, value in [("FEATURES", "05"), ("CNN MODELS", "02"), ("CV TOOLS", "03")]:
            stat = QVBoxLayout()
            stat.setSpacing(3)
            stat.addWidget(label(title, "eyebrow"))
            stat.addWidget(label(value, "value"))
            summary_layout.addLayout(stat, 1)
        layout.addWidget(summary)
        layout.addWidget(label("Choose a feature", "sectionTitle"))

        grid = QGridLayout()
        grid.setSpacing(12)
        for index, (key, spec) in enumerate(FEATURES.items()):
            card = self._feature_card(key, spec)
            grid.addWidget(card, index // 2, index % 2)
        grid.setColumnStretch(0, 1)
        grid.setColumnStretch(1, 1)
        layout.addLayout(grid)
        layout.addStretch()
        layout.addWidget(label(
            "Development build  •  All five features available for testing.",
            "status", True,
        ))
        self.setWidget(content)

    def _feature_card(self, key, spec):
        card = QFrame()
        card.setObjectName("featureCard")
        layout = QVBoxLayout(card)
        layout.setContentsMargins(16, 13, 16, 13)
        layout.setSpacing(7)

        header = QHBoxLayout()
        category = label(f"{spec['code']}  /  {spec['category']}", "eyebrow")
        category.setStyleSheet(f"color: {spec['accent']};")
        header.addWidget(category)
        header.addStretch()
        layout.addLayout(header)
        layout.addWidget(label(spec["title"], "cardTitle", True))
        layout.addWidget(label(spec["description"], "muted", True))
        layout.addStretch()
        layout.addWidget(label(spec["technology"], "status", True))

        button = QPushButton("Open feature  →")
        button.setCursor(Qt.CursorShape.PointingHandCursor)
        button.clicked.connect(lambda checked=False, feature=key: self.feature_requested.emit(feature))
        layout.addWidget(button)
        return card
