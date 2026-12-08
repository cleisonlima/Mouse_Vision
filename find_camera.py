import cv2
import os

for index in range(5):
    camera = cv2.VideoCapture(index, cv2.CAP_DSHOW)
    ok, frame = camera.read()
    if ok and frame is not None:
        mean_brightness = frame.mean()
        filename = f"camera_{index}.jpg"
        cv2.imwrite(filename, frame)
        print(f"Camera {index}: OK - {frame.shape[1]}x{frame.shape[0]} - brilho medio {mean_brightness:.1f} - {filename}")
    else:
        print(f"Camera {index}: indisponivel")
    camera.release()
