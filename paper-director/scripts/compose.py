"""Compose an edited video with a project-specific timeline and Canvas artwork."""
import argparse, base64, io, json, math, os, subprocess, tempfile
from pathlib import Path
import imageio_ffmpeg as ff
from cues import events, mix
from PIL import Image
from playwright.sync_api import sync_playwright

def require(ok, msg):
    if not ok:
        raise ValueError(msg)

def validate(plan, duration, fps):
    end = 0
    for i,s in enumerate(plan['scenes']):
        tag = f'scene {i+1}'
        require(abs(s['start']-end)<0.001 and s['end']>end, tag+' gap, overlap or invalid end')
        end=s['end']
        require(s.get('reason') and s.get('art'),tag+' needs reason and art')
        m=s['person']
        require(m in ['full','inset','off','custom'],tag+' invalid person')
        if m=='inset':
            x,y,d=s['box']
            require(0<d<=1 and d/2<=x<=1-d/2 and 0<y<1,tag+' invalid box')
            last=-1
            for t,u,v,r in s['focus']:
                require(last<t and 0<=u<=1 and 0<=v<=1 and 0<r<=1,tag+' invalid focus')
                last=t
            require(last>=0,tag+' needs focus keys')
    require(abs(end-duration)<=max(.06,1/fps),f'timeline ends at {end}, media ends at {duration}')
    if all(s['person']=='inset' for s in plan['scenes']) and not plan.get('continuousInsetReason'):
        raise ValueError('Explain continuous inset or reconsider full and off scenes')

def main():
    p=argparse.ArgumentParser()
    for name in ['source','plan','output']:
        p.add_argument(name,type=Path)
    p.add_argument('--width',type=int)
    p.add_argument('--mix',type=Path,help='Complete replacement audio including speech')
    p.add_argument('--no-sfx',action='store_true')
    a=p.parse_args()
    a.art=Path(__file__).with_name('motion.js')
    require(not a.output.exists(),'Use a fresh output path')
    plan=json.loads(a.plan.read_text(encoding='utf-8-sig'))
    probe=ff.read_frames(str(a.source))
    meta=next(probe);probe.close()
    w,h=meta['size']
    if meta.get('rotate',0)%180: w,h=h,w
    W=a.width or w
    H=round(W*h/w/2)*2
    fps=meta['fps']
    require(W>0 and W%2==0 and fps>0,'Use even width and constant frame rate')
    validate(plan,meta['duration'],fps)
    cues=events(plan)
    print('Planned cues:',len(cues))
    engine=(Path(__file__).parent/'stage.js').read_text(encoding='utf-8')
    cmd=[ff.get_ffmpeg_exe(),'-v','error','-n','-f','image2pipe','-framerate',str(fps),'-i','pipe:0','-i',str(a.mix or a.source),'-map','0:v','-map','1:a:0?' if not a.mix else '1:a:0','-c:v','libx264','-preset','veryfast','-crf','16','-pix_fmt','yuv420p','-c:a','aac','-b:a','192k','-movflags','+faststart']
    with tempfile.TemporaryDirectory(dir=a.output.parent) as tmp, sync_playwright() as pw:
        out=Path(tmp)/'composite.mp4'
        if not a.no_sfx and not a.mix:
            cmd[cmd.index(str(a.source))]=str(mix(cues,a.source,bool(meta.get('audio_codec')),meta['duration'],Path(tmp)/'mix.wav'))
        for channel in dict.fromkeys([os.getenv('PAPER_BROWSER','chrome') or None,'msedge',None]):
            try:
                browser=pw.chromium.launch(channel=channel)
                break
            except Exception:
                if channel is None: raise

        page=browser.new_page()
        page.set_content('<canvas></canvas>')
        page.add_script_tag(content=engine)
        page.add_script_tag(content=a.art.read_text(encoding='utf-8-sig'))
        page.evaluate('p=>setup(p)',[plan,W,H])
        frames=ff.read_frames(str(a.source),output_params=['-vf',f'scale={W}:{H}','-r',str(fps)])
        next(frames)
        n=0
        try:
            with subprocess.Popen(cmd+[str(out)],stdin=subprocess.PIPE) as proc:
                for raw in frames:
                    buf=io.BytesIO()
                    Image.frombytes('RGB',(W,H),raw).save(buf,'JPEG',quality=96)
                    data=page.evaluate('p=>paint(p)',[n/fps,base64.b64encode(buf.getvalue()).decode()])
                    proc.stdin.write(base64.b64decode(data))
                    n+=1
                proc.stdin.close()
                require(proc.wait()==0,'Video encode failed')
        finally:
            frames.close()
        require(n and abs(n/fps-meta['duration'])<max(.12,2/fps),'Check source duration and frame rate')
        out.rename(a.output)
        print(f'{n} frames, {W}x{H}, {n/fps:.3f}s, {len(plan["scenes"])} scenes')
if __name__=='__main__':
    main()
