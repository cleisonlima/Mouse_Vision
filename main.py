import time

import cv2
import mediapipe as mp
import numpy as np
import pyautogui

pyautogui.FAILSAFE = False
pyautogui.PAUSE = 0

LEFT_EYE = [33, 160, 158, 133, 153, 144]
RIGHT_EYE = [362, 385, 387, 263, 373, 380]
NOSE = 1

# Suavização mantida; a calibração define o alcance em toda a tela.
SMOOTHING_NORMAL = 0.18
SMOOTHING_PRECISION = 0.08
MOUSE_DEADZONE = 3
BLINK_THRESHOLD = 0.20
BLINK_COOLDOWN = 0.65
MOUTH_OPEN_THRESHOLD = 0.035
CALIBRATION_DURATION = 3.0
CALIBRATION_MARGIN = 0.03

screen_w, screen_h = pyautogui.size()
current_x, current_y = pyautogui.position()

paused = False
calibrating = True
precision_mode = False
calibration_start = time.time()
calibration_points = []
min_x, max_x = 0.15, 0.85
min_y, max_y = 0.15, 0.85
dragging = False
last_left_blink = 0.0
last_right_blink = 0.0


def eye_aspect_ratio(points, frame_w, frame_h):
    coordinates = [(point.x * frame_w, point.y * frame_h) for point in points]
    vertical_1 = np.linalg.norm(np.array(coordinates[1]) - np.array(coordinates[5]))
    vertical_2 = np.linalg.norm(np.array(coordinates[2]) - np.array(coordinates[4]))
    horizontal = np.linalg.norm(np.array(coordinates[0]) - np.array(coordinates[3]))
    return (vertical_1 + vertical_2) / (2 * horizontal) if horizontal else 0.0


def mouth_aspect_ratio(points, frame_w, frame_h):
    upper = np.array([points[13].x * frame_w, points[13].y * frame_h])
    lower = np.array([points[14].x * frame_w, points[14].y * frame_h])
    left = np.array([points[78].x * frame_w, points[78].y * frame_h])
    right = np.array([points[308].x * frame_w, points[308].y * frame_h])
    width = np.linalg.norm(left - right)
    return np.linalg.norm(upper - lower) / width if width else 0.0


def remap(value, input_min, input_max, output_min, output_max):
    if input_max <= input_min:
        return (output_min + output_max) / 2
    value = max(input_min, min(input_max, value))
    return output_min + (value - input_min) * (output_max - output_min) / (input_max - input_min)


face_mesh = mp.solutions.face_mesh.FaceMesh(
    max_num_faces=1,
    refine_landmarks=True,
    min_detection_confidence=0.6,
    min_tracking_confidence=0.6,
)

camera = cv2.VideoCapture(0, cv2.CAP_DSHOW)
if not camera.isOpened():
    raise RuntimeError("Não foi possível abrir a câmera.")

cv2.namedWindow("Controle por Visao", cv2.WINDOW_NORMAL)
cv2.resizeWindow("Controle por Visao", 960, 720)
cv2.moveWindow("Controle por Visao", 30, 30)
cv2.setWindowProperty("Controle por Visao", cv2.WND_PROP_TOPMOST, 1)

print("Controles: F pausa/continua | G recalibrar | P precisão | ESC sair")
print("Movimente o nariz/calibre os limites para alcançar toda a tela.")

