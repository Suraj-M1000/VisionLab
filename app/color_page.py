"""Selected-colour detection adapter for the shared camera service."""
from threading import Lock
from functools import partial

from PySide6.QtCore import Slot
from .camera_page import CameraPage


class ColorSelection:
    """Plain Python state shared between GUI and camera worker."""
    def __init__(self, color):
        self._color = color
        self._lock = Lock()

    def get(self):
        with self._lock:
            return self._color

    def set(self, color):
        with self._lock:
            self._color = color


def create_color_processor(selection):
    # The factory and processor run in the camera worker, not in the GUI.
    import cv2
    from features.Color_Detection.src.detector import detect_color

    def process(frame):
        color = selection.get()
        result = detect_color(frame, color)
        display = frame.copy()
        boxes = result["bounding_boxes"]
        for box in boxes:
            x, y, w, h = map(int, box)
            cv2.rectangle(display, (x, y), (x + w, y + h), (0, 255, 0), 2)
            cv2.putText(display, result["color"].upper(), (x, max(20, y - 10)),
                        cv2.FONT_HERSHEY_SIMPLEX, 0.6, (0, 255, 0), 2)
        return {
            "frame": display,
            "mask": result["mask"],
            "selected_color": color,
            "results": {
                "Selected color": result["color"].title(),
                "Detected regions": len(boxes),
            },
        }

    return process


class ColorPage(CameraPage):
    def __init__(self, key, spec, camera, parent=None):
        from features.Color_Detection.src.detector import get_available_colors
        colors = get_available_colors()
        if not colors:
            raise RuntimeError("No colors configured in the color detector")
        initial = "red" if "red" in colors else colors[0]
        selection = ColorSelection(initial)
        super().__init__(key, spec, camera, partial(create_color_processor, selection), parent)
        self._selection = selection
        self.color_combo.clear()
        for color in colors:
            self.color_combo.addItem(color.title(), color)
        self.color_combo.setCurrentIndex(colors.index(initial))
        self.color_combo.currentIndexChanged.connect(self._color_changed)
        self.color_combo.setEnabled(True)
        self.color_combo.setToolTip("Change the detected color before or during a camera session")
        self._clear_results()

    @Slot(int)
    def _color_changed(self, index):
        if index < 0:
            return
        self._selection.set(self.color_combo.itemData(index))
        if self._state == "running":
            self._clear_preview("Updating color…")
        self._clear_results()

    def _clear_results(self):
        super()._clear_results()
        if hasattr(self, "_selection"):
            self.result_labels["Selected color"].setText(self._selection.get().title())

    @Slot(str, object)
    def _camera_packet(self, owner, packet):
        # Ignore an in-flight packet from the previous colour selection.
        if owner != self.key or packet.get("selected_color") != self._selection.get():
            return
        super()._camera_packet(owner, packet)
