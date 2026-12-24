import tensorflow as tf
import numpy as np

from pathlib import Path
from tensorflow.keras.models import load_model


BASE_DIR = Path(__file__).resolve().parents[1]

MODEL_PATH = (
    BASE_DIR / "models" / "best_age_gender_model.keras"
)


def load_age_gender_model():   # Loads the trained model when requested.

    if not MODEL_PATH.is_file():
        raise FileNotFoundError(
            f"Model not found: {MODEL_PATH}"
        )

    model = load_model(str(MODEL_PATH), compile=False)

    return model


def load_rgb_image(image_path):    # Reads an image file and converts it into an RGB tensor.

    image_path = Path(image_path)

    if not image_path.is_file():
        raise FileNotFoundError(
            f"Image not found: {image_path}"
        )

    image = tf.io.read_file(str(image_path))

    image = tf.io.decode_image(
        image,
        channels=3,
        expand_animations=False
    )

    return image


def predict_age_gender(model, rgb_image):   # Preprocesses the image, performs inference and returns predictions.
                                            # This Function get an Original RGB Image
    # Preprocessing
    image = tf.image.resize(rgb_image, [200, 200])     # Resized floating-point image

    image = image / 255.0       # Pixel range: 0–1

    image = tf.expand_dims(image, axis=0)    # (1, 200, 200, 3) Batch dimension added

    # Model prediction
    predictions = model.predict(image, verbose=0)   # Multi-output inference

    # Handle multi-output predictions
    if isinstance(predictions, dict):

        age_prediction = predictions["age"]
        gender_prediction = predictions["gender"]

    else:

        output_predictions = dict(
            zip(model.output_names, predictions)
        )

        age_prediction = output_predictions["age"]
        gender_prediction = output_predictions["gender"]

    # Extract scalar predictions
    predicted_age = float(np.squeeze(age_prediction))

    gender_probability = float(
        np.squeeze(gender_prediction)
    )

    # Gender classification
    if gender_probability >= 0.5:

        predicted_gender = "Female"
        confidence = gender_probability * 100

    else:

        predicted_gender = "Male"
        confidence = (1 - gender_probability) * 100

    return {
        "age": round(predicted_age, 1),
        "gender": predicted_gender,
        "confidence": round(confidence, 2)
    }
