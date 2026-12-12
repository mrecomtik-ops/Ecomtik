#!/usr/bin/env python3
"""Create a new Ecomtik Amazon Brand Management live-footage promo.
Uses real filmed commercial-use stock clips, original branding and a neural voice.
No social publishing, no account access and no advertising spend.
"""
from __future__ import annotations
import argparse, asyncio, json, math, os, subprocess, urllib.request, wave
from pathlib import Path
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter
import imageio_ffmpeg

HERE=Path(__file__).resolve().parent
ROOT=HERE.parent
OUTPUT=HERE/'output_v3'
OUTPUT.mkdir(parents=True,exist_ok=True)
W,H,FPS=1080,1920,25
SHOT=3.70
END=5.10
TRANSITION=.26
FFMPEG=imageio_ffmpeg.get_ffmpeg_exe()
LOGO=ROOT/'public/images/ecomtik.png'
FINAL=OUTPUT/'Ecomtik_Brand_Management_Live_Action_V3.mp4'
NAVY=(9,22,43); ORANGE=(245,166,35); WHITE=(249,250,252)
FONT_REG='/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf'
FONT_BOLD='/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf'

STOCK=[
  dict(id='owner',page='https://www.pexels.com/video/a-woman-working-in-an-office-5716888/',
       url='https://videos.pexels.com/video-files/5716888/5716888-uhd_1440_2560_25fps.mp4',
       title='YOUR AMAZON BRAND',accent='NEEDS YOUR ATTENTION',detail='Every day. Every decision.'),
  dict(id='ads',page='https://www.pexels.com/video/looking-at-graphs-using-a-laptop-7947507/',
       url='https://videos.pexels.com/video-files/7947507/7947507-hd_1920_1080_30fps.mp4',
       title='ADS & ANALYTICS',accent='WITHOUT THE GUESSWORK',detail='Review spend. Track priorities.'),
  dict(id='product',page='https://www.pexels.com/video/woman-taking-a-photo-7667432/',
       url='https://videos.pexels.com/video-files/7667432/7667432-uhd_1440_2732_25fps.mp4',
       title='PRODUCT CONTENT',accent='THAT GETS ATTENTION',detail='Listings. Images. Search relevance.'),
  dict(id='team',page='https://www.pexels.com/video/business-people-having-a-meeting-while-using-laptop-8141304/',
       url='https://videos.pexels.com/video-files/8141304/8141304-uhd_1440_2560_25fps.mp4',
       title='ONE CLEAR PLAN',accent='ONE FOCUSED TEAM',detail='Coordinated marketplace management.'),
  dict(id='packing',page='https://www.pexels.com/video/person-putting-a-product-in-a-box-7855140/',
       url='https://videos.pexels.com/video-files/7855140/7855140-uhd_2560_1440_25fps.mp4',
       title='PRODUCT & STOCK',accent='UNDER CONTROL',detail='Planning across the full operation.'),
  dict(id='warehouse',page='https://www.pexels.com/video/warehouse-worker-organizing-and-checking-packages-6169087/',
       url='https://videos.pexels.com/video-files/6169087/6169087-uhd_1440_2560_25fps.mp4',
       title='DAILY OPERATIONS',accent='STAY ON TRACK',detail='Keep the details moving.'),
  dict(id='strategy',page='https://www.pexels.com/video/women-analyzing-data-on-laptop-in-office-38685311/',
       url='https://videos.pexels.com/video-files/38685311/16432398_2560_1440_25fps.mp4',
       title='LET ECOMTIK',accent='MANAGE YOUR BRAND',detail='Built around your next priorities.'),
]

VOICE=(
    "Already selling on Amazon? Then you know the work never stops. "
    "Advertising, product listings, inventory, and everyday operations all need attention. "
    "Ecomtik brings those moving parts into one clearer plan—so your brand gets focused management, not just another to-do list. "
    "Ready for the next step? Book an Amazon Brand Review. Message Ecomtik on WhatsApp."
)

def run(args):
    print('RUN', ' '.join(str(i) for i in args[:10]),flush=True)
    subprocess.run([str(i) for i in args],check=True)

