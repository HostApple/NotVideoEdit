import mediapipe as mp
from pathlib import Path
import cv2


BaseOptions=mp.tasks.BaseOptions
HandLandmarker=mp.tasks.vision.HandLandmarker
HandLandmarkerOptions=mp.tasks.vision.HandLandmarkerOptions
visionRunningmode=mp.tasks.vision.RunningMode



options=HandLandmarkerOptions(
    base_options=BaseOptions(model_asset_path="hand_landmarker.task"),
    running_mode=visionRunningmode.VIDEO,
    num_hands=2
)





cap=cv2.VideoCapture(0)
timestamp_ms=0

with HandLandmarker.create_from_options(options)as landmarker:

    while cap.isOpened():
        ok, frame=cap.read()
        if not ok:
            break
        rgb = cv2.cvtColor(frame,cv2.COLOR_BGR2RGB)
        mp_image=mp.Image(image_format=mp.ImageFormat.SRGB,data=rgb)
        result=landmarker.detect_for_video(mp_image,timestamp_ms)
        timestamp_ms +=30

        if result.hand_landmarks:
            label=result.handedness[0][0].category_name
            print(f"{timestamp_ms}ms:detected{label} hand")

        cv2.imshow("WEBCAM" , frame)
        if cv2.waitKey(1) & 0xFF==ord("q"):
            break

cap.release()
cv2.destroyAllWindows()