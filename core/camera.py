"""Single-owner webcam service. Capture and processing run off the GUI thread."""
from threading import Lock

from PySide6.QtCore import QObject, QThread, QTimer, Signal, Slot


class CameraThread(QThread):
    def __init__(self, processor_factory, camera_index=0, parent=None):
        super().__init__(parent)
        self.processor_factory = processor_factory
        self.camera_index = camera_index
        self.error = None
        self._lock = Lock()
        self._latest = None

    def take_latest(self):
        """Consume at most one packet; never queue an unlimited stream of frames."""
        with self._lock:
            packet, self._latest = self._latest, None
        return packet

    def run(self):
        camera = None
        try:
            import cv2
            processor = self.processor_factory()
            if self.isInterruptionRequested():
                return
            camera = cv2.VideoCapture(self.camera_index)
            if not camera.isOpened():
                raise RuntimeError("Unable to open webcam. Check permissions or close other camera apps.")
            while not self.isInterruptionRequested():
                ret, frame = camera.read()
                if self.isInterruptionRequested():
                    break
                if not ret or frame is None:
                    raise RuntimeError("Unable to capture a webcam frame.")
                frame = cv2.flip(frame, 1)
                packet = processor(frame)
                if self.isInterruptionRequested():
                    break
                with self._lock:
                    self._latest = packet
        except Exception as exc:
            self.error = f"{type(exc).__name__}: {exc}"
        finally:
            if camera is not None:
                try:
                    camera.release()
                except Exception as exc:
                    self.error = self.error or f"Camera release failed: {exc}"


class CameraController(QObject):
    """Owns at most one worker. All controller methods run on the GUI thread.

    A processor factory is called in the worker once per session. It returns
    a callable that accepts a mirrored BGR frame and returns a result packet.
    Only the newest packet is delivered to the page, on the GUI thread.
    """
    state_changed = Signal(str, str, str)  # owner, state, message
    packet_ready = Signal(str, object)    # owner, packet
    availability_changed = Signal(bool)

    def __init__(self, parent=None):
        super().__init__(parent)
        self._worker = None
        self._owner = None
        self._state = "idle"
        self._timer = QTimer(self)
        self._timer.setInterval(30)
        self._timer.timeout.connect(self._poll)

    @property
    def is_busy(self):
        return self._worker is not None

    def start(self, owner, processor_factory, camera_index=0):
        if self.is_busy:
            return False
        self._owner = owner
        self._state = "starting"
        self._worker = CameraThread(processor_factory, camera_index, self)
        self._worker.finished.connect(self._finished)
        self.availability_changed.emit(False)
        self.state_changed.emit(owner, "starting", "Starting camera…")
        self._worker.start()
        self._timer.start()
        return True

    def stop(self, owner=None):
        if not self.is_busy or (owner is not None and owner != self._owner):
            return
        if self._state == "stopping":
            return
        self._state = "stopping"
        self._timer.stop()
        self._worker.requestInterruption()
        self.state_changed.emit(self._owner, "stopping", "Stopping camera…")

    @Slot()
    def _poll(self):
        if not self.is_busy or self._state == "stopping":
            return
        packet = self._worker.take_latest()
        if packet is None:
            return
        if self._state == "starting":
            self._state = "running"
            self.state_changed.emit(self._owner, "running", "Camera running")
        self.packet_ready.emit(self._owner, packet)

    @Slot()
    def _finished(self):
        worker = self._worker
        if worker is None:
            return
        self._timer.stop()
        worker.wait()  # finished already emitted; ensure release is complete.
        owner, error = self._owner, worker.error
        worker.take_latest()
        self._worker = None
        self._owner = None
        self._state = "idle"
        worker.deleteLater()
        if error:
            self.state_changed.emit(owner, "error", error)
        else:
            self.state_changed.emit(owner, "idle", "Camera stopped. Ready to restart.")
        self.availability_changed.emit(True)
