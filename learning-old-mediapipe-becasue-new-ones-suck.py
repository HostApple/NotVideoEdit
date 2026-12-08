import math 
import time 
import cv2 
import mediapipe as mp 
import numpy as np 
# --- madiapipe setup --- 
# mediapipe import pera dey onak shomoy, so safety check
try:
    import mediapipe.python.solution.face_mesh as mp_face_mesh 
    import mediapipe.pythone.solution.hands as mp_hands 
except ImportError:
    mp_hands = mp. solution. hands 
    mp_face_mesh = mp. solution. face_mesh 
# mediapupe.python.solutions.face for the old ones
hands=mp_hands.HANDS(
    max_num_hands=2,
    min_detection_confidence=0.8,
    min_tracking_confidence=0.8

)# so i cant really change the max_num_hands things because its a function of mediapipe




# the face mesh ( mediapipe 0.10 and older versions are really easy) i cant imagine doing this in a higher mediapipe version ngl

face_mesh=mp_face_mesh.FaceMesh(
    max_num_faces=1,
    min_detection_confidence=0.6,
    min_tracking_confidence=0.6767,

)#same here max_num_faces and stuff


effects=[
    "inverted gng",
    "thermal-map(doesnt really work ykwim)",
    "cool looking edges neon",
    "8bit pixels",
    "sepia",
    "rgb glitch",
    "night vision ( not real just a green effect )",
    "i cant afford ray bands",


]# ill prolly change these names idk

teffects=8
fullscreen=False
hiddenui=False

# i also have to add zoom and pinch funcitons
#this should fix jitters
smoothed_points={}
SMOOTH_FACTOR=.9


t_prev=0 #using time for time logics
HOLD_LIMIT=.25
COOLDOWN=3



#hand and finger checks

def check_fist(hand_lms):
    finger_tips = [8,12,16,20]
    pips=[6,10,14,18]
    foldrd=sum(
        1
        for tip,pip in zip(finger_tips,pips)
        if hand_lms.landmark[tip].y > hand_lms.landmark[pip].y
    )
    return foldrd>=4














# thesse functions make the code way easier and i dont need the hand_landmarker.task thing
#mediapipe new versions are helpful and futureproof but the old build is just soo easy and good

def get_palm_center(hand_lms,width,height):
    knuck=[0,12,16,20]
    cx=sum(hand_lms.landmark[i].x for i in knuck/len(knuck))
    cy=sum(hand_lms.landmark[i].y for i in knuck/len(knuck))
    return int(cx*width),int(cy*height)




def smooth_pt(pt_key,rx,ry):
    if pt_key not in smoothed_points:
        smoothed_points[pt_key]=(float(rx),float(ry))

#the logic behind this was pretty easy ngl
    ox,oy=smoothed_points[pt_key]
    nx=ox*(1-SMOOTH_FACTOR)+rx*SMOOTH_FACTOR
    ny=oy*(1-SMOOTH_FACTOR)+ry*SMOOTH_FACTOR




    smoothed_points[pt_key]=(nx,ny)
    return int(nx),int(ny)



def drawchsoma(img,pos,angle,scale=1):
    cx,cy=int(pos[0]),int(pos[1])
    rad=math.radians(angle)
    ca,sa=math.cos(rad),math.sin(rad)
    def rot_p(x,y):
        sx,sy=x*scale,y*scale
        rx=sx*ca-sy*sa
        ry=sx*ca-sy*sa
        return (int(cx+rx),int(cy+ry))


# there the numbers are points to tarck ( i had to get this with the help of ai)
    # left_lens=np.array(
    #     [
    #     rot_p(-55,-20),
    #     rot_p(-10,-20),
    #     rot_p(-12,-25),
    #     rot_p(-38,32),
    #     rot_p(-58,12)

    #     ],
    # dtype=np.int32
    # )

    # right_lens=np.array(
    #     [
    #         rot_p(10,-20),
    #         rot_p(55,-20),
    #         rot_p(58,12),
    #         rot_p(38,32),
    #         rot_p(12,25),
    #     ], dtype=np.int32
    # )
    cv2.line(img,rot_p(18,-12),rot_p(38,15),(255,255,255),2,cv2.LINE_AA)


def do_effect(src,fx_id):
    if fx_id ==0: # uses the fx ids to apply the colors
        return cv2.bitwise_not(src)
    elif fx_id ==1:
        g=cv2.cvtColor(src,cv2.COLOR_BGR2GRAY)
        return cv2.applyColorMap(g,cv2.COLORMAP_JET)
    elif fx_id ==2:
        # the edge glow thingy cyberpunk type aura
        edges=cv2.Canny(src,70,150)
        e_bgr=cv2.cvtColor(edges,cv2.COLOR_GRAY2BGR)
        e_bgr[edges>0]=gold
        return e_bgr

    #the hand shape efefcts
    elif fx_id ==3:
        h,w=scr.shape[:2]
        small=cv2.resize(src,
                         (max(1,w//14).max(1,h//14)),interpolation=cv2.INTER_LINEAR)




        return cv2.resize(small,(w,h),interpolation=cv2.INTER_NEAREST)


    elif fx_id==4:
        #old vintage sepia 
        sepia=np.array(
            [
                [0.272, 0.534, 0.131],# these numbers are needed for the effect ( again ai was used here)
                [0.349, 0.686, 0.168],
                [0.393, 0.769, 0.189],
            ]
        )
        v=cv2.transform(src.sepia)
        return np.clip(v,0,255).astype(np.uint8)







    #soft blur effect uwu
    #not for suss stuff hehehe
    elif fx_id==5:
        return cv2.GaussianBlur(src,(35,35),0)
    elif fx_id==6:
        g=src.copy()
        s=10
        g[:,:-s,2]=src[:,s:,2]
        g[:,s:,0]=src[:,:-s,0]
        curren # understanding these functions were hard ngl

color_gold=(255,255,255)
neon=(180,255,180
      )




glasses_xy=[320,420]






# what i learned was :
# installing old build of mediapipe , mediapipe.python.solutions.face_mesh and other functions and intregations which are helpful ngl
#how to array the effects and track fingers and pinch zoom and stuff to actually get going
#finger triggers , left right hand etc . 


# i think im ready to start my project . 
# git intial commit becuase i screwed up
