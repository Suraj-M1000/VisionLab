import cv2

from features.Movement_Detection.src.detector import (
    MovementDetector
)


def main():

    detector = MovementDetector(
        threshold=30,
        min_area=800
    )

    camera = cv2.VideoCapture(0)

    print("Press Q or ESC to quit.")
    print("Press R to reset the detector.")

    try:

        if not camera.isOpened():
            raise RuntimeError("Unable to open webcam")

        while True:

            ret, frame = camera.read()

            if not ret or frame is None:
                print("Unable to capture frame")
                break

            frame = cv2.flip(frame, 1)

            # Process current frame
            result = detector.process_frame(frame)

            display_frame = frame.copy()

            # Draw bounding boxes
            for (x, y, w, h) in result["bounding_boxes"]:

                cv2.rectangle(
                    display_frame,
                    (x, y),
                    (x+w, y+h),
                    (0, 255, 255),
                    2
                )

            # Display movement status
            if result["bounding_boxes"]:
                status = "Movement Detected"
                text_color = (0, 255, 255)
            else:
                status = "No Movement"
                text_color = (0, 255, 0)

            cv2.putText(
                display_frame,
                status,
                (10, 30),
                cv2.FONT_HERSHEY_SIMPLEX,
                0.7,
                text_color,
                2
            )

            # Convert mask to three channels
            mask_bgr = cv2.cvtColor(
                result["mask"],
                cv2.COLOR_GRAY2BGR
            )

            # Combine both displays
            combined_frame = cv2.hconcat([
                display_frame,
                mask_bgr
            ])

            cv2.imshow(
                "VisionLab - Movement Detection",
                combined_frame
            )

            key = cv2.waitKey(20) & 0xFF

            if key in (ord("q"), ord("Q"), 27):
                break

            elif key in (ord("r"), ord("R")):

                detector.reset()
                print("Movement detector reset")

    finally:

        camera.release()
        detector.reset()
        cv2.destroyAllWindows()

        print("Camera resources released")


if __name__ == "__main__":
    main()
