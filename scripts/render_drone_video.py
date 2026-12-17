#!/usr/bin/env python3
"""Render a Bengali, caption-led educational animation about a safe indoor learning drone.
No hosted AI/GPU API is used. All frames are drawn locally on the GitHub Actions runner.
"""
from PIL import Image, ImageDraw, ImageFont
import math, os, subprocess, sys
import numpy as np

W, H, FPS = 1280, 720, 24
DURATION = 9
OUT = "output/bengali-drone-learning.mp4"
FONT_PATH = "/usr/share/fonts/truetype/noto/NotoSansBengali-Regular.ttf"
BOLD_PATH = "/usr/share/fonts/truetype/noto/NotoSansBengali-Bold.ttf"

def font(size, bold=False):
    path = BOLD_PATH if bold and os.path.exists(BOLD_PATH) else FONT_PATH
    if not os.path.exists(path):
        path = "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"
    return ImageFont.truetype(path, size)

F_TITLE, F_HEAD, F_BODY, F_SMALL = font(48, True), font(34, True), font(27), font(21)

def rounded(draw, xy, fill, outline=None, radius=18, width=2):
    draw.rounded_rectangle(xy, radius=radius, fill=fill, outline=outline, width=width)

def base(scene_no, heading, subtitle, t):
    im = Image.new("RGB", (W,H), (8,17,29))
    d = ImageDraw.Draw(im)
    # subtle technical grid
    for x in range(0,W,48):
        d.line((x,0,x,H), fill=(17,34,48), width=1)
    for y in range(0,H,48):
        d.line((0,y,W,y), fill=(17,34,48), width=1)
    d.text((54,30), "নিরাপদ ইনডোর ড্রোন • শেখার ভিডিও", font=F_SMALL, fill=(99,224,190))
    d.text((54,74), heading, font=F_TITLE, fill=(245,249,255))
    d.text((56,139), subtitle, font=F_BODY, fill=(177,199,216))
    rounded(d,(48,626,1232,690),(13,31,47),(42,77,96),16)
    d.text((72,642), captions[scene_no], font=F_BODY, fill=(245,249,255))
    d.text((1160,34), f"{scene_no+1}/6", font=F_SMALL, fill=(99,224,190))
    return im,d

captions = [
"আজ আমরা একটি ছোট, অস্ত্রবিহীন শেখার ড্রোনের গঠন ও নিরাপদ ব্যবহার বুঝব।",
"ফ্রেমে চারটি মোটর বসে। কন্ট্রোলার মোটরের গতি সামলায়; গার্ড প্রপেলার ঢেকে রাখে।",
"ক্যামেরা নিচের মেঝের নকশা দেখে নড়াচড়া মাপে। Visual SLAM ঘরের মানচিত্র ও অবস্থান অনুমান করে।",
"Depth camera সামনে কত দূরে বাধা আছে বোঝায়। বাধা কাছে এলে ড্রোন থামে বা নিরাপদে সরে যায়।",
"ব্যাটারি বিচ্ছিন্ন রেখে সংযোগ পরীক্ষা করুন। নির্মাতার নির্দেশিকা ছাড়া তার জোড়া দেবেন না।",
"প্রথম পরীক্ষা প্রপেলার খুলে, পরে নিরাপত্তা জালের ভেতর ধীরে করুন। জরুরি বন্ধ ও তত্ত্বাবধায়ক রাখুন।"
]

def drone(d, cx, cy, scale=1.0, rot=0.0, labels=False):
    # arms and central body
    pts=[(-125,-90),(125,-90),(-125,90),(125,90)]
    for ax,ay in pts:
        x1,y1=cx,cy
        x2,y2=cx+ax*scale,cy+ay*scale
        d.line((x1,y1,x2,y2), fill=(151,177,195), width=max(5,int(12*scale)))
        r=30*scale
        d.ellipse((x2-r,y2-r,x2+r,y2+r), outline=(83,221,185), width=4)
        d.ellipse((x2-7,y2-7,x2+7,y2+7), fill=(83,221,185))
    d.rounded_rectangle((cx-48*scale,cy-35*scale,cx+48*scale,cy+35*scale),radius=13,fill=(42,88,111),outline=(123,210,230),width=3)
    d.ellipse((cx-12*scale,cy-12*scale,cx+12*scale,cy+12*scale),fill=(245,181,73))
    # front camera
    d.ellipse((cx+32*scale,cy-8*scale,cx+48*scale,cy+8*scale),fill=(10,15,22),outline=(245,181,73),width=3)
    if labels:
        d.text((cx-45,cy+48),"ফ্লাইট কন্ট্রোলার",font=F_SMALL,fill=(230,241,248))
        d.text((cx+175,cy-112),"৪টি মোটর",font=F_SMALL,fill=(99,224,190))
        d.text((cx+75,cy-4),"সামনের ক্যামেরা",font=F_SMALL,fill=(245,181,73))

