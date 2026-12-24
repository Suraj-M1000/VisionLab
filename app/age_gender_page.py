"""On-demand age and gender inference using the shared webcam and CNN predictor."""
from math import isfinite
from threading import Lock

from PySide6.QtCore import QThread, Signal, Slot, Qt
from PySide6.QtGui import QImage, QPixmap
from PySide6.QtWidgets import QLabel, QPushButton

from .camera_page import CameraPage
from .dashboard import label


class AgeGenderProcessorFactory:
    """Provides continuous face detection and a lazily loaded, cached CNN."""

    def __init__(self):
        self._model = None
        self._model_lock = Lock()

    def __call__(self):
        """Build the lightweight per-frame face detector for the camera worker."""
        import cv2
        from features.Face_Eye_Detection.src.detector import (
            load_face_cascade,
            detect_faces,
        )

        face_cascade = load_face_cascade()

        def process(frame):
            gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
            detected_faces = detect_faces(face_cascade, gray)
            height, width = frame.shape[:2]
            boxes = []

            for face in detected_faces:
                x, y, w, h = map(int, face)

                # Expand the detected face region
                pad_x = int(w * 0.25)       # 25% extra on left and right
                pad_top = int(h * 0.40)    # 40% extra above (hair)
                pad_bottom = int(h * 0.20) # 20% extra below

                x1 = max(0, x - pad_x)
                y1 = max(0, y - pad_top)
                x2 = min(width, x + w + pad_x)
                y2 = min(height, y + h + pad_bottom)

                if x2 > x1 and y2 > y1:
                    boxes.append((x1, y1, x2, y2))

            display = frame.copy()
            selected_box = None
            if boxes:
                selected_box = max(
                    boxes,
                    key=lambda box: (box[2] - box[0]) * (box[3] - box[1]),
                )
                for box in boxes:
                    x1, y1, x2, y2 = box
                    # Green identifies the face that Capture & Predict will use.
                    color = (0, 255, 0) if box == selected_box else (0, 255, 255)
                    cv2.rectangle(display, (x1, y1), (x2 - 1, y2 - 1), color, 2)
                status = (
                    f"Camera running · {len(boxes)} face(s) detected · "
                    "Largest face selected"
                )
            else:
                status = "Camera running · No face detected"

            # source_frame is not annotated. The page copies the exact packet frame
            # currently displayed before handing its selected face to the CNN.
            return {
                "frame": display,
                "source_frame": frame,
                "face_boxes": boxes,
                "selected_box": selected_box,
                "results": {
                    "Estimated age": "—",
                    "Predicted gender label": "—",
                    "Model confidence": "—",
                },
                "status": status,
            }

        return process

    def predict(self, rgb_face):
        """Load the CNN on the first request, then reuse it for later requests."""
        from features.Age_Gender.src.predictor import (
            load_age_gender_model,
            predict_age_gender,
        )

        # One prediction at a time; the lock also protects lazy model creation.
        with self._model_lock:
            if self._model is None:
                self._model = load_age_gender_model()
            prediction = predict_age_gender(self._model, rgb_face)

        age = float(prediction["age"])
        gender = str(prediction["gender"])
        confidence = float(prediction["confidence"])

        if not isfinite(age):
            raise ValueError("Model returned an invalid age prediction")
        if not isfinite(confidence) or not 0 <= confidence <= 100:
            raise ValueError("Model returned an invalid confidence score")
        if gender not in ("Male", "Female"):
            raise ValueError("Unexpected gender label returned by predictor")

        return {
            "age": age,
            "gender": gender,
            "confidence": confidence,
        }


class AgeGenderInferenceThread(QThread):
    """Runs one requested CNN prediction without blocking the live preview."""

    result_ready = Signal(int, object)
    error_occurred = Signal(int, str)

    def __init__(self, processor_factory, rgb_face, session_id, parent=None):
        super().__init__(parent)
        self.processor_factory = processor_factory
        self.rgb_face = rgb_face.copy()
        self.session_id = session_id

    def run(self):
        try:
            result = self.processor_factory.predict(self.rgb_face)
            self.result_ready.emit(self.session_id, result)
        except Exception as exc:
            self.error_occurred.emit(
                self.session_id, f"{type(exc).__name__}: {exc}"
            )


