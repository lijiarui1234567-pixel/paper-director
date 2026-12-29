from pathlib import Path
import subprocess, wave, array, sys, math
import imageio_ffmpeg as ff

def events(plan):
    cues=[]
    for s in plan['scenes']:
        a=s['art'];t=s['start'];end=s['end']
        if a in ('clean','push'): continue
        if not s.get('title','').strip() or end-t<.35: raise ValueError('Missing title or shot too short at '+str(t))
        if a in ('title','stamp'):
            if s['person']!='full': raise ValueError('title and stamp require full')
            cues.append((t,'snap' if a=='stamp' else 'tap'))
            if s.get('detail'): cues.append((t+s.get('delay',.32),'tap'))
        elif a in ('checklist','compare','flow'):
            if s['person'] not in ('off','inset') or not s.get('items'): raise ValueError('Need off/inset and items')
            if a=='compare' and len(s['items'])!=2: raise ValueError('Comparison needs two sides')
            cues.append((t,'slide'))
            last=t-.01
            for it in s['items']:
                at=it['at']
                if not last<at<end-.15 or not it['label']: raise ValueError('Check item times at '+str(t))
                last=at
                cues.append((at,'tap'))
                if 'check' in it:
                    if not at<=it['check']<end-.1: raise ValueError('Invalid check time')
                    cues.append((it['check'],'snap'))
            if s.get('summary'): cues.append((s['summary']['at'],'snap'))
        else: raise ValueError('Unknown art '+a)
    if not cues: raise ValueError('No motion graphics. Add a relevant scene before exporting.')
    return cues

def mix(cues,source,has_voice,duration,target):
    rate=48000
    track=array.array('h',[0])*round(duration*rate)
    for key in set(k for _,k in cues):
        path=Path(__file__).resolve().parents[1]/'assets'/(key+'.wav')
        raw=subprocess.check_output([ff.get_ffmpeg_exe(),'-v','error','-i',str(path),'-ar',str(rate),'-ac','1','-f','s16le','-'])
        samples=array.array('h',raw)
        if sys.byteorder!='little': samples.byteswap()
        gain=(3900 if has_voice else 12000)/max(1,max(map(abs,samples)))
        for t,k in cues:
            if k!=key: continue
            start=round(t*rate)
            if not 0<=start<len(track): raise ValueError('Cue outside timeline')
            for j,v in enumerate(samples[:len(track)-start]):
                track[start+j]=max(-32767,min(32767,track[start+j]+round(v*gain)))
    if sys.byteorder!='little': track.byteswap()
    bed=target.with_name('effects.wav')
    with wave.open(str(bed),'wb') as w:
        w.setparams((1,2,rate,0,'NONE','NONE'));w.writeframes(track.tobytes())
    if not has_voice:return bed
    subprocess.run([ff.get_ffmpeg_exe(),'-v','error','-i',str(source),'-i',str(bed),'-filter_complex','[0:a:0][1:a]amix=inputs=2:normalize=0,alimiter=limit=0.93:level=0:latency=1','-t',str(duration),str(target)],check=True)
    return target