def scene(i,t):
    headings=[
      ("ড্রোনটি কীভাবে কাজ করে?","GPS ছাড়াই ঘরের ভেতর নিরাপদে চলার ধারণা"),
      ("১. প্রধান যন্ত্রাংশ","প্রতিটি অংশের কাজ আলাদা—সবগুলো মিলে উড়ান নিয়ন্ত্রণ করে"),
      ("২. GPS ছাড়া অবস্থান বোঝা","Optical Flow + Visual SLAM"),
      ("৩. বাধা চিনে থামা","Depth camera দেয়াল, চেয়ার ও অন্যান্য বস্তু বুঝতে সাহায্য করে"),
      ("৪. সংযোগ ও প্রাথমিক পরীক্ষা","বিদ্যুৎ বন্ধ রেখে পরীক্ষা; সঠিক তারের জন্য ম্যানুয়াল অনুসরণ করুন"),
      ("৫. নিরাপদ পরীক্ষামূলক উড্ডয়ন","প্রপেলার গার্ড, জাল, জরুরি বন্ধ ও মানুষের তত্ত্বাবধান")
    ]
    im,d=base(i,headings[i][0],headings[i][1],t)
    p=(t/DURATION)
    if i==0:
        # hero drone with animated gentle bob
        drone(d,640,385+int(10*math.sin(t*2)),1.25,labels=False)
        rounded(d,(120,505,1160,585),(16,42,58),(53,105,124),18)
        d.text((170,526),"শুধু বেসামরিক শিক্ষা • কোনো অস্ত্র বা আক্রমণ নয়",font=F_HEAD,fill=(99,224,190))
    elif i==1:
        drone(d,480,390,1.15,labels=True)
        cards=[("ফ্রেম","সব অংশ ধরে রাখে"),("মোটর + ESC","ঘূর্ণন তৈরি ও নিয়ন্ত্রণ"),("ফ্লাইট কন্ট্রোলার","স্থিতি ও নির্দেশ সামলায়"),("ব্যাটারি","বিদ্যুৎ সরবরাহ করে"),("প্রপেলার গার্ড","ঘূর্ণায়মান ব্লেড থেকে সুরক্ষা")]
        for j,(a,b) in enumerate(cards):
            x=780+(j%1)*0; y=220+j*75
            rounded(d,(x,y,1190,y+62),(17,42,58),(49,91,111),12)
            d.text((x+16,y+5),a,font=F_HEAD,fill=(99,224,190))
            d.text((x+220,y+15),b,font=F_SMALL,fill=(228,238,246))
    elif i==2:
        # room map with feature points, path and drone
        rounded(d,(115,220,1165,565),(13,37,53),(62,103,124),18)
        for x in range(170,1130,80):
            d.line((x,245,x,540),fill=(26,57,73),width=1)
        for y in range(260,550,60):
            d.line((140,y,1140,y),fill=(26,57,73),width=1)
        for k in range(35):
            x=170+(k*83)%900; y=260+(k*47)%260
            d.ellipse((x-4,y-4,x+4,y+4),fill=(245,181,73))
        path=[(250,455),(400,390),(550,420),(720,330),(900,360),(1050,285)]
        d.line(path,fill=(83,221,185),width=6)
        x=250+800*p; y=440-150*math.sin(p*math.pi)
        drone(d,int(x),int(y),0.45)
        rounded(d,(160,235,450,300),(24,60,76),(83,221,185),12)
        d.text((180,250),"Optical Flow: মেঝের নড়াচড়া",font=F_SMALL,fill=(245,249,255))
        rounded(d,(760,470,1090,530),(24,60,76),(83,221,185),12)
        d.text((780,485),"Visual SLAM: মানচিত্র + অবস্থান",font=F_SMALL,fill=(245,249,255))
    elif i==3:
        rounded(d,(110,220,1170,565),(13,37,53),(62,103,124),18)
        # wall, chair, safe route
        d.rectangle((1080,250,1120,530),fill=(114,139,153))
        d.rectangle((760,420,870,445),fill=(165,133,91))
        d.rectangle((780,445,800,510),fill=(165,133,91))
        d.rectangle((850,445,870,510),fill=(165,133,91))
        d.text((1030,225),"দেয়াল",font=F_SMALL,fill=(230,240,247))
        d.text((770,515),"চেয়ার",font=F_SMALL,fill=(230,240,247))
        drone(d,300+int(320*p),360,0.7)
        # depth rays
        for a in [-28,-14,0,14,28]:
            endx=700+max(0,int(230*p))
            d.line((370,360,endx,360+a*3),fill=(245,181,73),width=3)
        rounded(d,(470,240,690,300),(72,48,22),(245,181,73),12)
        d.text((490,255),"বাধা শনাক্ত!",font=F_HEAD,fill=(255,213,132))
        d.text((470,535),"বাধা কাছে এলে: ধীর হও → থামো → নিরাপদ পথ বেছে নাও",font=F_SMALL,fill=(99,224,190))
    elif i==4:
        # bench setup and safety checklist
        rounded(d,(120,230,660,560),(13,37,53),(62,103,124),18)
        d.rectangle((190,420,590,445),fill=(113,132,143))
        d.rectangle((240,445,260,520),fill=(113,132,143))
        d.rectangle((520,445,540,520),fill=(113,132,143))
        drone(d,400,350,0.72)
        d.line((330,380,470,380),fill=(245,181,73),width=4)
        d.text((225,470),"প্রপেলার খুলে বেঞ্চ পরীক্ষা",font=F_HEAD,fill=(99,224,190))
        checks=["ব্যাটারি খুলে সংযোগ পরীক্ষা","শর্ট সার্কিট/ঢিলা তার দেখুন","প্রস্তুতকারকের ম্যানুয়াল মানুন","ব্যাটারি ফুলে গেলে ব্যবহার নয়"]
        for j,s in enumerate(checks):
            y=240+j*75
            rounded(d,(720,y,1160,y+58),(17,42,58),(49,91,111),12)
            d.text((742,y+12),"✓",font=F_HEAD,fill=(99,224,190))
            d.text((790,y+12),s,font=F_BODY,fill=(235,242,248))
    else:
        # netted test cage
        rounded(d,(150,220,1130,555),(13,37,53),(83,221,185),22,width=5)
        for x in range(180,1120,45): d.line((x,230,x,545),fill=(29,73,84),width=1)
        for y in range(245,545,40): d.line((165,y,1115,y),fill=(29,73,84),width=1)
        drone(d,640,380+int(8*math.sin(t*2)),0.9)
        d.text((195,245),"নিরাপত্তা জাল",font=F_HEAD,fill=(99,224,190))
        rounded(d,(210,475,520,530),(60,38,22),(245,181,73),12)
        d.text((230,489),"জরুরি বন্ধ সুইচ",font=F_HEAD,fill=(255,213,132))
        d.text((740,490),"মানুষের তত্ত্বাবধান",font=F_HEAD,fill=(99,224,190))
    return im

def main():
    os.makedirs("output",exist_ok=True)
    cmd=["ffmpeg","-y","-f","rawvideo","-vcodec","rawvideo","-pix_fmt","rgb24","-s",f"{W}x{H}","-r",str(FPS),"-i","-","-an","-c:v","libx264","-preset","veryfast","-crf","20","-pix_fmt","yuv420p","-movflags","+faststart",OUT]
    proc=subprocess.Popen(cmd,stdin=subprocess.PIPE)
    try:
        for scene_no in range(6):
            for frame in range(DURATION*FPS):
                t=frame/FPS
                im=scene(scene_no,t)
                proc.stdin.write(np.asarray(im,dtype=np.uint8).tobytes())
            print(f"Rendered scene {scene_no+1}/6",flush=True)
        proc.stdin.close()
        code=proc.wait()
        if code: raise RuntimeError(f"ffmpeg exited with code {code}")
    except Exception:
        proc.kill()
        raise
    size=os.path.getsize(OUT)
    if size < 100_000: raise RuntimeError("Rendered MP4 unexpectedly small")
    print(f"VIDEO_READY={OUT} SIZE_BYTES={size}",flush=True)

if __name__=="__main__":
    main()
