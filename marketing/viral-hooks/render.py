#!/usr/bin/env python3
"""Ecomtik humorous reel factory: three original hook ads from licensed filmed footage.

Commands: python render.py validate | plan | render
No bot publishing, no AI voice, no copyrighted third-party trending clips.
"""
import argparse, json, subprocess, urllib.request, wave
from pathlib import Path
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter
import imageio_ffmpeg

HERE=Path(__file__).resolve().parent
ROOT=HERE.parent.parent
DB=json.loads((HERE/'hook_library.json').read_text(encoding='utf-8'))
OUT=HERE/'output'
STOCK=OUT/'stock'
OUT.mkdir(exist_ok=True,parents=True)
STOCK.mkdir(exist_ok=True,parents=True)
FFMPEG=imageio_ffmpeg.get_ffmpeg_exe()
W,H,FPS=1080,1920,25
BOLD='/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf'
REG='/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf'
NAVY=(11,26,51); AMBER=(245,166,35)
LOGO=ROOT/'public/images/ecomtik.png'

def cmd(args):
    print('RUN', ' '.join(map(str,args[:8])), flush=True)
    subprocess.run([str(x) for x in args],check=True)

def fnt(size,heavy=True):
    return ImageFont.truetype(BOLD if heavy else REG,size)

def fit(d,text,requested,maxwidth):
    for sz in range(requested,29,-2):
        font=fnt(sz)
        if d.textbbox((0,0),text,font=font)[2]<=maxwidth:
            return font
    return fnt(30)

def lines(d,text,font,width):
    result=[]; current=''
    for word in text.split():
        attempt=(current+' '+word).strip()
        if d.textbbox((0,0),attempt,font=font)[2]<=width: current=attempt
        else:
            if current: result.append(current)
            current=word
    if current: result.append(current)
    return result

def transparent_logo():
    source=Image.open(LOGO).convert('RGBA')
    box=source.getbbox()
    if box: source=source.crop(box)
    rgb=np.array(source)
    mask=(rgb[:,:,3]>5)&(rgb[:,:,0]<125)&(rgb[:,:,1]<125)&(rgb[:,:,2]<125)
    rgb[mask,0]=250
    rgb[mask,1]=250
    rgb[mask,2]=252
    logo=Image.fromarray(rgb,'RGBA')
    logo.thumbnail((305,120),Image.Resampling.LANCZOS)
    return logo

def corner(img):
    logo=transparent_logo()
    # Transparent logo with subtle shadow. No white rectangle.
    sh=Image.new('RGBA',logo.size,(0,0,0,0))
    sh.putalpha(logo.getchannel('A'))
    img.alpha_composite(sh.filter(ImageFilter.GaussianBlur(5)),(64,170))
    img.alpha_composite(logo,(61,166))

def gradient(img,start,end,alpha0,alpha1):
    d=ImageDraw.Draw(img)
    for y in range(start,end,3):
        alpha=int(alpha0+(alpha1-alpha0)*(y-start)/max(1,end-start))
        d.rectangle((0,y,W,y+3),fill=(6,15,29,alpha))

def overlay(v,segment,idx):
    img=Image.new('RGBA',(W,H),(0,0,0,0))
    gradient(img,0,480,175,0)
    gradient(img,980,1870,0,210)
    d=ImageDraw.Draw(img)
    d.rounded_rectangle((60,1150,216,1162),radius=5,fill=AMBER+(255,))
    d.text((62,1203),segment['eyebrow'],font=fnt(32),fill=AMBER+(255,))
    big=fit(d,segment['title'],75,950)
    y=1282
    for ln in lines(d,segment['title'],big,948):
        d.text((62,y),ln,font=big,fill=(252,253,255,255),stroke_width=2,stroke_fill=(0,0,0,180))
        y+=big.size+16
    y+=12
    sub=fnt(36,False)
    for ln in lines(d,segment['subtitle'],sub,950):
        d.text((64,y),ln,font=sub,fill=(238,243,250,255))
        y+=55
    d.text((63,1790),'ECOMTIK.COM  |  AMAZON BRAND SERVICES',
           font=fnt(25),fill=(228,237,246,245))
    corner(img)
    dest=OUT/f"overlay_{v['id']}_{idx}.png"
    img.save(dest)
    return dest

