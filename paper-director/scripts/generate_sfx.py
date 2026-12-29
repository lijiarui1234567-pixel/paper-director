"""Recreate the three original, procedural paper-motion sound effects. No source samples."""
import math
import random
import struct
import wave
from pathlib import Path

RATE = 48000
def make(name, seconds, kind):
    rng = random.Random(2079 + kind)
    data = []
    last = 0.0
    for i in range(int(RATE * seconds)):
        t = i / RATE
        white = rng.uniform(-1, 1)
        last = .7 * last + .3 * white
        noise = white - last
        if kind == 0:
            env = min(1, t / .0015) * math.exp(-t * 36)
            y = env * (.27 * noise + .42 * math.sin(2 * math.pi * (155*t - 14*t*t)))
        elif kind == 1:
            env = math.sin(math.pi * min(t/seconds, 1))**2
            y = env * (.42 * noise + .24 * last)
        else:
            env = min(1, t/.001) * math.exp(-t*48)
            y = env * (.47 * noise + .18 * math.sin(2*math.pi*560*t))
        data.append(struct.pack("<h", max(-32767,min(32767,int(y*22000)))))
    dest = Path(__file__).resolve().parents[1] / 'assets' / (name + '.wav')
    with wave.open(str(dest), 'wb') as f:
        f.setparams((1, 2, RATE, 0, 'NONE', 'NONE'))
        f.writeframes(b''.join(data))
if __name__ == '__main__':
    make('tap', .22, 0)
    make('slide', .42, 1)
    make('snap', .24, 2)
