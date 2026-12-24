"""Reusable UI shell; inference and camera wiring will be added separately."""
from PySide6.QtCore import Qt, Signal
from PySide6.QtWidgets import (
    QComboBox, QFrame, QHBoxLayout, QLabel, QPushButton, QScrollArea,
    QSizePolicy, QSpinBox, QVBoxLayout, QWidget,
)

from .dashboard import label


class FeaturePage(QScrollArea):
    back_requested = Signal()

    def __init__(self, key, spec, parent=None):
        super().__init__(parent)
        self.key = key
        self.spec = spec
        self.setWidgetResizable(True)
        self.setHorizontalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAlwaysOff)

        content = QWidget()
        layout = QVBoxLayout(content)
        layout.setContentsMargins(28, 24, 28, 24)
        layout.setSpacing(14)

        header = QHBoxLayout()
        back = QPushButton("←  Dashboard")
        back.setCursor(Qt.CursorShape.PointingHandCursor)
        back.clicked.connect(lambda checked=False: self.back_requested.emit())
        header.addWidget(back)
        header.addStretch()
        header.addWidget(label(spec["category"], "eyebrow"))
        layout.addLayout(header)
        layout.addWidget(label(spec["title"], "pageTitle", True))
        layout.addWidget(label(spec["description"], "muted", True))

        workspace = QHBoxLayout()
        workspace.setSpacing(14)
        workspace.addWidget(self._preview_panel(), 3)
        workspace.addWidget(self._results_panel(), 2)
        layout.addLayout(workspace, 1)
        layout.addWidget(label(spec["note"], "muted", True))
        self.setWidget(content)

    def _preview_panel(self):
        panel = QFrame()
        panel.setObjectName("panel")
        layout = QVBoxLayout(panel)
        layout.setContentsMargins(16, 16, 16, 16)
        layout.setSpacing(12)
        source = self.spec["source"]
        layout.addWidget(label("Camera preview" if source == "camera" else "Image preview", "sectionTitle"))

        preview = QFrame()
        preview.setObjectName("preview")
        preview_layout = QVBoxLayout(preview)
        self.preview_label = QLabel("Camera preview will appear here" if source == "camera" else "Selected image will appear here")
        self.preview_label.setObjectName("muted")
        self.preview_label.setWordWrap(True)
        self.preview_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.preview_label.setMinimumSize(240, 240)
        # Future integration can set a scaled QPixmap on this label.
        self.preview_label.setSizePolicy(QSizePolicy.Policy.Ignored, QSizePolicy.Policy.Ignored)
        preview_layout.addWidget(self.preview_label)
        layout.addWidget(preview, 1)

        if self.key in ("color", "movement"):
            self.mask_label = QLabel("Detection mask — integration pending")
            self.mask_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
            self.mask_label.setMinimumHeight(70)
            self.mask_label.setObjectName("muted")
            layout.addWidget(self.mask_label)

        buttons = QHBoxLayout()
        self.start_button = None
        self.stop_button = None
        self.select_button = None
        self.predict_button = None
        if source == "camera":
            self.start_button = self._pending_button("Start camera", primary=True)
            self.stop_button = self._pending_button("Stop camera")
            buttons.addWidget(self.start_button)
            buttons.addWidget(self.stop_button)
        else:
            self.select_button = self._pending_button("Choose image", primary=True)
            self.predict_button = self._pending_button("Run prediction")
            buttons.addWidget(self.select_button)
            buttons.addWidget(self.predict_button)
        layout.addLayout(buttons)
        return panel

    def _pending_button(self, text, primary=False):
        button = QPushButton(text)
        if primary:
            button.setObjectName("primary")
        button.setEnabled(False)
        button.setToolTip("Available after feature integration")
        return button

    def _results_panel(self):
        panel = QFrame()
        panel.setObjectName("panel")
        layout = QVBoxLayout(panel)
        layout.setContentsMargins(16, 16, 16, 16)
        layout.setSpacing(12)
        layout.addWidget(label("Results", "sectionTitle"))
        self.status_label = label("Integration pending", "status", True)
        layout.addWidget(self.status_label)

        self.result_labels = {}
        for name in self.spec["results"]:
            layout.addWidget(label(name, "muted", True))
            value = label("—", "value", True)
            layout.addWidget(value)
            self.result_labels[name] = value

        if self.key == "color":
            layout.addWidget(label("Color selection", "sectionTitle"))
            self.color_combo = QComboBox()
            # Populate from get_available_colors() when the feature is wired.
            self.color_combo.addItem("Available after integration")
            self.color_combo.setEnabled(False)
            layout.addWidget(self.color_combo)
        elif self.key == "movement":
            layout.addWidget(label("Detection threshold", "muted"))
            self.threshold_spin = QSpinBox()
            self.threshold_spin.setRange(0, 255)
            self.threshold_spin.setValue(30)
            self.threshold_spin.setEnabled(False)
            layout.addWidget(self.threshold_spin)
            layout.addWidget(label("Minimum contour area", "muted"))
            self.area_spin = QSpinBox()
            self.area_spin.setRange(0, 1000000)
            self.area_spin.setValue(800)
            self.area_spin.setEnabled(False)
            layout.addWidget(self.area_spin)

        layout.addStretch()
        layout.addWidget(label(self.spec["technology"], "status", True))
        return panel
