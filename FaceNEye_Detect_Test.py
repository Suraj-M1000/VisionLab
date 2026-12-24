import cv2

from features.Face_Eye_Detection.src.detector import (
    load_face_cascade,
    load_eye_cascade,
    detect_face_eyes
)


def main():

    face_cascade = load_face_cascade()
    eye_cascade = load_eye_cascade()

    print("Face and Eye Cascades loaded successfully!")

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

            results = detect_face_eyes(
                face_cascade,
                eye_cascade,
                frame
            )

            for result in results:

                x, y, w, h = result["face"]

                cv2.rectangle(
                    frame,
                    (x, y),
                    (x+w, y+h),
                    (0, 255, 255),
                    2
                )

                for (ex, ey, ew, eh) in result["eyes"]:

                    cv2.rectangle(
                        frame,
                        (ex, ey),
                        (ex+ew, ey+eh),
                        (0, 255, 0),
                        2
                    )

            cv2.imshow("VisionLab - Face and Eye Detection", frame)

            if cv2.waitKey(1) & 0xFF == ord("q"):
                break

    finally:

        camera.release()
        cv2.destroyAllWindows()

        print("Camera resources released")


if __name__ == "__main__":
    main()
