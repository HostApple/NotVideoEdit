import cv2 
import mediapipe as mp
import time

from mediapipe.tasks import python
from mediapipe.tasks.python import vision



model_path ="hand_landmarker.task"
base_options=python.BaseOptions(
    model_asset_path=model_path
)

opt=vision.HandLandmarkerOptions(
    base_options=base_options,
    running_mode=vision.RunningMode.VIDEO,
    num_hands=2,
    min_hand_detection_confidence=0.7,
    min_hand_presence_confidence=0.7
)
hand=vision.HandLandmarker.create_from_options(opt)
camera=cv2.VideoCapture(0)









#tracking the fingers andd hands
connections=[
    (0, 1), (1, 2), (2, 3), (3, 4),
    (0, 5), (5, 6), (6, 7), (7, 8),
    (5, 9), (9, 10), (10, 11), (11, 12),
    (9, 13), (13, 14), (14, 15), (15, 16),
    (13, 17), (17, 18), (18, 19), (19, 20),
    (0, 17)
]
while True:
    success,frame=camera.read()
    if not success:
        print("your camera doesnt work lol")
        break




    # this is to mirror the camera so the good looking side is always looking at me <3
    frame=cv2.flip(frame,1)
    rgb=cv2.cvtColor(frame,cv2.COLOR_BGR2RGB)#idk why changing bgr to rgb is needed but it breaks if i dont convert
    mp_image=mp.Image(
        image_format=mp.ImageFormat.SRGB,
        data=rgb
    )
    timestamp_ms=int(time.time()*1000)
    final=hand.detect_for_video(
        mp_image,
        timestamp_ms
    )
    if final.hand_landmarks:
        for hand_index,hand_landmarks in enumerate(final.hand_landmarks):
            handedness=final.handedness[hand_index]
            hn=handedness[0].category_name


            #all of this bs because of mediapipe new update holy fuck

            height,width,_=frame.shape
            for start,end in connections:
                p1=(
                    int(hand_landmarks[start].x*width),
                    int(hand_landmarks[start].y*height)

                )
                p2=(
                    int(hand_landmarks[end].x*width),
                    int(hand_landmarks[end].y*height)
                
                )


                cv2.line(frame,p1,p2,(83,49,0),2)
            for point in hand_landmarks:
                x=int(point.x*width)
                y=int(point.y*height)

                cv2.circle(frame,(x,y),4,(239,241,244),-1)
                





            hl=hand_landmarks
            hn=handedness[0].category_name







            #this will check the fingers and how many i pull up and wont check how many are down
            #tenary conditional expression

            fingers={}
            fingers["thumb"]=(
                hl[4].x < hl[3].x if hn=="Right"
                else hl[4].x > hl[3].x
            )
            fingers["Index"]=hl[8].y < hl[6].y
            fingers["middle"]=hl[12].y < hl[10].y
            fingers["ring"]=hl[16].y < hl[14].y
            fingers["pinky"]=hl[20].y < hl[18].y


            fc=sum(fingers.values())














            #this will put the info in the display screen / text
            cv2.putText(
                frame,
                f"{hn} Hand: {fc} fingers",
                (30,50+len(fingers)*0),
                cv2.FONT_HERSHEY_SCRIPT_COMPLEX,
                1.0,
                (83,49,0), #purssian blue cuz im fancy like that hehehe
                2
            )







            ypos=85
            for finger,raised in fingers.items():
                sts="up"if raised else "down"








                cv2.putText(
                    frame,
                    f"{finger}:{sts}",
                    (20,ypos),
                    cv2.FONT_HERSHEY_SCRIPT_COMPLEX,
                    0.7,
                    (239,241,244),#porcelain whhite or something idk . its fun using ramdom rich people fancy colors
                    1
                )
                ypos+=25



    cv2.imshow("Hostapple sniffer",frame)
    if cv2.waitKey(1) & 0xFF ==ord("q"):
        break










hand.close()
camera.release()
cv2.destroyAllWindows()



         # git intial commit becuase i screwed up   