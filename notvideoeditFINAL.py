import math
import time
import mediapipe as mp
import numpy as np
import cv2
import mediapipe.python.solutions.drawing_utils as du


try: 
    import mediapipe.python.solutions.face_mesh as mfm   #uses mediapipe 0.10.21 because its simpler and easier

    import mediapipe.python.solutions.hands as mh

    #these fallbacks should not fail because inside the venv i installed 0.10.21 of mediapipe 
    # if it fails then its over 
    

except ImportError:
    mh=mp.solutions.hands
    mfm=mp.solutions.face_mesh


hnds=mh.Hands(
    max_num_hands=2,                       # max_num_hands and stuff are mediapipe functions so i cant change em . i learnt it in the other python file
    min_detection_confidence=0.7,
    min_tracking_confidence=0.7
)
fm=mfm.FaceMesh(
    max_num_faces=1,
    min_detection_confidence=0.7,
    min_tracking_confidence=0.7
)

camera=cv2.VideoCapture(0) # here 0 just means webcam , if i put a link it would be a picture if im not worng
if not camera.isOpened():
       print("fix yo cam bluddiddy")
       exit()


#the title of the window 
#this wont be helpful if i end up porting this into a website ngl
title="NotVideoEdit"
cv2.namedWindow(title,cv2.WINDOW_NORMAL)
effects=[
    "Inverted",
    "Heatmap(more like lightmap xD)",
    "Edgeglow",
    "Pixl-lol",
    "Sepia",
    "Gaus blur",
    "Glitched",
    "Night vision(greentheme)",
    "coolest glasses ever"
]
curfx=8
fullscreen=False
ui_hidden=False # this will toggle if i if press a specific button to take screenshots or something like that


colors= {# this is supposed to be a more efficient way . to write i just need to do this ["""cv2.circle(frame, (x, x), x, colors["gold"], -x)""""]
    "gold":(255, 200, 100),
    "neon":(20, 255, 57),
    "white":(255, 255, 255),
    "dimmed":(85, 75, 70),
    "lock":(15, 195, 255)
}

coolglasses={
    "position":[320,240],
    "rotation":0,
    "zoom":1 # depends on distance and eye
}

is_pinching=False   
lockedlyr=[]
smoothP={}
smoothF=0.3
mask_points = []
drawing_mask = False
was_pinching = False
effect_mask = None
fist_start_time = None
last_trigger = 0
banner_txt = ""
banner_timer = 0

HOLD_LIMIT = 0.85
COOLDOWN = 0.8

glasses_velocity = 0.35

#timing and the logic behind it 
tp=0
hlimit=.8
cooldown=.8
firstdetected=None
ltrig=0
bannerT=""
bannerTi=0







# getting the palm center and nuckls to track and deploy the efefct
def check_fist(hand_landmarks):
    finger_tips = [8, 12, 16, 20]
    finger_pips = [6, 10, 14, 18]
    folded = sum(
        1
        for tip, pip in zip(finger_tips, finger_pips)
        if hand_landmarks.landmark[tip].y > hand_landmarks.landmark[pip].y
    )
    return folded >= 4




def calc_palm(hand_landmarks,width,height):
    knuck=[0,5,9,13,17]
    cx=sum(hand_landmarks.landmark[i].x for i in knuck)/len(knuck)
    cy=sum(hand_landmarks.landmark[i].y for i in knuck)/len(knuck)
    return int(cx*width),int(cy*height)







def smoothPT(pointkey,rx,ry):
    if pointkey not in smoothP:
        smoothP[pointkey]=(float(rx),float(ry)) #why did i use float ? its because my coords contain decimal values









    ox,oy=smoothP[pointkey]
    nx=ox*(1-smoothF)+rx*smoothF
    ny=oy*(1-smoothF)+ry*smoothF
    smoothP[pointkey]=(nx,ny)
    return int(nx),int(ny)


#glasses and stuff


def draw_glasses(img,pos,angle,scale=1):
    cx,cy=int(pos[0]),int(pos[1])
    rad=math.radians(angle)
    c_a,s_a=math.cos(rad), math.sin(rad)


    def rot_p(x,y):
        sx,sy =x*scale,y*scale
        rx=sx*c_a-sy*s_a
        ry=sx*s_a+sy*c_a
        return (int(cx+rx),int(cy+ry))




    # the left lens of the glass

    leftlens=np.array(
        [
            rot_p(-55,-20),
            rot_p(-10,-20),
            rot_p(-12,25),
            rot_p(-38,32),
            rot_p(-58,12),
        ],
        dtype=np.int32,
    )


    #right lesns ( only the posistions are different)
    rightlens=np.array(
        [
            rot_p(10,-20),
            rot_p(55,-20),
            rot_p(58,12),
            rot_p(38,32),
            rot_p(12,25),
        ],
        dtype=np.int32,
    )


    #filling the poly because its not an image its a vector drawing directly via python
    cv2.fillPoly(img,[leftlens],(20,20,20),cv2.LINE_AA)
    cv2.fillPoly(img,[rightlens],(20,20,20),cv2.LINE_AA)







    cv2.polylines(img,[leftlens],True,colors["gold"],3,cv2.LINE_AA)
    cv2.polylines(img,[rightlens],True,colors["gold"],3,cv2.LINE_AA)
    cv2.line(img,rot_p(-10,-18),rot_p(10,-18),colors["gold"],3,cv2.LINE_AA)
    cv2.line(img,rot_p(-8,-10),rot_p(8,-10),colors["gold"],2,cv2.LINE_AA)
    cv2.line(img,rot_p(-48,-12),rot_p(-28,15),(255,255,255),2,cv2.LINE_AA)
    cv2.line(img,rot_p(18,-12),rot_p(38,15),(255,255,255),2,cv2.LINE_AA)





