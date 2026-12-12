import cv2, time, math
import mediapipe as mp
from mediapipe.tasks import python as mp_python
from mediapipe.tasks.python import vision

options = vision.HandLandmarkerOptions(
    base_options=mp_python.BaseOptions(model_asset_path="hand_landmarker.task"),
    running_mode=vision.RunningMode.VIDEO,
    num_hands=1,
    min_hand_detection_confidence=0.6,
    min_tracking_confidence=0.6)
detector = vision.HandLandmarker.create_from_options(options)

rows = ["QWERTYUIOP", "ASDFGHJKL", "ZXCVBNM"]
keys = []  # (label, x, y, w, h)

def build_keys(W, H):
    kw, kh = 70, 70
    for r, row in enumerate(rows):
        x0 = (W - len(row) * (kw + 8)) // 2
        for c, ch in enumerate(row):
            keys.append((ch, x0 + c * (kw + 8), H - 330 + r * (kh + 8), kw, kh))
    keys.append(("SPACE", W // 2 - 200, H - 330 + 3 * (kh + 8), 400, kh))
    keys.append(("DEL", W - 160, H - 330 + 3 * (kh + 8), 120, kh))

cap = cv2.VideoCapture(0)
text, last_click, pinched = "", 0, False

while True:
    ok, frame = cap.read()
    if not ok:
        break
    frame = cv2.flip(frame, 1)
    H, W = frame.shape[:2]
    if not keys:
        build_keys(W, H)

    rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
    img = mp.Image(image_format=mp.ImageFormat.SRGB, data=rgb)
    res = detector.detect_for_video(img, int(time.time() * 1000))

    hover = None
    if res.hand_landmarks:
        lm = res.hand_landmarks[0]
        ix, iy = int(lm[8].x * W), int(lm[8].y * H)
        hand_size = math.dist((lm[0].x, lm[0].y), (lm[5].x, lm[5].y))
        pinch = math.dist((lm[8].x, lm[8].y), (lm[4].x, lm[4].y)) / hand_size
        cv2.circle(frame, (ix, iy), 10, (0, 255, 0), -1)

        for k in keys:
            if k[1] < ix < k[1] + k[3] and k[2] < iy < k[2] + k[4]:
                hover = k[0]

        is_pinch = pinch < 0.35
        if is_pinch and not pinched and hover and time.time() - last_click > 0.4:
            if hover == "SPACE":
                text += " "
            elif hover == "DEL":
                text = text[:-1]
            else:
                text += hover
            last_click = time.time()
        pinched = is_pinch

    for label, x, y, w, h in keys:
        color = (0, 200, 0) if label == hover else (200, 200, 200)
        cv2.rectangle(frame, (x, y), (x + w, y + h), color, 2)
        cv2.putText(frame, label, (x + 8, y + h // 2 + 8),
                    cv2.FONT_HERSHEY_SIMPLEX, 0.7, color, 2)
    cv2.putText(frame, text, (30, 50), cv2.FONT_HERSHEY_SIMPLEX, 1.2, (255, 255, 255), 3)

    cv2.imshow("Virtual Keyboard", frame)
    if cv2.waitKey(1) & 0xFF == ord("q"):
        break

cap.release()
cv2.destroyAllWindows()