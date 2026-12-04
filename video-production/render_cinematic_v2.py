#!/usr/bin/env python3
"""Ecomtik Cinematic Amazon Brand Management v2 — actual filmed footage.

All footage comes from named Pexels stock clips under the Pexels license.
The actors do not represent Ecomtik employees. No fabricated performance data.
No social publishing or ads spend is performed.
"""
from __future__ import annotations
import asyncio
import json
import math
import os
import subprocess
import urllib.request
import wave
from pathlib import Path
import numpy as np
from PIL import Image, ImageDraw, ImageFont
import imageio_ffmpeg

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
OUT = HERE / "output_cinematic_v2"
OUT.mkdir(exist_ok=True, parents=True)
LOGO = ROOT / "public/images/ecomtik.png"
FFMPEG = imageio_ffmpeg.get_ffmpeg_exe()
W,H,FPS = 1080,1920,25
DURATION_SCENE = 4.2
DURATION_END = 5.8
FINAL = OUT / "Ecomtik_Amazon_Management_Cinematic_V2.mp4"
NAVY=(11,26,51)
DARK=(7,18,33)
ORANGE=(245,166,35)
CREAM=(249,249,245)
FONT_BOLD="/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"
FONT_REG="/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"

# Actual filmed Pexels clips. Sources checked against the Pexels pages.
SCENES=[
  dict(id="owner", url="https://videos.pexels.com/video-files/5716888/5716888-uhd_1440_2560_25fps.mp4",
       page="https://www.pexels.com/video/a-woman-working-in-an-office-5716888/",
       eyebrow="THE CHALLENGE",title="AMAZON BRAND OWNER?",
       sub="Your day shouldn't revolve around putting out fires."),
  dict(id="analytics", url="https://videos.pexels.com/video-files/6930652/6930652-uhd_1440_2560_25fps.mp4",
       page="https://www.pexels.com/video/using-laptop-at-work-6930652/",
       eyebrow="EVERY DETAIL MATTERS",title="ADS. LISTINGS. INVENTORY.",
       sub="Every moving part needs a clear operating plan."),
  dict(id="team", url="https://videos.pexels.com/video-files/8141304/8141304-uhd_1440_2560_25fps.mp4",
       page="https://www.pexels.com/video/business-people-having-a-meeting-while-using-laptop-8141304/",
       eyebrow="THE ECOMTIK APPROACH",title="ONE COORDINATED TEAM",
       sub="Strategy, priorities and execution—aligned."),
  dict(id="product", url="https://videos.pexels.com/video-files/7287509/7287509-uhd_2560_1440_25fps.mp4",
       page="https://www.pexels.com/video/man-doing-a-product-shoot-7287509/",
       eyebrow="LISTING & CONTENT",title="MAKE PRODUCT CONTENT COUNT",
       sub="Images and listings deserve careful attention."),
  dict(id="packaging", url="https://videos.pexels.com/video-files/7855140/7855140-uhd_2560_1440_25fps.mp4",
       page="https://www.pexels.com/video/person-putting-a-product-in-a-box-7855140/",
       eyebrow="OPERATIONS & INVENTORY",title="KEEP THE DETAILS MOVING",
       sub="Coordinate listings, products and stock."),
  dict(id="fulfilment", url="https://videos.pexels.com/video-files/6169087/6169087-uhd_1440_2560_25fps.mp4",
       page="https://www.pexels.com/video/storage-shelves-packages-shipping-6169087/",
       eyebrow="WHAT'S NEXT?",title="YOUR BRAND DESERVES FOCUS",
       sub="Let's review your brand's next priorities."),
]

VOICEOVER=(
  "Already running a brand on Amazon? "
  "Between advertising, listings, inventory and daily operations, the details add up. "
  "That's where Ecomtik comes in. "
  "We help brand owners coordinate marketplace management, improve product content, "
  "and make decisions with a clearer plan. "
  "Your brand deserves focused attention. "
  "Book an Amazon Brand Review. Message Ecomtik on WhatsApp."
)

def run(args):
    print("$", " ".join(map(str,args[:9])),flush=True)
    subprocess.run([str(a) for a in args],check=True)

def font(sz,bold=True):
    return ImageFont.truetype(FONT_BOLD if bold else FONT_REG,sz)

def draw_fit_text(draw, text, maxw, desired):
    for pt in range(desired,29,-2):
        f=font(pt)
        if draw.textbbox((0,0),text,font=f)[2] <= maxw:
            return f
    return font(30)

def wrap(draw,txt,f,maxwidth):
    lines=[];cur=""
    for w in txt.split():
        trial=(cur+" "+w).strip()
        if draw.textbbox((0,0),trial,font=f)[2] <= maxwidth:
            cur=trial
        else:
            if cur:lines.append(cur)
            cur=w
    if cur:lines.append(cur)
    return lines

