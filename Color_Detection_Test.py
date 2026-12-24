import cv2

from features.Color_Detection.src.detector import (
    get_available_colors,
    detect_color
)


def main():

    colors = get_available_colors()

    print("Available colors:")

    for index, color in enumerate(colors, start=1):
        print(f"{index} - {color.upper()}")

    print("\nPress a number to change color.")
    print("Press Q to quit.")

    selected_color = "blue"

    camera = cv2.VideoCapture(0)

    try:

        if not camera.isOpened():
            raise RuntimeError("Unable to open webcam")

        while True:

            ret, frame = camera.read()

            if not ret or frame is None:
                print("Unable to capture frame")
                break

            frame = cv2.flip(frame, 1)

            result = detect_color(
                frame,
                selected_color
            )

            display_frame = frame.copy()

            for (x, y, w, h) in result["bounding_boxes"]:

                cv2.rectangle(
                    display_frame,
                    (x, y),
                    (x+w, y+h),
                    (0, 255, 0),
                    2
                )

                cv2.putText(
                    display_frame,
                    result["color"].upper(),
                    (x, max(20, y-10)),
                    cv2.FONT_HERSHEY_SIMPLEX,
                    0.6,
                    (0, 255, 0),
                    2
                )

            cv2.putText(
                display_frame,
                f"Selected: {selected_color.upper()}",
                (10, 30),
                cv2.FONT_HERSHEY_SIMPLEX,
                0.7,
                (255, 255, 255),
                2
            )

            cv2.imshow(
                "VisionLab - Color Detection",
                display_frame
            )

            cv2.imshow(
                "VisionLab - Color Mask",
                result["mask"]
            )

            key = cv2.waitKey(1) & 0xFF

            if key == ord("q"):
                break

            elif ord("1") <= key <= ord(str(len(colors))):

                selected_color = colors[key - ord("1")]

                print(f"Selected color: {selected_color}")

    finally:

        camera.release()
        cv2.destroyAllWindows()

        print("Camera resources released")


if __name__ == "__main__":
    main()

