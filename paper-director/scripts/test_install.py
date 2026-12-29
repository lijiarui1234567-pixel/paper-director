"""Check browser, renderer, soundtrack and subtitle-only rejection on local test data."""
import json, subprocess, sys, tempfile
from pathlib import Path
import imageio_ffmpeg as ff
from cues import events
def main():
    with tempfile.TemporaryDirectory() as tmp:
        folder=Path(tmp)
        source=folder/'sample.mp4'
        plan=folder/'example.json'
        result=folder/'animated.mp4'
        subprocess.run([ff.get_ffmpeg_exe(),'-loglevel','error','-f','lavfi','-i','color=c=0x214641:s=640x360:r=24:d=4','-c:v','libx264',str(source)],check=True)
        data={'scenes':[dict(start=0,end=2,person='off',art='compare',reason='contrast',title='学习方式',items=[dict(label='旁听',at=.25,icon='cross'),dict(label='动手做',at=.83,icon='tick')]),dict(start=2,end=4,person='off',art='flow',reason='order',title='学习步骤',items=[dict(at=2.25,label='提出问题'),dict(at=2.85,label='动手验证')])]}
        plan.write_text(json.dumps(data),encoding='utf-8')
        subprocess.run([sys.executable,'-B',str(Path(__file__).with_name('compose.py')),str(source),str(plan),str(result)],check=True)
        frames=ff.read_frames(str(result));meta=next(frames)
        if not meta['audio_codec']:raise RuntimeError('Missing SFX')
        picks=[raw for i,raw in enumerate(frames) if i in (1,35,83)]
        if len(set(picks))!=3:raise RuntimeError('Missing motion')
        try:events({'scenes':[dict(art='clean',start=0,end=4)]})
        except ValueError:pass
        else:raise RuntimeError('Caption-only plan passed')
        print('PASS: compare, flow, audio track and rejection of clean-only plan')
if __name__=='__main__':main()