def font(sz,bold=True):
    return ImageFont.truetype(FONT_BOLD if bold else FONT_REG,sz)

def fit(draw,s,max_width,initial=74):
    for size in range(initial,28,-2):
        f=font(size)
        if draw.textbbox((0,0),s,font=f)[2] <= max_width:return f
    return font(28)

def logo_lockup():
    original=Image.open(LOGO).convert('RGBA')
    cut=int(original.height*.64)
    mark=original.crop((0,0,original.width,cut))
    word=original.crop((0,cut,original.width,original.height))
    mb=mark.getbbox();wb=word.getbbox()
    if not mb or not wb:raise ValueError('Official logo could not be separated')
    mark=mark.crop(mb);word=word.crop(wb)
    # Trim stray thin strokes below the symbol without changing its main shape.
    alpha_mark=np.asarray(mark.getchannel('A'))
    coverage=(alpha_mark>48).sum(axis=1)
    strong=np.flatnonzero(coverage>max(32,int(coverage.max()*.18)))
    if len(strong)>0 and strong[-1]+6<mark.height:
        mark=mark.crop((0,0,mark.width,int(strong[-1])+7))
    m=np.array(mark,dtype=np.uint8)
    # Keep orange brand mark; lighten its dark triangle for dark footage.
    dark=(m[:,:,0]<135)&(m[:,:,1]<135)&(m[:,:,2]<135)&(m[:,:,3]>0)
    m[dark,:3]=[248,250,253]
    mark=Image.fromarray(m,'RGBA')
    a=np.array(word,dtype=np.uint8)
    visible=a[:,:,3]>0
    a[visible,:3]=[251,251,252]
    word=Image.fromarray(a,'RGBA')
    mark.thumbnail((142,135),Image.Resampling.LANCZOS)
    word.thumbnail((300,66),Image.Resampling.LANCZOS)
    output=Image.new('RGBA',(500,162),(0,0,0,0))
    output.alpha_composite(mark,(0,(162-mark.height)//2))
    output.alpha_composite(word,(158,(162-word.height)//2))
    # Soft, transparent shadow. No white box of any kind.
    shadow=Image.new('RGBA',output.size,(0,0,0,0))
    alpha=output.getchannel('A').filter(ImageFilter.GaussianBlur(8))
    shadow.putalpha(alpha.point(lambda p:int(p*.6)))
    under=Image.new('RGBA',output.size,(0,0,0,0))
    under.alpha_composite(shadow,(0,0))
    under.alpha_composite(output,(0,0))
    return under

LOCKUP=None

def add_logo(im):
    global LOCKUP
    if LOCKUP is None:LOCKUP=logo_lockup()
    im.alpha_composite(LOCKUP,(64,135))

def gradient_overlay():
    im=Image.new('RGBA',(W,H),(0,0,0,0))
    # Muted top gradient keeps transparent white wordmark visible over light clips.
    mask=Image.new('L',(1,H),0)
    for y in range(H):
        if y<490:a=int(170*max(0,1-y/490)**.76)
        elif y>1030:a=int(220*min(1,(y-1030)/730)**.86)
        else:a=0
        mask.putpixel((0,y),a)
    back=Image.new('RGBA',(W,H),NAVY+(255,))
    back.putalpha(mask.resize((W,H)))
    return back


def overlay_scene(s,index):
    im=gradient_overlay()
    d=ImageDraw.Draw(im)
    add_logo(im)
    # No scene numbers or progress bars anywhere in this video.
    y=1350
    d.rounded_rectangle((78,y,194,y+9),radius=5,fill=ORANGE+(255,))
    first=fit(d,s['title'],928,66)
    second=fit(d,s['accent'],928,75)
    d.text((76,y+51),s['title'],font=first,fill=WHITE+(255,),stroke_width=1,stroke_fill=(11,24,43,150))
    d.text((76,y+136),s['accent'],font=second,fill=ORANGE+(255,),stroke_width=1,stroke_fill=(11,24,43,170))
    small=font(34,False)
    d.text((80,y+241),s['detail'],font=small,fill=(243,246,249,255))
    path=OUTPUT/f'overlay_{index}.png'
    im.save(path)
    return path

def end_card():
    im=Image.new('RGBA',(W,H),NAVY+(255,))
    d=ImageDraw.Draw(im)
    # Single, clean visual motif—no fake dashboards or duplicate central logo.
    d.ellipse((715,120,1370,775),outline=(205,134,44,255),width=5)
    d.ellipse((748,155,1348,755),outline=(41,70,107,255),width=2)
    for i in range(13):
        x=610+i*53
        d.line((x,350,x-190,1170),fill=(39,58,80,255),width=2)
    add_logo(im)
    d.rounded_rectangle((79,645,232,659),radius=7,fill=ORANGE+(255,))
    d.text((79,718),'YOUR AMAZON BRAND.',font=fit(d,'YOUR AMAZON BRAND.',926,76),fill=WHITE+(255,))
    d.text((79,823),'OUR FOCUS.',font=font(84),fill=ORANGE+(255,))
    d.text((81,947),'Brand management for sellers ready to grow.',font=font(31,False),fill=(211,227,241,255))
    # Primary WhatsApp CTA with strong contrast.
    d.rounded_rectangle((73,1100,1006,1240),radius=26,fill=ORANGE+(255,))
    d.text((114,1137),'CHAT WITH ECOMTIK',font=font(56),fill=NAVY+(255,))
    d.rounded_rectangle((73,1304,1006,1415),radius=21,fill=(255,255,255,245))
    d.text((110,1332),'+971 56 167 7408',font=font(53),fill=NAVY+(255,))
    d.text((81,1518),'ecomtik.com',font=font(55),fill=WHITE+(255,))
    d.text((81,1605),'mr.ecomtik@gmail.com',font=font(38,False),fill=(222,231,241,255))
    d.text((81,1738),'BOOK YOUR AMAZON BRAND REVIEW',font=font(37),fill=ORANGE+(255,))
    p=OUTPUT/'endcard.png'
    im.convert('RGB').save(p)
    return p

def download_stock(s):
    path=OUTPUT/f"stock_{s['id']}.mp4"
    if path.exists() and path.stat().st_size>100_000:return path
    request=urllib.request.Request(s['url'],headers={'User-Agent':'Mozilla/5.0 (Ecomtik creative studio)'})
    with urllib.request.urlopen(request,timeout=180) as resp,open(path,'wb') as f:
        ct=resp.headers.get('Content-Type','')
        if 'video' not in ct.lower() and 'octet' not in ct.lower():raise RuntimeError(f'Not video for {s["id"]}: {ct}')
        total=0
        while True:
            b=resp.read(1024*1024)
            if not b:break
            total+=len(b)
            if total>270_000_000:raise RuntimeError('Stock source exceeded size limit')
            f.write(b)
    if path.stat().st_size<100_000:raise RuntimeError('Downloaded footage too short')
    print('STOCK',s['id'],path.stat().st_size,flush=True)
    return path

def render_scene(s,index):
    source=download_stock(s)
    overlay=overlay_scene(s,index)
    output=OUTPUT/f'scene_{index}.mp4'
    # Original filmed footage: no still-photo camera animation.
    vf=(f'[0:v]scale={W}:{H}:force_original_aspect_ratio=increase,'
        f'crop={W}:{H},fps={FPS},setsar=1,eq=contrast=1.075:saturation=1.07,'
        f'format=yuv420p[base];'
        f'[1:v]format=rgba,fade=t=in:st=0.15:d=0.33:alpha=1[fg];'
        f'[base][fg]overlay=0:0:shortest=1,format=yuv420p[v]')
    run([FFMPEG,'-hide_banner','-loglevel','error','-y','-ss','0.45','-i',source,
         '-loop','1','-framerate',FPS,'-i',overlay,
         '-filter_complex',vf,'-map','[v]','-an','-t',SHOT,
         '-c:v','libx264','-crf','21','-preset','veryfast',
         '-pix_fmt','yuv420p','-r',FPS,output])
    return output

def original_music(length):
    # A new original electronic corporate score, licensed by its creator (Ecomtik production).
    sr=24000;n=int(length*sr);t=np.arange(n,dtype=np.float64)/sr
    result=np.zeros(n,dtype=np.float64)
    chords=[(164.81,196.0,246.94,329.63),(130.81,164.81,196.0,261.63),(146.83,185.,220.,293.66),(196.0,246.94,293.66,392.0)]
    bar=2.4
    for k in range(math.ceil(length/bar)):
        st=k*bar;en=min(length,(k+1)*bar)
        if st>=en:break
        select=(t>=st)&(t<en)
        tau=t[select]-st
        tones=chords[k%4];wave_pad=np.zeros_like(tau)
        for f in tones:
            wave_pad+=(np.sin(2*np.pi*f*tau)+0.18*np.sin(4*np.pi*f*tau))/len(tones)
        swell=np.clip(tau/.22,0,1)*np.clip((en-st-tau)/.4,0,1)
        result[select]+=0.12*wave_pad*swell
    tempo=60/108
    rng=np.random.default_rng(2412)
    for st in np.arange(0,length,tempo):
        a=int(st*sr);end=min(n,a+int(sr*.20));u=np.arange(end-a)/sr
        result[a:end]+=.043*np.sin(2*np.pi*(78-38*u)*u)*np.exp(-18*u)
    for st in np.arange(tempo/2,length,tempo/2):
        a=int(st*sr);end=min(n,a+int(sr*.07));u=np.arange(end-a)/sr
        result[a:end]+=.005*rng.standard_normal(len(u))*np.exp(-34*u)
    fade=np.minimum(1,np.arange(n)/(sr*.7))*np.minimum(1,(n-np.arange(n))/(sr*1.3))
    result=np.clip(result*fade,-.9,.9)
    path=OUTPUT/'ecomtik_original_score.wav'
    with wave.open(str(path),'wb') as f:
        f.setnchannels(1);f.setsampwidth(2);f.setframerate(sr);f.writeframes((result*32767).astype(np.int16).tobytes())
    return path

async def neural_voice(path,voice_name):
    import edge_tts
    c=edge_tts.Communicate(VOICE,voice_name,rate='-4%',pitch='-1Hz')
    await c.save(str(path))

def voiceover():
    outfile=OUTPUT/'narration.mp3'
    for name in ('en-US-AndrewMultilingualNeural','en-US-AndrewNeural','en-US-AvaNeural'):
        try:
            asyncio.run(neural_voice(outfile,name))
            if outfile.stat().st_size>8000:
                print('VOICE',name,outfile.stat().st_size,flush=True)
                return outfile,name
        except Exception as e:
            print('VOICE FAILURE',name,repr(e),flush=True)
    return None,'none'

def merge_video(segments):
    # H.264 shot files share resolution, frame rate, pixel format and codec settings.
    close=OUTPUT/'closing.mp4'
    end=end_card()
    run([FFMPEG,'-hide_banner','-loglevel','error','-y','-loop','1',
         '-framerate',FPS,'-i',end,'-t',END,
         '-c:v','libx264','-crf','21','-preset','veryfast','-pix_fmt','yuv420p','-r',FPS,close])
    parts=segments+[close]
    # Dissolve between filmed scenes, no edit-suite progress markers.
    fc=[]
    for i in range(len(parts)):
        fc.append(f'[{i}:v]settb=AVTB,setpts=PTS-STARTPTS,format=yuv420p[v{i}]')
    last='v0'
    for i in range(1,len(parts)):
        nxt=f'x{i}'
        offset=(SHOT-TRANSITION)*i if i<len(parts) else 0
        fc.append(f'[{last}][v{i}]xfade=transition=fade:duration={TRANSITION}:offset={offset:.2f}[{nxt}]')
        last=nxt
    cmd=[FFMPEG,'-hide_banner','-loglevel','error','-y']
    for p in parts:cmd.extend(['-i',p])
    cmd+=['-filter_complex',';'.join(fc),'-map',f'[{last}]','-r',FPS,'-pix_fmt','yuv420p',
          '-c:v','libx264','-crf','21','-preset','veryfast','-an',OUTPUT/'silent.mp4']
    run(cmd)
    return OUTPUT/'silent.mp4'

def add_audio(silent):
    length=SHOT*len(STOCK)+END-TRANSITION*len(STOCK)
    music=original_music(length)
    narration,name=voiceover()
    if narration:
        # Compression + EQ improve intelligibility; background music sits well below voice.
        mix=(f'[1:a]highpass=f=90,lowpass=f=9000,acompressor=threshold=0.065:ratio=2.3:attack=8:release=150,'
             f'volume=1.65,adelay=350|350,apad,atrim=0:{length:.2f}[n];'
             f'[2:a]volume=0.36,afade=t=out:st={length-1:.2f}:d=1,atrim=0:{length:.2f}[music];'
             f'[n][music]amix=inputs=2:duration=longest:weights=1 0.42,alimiter=limit=0.92[a]')
        run([FFMPEG,'-hide_banner','-loglevel','error','-y','-i',silent,'-i',narration,'-i',music,
             '-filter_complex',mix,'-map','0:v','-map','[a]','-c:v','copy','-c:a','aac',
             '-b:a','192k','-movflags','+faststart','-t',f'{length:.2f}',FINAL])
    else:
        run([FFMPEG,'-hide_banner','-loglevel','error','-y','-i',silent,'-i',music,
             '-map','0:v','-map','1:a','-c:v','copy','-c:a','aac','-b:a','192k',
             '-af',f'volume=0.70,afade=t=out:st={length-1:.2f}:d=1',
             '-movflags','+faststart','-t',f'{length:.2f}',FINAL])
    return length,name

def create_report(length,voice_name):
    frames=[]
    sample_times=[1.5,5,8.5,12,15.5,19,22.5,27.5]
    for i,sec in enumerate(sample_times):
        still=OUTPUT/f'frame_{i}.jpg'
        run([FFMPEG,'-hide_banner','-loglevel','error','-y','-ss',sec,'-i',FINAL,
             '-frames:v','1','-q:v','3',still])
        im=Image.open(still).convert('RGB');im.thumbnail((270,480),Image.Resampling.LANCZOS)
        frames.append(im)
    sheet=Image.new('RGB',(270*4,480*2),(249,250,252))
    for i,im in enumerate(frames):sheet.paste(im,((i%4)*270,(i//4)*480))
    sheet.save(OUTPUT/'Ecomtik_V3_Storyboard.jpg',quality=92)
    license_txt='Real filmed illustrative Pexels stock; the actors are not Ecomtik staff.\n'
    license_txt+='\n'.join(s['page'] for s in STOCK)
    license_txt+='\nCommercial use license: https://www.pexels.com/license/\n'
    (OUTPUT/'footage_sources.txt').write_text(license_txt,encoding='utf8')
    report=dict(title='Ecomtik Amazon Brand Management — New Live-Action Cut V3',
                resolution=f'{W}x{H}',fps=FPS,duration_seconds=length,format='MP4 H264+AAC',
                voice='Neural narration ('+voice_name+')' if voice_name!='none' else 'Instrumental only',
                logo='Original Ecomtik art, transparent horizontal lockup upper-left',
                scene_numbers=False,white_logo_box=False,real_filmed_footage=True,
                background_music='New original instrumental',published_to_buffer=False,
                source_count=len(STOCK),bytes=FINAL.stat().st_size)
    (OUTPUT/'render_report.json').write_text(json.dumps(report,indent=2),encoding='utf8')
    print('REPORT',json.dumps(report),flush=True)

def main():
    args=argparse.ArgumentParser()
    args.add_argument('--preview',action='store_true')
    options=args.parse_args()
    if not LOGO.exists():raise FileNotFoundError(LOGO)
    if options.preview:
        for i,s in enumerate(STOCK):overlay_scene(s,i)
        end_card()
        print('PREVIEW READY',flush=True)
        return
    segments=[render_scene(s,i) for i,s in enumerate(STOCK)]
    silent=merge_video(segments)
    length,voice_name=add_audio(silent)
    run([FFMPEG,'-hide_banner','-v','error','-i',FINAL,'-f','null','-'])
    if FINAL.stat().st_size<1_000_000:raise RuntimeError('Export unexpectedly small')
    create_report(length,voice_name)
    print('COMPLETE',FINAL,flush=True)

if __name__=='__main__':main()
