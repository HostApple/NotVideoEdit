import math
import time
import mediapipe as mp
import numpy as np
import cv2


try: 
    import mediapipe.python.solutions.face_mesh as mfm   #uses mediapipe 0.10.21 because its simpler and easier

    import mediapipe.python.solutions.hands as mh

    #these fallbacks should not fail because inside the venv i installed 0.10.21 of mediapipe 
    # if it fails then its over 
    

except ImportError:
    mh=mp.solutions.hands
    mfm=mp.solutions.face_mesh


hnds=mh.HANDS(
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


#the title of the window 
#this wont be helpful if i end up porting this into a website ngl
title="NotVideoEdit"
cv2.namedWindow(title,cv2.WINDOW_NORMAL)
effects=[
    "Inverted"
    "Heatmap(more like lightmap xD)"
    "Edgeglow"
    "Pixl-lol"
    "Sepia"
    "Gaus blur"
    "Glitched"
    "Night vision(greentheme)"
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

#timing and the logic behind it 
tp=0
hlimit=.8
cooldown=.8
firstdetected=None
ltrig=0
bannerT=""
bannerTi=0







# getting the palm center and nuckls to track and deploy the efefct

def calc_palm(hlms,width,height):
    knuck=[0,5,9,13,17]
    cx=sum(hlms.landmark[i].x for i in knuck)/len(knuck)
    cy=sum(hlms.landmark[i].y for i in knuck)/len(knuck)
    return int(cx*width),int(cy*height)







def smoothPT(pointkey,rx,ry):
    if pointkey not in smoothP:
        smoothP[pointkey]=(float(rx),float(ry)) #why did i use float ? 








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







    cv2.polylines(img,[leftlens],True,colors("gold"),3,cv2.LINE_AA)
    cv2.polylines(img,[rightlens],True,colors("gold"),3,cv2.LINE_AA)
    cv2.line(img,rot_p(-10,-18),rot_p(10,-18),colors("gold"),3,cv2.LINE_AA)
    cv2.line(img,rot_p(-8,-10),rot_p(8,-10),colors("gold"),2,cv2.LINE_AA)
    cv2.line(img,rot_p(-48,-12),rot_p(-28,15),(255,255,255),2,cv2.LINE_AA)
    cv2.line(img,rot_p(18,-12),rot_p(38,15),(255,255,255),2,cv2.LINE_AA)





#now its time for making the effects 
#ill use if else for effects 
#each effect will have different parts 
#ill add more memes like gazi did on her project :3


def doeffect(src,fx_id):
    if fx_id==0:
        return cv2.bitwise_not(src)# NOT GATES FUH NAH
    elif fx_id==1:
        g=cv2.cvtColor(src,cv2.COLOR_BGR2GRAY)
        return cv2.applyColorMap(g,cv2.COLORMAP_JET)
    elif fx_id==2:
        edges=cv2.Canny(src,70,150)
        ebgr=cv2.cvtColor(edges, cv2.COLOR_GRAY2BGR)
        ebgr[edges>0]=colors("gold")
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
        sepia=np.array(
            [
                [0.272, 0.534, 0.131],
                [0.349, 0.686, 0.168],
                [0.393, 0.769, 0.189],
            ]
        )
        v=cv2.transform(src,sepia)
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
        draw_glasses(src,coolglasses)
        return src
    return src






    