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









#time to code the coolest glasses yoe've ever seen