#now its time for making the effects 
#ill use if else for effects 
#each effect will have different parts 
#ill add more memes like gazi did on her project :3

sepiaMatrix=np.array([
       [0.272, 0.534, 0.131],
       [0.349, 0.686, 0.168],
       [0.393, 0.769, 0.189]
], dtype=np.float32)
def doeffect(src,fx_id):
    if fx_id==0:
        return cv2.bitwise_not(src)# NOT GATES FUH NAH
    elif fx_id==1:
        g=cv2.cvtColor(src,cv2.COLOR_BGR2GRAY)
        return cv2.applyColorMap(g,cv2.COLORMAP_JET)
    elif fx_id==2:
        edges=cv2.Canny(src,70,150)
        ebgr=cv2.cvtColor(edges, cv2.COLOR_GRAY2BGR)
        ebgr[edges>0]=colors["gold"]
        return ebgr


    elif fx_id==3:
        h,w=src.shape[:2]
        small=cv2.resize(src,
                         (max(1,w//14),
                          max(1,h//13)),
                          interpolation=cv2.INTER_LINEAR)
        return cv2.resize(small,
                          (w,h),
                          interpolation=cv2.INTER_NEAREST)


    elif fx_id==4:
        v=cv2.transform(src,sepiaMatrix)
        return np.clip(v,0,255).astype(np.uint8)
    #time for blur heuahuaehahahhahhahhha mewo
    elif fx_id==5:
        return cv2.GaussianBlur(src,(35,35),0)#why was ts soo easy i wish everything was this easy
    elif fx_id==6:
        g=src.copy()
        s=10
        g[:,:-s,2]=src[:,s:,2]
        g[:,s:,0]=src[:,:-s,0]
        return g



    elif fx_id ==7:
        g=cv2.cvtColor(src,cv2.COLOR_BGR2GRAY)
        hud_g=cv2.cvtColor(g,cv2.COLOR_GRAY2BGR)
        hud_g[:,:,0]=0
        hud_g[:,:,2]=0
        return hud_g


    #now for the coolest glasses
    # why do i think its gonna be hard asf to debug this X_X
    # also why is it 13C in Bangladesh bro ts is nerfing me from coding

    elif fx_id==8:
        draw_glasses(src,
                     coolglasses["position"],
                     coolglasses["rotation"],
                     coolglasses["zoom"])
        return src
    return src




#tnow the fingertips . so it draws a little skeleton points on fingertips

def dfingertips(img,pt,color):
    cv2.circle(img,pt,5,color,-1,cv2.LINE_AA)
    cv2.circle(img,pt,2,(255,255,255),-1,cv2.LINE_AA)


def dbracks(img,p1,p2,color):
    x1,y1=p1
    x2,y2=p2
    L=14
    #simple formula from coordinates . math classes helped me xD

    cv2.line(img,(x1,y1),(x1+L,y1),color,1,cv2.LINE_AA)    
    cv2.line(img,(x1,y1),(x1,L+y1),color,1,cv2.LINE_AA)    
    cv2.line(img,(x1,y2),(x1+L,y2),color,1,cv2.LINE_AA) #bottom left corner horizontal line    
    cv2.line(img,(x2,y1),(x2-L,y1),color,1,cv2.LINE_AA)    
    cv2.line(img,(x2,y1),(x2,L+y1),color,1,cv2.LINE_AA)    
    cv2.line(img,(x1,y2),(x1,y2-L),color,1,cv2.LINE_AA)    
    cv2.line(img,(x2,y2),(x2-L,y2),color,1,cv2.LINE_AA)    
    cv2.line(img,(x2,y2),(x2,y2-L),color,1,cv2.LINE_AA) 







print("notavideoedit is running :3")

tprev=time.time()

try:
    while camera.isOpened():
        rett,frame=camera.read()
        if not rett:
            print("cam stopped")
            break
        frame=cv2.flip(frame,1)# we need flipped because we mog




        h,w=frame.shape[:2] #NEW CONCEPT ( took me around 1.5 hrs to learn this camera look )
        # i learnt this on another file so i didnt false time this project
        if effect_mask is None or effect_mask.shape !=(h,w):
            effect_mask=np.zeros((h,w),dtype=np.uint8)

        #rgbhueauhahahahah
        rgb=cv2.cvtColor(frame,cv2.COLOR_BGR2RGB)
        res_hand=hnds.process(rgb)
        res_face=fm.process(rgb)








        #it applies the effects with doeeffect and curfx
        display=frame.copy()
























        #hand tracking time 
        is_pinching=False
        draw_point=None
        # this version of mediapipe makes it SOO Easier


        




        if res_hand.multi_hand_landmarks:
            for idx,hand_lms in enumerate(res_hand.multi_hand_landmarks):
                du.draw_landmarks(
                    display,
                    hand_lms,
                    mh.HAND_CONNECTIONS
                )
                if check_fist(hand_lms):
                    paalm=calc_palm(hand_lms,w,h)# calculats and checks the palm width and height
                    dfingertips(display, paalm, colors["lock"])






                else:
                    thumbR=(hand_lms.landmark[4].x*w,
                            hand_lms.landmark[4].y*h)
                    indexR=(
                        hand_lms.landmark[8].x*w,
                        hand_lms.landmark[8].y*h,
                    )










                    thumbK=f"h{idx}_thumb"
                    indexK=f"h{idx}_index"


                    thumb=smoothPT(thumbK,thumbR[0],thumbR[1])
                    index = smoothPT(indexK, indexR[0], indexR[1])
                    draw_point = index
                    distpnch=math.hypot(
                        thumb[0]-index[0],
                        thumb[1]-index[1]

                    )
                    is_pinching=distpnch<45
                    #colorng the fingertips :3
                    dfingertips(display,thumb,colors["gold"])
                    dfingertips(display,index,colors["neon"])


        if res_face.multi_face_landmarks:

                face_lms = res_face.multi_face_landmarks[0]

                eye_l = (
                    int(face_lms.landmark[33].x * w),
                    int(face_lms.landmark[33].y * h)
                )

                eye_r = (
                    int(face_lms.landmark[263].x * w),
                    int(face_lms.landmark[263].y * h)
                )

                e_cx = (eye_l[0] + eye_r[0]) / 2
                e_cy = (eye_l[1] + eye_r[1]) / 2

                dx = eye_r[0] - eye_l[0]
                dy = eye_r[1] - eye_l[1]

                dist_eyes = math.hypot(dx, dy)

                target_rot = math.degrees(math.atan2(dy, dx))
                target_zoom = max(0.5, dist_eyes / 110)

                coolglasses["position"][0] += (
                    e_cx - coolglasses["position"][0]
                ) * 0.4

                coolglasses["position"][1] += (
                    e_cy - coolglasses["position"][1]
                ) * 0.4

                coolglasses["rotation"] += (
                    target_rot - coolglasses["rotation"]
                ) * 0.4

                coolglasses["zoom"] += (
                    target_zoom - coolglasses["zoom"]
                ) * 0.4




    
        if is_pinching and draw_point is not None:

            # Start drawing
            if not drawing_mask:
                drawing_mask = True
                mask_points = []

                # Start a fresh mask
                effect_mask[:] = 0

            # Save current index finger position
            mask_points.append(draw_point)

            # Draw live preview
            if len(mask_points) > 1:

                points = np.array(
                    mask_points,
                    dtype=np.int32
                )

                cv2.polylines(
                    display,
                    [points],
                    False,
                    colors["gold"],
                    2,
                    cv2.LINE_AA
                )

        # Finish when pinch is released
        elif was_pinching and drawing_mask:

            drawing_mask = False

            if len(mask_points) >= 3:

                points = np.array(
                    mask_points,
                    dtype=np.int32
                )

                cv2.fillPoly(
                    effect_mask,
                    [points],
                    255
                )

        was_pinching = is_pinching
        if np.any(effect_mask) and curfx != 8:
        
                    processed = doeffect(frame.copy(), curfx)
        
                    cv2.copyTo(
                        processed,
                        effect_mask,
                        display
                    )
        
                
        if curfx == 8:
            draw_glasses(
                display,
                coolglasses["position"],
                coolglasses["rotation"],
                coolglasses["zoom"]
            )
                #fps counter / frames 
        if res_hand.multi_hand_landmarks:
            status = "hand found"
        else:
            status = "tryna find hand"


        cv2.putText(
            display,
            status,
            (20, 35),cv2.FONT_HERSHEY_SIMPLEX,
            0.7,
            colors["neon"],
            2
        )
        cv2.imshow(title,display)
        Key=cv2.waitKey(1)&0xFF # 0xFF 255 i did this in my it class too xD

        





        if Key ==ord("q"):
            break


        elif ord("1") <= Key <= ord("9"): # i might just add more stuff
            curfx=Key-ord("1")













finally:
    camera.release()
    hnds.close()
    fm.close()
    cv2.destroyAllWindows()






