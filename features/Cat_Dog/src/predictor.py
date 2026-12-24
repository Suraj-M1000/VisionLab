import numpy as np
from pathlib import Path
from tensorflow.keras.models import load_model
from tensorflow.keras.preprocessing import image


BASE_DIR = Path(__file__).resolve().parents[1]   # Base_Dir hold the path value of the Cat_Dog

MODEL_PATH = (
    BASE_DIR / "models" / "Best_CNN_by_VGG16.keras"
)


def load_cat_dog_model():

    if not MODEL_PATH.is_file():
        raise FileNotFoundError(
            f"Model not found: {MODEL_PATH}"
        )

    model = load_model(str(MODEL_PATH), compile=False)

    return model


def predict_image(model, image_path):

    img = image.load_img(
        str(image_path),
        target_size=(150, 150)
    )

    img_array = image.img_to_array(img)

    img_array = img_array / 255.0

    img_array = np.expand_dims(img_array, axis=0)

    prediction = model.predict(img_array, verbose=0)

    probability = float(prediction[0][0])

    if probability > 0.5:
        label = "Dog"
        confidence = probability * 100
    else:
        label = "Cat"
        confidence = (1 - probability) * 100

    return {
        "label": label,
        "confidence": round(confidence, 2),
        "probability": probability
    }
