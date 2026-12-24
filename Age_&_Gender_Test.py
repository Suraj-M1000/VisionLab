import matplotlib.pyplot as plt

from pathlib import Path

from features.Age_Gender.src.predictor import (
    load_age_gender_model,
    load_rgb_image,
    predict_age_gender
)


BASE_DIR = Path(__file__).resolve().parent

TEST_IMAGE = (
    BASE_DIR
    / "features"
    / "Age_Gender"
    / "data"
    / "Test_images"
    / "70_Male.png"    # Mention the file .png or .jpg here if u want to change the image for prediction
)


def main():

    print("Loading Age and Gender model...")

    model = load_age_gender_model()

    print("\nModel loaded successfully!")
    print("Input shape:", model.input_shape)
    print("Output names:", model.output_names)

    # Load the original image
    original_image = load_rgb_image(TEST_IMAGE)

    # Perform prediction
    result = predict_age_gender(
        model,
        original_image.numpy()
    )

    print(result)

    # Display results
    plt.figure(figsize=(6, 6))

    plt.imshow(original_image)

    plt.title(
        f"Gender: {result['gender']} | "
        f"Age: {result['age']:.1f}\n"
        f"Gender Confidence: {result['confidence']:.2f}%"
    )

    plt.axis("off")
    plt.tight_layout()
    plt.show()


if __name__ == "__main__":
    main()