def crop_logo(maxwidth=275,maxheight=142):
    img=Image.open(LOGO).convert("RGBA")
    bbox=img.getbbox()
    if bbox:img=img.crop(bbox)
    img.thumbnail((maxwidth,maxheight),Image.Resampling.LANCZOS)
    return img

def add_logo(img):
    # Logo remains fixed at upper LEFT throughout video; white panel preserves the dark wordmark.
    card=Image.new("RGBA",(345,174),(255,255,255,0))
    cd=ImageDraw.Draw(card)
    cd.rounded_rectangle((0,0,344,173),radius=28,fill=(255,255,255,245))
    logo=crop_logo()
    card.alpha_composite(logo,((345-logo.width)//2,(174-logo.height)//2))
    img.alpha_composite(card,(50,116))

def slide_overlay(scene,index):
    image=Image.new("RGBA",(W,H),(0,0,0,0))
    d=ImageDraw.Draw(image)
    # Unified brand framing and information architecture.
    d.rounded_rectangle((48,326,64,414),radius=7,fill=ORANGE+(255,))
    d.text((88,341),"ECOMTIK  /  AMAZON BRAND MANAGEMENT",font=font(23),fill=CREAM+(245,))
    d.rounded_rectangle((54,1232,1026,1682),radius=34,fill=DARK+(213,))
    d.rounded_rectangle((83,1270,231,1280),radius=5,fill=ORANGE+(255,))
    d.text((86,1311),scene["eyebrow"],font=font(29),fill=ORANGE+(255,))
    f=draw_fit_text(d,scene["title"],890,62)
    y=1370
    for line in wrap(d,scene["title"],f,890):
        d.text((86,y),line,font=f,fill=CREAM+(255,))
        y+=77
    ff=font(34,False)
    y+=15
    for line in wrap(d,scene["sub"],ff,870):
        d.text((86,y),line,font=ff,fill=(227,235,245,255))
        y+=48
    d.text((59,1770),f"{index+1:02}  /  {len(SCENES):02}",font=font(27),fill=CREAM+(230,))
    d.rounded_rectangle((167,1789,1027,1797),radius=5,fill=(255,255,255,74))
    d.rounded_rectangle((167,1789,167+int((index+1)/len(SCENES)*860),1797),radius=5,fill=ORANGE+(255,))
    add_logo(image)
    path=OUT/f"overlay_{scene['id']}.png"
    image.save(path)
    return path

def make_endcard():
    image=Image.new("RGBA",(W,H),NAVY+(255,))
    d=ImageDraw.Draw(image)
    for x in range(-180,1400,173):
        d.line((x,0,x-320,1920),fill=(255,255,255,16),width=3)
    d.ellipse((760,155,1480,880),outline=ORANGE+(125,),width=7)
    d.rounded_rectangle((75,545,1005,564),radius=9,fill=ORANGE+(255,))
    d.text((78,615),"YOUR BRAND.",font=font(86),fill=CREAM+(255,))
    d.text((78,721),"OUR FOCUS.",font=font(86),fill=ORANGE+(255,))
    d.text((79,870),"Amazon Brand Management",font=font(43,False),fill=(211,226,242,255))
    d.rounded_rectangle((74,995,1006,1135),radius=31,fill=ORANGE+(255,))
    cta="BOOK AN AMAZON BRAND REVIEW"
    ff=draw_fit_text(d,cta,825,53)
    tw=d.textbbox((0,0),cta,font=ff)[2]
    d.text(((W-tw)//2,1038),cta,font=ff,fill=NAVY+(255,))
    contacts=[
      ("WHATSAPP", "+971 56 167 7408"),
      ("EMAIL", "mr.ecomtik@gmail.com"),
      ("WEBSITE", "ecomtik.com"),
    ]
    for i,(label,value) in enumerate(contacts):
        y=1206+i*147
        d.rounded_rectangle((74,y,1006,y+115),radius=23,fill=(252,252,252,245))
        d.text((108,y+18),label,font=font(25),fill=(115,120,127,255))
        d.text((108,y+54),value,font=font(40),fill=NAVY+(255,))
    d.text((80,1750),"Global Amazon Brand Management",font=font(31,False),fill=(210,224,239,255))
    add_logo(image)
    file=OUT/"endcard.png"
    image.convert("RGB").save(file)
    return file

def download(scene):
    file=OUT/f"stock_{scene['id']}.mp4"
    if file.exists() and file.stat().st_size>150_000:return file
    request=urllib.request.Request(scene["url"],headers={"User-Agent":"Mozilla/5.0"})
    with urllib.request.urlopen(request, timeout=210) as response,open(file,"wb") as sink:
        ctype=response.headers.get("Content-Type","").lower()
        if "video" not in ctype and "octet" not in ctype:
            raise RuntimeError(f"Non-video content for {scene['id']}: {ctype}")
        total=0
        while True:
            chunk=response.read(1024*1024)
            if not chunk:break
            total+=len(chunk)
            if total>350*1024*1024:raise RuntimeError("Source footage too large")
            sink.write(chunk)
    if file.stat().st_size<150_000:raise RuntimeError(f"Stock footage empty: {scene['id']}")
    print("Source downloaded",scene['id'],file.stat().st_size,flush=True)
    return file

def make_scene(scene,index):
    footage=download(scene)
    overlay=slide_overlay(scene,index)
    file=OUT/f"segment_{index:02}.mp4"
    # Actual filmed stock clip, NOT artificial moving photos.
    # 1080x1920 with polished mild contrast, darkened right below text.
    filters=(
        f"[0:v]scale={W}:{H}:force_original_aspect_ratio=increase,"
        f"crop={W}:{H},setsar=1,eq=contrast=1.06:saturation=1.08,"
        f"fps={FPS},format=yuv420p[film];"
        f"[1:v]format=rgba,fade=t=in:st=0:d=0.28:alpha=1[gfx];"
        f"[film][gfx]overlay=0:0:shortest=1,format=yuv420p,"
        f"fade=t=in:st=0:d=0.12,fade=t=out:st={DURATION_SCENE-0.14}:d=0.14[v]"
    )
    run([FFMPEG,"-hide_banner","-loglevel","error","-y","-ss","0.7",
         "-i",footage,"-loop","1","-framerate",FPS,"-i",overlay,
         "-filter_complex",filters,"-map","[v]","-an","-t",DURATION_SCENE,
         "-c:v","libx264","-preset","veryfast","-crf","20","-pix_fmt","yuv420p",file])
    return file

def music_wav(duration):
    # Original in-house generated background track; no borrowed music or licensing burden.
    sr=22050
    n=int(sr*duration)
    t=np.arange(n,dtype=np.float64)/sr
    sig=np.zeros(n,dtype=np.float64)
    # Four-chord progression with soft pad + an arpeggio and restrained percussive pulse.
    chords=[[220.0,261.63,329.63],[174.61,220.,261.63],[130.81,196.,261.63],[196.,246.94,293.66]]
    chord_length=4.2
    for idx, chord in enumerate(chords*2):
        st=idx*chord_length
        if st >=duration:break
        en=min(duration,st+chord_length)
        m=(t>=st)&(t<en)
        tau=t[m]-st
        pad=0.0
        for freq in chord:
            pad+=np.sin(2*np.pi*freq*tau)+0.23*np.sin(2*np.pi*2*freq*tau)
        pad=pad/len(chord)
        envelope=np.minimum(tau/0.35,1)*np.minimum((en-st-tau)/0.65,1)
        sig[m]+=0.085*pad*np.clip(envelope,0,1)
    beat=60/102
    for start in np.arange(0,duration,beat):
        ix=int(start*sr);end=min(n,ix+int(.22*sr))
        dt=np.arange(end-ix,dtype=np.float64)/sr
        if len(dt):
            sig[ix:end]+=0.045*np.sin(2*np.pi*(90-35*dt)*dt)*np.exp(-20*dt)
    rng=np.random.default_rng(2026)
    for start in np.arange(beat/2,duration,beat/2):
        ix=int(start*sr);end=min(n,ix+int(.045*sr))
        dt=np.arange(end-ix,dtype=np.float64)/sr
        if len(dt):sig[ix:end]+=0.008*rng.standard_normal(len(dt))*np.exp(-70*dt)
    fade=np.minimum(1,np.arange(n)/(sr*.7))*np.minimum(1,(n-np.arange(n))/(sr*1.7))
    sig=np.clip(sig*fade,-0.98,0.98)
    audio=(sig*32767).astype(np.int16)
    file=OUT/"ecomtik_original_music.wav"
    with wave.open(str(file),"wb") as wav:
        wav.setnchannels(1); wav.setsampwidth(2); wav.setframerate(sr);wav.writeframes(audio.tobytes())
    return file

def make_voiceover():
    dest=OUT/"narration.mp3"
    try:
        import edge_tts
        async def synth():
            voice=edge_tts.Communicate(VOICEOVER, "en-US-GuyNeural", rate="+7%", pitch="+0Hz")
            await voice.save(str(dest))
        asyncio.run(synth())
        if dest.exists() and dest.stat().st_size>4000:
            print("Narration: neural voice",flush=True)
            return dest
    except Exception as e:
        print("Neural narration failed; trying alternate synthesis:",repr(e),flush=True)
    try:
        from gtts import gTTS
        gTTS(text=VOICEOVER,lang="en",tld="com").save(str(dest))
        if dest.exists() and dest.stat().st_size>4000:
            print("Narration: alternate English voice",flush=True)
            return dest
    except Exception as e:
        print("Alternate narration failed:",repr(e),flush=True)
    return None

def verify_with_ffmpeg(file):
    command=[FFMPEG,"-hide_banner","-v","error","-i",str(file),"-f","null","-"]
    subprocess.run(command,check=True)

def main():
    if not LOGO.exists():raise FileNotFoundError(f"Missing official logo: {LOGO}")
    portions=[make_scene(scene,index) for index,scene in enumerate(SCENES)]
    end=make_endcard()
    end_segment=OUT/"segment_outro.mp4"
    run([FFMPEG,"-hide_banner","-loglevel","error","-y","-loop","1",
         "-framerate",FPS,"-i",end,"-t",DURATION_END,
         "-vf","fade=t=in:st=0:d=0.22,fade=t=out:st=5.55:d=0.25",
         "-c:v","libx264","-preset","veryfast","-crf","20","-pix_fmt","yuv420p",end_segment])
    manifest=OUT/"segments.txt"
    manifest.write_text("".join(f"file '{p.resolve()}'\n" for p in portions+[end_segment]),encoding="utf8")
    silent=OUT/"silent.mp4"
    run([FFMPEG,"-hide_banner","-loglevel","error","-y",
         "-f","concat","-safe","0","-i",manifest,"-c","copy",silent])
    total=DURATION_SCENE*len(SCENES)+DURATION_END
    bed=music_wav(total)
    voice=make_voiceover()
    if voice:
        filters=f"[1:a]volume=1.5,highpass=f=100,lowpass=f=8500,adelay=250|250,apad,atrim=0:{total}[voice];[2:a]volume=0.28,atrim=0:{total}[music];[voice][music]amix=inputs=2:duration=longest:weights='1 0.45',alimiter=limit=0.9,afade=t=out:st={total-1}:d=1[a]"
        run([FFMPEG,"-hide_banner","-loglevel","error","-y","-i",silent,"-i",voice,"-i",bed,
             "-filter_complex",filters,"-map","0:v","-map","[a]","-c:v","copy",
             "-c:a","aac","-b:a","160k","-movflags","+faststart","-t",total,FINAL])
    else:
        run([FFMPEG,"-hide_banner","-loglevel","error","-y","-i",silent,"-i",bed,
             "-map","0:v","-map","1:a","-c:v","copy","-c:a","aac","-b:a","160k",
             "-af",f"volume=0.75,afade=t=out:st={total-1}:d=1",
             "-movflags","+faststart","-t",total,FINAL])
    verify_with_ffmpeg(FINAL)
    # Useful visual QA frames for review.
    sample_times=[1.3,5.4,9.6,13.8,18.0,22.2,27.7]
    shots=[]
    for i,t in enumerate(sample_times):
        dest=OUT/f"shot_{i+1}.jpg"
        run([FFMPEG,"-hide_banner","-loglevel","error","-y","-ss",t,"-i",FINAL,
             "-vframes","1","-q:v","3",dest])
        im=Image.open(dest).convert("RGB").resize((270,480),Image.Resampling.LANCZOS)
        shots.append(im)
    sheet=Image.new("RGB",(270*4,480*2),color=CREAM)
    for i,img in enumerate(shots):
        sheet.paste(img,((i%4)*270,(i//4)*480))
    sheet.save(OUT/"Ecomtik_Cinematic_V2_Storyboard.jpg",quality=87)
    sources="\n".join(f"{s['id']}: {s['page']}" for s in SCENES)
    (OUT/"footage_license_sources.txt").write_text(
        "Real filmed Pexels stock; actors are illustrative and are not Ecomtik staff.\n"+
        sources+"\nPexels license: https://www.pexels.com/legal-pages/license/\n",encoding="utf8")
    (OUT/"render_report.json").write_text(json.dumps({
        "title":"Ecomtik Brand Management Cinematic V2",
        "resolution":[W,H],"fps":FPS,"duration_seconds":total,
        "audio":"English voiceover and original instrumental" if voice else "Original instrumental (narration network unavailable)",
        "logo":"Original Ecomtik logo, top-left on every shot",
        "buffer_publishing":False,
        "source_count":len(SCENES),
        "size_bytes":FINAL.stat().st_size
    },indent=2),encoding="utf8")
    if FINAL.stat().st_size < 800_000:
        raise RuntimeError("Final video too small")
    print("SUCCESS",FINAL,FINAL.stat().st_size,flush=True)

if __name__=="__main__":
    main()
