
import numpy as np
import cv2


def movement_detection():
    camera = cv2.VideoCapture(0)
    print(camera.get(cv2.CAP_PROP_FPS))

    if not camera.isOpened():
        print("Cam Doesn't Anything.")
        return

    previous = None
    while True:
        return_ , frame = camera.read()

        if not return_:
            print("Cam Doesn't Return Anything.")
            return

        gray_scale_frame = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
        blur_gray_scale = cv2.GaussianBlur(gray_scale_frame, (7,7), 3)

        if previous is None:
            previous = blur_gray_scale.copy()
            continue

        diff_frame = cv2.absdiff(previous, blur_gray_scale)
        _ , Threshold_frame = cv2.threshold(diff_frame, 30, 255, cv2.THRESH_BINARY)

        Threshold_frame = cv2.dilate(Threshold_frame, None, iterations=2)

        contours, heirarchy = cv2.findContours(Threshold_frame,
                                                cv2.RETR_TREE,
                                                cv2.CHAIN_APPROX_SIMPLE)

        for contour in contours:
            if cv2.contourArea(contour) < 500:
                continue
            x,y,w,h = cv2.boundingRect(contour)

            cv2.rectangle(frame , (x,y), (x+w, y+h), (0,255,255), 2)

        cv2.imshow("Movement Mask", Threshold_frame)
        cv2.imshow("Movement Detection", frame)
        previous = blur_gray_scale


        if cv2.waitKey(30) & 0xff == ord("q"):
            break

    camera.release()
    cv2.destroyAllWindows()


movement_detection()
