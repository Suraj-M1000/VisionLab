"""Movement detection using the existing stateful detector and shared camera."""
from functools import partial
from threading import Lock

from PySide6.QtCore import Slot
from PySide6.QtWidgets import QPushButton

from .camera_page import CameraPage


class MovementSettings:
    """Thread-safe settings; the detector itself belongs to the camera worker."""

    def __init__(self, threshold=30, min_area=800):
        self._lock = Lock()
        self._threshold = threshold
        self._min_area = min_area
        self._revision = 0
        self._reset_generation = 0

    def snapshot(self):
        with self._lock:
            return (self._threshold, self._min_area,
                    self._revision, self._reset_generation)

    def update(self, threshold, min_area):
        with self._lock:
            if (threshold, min_area) != (self._threshold, self._min_area):
                self._threshold = threshold
                self._min_area = min_area
                self._revision += 1

    def request_reset(self):
        with self._lock:
            self._reset_generation += 1
            self._revision += 1


def create_movement_processor(settings):
    """Create exactly one MovementDetector per camera session, in the worker."""
    import cv2
    from features.Movement_Detection.src.detector import MovementDetector

    threshold, min_area, _, reset_generation = settings.snapshot()
    detector = MovementDetector(threshold=threshold, min_area=min_area)
    initialized = False

    def process(frame):
        nonlocal reset_generation, initialized
        threshold, min_area, revision, requested_reset = settings.snapshot()
        if requested_reset != reset_generation:
            detector.reset()
            reset_generation = requested_reset
            initialized = False

        detector.threshold = threshold
        detector.min_area = min_area
        # A new resolution also initializes a fresh reference in the detector.
        reference_ready = (initialized and detector.previous is not None
                           and detector.previous.shape == frame.shape[:2])
        result = detector.process_frame(frame)
        initialized = True

        boxes = result["bounding_boxes"]
        display = frame.copy()
        for box in boxes:
            x, y, w, h = map(int, box)
            cv2.rectangle(display, (x, y), (x + w, y + h), (0, 255, 255), 2)

        if not reference_ready:
            status = "Initializing"
        elif boxes:
            status = "Movement detected"
        else:
            status = "No movement detected"

        return {
            "frame": display,
            "mask": result["mask"],
            "settings_revision": revision,
            "results": {
                "Movement status": status,
                "Changed regions": len(boxes),
            },
        }

    return process


class MovementPage(CameraPage):
    def __init__(self, key, spec, camera, parent=None):
        settings = MovementSettings()
        super().__init__(key, spec, camera, partial(create_movement_processor, settings), parent)
        self._settings = settings
        self.threshold_spin.setEnabled(True)
        self.threshold_spin.setToolTip("Lower values detect smaller pixel intensity changes")
        self.area_spin.setEnabled(True)
        self.area_spin.setToolTip("Minimum contour area in square pixels; smaller regions are ignored")
        self.threshold_spin.valueChanged.connect(self._settings_changed)
        self.area_spin.valueChanged.connect(self._settings_changed)
        self.reset_button = QPushButton("Reset detector")
        self.reset_button.setToolTip("Forget the previous frame; the next frame becomes the reference")
        layout = self.area_spin.parentWidget().layout()
        layout.insertWidget(layout.indexOf(self.area_spin) + 1, self.reset_button)
        self.reset_button.clicked.connect(self._reset_detector)
        self._sync_buttons()

    def _sync_buttons(self):
        super()._sync_buttons()
        if hasattr(self, "reset_button"):
            self.reset_button.setEnabled(self._state == "running")

    @Slot(int)
    def _settings_changed(self, _value):
        self._settings.update(self.threshold_spin.value(), self.area_spin.value())
        if self._state == "running":
            self._clear_preview("Updating detection settings…")
            self._clear_results()

    @Slot()
    def _reset_detector(self):
        if self._state != "running":
            return
        self._settings.request_reset()
        self._clear_preview("Resetting detector…")
        self._clear_results()

    @Slot(str, object)
    def _camera_packet(self, owner, packet):
        if owner != self.key or packet.get("settings_revision") != self._settings.snapshot()[2]:
            return
        super()._camera_packet(owner, packet)
