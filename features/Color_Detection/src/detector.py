import cv2
import numpy as np


COLOR_RANGES = {
    "red": [
        ((0, 50, 70), (10, 255, 255)),
        ((170, 50, 70), (179, 255, 255))
    ],
    "yellow": [
        ((25, 50, 70), (35, 255, 255))
    ],
    "green": [
        ((35, 50, 70), (85, 255, 255))
    ],
    "cyan": [
        ((85, 50, 70), (105, 255, 255))
    ],
    "blue": [
        ((105, 50, 70), (135, 255, 255))
    ],
    "purple": [
        ((135, 50, 70), (160, 255, 255))
    ],
    "orange": [
        ((10, 50, 70), (25, 255, 255))
    ]
}


def get_available_colors():

    return list(COLOR_RANGES.keys())


def detect_color(frame, color, min_area=500):

    color = color.strip().lower()

    if color not in COLOR_RANGES:
        raise ValueError(f"Unsupported color: {color}")

    # Convert BGR to HSV
    hsv_frame = cv2.cvtColor(
        frame,
        cv2.COLOR_BGR2HSV
    )

    # Create an empty binary mask
    mask = np.zeros(
        frame.shape[:2],
        dtype=np.uint8
    )

    # Apply all HSV ranges for the selected color
    for lower, upper in COLOR_RANGES[color]:

        color_mask = cv2.inRange(
            hsv_frame,
            lower,
            upper
        )

        mask = cv2.bitwise_or(mask, color_mask)

    # Find contours
    contours, _ = cv2.findContours(
        mask,
        cv2.RETR_EXTERNAL,
        cv2.CHAIN_APPROX_SIMPLE
    )

    bounding_boxes = []

    for contour in contours:

        if cv2.contourArea(contour) < min_area:
            continue

        x, y, w, h = cv2.boundingRect(contour)

        bounding_boxes.append((x, y, w, h))

    return {
        "color": color,
        "bounding_boxes": bounding_boxes,
        "mask": mask
    }
