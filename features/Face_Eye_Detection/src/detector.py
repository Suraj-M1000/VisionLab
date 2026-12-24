import cv2


def load_face_cascade():

    face_cascade = cv2.CascadeClassifier(
        cv2.data.haarcascades +
        "haarcascade_frontalface_default.xml"
    )

    if face_cascade.empty():
        raise RuntimeError("Face Cascade failed to load")

    return face_cascade


def load_eye_cascade():

    eye_cascade = cv2.CascadeClassifier(
        cv2.data.haarcascades +
        "haarcascade_eye.xml"
    )

    if eye_cascade.empty():
        raise RuntimeError("Eye Cascade failed to load")

    return eye_cascade


def detect_faces(face_cascade, gray_frame):

    faces = face_cascade.detectMultiScale(
        gray_frame,
        scaleFactor=1.1,
        minNeighbors=6
    )

    return faces


def detect_face_eyes(face_cascade, eye_cascade, frame):

    gray_frame = cv2.cvtColor(
        frame,
        cv2.COLOR_BGR2GRAY
    )

    faces = detect_faces(face_cascade, gray_frame)

    results = []

    for (x, y, w, h) in faces:

        gray_face = gray_frame[y:y+h, x:x+w]

        eyes = eye_cascade.detectMultiScale(
            gray_face,
            scaleFactor=1.1,
            minNeighbors=10
        )

        eye_boxes = []

        for (a, b, ew, eh) in eyes:

            eye_boxes.append(
                (x + a, y + b, ew, eh)
            )

        results.append({
            "face": (x, y, w, h),
            "eyes": eye_boxes
        })

    return results