def endcard(v):
    img=Image.new('RGBA',(W,H),NAVY+(255,))
    d=ImageDraw.Draw(img)
    for x in range(-200,1250,170):
        d.line((x,0,x+370,H),fill=(255,255,255,19),width=3)
    d.ellipse((680,-170,1560,730),outline=AMBER+(190,),width=6)
    d.rounded_rectangle((64,680,245,695),radius=6,fill=AMBER+(255,))
    heading=v['end']['headline']
    big=fit(d,heading,80,946)
    y=755
    for ln in lines(d,heading,big,946):
        d.text((64,y),ln,font=big,fill=(255,255,255,255))
        y+=big.size+20
    d.text((67,y+35),v['end']['subheadline'],font=fnt(39,False),fill=(219,230,241,255))
    d.rounded_rectangle((63,1180,1018,1301),radius=29,fill=AMBER+(255,))
    cta='WHATSAPP  +971 56 167 7408'
    cfont=fit(d,cta,54,886)
    d.text((93,1220),cta,font=cfont,fill=NAVY+(255,))
    d.text((69,1391),'ecomtik.com',font=fnt(62),fill=(251,251,251,255))
    d.text((70,1471),'mr.ecomtik@gmail.com',font=fnt(38,False),fill=(210,227,244,255))
    d.text((70,1780),'GLOBAL AMAZON BRAND MANAGEMENT & LAUNCH',
           font=fnt(24),fill=(208,224,236,255))
    corner(img)
    dest=OUT/f"end_{v['id']}.png"
    img.convert('RGB').save(dest)
    return dest

def validate():
    assert LOGO.exists(),f'Missing logo file {LOGO}'
    assert len(DB['versions'])>=3
    assert DB['brand']['whatsapp']=='+971 56 167 7408'
    ids=set()
    for name,a in DB['assets'].items():
        assert a['url'].startswith('https://videos.pexels.com/video-files/')
        assert a['source_page'].startswith('https://www.pexels.com/video/')
    for v in DB['versions']:
        assert v['id'] not in ids
        ids.add(v['id'])
        assert v['offer'] in ('management','launch')
        assert len(v['segments'])>=3
        assert 12<sum(x['seconds'] for x in v['segments'])+v['end']['seconds']<24
        for x in v['segments']:
            assert x['asset'] in DB['assets']
            assert 1<=x['seconds']<=5
            assert len(x['title'])<=65
    print('PASS: videos, footage provenance, copy lengths and contacts validated')

def download(asset):
    dest=STOCK/(asset+'.mp4')
    if dest.exists() and dest.stat().st_size>150000:return dest
    request=urllib.request.Request(DB['assets'][asset]['url'],
                                headers={'User-Agent':'Mozilla/5.0'})
    with urllib.request.urlopen(request,timeout=200) as stream,open(dest,'wb') as sink:
        content_type=stream.headers.get('Content-Type','')
        if 'video' not in content_type and 'octet' not in content_type:
            raise ValueError('Expected video file: '+content_type)
        total=0
        while True:
            chunk=stream.read(1024*1024)
            if not chunk:break
            total+=len(chunk)
            if total>250*1024*1024: raise ValueError('Stock clip too large')
            sink.write(chunk)
    if dest.stat().st_size<150000:raise ValueError('Stock clip empty')
    print('FILMED CLIP',asset,dest.stat().st_size,flush=True)
    return dest

def part(v,x,i):
    clip=download(x['asset'])
    art=overlay(v,x,i)
    target=OUT/f"part_{v['id']}_{i}.mp4"
    ff=(f"[0:v]scale={W}:{H}:force_original_aspect_ratio=increase,"
        f"crop={W}:{H},setsar=1,fps={FPS},"
        "eq=contrast=1.05:saturation=1.08[real];"
        "[1:v]format=rgba,fade=t=in:st=0:d=0.09:alpha=1[art];"
        "[real][art]overlay=0:0:shortest=1,format=yuv420p[v]")
    cmd([FFMPEG,'-hide_banner','-loglevel','error','-y','-ss',DB['assets'][x['asset']].get('start_second',0.5),
         '-i',clip,'-loop','1','-framerate',FPS,'-i',art,
         '-filter_complex',ff,'-map','[v]','-t',x['seconds'],
         '-an','-c:v','libx264','-preset','veryfast','-crf','22',
         '-pix_fmt','yuv420p',target])
    return target

def audio(v,length):
    # Original, copyright-clear sound effects. No robotic narration or unlicensed meme audio.
    sr=24000;n=int(length*sr)
    sig=np.zeros(n,dtype=float)
    beat=60/116
    chords=[[196,246.94,293.66],[174.61,220,261.63],
            [146.83,220,293.66],[164.81,196,246.94]]
    for j,start in enumerate(np.arange(0,length,2*beat)):
        pos=int(start*sr);count=min(n-pos,int(2*beat*sr))
        if count<=0:continue
        t=np.arange(count)/sr
        pad=sum(np.sin(2*np.pi*hz*t) for hz in chords[j%4])/3
        env=np.clip(t/.12,0,1)*np.clip((t[-1]-t)/.3,0,1)
        sig[pos:pos+count]+=0.055*pad*env
    for st in np.arange(0,length,beat):
        pos=int(st*sr);count=min(n-pos,int(.17*sr))
        if count<=0:continue
        t=np.arange(count)/sr
        sig[pos:pos+count]+=0.075*np.sin(2*np.pi*(100-35*t)*t)*np.exp(-23*t)
    for j,st in enumerate([0.15,2.08,4.3,7.6]):
        if st>=length-.4:continue
        pos=int(st*sr);count=min(n-pos,int(.35*sr))
        t=np.arange(count)/sr
        freq=480+280*t if j%2==0 else 400-210*t
        sig[pos:pos+count]+=0.18*np.sin(2*np.pi*freq*t)*np.exp(-12*t)
    fade=np.minimum(1,np.arange(n)/(sr*.12))*np.minimum(1,(n-np.arange(n))/(sr*.6))
    pcm=np.int16(np.clip(sig*fade,-.96,.96)*32767)
    dest=OUT/f"audio_{v['id']}.wav"
    with wave.open(str(dest),'wb') as wav:
        wav.setnchannels(1);wav.setsampwidth(2);wav.setframerate(sr)
        wav.writeframes(pcm.tobytes())
    return dest