class AgeGenderPage(CameraPage):
    def __init__(self, key, spec, camera, parent=None):
        spec = dict(spec)
        spec["note"] = (
            "Live face detection runs continuously. The CNN runs only after you click "
            "Capture & Predict. The largest detected face is selected. Age and binary "
            "gender labels are experimental estimates; confidence is not accuracy."
        )

        self.processor_factory = AgeGenderProcessorFactory()
        super().__init__(key, spec, camera, self.processor_factory, parent)

        self._latest_frame = None
        self._latest_face_boxes = []
        self._captured_face_rgb = None
        self._inference_thread = None
        self._session_id = 0
        self._prediction_running = False
        self._latest_camera_status = "Camera stopped"
        self._last_prediction_status = "No prediction requested yet"

        # Add the on-demand action beneath the existing camera controls.
        self.capture_button = QPushButton("Capture & Predict")
        self.capture_button.setObjectName("primary")
        self.capture_button.setToolTip(
            "Use the currently displayed frame and predict the largest detected face"
        )
        self.capture_button.setEnabled(False)
        self.capture_button.clicked.connect(self.capture_and_predict)
        self.start_button.parentWidget().layout().addWidget(self.capture_button)

        # Show the exact face crop submitted to the model.
        results_layout = self.result_labels["Estimated age"].parentWidget().layout()
        results_layout.insertWidget(2, label("Captured face", "sectionTitle"))
        self.captured_face_label = QLabel("No face captured yet")
        self.captured_face_label.setObjectName("muted")
        self.captured_face_label.setAlignment(self.preview_label.alignment())
        self.captured_face_label.setMinimumHeight(90)
        self.captured_face_label.setMaximumHeight(120)
        results_layout.insertWidget(3, self.captured_face_label)

        self.status_label.setText(
            "Ready. Start the camera; the CNN loads only when you request a prediction."
        )

    @property
    def is_inference_busy(self):
        return self._inference_thread is not None

    def _sync_capture_button(self):
        ready = (
            self._state == "running"
            and self._latest_frame is not None
            and bool(self._latest_face_boxes)
            and self._inference_thread is None
        )
        self.capture_button.setEnabled(ready)

    def _clear_captured_face(self):
        self._captured_face_rgb = None
        self.captured_face_label.setPixmap(QPixmap())
        self.captured_face_label.setText("No face captured yet")

    def _show_captured_face(self, rgb_face):
        self._captured_face_rgb = rgb_face.copy()
        height, width, _ = rgb_face.shape
        image = QImage(
            rgb_face.data,
            width,
            height,
            rgb_face.strides[0],
            QImage.Format.Format_RGB888,
        ).copy()
        pixmap = QPixmap.fromImage(image)
        self.captured_face_label.setText("")
        self.captured_face_label.setPixmap(
            pixmap.scaled(
                150,
                105,
                Qt.AspectRatioMode.KeepAspectRatio,
                Qt.TransformationMode.SmoothTransformation,
            )
        )

    @Slot()
    def start_camera(self):
        self._session_id += 1
        self._latest_frame = None
        self._latest_face_boxes = []
        self._last_prediction_status = "No prediction requested yet"
        self._prediction_running = False
        self._latest_camera_status = "Opening camera…"
        self._clear_captured_face()
        self._clear_results()
        super().start_camera()
        self._sync_capture_button()

    @Slot()
    def stop_camera(self):
        self._session_id += 1
        self._latest_frame = None
        self._latest_face_boxes = []
        self._sync_capture_button()
        super().stop_camera()

    @Slot(str, str, str)
    def _camera_state(self, owner, state, message):
        if owner == self.key and state == "starting":
            message = "Opening camera… CNN loads only when you click Capture & Predict."
        super()._camera_state(owner, state, message)
        if owner != self.key:
            return
        if state in ("starting", "stopping", "idle", "error"):
            self._latest_frame = None
            self._latest_face_boxes = []
            self._latest_camera_status = message
            if state in ("stopping", "idle", "error"):
                self._clear_captured_face()
            self._sync_capture_button()

    def update_results(self, packet):
        # CameraPage calls this after updating the preview from this same packet.
        # Keep a copy so a button click uses the exact frame currently displayed.
        self._latest_frame = packet["source_frame"].copy()
        self._latest_face_boxes = list(packet["face_boxes"])
        self._latest_camera_status = packet["status"]

        if self._prediction_running:
            self.status_label.setText(
                "Prediction in progress… Live camera preview continues."
            )
        elif self._last_prediction_status == "Prediction completed for captured face":
            self.status_label.setText(
                f"{packet['status']} · Last prediction belongs to the captured face"
            )
        elif self._last_prediction_status == "Prediction failed":
            self.status_label.setText(
                f"{packet['status']} · Last prediction failed"
            )
        else:
            self.status_label.setText(packet["status"])

        self._sync_capture_button()

    @Slot()
    def capture_and_predict(self):
        if self._inference_thread is not None:
            return
        if self._state != "running" or self._latest_frame is None:
            return
        if not self._latest_face_boxes:
            return

        # Select the largest face from the exact latest displayed frame.
        x1, y1, x2, y2 = max(
            self._latest_face_boxes,
            key=lambda box: (box[2] - box[0]) * (box[3] - box[1]),
        )
        face_bgr = self._latest_frame[y1:y2, x1:x2].copy()
        if face_bgr.size == 0:
            self.status_label.setText("Unable to capture the detected face. Try again.")
            return

        import cv2
        rgb_face = cv2.cvtColor(face_bgr, cv2.COLOR_BGR2RGB)
        self._show_captured_face(rgb_face)
        self._clear_results()
        self._last_prediction_status = "Prediction in progress"
        self._prediction_running = True
        self.status_label.setText("Loading the CNN if needed and predicting the captured face…")
        self.capture_button.setText("Predicting…")
        self.capture_button.setEnabled(False)

        session_id = self._session_id
        worker = AgeGenderInferenceThread(
            self.processor_factory, rgb_face, session_id, self
        )
        self._inference_thread = worker
        # Bound QObject slots ensure all widget updates run on the GUI thread.
        worker.result_ready.connect(self._prediction_completed)
        worker.error_occurred.connect(self._prediction_failed)
        worker.finished.connect(self._inference_finished)
        worker.start()

    @Slot(int, object)
    def _prediction_completed(self, session_id, prediction):
        if session_id != self._session_id:
            return
        self.result_labels["Estimated age"].setText(f"{prediction['age']:.1f} years")
        self.result_labels["Predicted gender label"].setText(prediction["gender"])
        self.result_labels["Model confidence"].setText(
            f"{prediction['confidence']:.2f}%"
        )
        self._last_prediction_status = "Prediction completed for captured face"
        self._prediction_running = False
        self.status_label.setText(
            "Prediction completed for the captured face. Live preview continues."
        )

    @Slot(int, str)
    def _prediction_failed(self, session_id, message):
        if session_id != self._session_id:
            return
        self._last_prediction_status = "Prediction failed"
        self._prediction_running = False
        self.status_label.setText(f"Prediction failed: {message}")

    @Slot()
    def _inference_finished(self):
        worker = self.sender() or self._inference_thread
        if self._inference_thread is worker:
            self._inference_thread = None
        self._prediction_running = False
        if worker is not None:
            worker.deleteLater()
        self.capture_button.setText("Capture & Predict")
        if self._state == "running":
            if self._last_prediction_status == "Prediction completed for captured face":
                self.status_label.setText(
                    f"{self._latest_camera_status} · Last prediction belongs to the captured face"
                )
            elif self._last_prediction_status == "Prediction failed":
                self.status_label.setText(
                    f"{self._latest_camera_status} · Last prediction failed"
                )
            else:
                self.status_label.setText(self._latest_camera_status)
        self._sync_capture_button()
