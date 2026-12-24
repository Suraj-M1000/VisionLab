
import cv2
import numpy as np

class MovementDetector:
    def __init__(self, threshold=30, min_area=500):
        self.threshold = threshold
        self.min_area = min_area
        self.previous = None

    def reset(self):
        self.previous = None

    def process_frame(self, frame):
        gray_frame = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)

        blurred_frame = cv2.GaussianBlur(gray_frame, (7,7), 3)

        if (self.previous is None or self.previous.shape != blurred_frame.shape):
            self.previous = blurred_frame
            return {
                "bounding_boxes" : [],
                "mask" : np.zeros_like(blurred_frame)
            }

        diff_frame = cv2.absdiff(self.previous, blurred_frame)

        _, mask = cv2.threshold(diff_frame, self.threshold, 255, cv2.THRESH_BINARY)

        mask = cv2.dilate(mask, None, iterations=2)

        # Find contours
        contours, _ = cv2.findContours(
            mask,
            cv2.RETR_EXTERNAL,
            cv2.CHAIN_APPROX_SIMPLE
        )

        bounding_boxes = []

        for contour in contours:

            if cv2.contourArea(contour) < self.min_area:
                continue

            x, y, w, h = cv2.boundingRect(contour)

            bounding_boxes.append((x, y, w, h))

        # Store current frame for next iteration
        self.previous = blurred_frame

        return {
            "bounding_boxes": bounding_boxes,
            "mask": mask
        }

        