def render(v):
    segments=[part(v,x,i) for i,x in enumerate(v['segments'])]
    card=endcard(v)
    finalpart=OUT/f"part_{v['id']}_outro.mp4"
    cmd([FFMPEG,'-hide_banner','-loglevel','error','-y',
         '-loop','1','-framerate',FPS,'-i',card,
         '-t',v['end']['seconds'],'-c:v','libx264','-preset','veryfast',
         '-crf','22','-pix_fmt','yuv420p',finalpart])
    manifest=OUT/f"manifest_{v['id']}.txt"
    manifest.write_text(''.join(f"file '{p.resolve()}'\n" for p in segments+[finalpart]))
    silent=OUT/f"silent_{v['id']}.mp4"
    cmd([FFMPEG,'-hide_banner','-loglevel','error','-y','-f','concat','-safe','0',
         '-i',manifest,'-c','copy',silent])
    duration=sum(x['seconds'] for x in v['segments'])+v['end']['seconds']
    soundtrack=audio(v,duration)
    final=OUT/f"ECOMTIK_{v['id']}_FUNNY_HOOK.mp4"
    cmd([FFMPEG,'-hide_banner','-loglevel','error','-y',
         '-i',silent,'-i',soundtrack,'-map','0:v','-map','1:a',
         '-c:v','copy','-c:a','aac','-b:a','160k','-t',duration,
         '-movflags','+faststart',final])
    cmd([FFMPEG,'-hide_banner','-loglevel','error','-i',final,'-f','null','-'])
    if final.stat().st_size<350000:raise RuntimeError('Broken final video file')
    print('RENDER COMPLETE:',final,final.stat().st_size,flush=True)
    return final

def plan():
    from datetime import datetime,timezone
    ideas=DB['extra_hook_ideas']
    wk=datetime.now(timezone.utc).isocalendar().week
    chosen=[ideas[(wk*3+i)%len(ideas)] for i in range(3)]
    brief=['# Ecomtik — weekly short-video hooks','','Audience: existing Amazon brands and funded new-brand founders.','',
           'Start mid-action; first 2 seconds create a relatable surprise; then show a clear service payoff.','',
           'Use LICENSED filmed assets or original creator footage, NEVER rip trending videos or commercial sounds.','',
           'Ideas for editorial approval:','']
    brief += [f"- {idea}" for idea in chosen]
    brief += ['','After posting, compare 3-second retention, completion, shares, profile visits,',
              'qualified WhatsApp enquiries and booked consultations. No guaranteed virality.']
    (OUT/'WEEKLY_HOOK_BRIEF.md').write_text('\n'.join(brief)+'\n')
    (OUT/'SOCIAL_CAPTIONS.txt').write_text(
      '\n\n'.join(v['id']+'\n'+v['caption'] for v in DB['versions']))
    (OUT/'RIGHTS_AND_SOURCES.md').write_text(
      '# Real filmed Pexels stock clips\n\n'+
      '\n'.join(f"- {k}: {a['source_page']}" for k,a in DB['assets'].items())+
      '\n\nCommercial license: https://www.pexels.com/license/\n'+
      'Illustrative actors only; never imply they are clients or endorse Ecomtik.\n')

def preview(videos):
    thumbs=[]
    for idx,path in enumerate(videos):
        image=OUT/f"thumbnail_{idx}.png"
        cmd([FFMPEG,'-hide_banner','-loglevel','error','-y','-ss','1.2',
             '-i',path,'-vframes','1',image])
        thumbs.append(Image.open(image).convert('RGB').resize((360,640)))
    sheet=Image.new('RGB',(1080,640),NAVY)
    for i,img in enumerate(thumbs):sheet.paste(img,(360*i,0))
    sheet.save(OUT/'ECOMTIK_HOOK_VIDEOS_PREVIEW.jpg',quality=88)

if __name__=='__main__':
    parser=argparse.ArgumentParser()
    parser.add_argument('mode',choices=['validate','plan','render'],
                        nargs='?',default='validate')
    mode=parser.parse_args().mode
    validate()
    plan()
    if mode=='render':
        videos=[render(v) for v in DB['versions']]
        preview(videos)
        (OUT/'render_receipt.json').write_text(json.dumps({
          'videos':[{'id':v['id'],'filename':p.name,'bytes':p.stat().st_size}
                    for v,p in zip(DB['versions'],videos)],
          'published_to_buffer':False},indent=2))
