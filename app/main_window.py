"""Main window, sidebar and page navigation."""
from PySide6.QtCore import Qt, QTimer, Slot
from PySide6.QtWidgets import (
    QButtonGroup, QFrame, QHBoxLayout, QMainWindow, QPushButton,
    QStackedWidget, QVBoxLayout, QWidget, QMessageBox,
)

from .catalog import FEATURES
from .dashboard import Dashboard, label
from .age_gender_page import AgeGenderPage
from .cat_dog_page import CatDogPage
from .face_eye_page import FaceEyePage
from .color_page import ColorPage
from .movement_page import MovementPage
from core.camera import CameraController


class MainWindow(QMainWindow):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("VisionLab | Computer Vision Studio")
        self.resize(1180, 780)
        self.setMinimumSize(900, 620)

        root = QWidget()
        layout = QHBoxLayout(root)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(0)

        self.stack = QStackedWidget()
        self.pages = {}
        self.camera = CameraController(self)
        self._current_key = None
        self._close_pending = False
        self.camera.availability_changed.connect(self._camera_availability)
        self.nav_buttons = {}
        self.nav_group = QButtonGroup(self)
        self.nav_group.setExclusive(True)

        dashboard = Dashboard()
        dashboard.feature_requested.connect(self.show_page)
        self.pages["home"] = dashboard
        self.stack.addWidget(dashboard)

        for key, spec in FEATURES.items():
            if key == "age_gender":
                page = AgeGenderPage(key, spec, self.camera)
            elif key == "cat_dog":
                page = CatDogPage(key, spec)
            elif key == "face_eye":
                page = FaceEyePage(key, spec, self.camera)
            elif key == "color":
                page = ColorPage(key, spec, self.camera)
            elif key == "movement":
                page = MovementPage(key, spec, self.camera)
            else:
                raise ValueError(f"Unknown feature: {key}")
            page.back_requested.connect(lambda: self.show_page("home"))
            self.pages[key] = page
            self.stack.addWidget(page)

        layout.addWidget(self._build_sidebar())
        layout.addWidget(self.stack, 1)
        self.setCentralWidget(root)
        self.show_page("home")

    def _build_sidebar(self):
        sidebar = QFrame()
        sidebar.setObjectName("sidebar")
        sidebar.setFixedWidth(218)
        layout = QVBoxLayout(sidebar)
        layout.setContentsMargins(14, 22, 14, 16)
        layout.setSpacing(6)

        brand = label("VisionLab", "brand")
        layout.addWidget(brand)
        layout.addWidget(label("COMPUTER VISION STUDIO", "eyebrow"))
        layout.addSpacing(20)
        layout.addWidget(label("WORKSPACE", "eyebrow"))
        layout.addWidget(self._nav_button("home", "⌂   Dashboard"))
        layout.addSpacing(14)
        layout.addWidget(label("FEATURES", "eyebrow"))
        for key, spec in FEATURES.items():
            layout.addWidget(self._nav_button(key, f"{spec['code']}   {spec['short']}"))
        layout.addStretch()
        divider = QFrame()
        divider.setObjectName("divider")
        divider.setFixedHeight(1)
        layout.addWidget(divider)
        layout.addWidget(label("V1.0  /  Development", "eyebrow"))
        layout.addWidget(label("OpenCV + TensorFlow", "muted"))
        return sidebar

    def _nav_button(self, key, text):
        button = QPushButton(text)
        button.setObjectName("nav")
        button.setCheckable(True)
        button.setCursor(Qt.CursorShape.PointingHandCursor)
        button.clicked.connect(lambda checked=False, page=key: self.show_page(page))
        self.nav_group.addButton(button)
        self.nav_buttons[key] = button
        return button

    def show_page(self, key):
        """Stop the active camera session before leaving its page."""
        if self._current_key != key:
            if self._current_key is not None:
                old_page = self.pages[self._current_key]
                if hasattr(old_page, "on_leave"):
                    old_page.on_leave()
            self._current_key = key
        self.stack.setCurrentWidget(self.pages[key])
        self.nav_buttons[key].setChecked(True)

    @Slot(bool)
    def _camera_availability(self, available):
        if available and self._close_pending:
            self._close_pending = False
            QTimer.singleShot(0, self.close)

    def closeEvent(self, event):
        # Never destroy a running inference QThread. Let the user close again
        # after the requested age/gender prediction has completed.
        if self.pages["age_gender"].is_inference_busy:
            event.ignore()
            QMessageBox.information(
                self, "Prediction in progress",
                "The Age & Gender CNN is still processing the captured face. "
                "Close VisionLab after the prediction finishes.",
            )
            return

        # Stop asynchronously and close again only after the camera is released.
        if self.camera.is_busy:
            event.ignore()
            self._close_pending = True
            self.centralWidget().setEnabled(False)
            self.camera.stop()
            self.statusBar().showMessage("Stopping camera before closing…")
            return
        # Never destroy a running QThread. Other pages remain navigable.
        if self.pages["cat_dog"].is_busy:
            self.statusBar().clearMessage()
            self.centralWidget().setEnabled(True)
            event.ignore()
            QMessageBox.information(
                self, "Prediction in progress",
                "The CNN is still processing an image. Close VisionLab after the prediction finishes.",
            )
            return
        super().closeEvent(event)
