import matplotlib.pyplot as plt

from pathlib import Path
from tensorflow.keras.preprocessing import image

from features.Cat_Dog.src.predictor import (
    load_cat_dog_model,
    predict_image
)


BASE_DIR = Path(__file__).resolve().parent

TEST_IMAGE = (
    BASE_DIR
    / "features"
    / "Cat_Dog"
    / "data"
    / "Test_Images"
    / "Cat_1.png"    # Mention your file .png or .jpg here if u want to change the image for prediction
)


def main():

    if not TEST_IMAGE.is_file():
        raise FileNotFoundError(
            f"Image not found: {TEST_IMAGE}"
        )

    print("Loading Dog and Cat model...")

    model = load_cat_dog_model()

    print("Model loaded successfully!")
    print("Input shape:", model.input_shape)

    result = predict_image(model, TEST_IMAGE)

    print(result)

    img = image.load_img(str(TEST_IMAGE))

    plt.imshow(img)

    plt.title(
        f"{result['label']} | "
        f"Confidence: {result['confidence']:.2f}%"
    )

    plt.axis("off")
    plt.show()


if __name__ == "__main__":
    main()
