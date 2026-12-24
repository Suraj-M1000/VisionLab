import numpy as np
import cv2

camera = cv2.VideoCapture(0)

if not camera.isOpened():
    print("The Cam does'nt work!!")

print("Enter Which Color U want to detect: ")
print("1 - RED")
print("2 - YELLOW")
print("3 - GREEN")
print("4 - CYAN")
print("5 - BLUE")
print("6 - PURPLE")
print("7 - ORANGE")

Preferred_color = input("Enter the Color u want: ")
if Preferred_color == "1":
    lower_color = (0,50,70)
    upper_color = (10,255,255)
elif Preferred_color == "2":
    lower_color = (25,50,70)
    upper_color = (35,255,255)
elif Preferred_color == "3":
    lower_color = (35,50,70)
    upper_color = (85,255,255)
elif Preferred_color == "4":
    lower_color = (85,50,70)
    upper_color = (105,255,255)
elif Preferred_color == "5":
    lower_color = (105,50,70)
    upper_color = (135,255,255)
elif Preferred_color == "6":
    lower_color = (135,50,70)
    upper_color = (160,255,255)
elif Preferred_color == "7":
    lower_color = (10,50,70)
    upper_color = (25,255,255)
else:
    print("Invalid Input")


while True:
    return_, frame = camera.read()

    if return_ is None:
        print("The frame didn't get capture")
        break

    image = frame.copy()
    hsv_frame = cv2.cvtColor(frame, cv2.COLOR_BGR2HSV)

    mask = cv2.inRange(hsv_frame,lower_color,upper_color)

    coutours , heirarchy = cv2.findContours(mask , cv2.RETR_TREE, cv2.CHAIN_APPROX_SIMPLE)
    for coutour in coutours:
        if cv2.contourArea(coutour) < 500:
            continue

        x,y,w,h = cv2.boundingRect(coutour)
        cv2.rectangle(image, (x,y),(x+w,y+h),(0,255,0), 2)

    cv2.imshow("Color Detection", image)
    cv2.imshow("HSV Frame", hsv_frame)

    if cv2.waitKey(1) & 0xFF == ord('q'):
        print("Cam Quitting....")
        break

camera.release()
cv2.destroyAllWindows()
