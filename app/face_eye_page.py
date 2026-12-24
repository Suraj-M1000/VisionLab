"""Face and eye feature adapter; delegates detection to the existing module."""
from .camera_page import CameraPage


def create_face_eye_processor():
    # Called inside the camera worker; load each cascade once per session.
    import cv2
    from features.Face_Eye_Detection.src.detector import (
        load_face_cascade, load_eye_cascade, detect_face_eyes,
    )
    face_cascade = load_face_cascade()
    eye_cascade = load_eye_cascade()

    def process(frame):
        detections = detect_face_eyes(face_cascade, eye_cascade, frame)
        display = frame.copy()
        eye_count = 0
        for detection in detections:
            x, y, w, h = map(int, detection["face"])
            cv2.rectangle(display, (x, y), (x+w, y+h), (0, 255, 255), 2)
            for eye in detection["eyes"]:
                ex, ey, ew, eh = map(int, eye)
                cv2.rectangle(display, (ex, ey), (ex+ew, ey+eh), (0, 255, 0), 2)
                eye_count += 1
        return {
            "frame": display,
            "results": {"Faces detected": len(detections), "Eyes detected": eye_count},
        }

    return process


class FaceEyePage(CameraPage):
    def __init__(self, key, spec, camera, parent=None):
        super().__init__(key, spec, camera, create_face_eye_processor, parent)
