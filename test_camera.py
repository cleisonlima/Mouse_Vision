import cv2

camera = cv2.VideoCapture(0, cv2.CAP_DSHOW)
if not camera.isOpened():
    raise RuntimeError("Não foi possível abrir a câmera")

ok, frame = camera.read()
if not ok:
    raise RuntimeError("A câmera abriu, mas não entregou uma imagem")

cv2.imwrite("camera_test.jpg", frame)
print("Imagem salva em camera_test.jpg")
print("Resolucao:", frame.shape[1], "x", frame.shape[0])
camera.release()