while True:
    ok, frame = camera.read()
    if not ok:
        break

    frame = cv2.flip(frame, 1)
    frame_h, frame_w = frame.shape[:2]

    if frame.mean() < 3:
        cv2.putText(frame, "CAMERA SEM IMAGEM", (20, 45), cv2.FONT_HERSHEY_SIMPLEX,
                    1.0, (0, 0, 255), 2)
        cv2.imshow("Controle por Visao", frame)
        if (cv2.waitKey(1) & 0xFF) == 27:
            break
        continue

    results = face_mesh.process(cv2.cvtColor(frame, cv2.COLOR_BGR2RGB))

    key = cv2.waitKey(1) & 0xFF
    if key == 27:
        if dragging:
            pyautogui.mouseUp(button="left")
        break
    if key in (ord("f"), ord("F")):
        paused = not paused
        if paused and dragging:
            pyautogui.mouseUp(button="left")
            dragging = False
    if key in (ord("g"), ord("G")):
        calibrating = True
        calibration_start = time.time()
        calibration_points = []
        print("Calibração iniciada: mova o nariz pelos limites da tela.")
    if key in (ord("p"), ord("P")):
        precision_mode = not precision_mode
        if precision_mode:
            print("Modo de precisão ATIVADO.")
        else:
            print("Modo de precisão DESATIVADO.")

    if results.multi_face_landmarks:
        landmarks = results.multi_face_landmarks[0].landmark

        left_eye = [landmarks[index] for index in LEFT_EYE]
        right_eye = [landmarks[index] for index in RIGHT_EYE]
        left_ear = eye_aspect_ratio(left_eye, frame_w, frame_h)
        right_ear = eye_aspect_ratio(right_eye, frame_w, frame_h)
        mar = mouth_aspect_ratio(landmarks, frame_w, frame_h)
        nose = landmarks[NOSE]

        if calibrating:
            calibration_points.append((nose.x, nose.y))
            cv2.putText(frame, "CALIBRANDO - mova o nariz pelos limites", (20, 40),
                        cv2.FONT_HERSHEY_SIMPLEX, 0.7, (0, 165, 255), 2)

            if time.time() - calibration_start >= CALIBRATION_DURATION:
                if len(calibration_points) >= 10:
                    xs = [point[0] for point in calibration_points]
                    ys = [point[1] for point in calibration_points]
                    min_x = max(0.0, min(xs) - CALIBRATION_MARGIN)
                    max_x = min(1.0, max(xs) + CALIBRATION_MARGIN)
                    min_y = max(0.0, min(ys) - CALIBRATION_MARGIN)
                    max_y = min(1.0, max(ys) + CALIBRATION_MARGIN)
                calibrating = False
                print("Calibração concluída.")

        if not paused and not calibrating:
            target_x = remap(nose.x, min_x, max_x, 0, screen_w - 1)
            target_y = remap(nose.y, min_y, max_y, 0, screen_h - 1)
            if precision_mode:
                current_x += (target_x - current_x) * SMOOTHING_PRECISION
                current_y += (target_y - current_y) * SMOOTHING_PRECISION
            else:
                current_x += (target_x - current_x) * SMOOTHING_NORMAL
                current_y += (target_y - current_y) * SMOOTHING_NORMAL

            if abs(target_x - current_x) < MOUSE_DEADZONE:
                current_x = target_x
            if abs(target_y - current_y) < MOUSE_DEADZONE:
                current_y = target_y
            pyautogui.moveTo(int(current_x), int(current_y), _pause=False)

            now = time.time()
            if left_ear < BLINK_THRESHOLD and now - last_left_blink > BLINK_COOLDOWN:
                pyautogui.click(button="left")
                last_left_blink = now

            if right_ear < BLINK_THRESHOLD and now - last_right_blink > BLINK_COOLDOWN:
                pyautogui.click(button="right")
                last_right_blink = now

            if mar > MOUTH_OPEN_THRESHOLD:
                if not dragging:
                    pyautogui.mouseDown(button="left")
                    dragging = True
            elif dragging:
                pyautogui.mouseUp(button="left")
                dragging = False

        nose_x = int(nose.x * frame_w)
        nose_y = int(nose.y * frame_h)
        cv2.circle(frame, (nose_x, nose_y), 8, (0, 255, 0), -1)

        for point in left_eye:
            cv2.circle(frame, (int(point.x * frame_w), int(point.y * frame_h)),
                       4, (255, 0, 0), -1)
        for point in right_eye:
            cv2.circle(frame, (int(point.x * frame_w), int(point.y * frame_h)),
                       4, (0, 165, 255), -1)

        status = "PAUSADO" if paused else ("PRECISAO" if precision_mode else ("ATIVO" if not calibrating else "CALIBRANDO"))
        cv2.putText(frame, status, (20, 40), cv2.FONT_HERSHEY_SIMPLEX, 1.0,
                    (0, 0, 255) if paused else (0, 255, 0), 2)

        cv2.putText(frame, "ESC sair | F pausa | G calibrar | P precisao", (20, frame_h - 20),
                    cv2.FONT_HERSHEY_SIMPLEX, 0.65, (255, 255, 255), 2)
    else:
        cv2.putText(frame, "Nenhum rosto detectado", (20, 40),
                    cv2.FONT_HERSHEY_SIMPLEX, 1.0, (0, 0, 255), 2)

    cv2.imshow("Controle por Visao", frame)

face_mesh.close()
camera.release()
cv2.destroyAllWindows()
