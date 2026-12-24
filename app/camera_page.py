"""Reusable live preview and camera lifecycle for camera-based feature pages."""
from PySide6.QtCore import QEvent, Qt, Slot
from PySide6.QtGui import QImage, QPixmap
from PySide6.QtWidgets import QSizePolicy

from .feature_page import FeaturePage


class CameraPage(FeaturePage):
    def __init__(self, key, spec, camera, processor_factory, parent=None):
        super().__init__(key, spec, parent)
        self.camera = camera
        self.processor_factory = processor_factory
        self._frame_pixmap = None
        self._mask_pixmap = None
        self._state = "idle"
        self._preview_error = None
        self.status_label.setTextFormat(Qt.TextFormat.PlainText)
        self.status_label.setText("Ready. Start the camera to begin.")
        self.preview_label.installEventFilter(self)
        if hasattr(self, "mask_label"):
            self.mask_label.setText("Detection mask will appear here")
            self.mask_label.setSizePolicy(QSizePolicy.Policy.Ignored, QSizePolicy.Policy.Fixed)
            self.mask_label.setFixedHeight(150)
            self.mask_label.setStyleSheet("background: #080e19; border: 1px solid #34445e; border-radius: 7px;")
            self.mask_label.setToolTip("Binary mask: white pixels match the detection criteria")
            self.mask_label.installEventFilter(self)
        self.start_button.setToolTip("Open the default webcam")
        self.stop_button.setToolTip("Stop the webcam and release its resources")
        self.start_button.clicked.connect(self.start_camera)
        self.stop_button.clicked.connect(self.stop_camera)
        camera.state_changed.connect(self._camera_state)
        camera.packet_ready.connect(self._camera_packet)
        camera.availability_changed.connect(self._availability)
        self._sync_buttons()

    def _sync_buttons(self):
        self.start_button.setEnabled(not self.camera.is_busy)
        self.stop_button.setEnabled(self._state in ("starting", "running"))

    @Slot(bool)
    def _availability(self, available):
        self._sync_buttons()

    @Slot()
    def start_camera(self):
        if self.camera.is_busy:
            return
        self._preview_error = None
        self._clear_preview("Starting camera…")
        self._clear_results()
        self.camera.start(self.key, self.processor_factory)

    @Slot()
    def stop_camera(self):
        self.camera.stop(self.key)

    def on_leave(self):
        self.stop_camera()

    def _clear_results(self):
        for value in self.result_labels.values():
            value.setText("—")

    def _clear_preview(self, text):
        self._frame_pixmap = None
        self.preview_label.clear()
        self.preview_label.setText(text)
        self._mask_pixmap = None
        if hasattr(self, "mask_label"):
            self.mask_label.clear()
            self.mask_label.setText("Detection mask will appear here")

    @Slot(str, str, str)
    def _camera_state(self, owner, state, message):
        if owner != self.key:
            return
        self._state = state
        self.status_label.setText(self._preview_error or message)
        if state in ("idle", "error", "stopping"):
            self._clear_preview("Camera unavailable" if state == "error" else
                                "Stopping camera…" if state == "stopping" else
                                "Camera preview will appear here")
            self._clear_results()
        self._sync_buttons()

    @Slot(str, object)
    def _camera_packet(self, owner, packet):
        if owner != self.key or self._state != "running":
            return
        try:
            import cv2
            rgb = cv2.cvtColor(packet["frame"], cv2.COLOR_BGR2RGB)
            h, w, _ = rgb.shape
            image = QImage(rgb.data, w, h, rgb.strides[0], QImage.Format.Format_RGB888).copy()
            self._frame_pixmap = QPixmap.fromImage(image)
            self._refresh_preview()
            if hasattr(self, "mask_label") and "mask" in packet:
                mask = packet["mask"]
                if mask.ndim != 2:
                    raise ValueError("Expected a single-channel detection mask")
                h, w = mask.shape
                image = QImage(mask.data, w, h, mask.strides[0], QImage.Format.Format_Grayscale8).copy()
                self._mask_pixmap = QPixmap.fromImage(image)
                self._refresh_mask()
            self.update_results(packet)
        except Exception as exc:
            self._preview_error = f"Preview error: {exc}"
            self.camera.stop(self.key)
            self.status_label.setText(self._preview_error)

    def update_results(self, packet):
        for name, value in packet["results"].items():
            if name in self.result_labels:
                self.result_labels[name].setText(str(value))

    def _refresh_preview(self):
        if self._frame_pixmap is None:
            return
        size = self.preview_label.contentsRect().size()
        if size.width() > 0 and size.height() > 0:
            self.preview_label.setPixmap(self._frame_pixmap.scaled(
                size, Qt.AspectRatioMode.KeepAspectRatio,
                Qt.TransformationMode.SmoothTransformation,
            ))

    def _refresh_mask(self):
        if self._mask_pixmap is None:
            return
        size = self.mask_label.contentsRect().size()
        if size.width() > 0 and size.height() > 0:
            self.mask_label.setPixmap(self._mask_pixmap.scaled(
                size, Qt.AspectRatioMode.KeepAspectRatio,
                Qt.TransformationMode.FastTransformation,
            ))

    def eventFilter(self, watched, event):
        if watched is self.preview_label and event.type() == QEvent.Type.Resize:
            self._refresh_preview()
        elif watched is getattr(self, "mask_label", None) and event.type() == QEvent.Type.Resize:
            self._refresh_mask()
        return super().eventFilter(watched, event)
