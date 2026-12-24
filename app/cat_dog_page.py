"""Connect the existing Cat_Dog predictor to the reusable feature screen."""
from pathlib import Path

from PySide6.QtCore import QEvent, QThread, Qt, Slot
from PySide6.QtGui import QImageReader, QPixmap
from PySide6.QtWidgets import QFileDialog

from .feature_page import FeaturePage


class PredictionThread(QThread):
    """One inference job; no GUI operations run in this thread."""

    def __init__(self, image_path, model=None, parent=None):
        super().__init__(parent)
        self.image_path = image_path
        self.model = model
        self.result = None
        self.error = None

    def run(self):
        try:
            # Import TensorFlow only when a prediction is requested.
            from features.Cat_Dog.src.predictor import (
                load_cat_dog_model, predict_image,
            )

            if self.model is None:
                self.model = load_cat_dog_model()
            self.result = predict_image(self.model, self.image_path)
        except Exception as exc:
            self.error = f"{type(exc).__name__}: {exc}"


class CatDogPage(FeaturePage):
    """Image selection, preview and asynchronous CNN inference."""

    def __init__(self, key, spec, parent=None):
        super().__init__(key, spec, parent)
        self._image_path = None
        self._original_pixmap = None
        self._model = None
        self._worker = None

        self.status_label.setTextFormat(Qt.TextFormat.PlainText)
        self.status_label.setText("Choose a dog or cat image to begin.")
        self.preview_label.installEventFilter(self)
        self.select_button.setEnabled(True)
        self.select_button.setToolTip("Select a dog or cat image from your computer")
        self.predict_button.setToolTip("Select an image before running prediction")
        self.select_button.clicked.connect(self.choose_image)
        self.predict_button.clicked.connect(self.run_prediction)

    @property
    def is_busy(self):
        return self._worker is not None

    def eventFilter(self, watched, event):
        if watched is self.preview_label and event.type() == QEvent.Type.Resize:
            self._refresh_preview()
        return super().eventFilter(watched, event)

    def _refresh_preview(self):
        if self._original_pixmap is None:
            return
        size = self.preview_label.contentsRect().size()
        if size.width() > 0 and size.height() > 0:
            self.preview_label.setPixmap(self._original_pixmap.scaled(
                size,
                Qt.AspectRatioMode.KeepAspectRatio,
                Qt.TransformationMode.SmoothTransformation,
            ))

    def _clear_results(self):
        for value in self.result_labels.values():
            value.setText("—")

    @Slot()
    def choose_image(self):
        if self.is_busy:
            return
        filename, _ = QFileDialog.getOpenFileName(
            self, "Choose a dog or cat image", "",
            "Images (*.jpg *.jpeg *.png *.bmp *.gif *.tif *.tiff *.webp);;All files (*)",
        )
        if not filename:
            return  # Cancel leaves the existing selection unchanged.

        # Preview only. The predictor reads and preprocesses the original file.
        reader = QImageReader(filename)
        image = reader.read()
        if image.isNull():
            self.status_label.setText(
                f"Could not open image: {reader.errorString()}. "
                "Previous selection, if any, is unchanged."
            )
            return

        self._image_path = Path(filename)
        self._original_pixmap = QPixmap.fromImage(image)
        self._refresh_preview()
        self.preview_label.setToolTip(str(self._image_path))
        self._clear_results()
        self.status_label.setText(f"Selected: {self._image_path.name}. Ready to predict.")
        self.predict_button.setEnabled(True)
        self.predict_button.setToolTip("Run the existing CNN model")

    @Slot()
    def run_prediction(self):
        if self.is_busy or self._image_path is None:
            return

        self._clear_results()
        self.select_button.setEnabled(False)
        self.predict_button.setEnabled(False)
        self.status_label.setText(
            "Loading CNN model and running prediction…"
            if self._model is None else "Running prediction…"
        )
        self._worker = PredictionThread(self._image_path, self._model, self)
        self._worker.finished.connect(self._prediction_finished)
        self._worker.start()

    @Slot()
    def _prediction_finished(self):
        worker = self._worker
        if worker is None:
            return
        # finished is emitted when run() returns; join before discarding it.
        worker.wait()
        self._model = worker.model  # Reuse checkpoint for later images.
        try:
            if worker.error is not None:
                self.status_label.setText(f"Prediction failed: {worker.error}")
            elif worker.result is None:
                self.status_label.setText("Prediction failed: no result returned.")
            else:
                result = worker.result
                self.result_labels["Predicted class"].setText(str(result["label"]))
                self.result_labels["Model confidence"].setText(f"{result['confidence']:.2f}%")
                self.status_label.setText("Prediction complete. Score is the model's estimate.")
        except (KeyError, TypeError, ValueError) as exc:
            self._clear_results()
            self.status_label.setText(f"Unexpected prediction result: {exc}")
        finally:
            self._worker = None
            worker.deleteLater()
            self.select_button.setEnabled(True)
            self.predict_button.setEnabled(self._image_path is not None)
