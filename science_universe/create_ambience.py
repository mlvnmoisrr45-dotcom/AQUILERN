import math, random, wave, struct, os
OUT="output/science-universe"
os.makedirs(OUT,exist_ok=True)
rate=48000
duration=20
random.seed(41)
# A restrained designed ambience: soft fluid movement, airy microscopic room tone,
# and occasional tiny bubbles. No speech, melody, rhythm, or music.
n=rate*duration
noise=0.0
samples=[]
for i in range(n):
    t=i/rate
    white=random.uniform(-1,1)
    noise=noise*.992+white*.008
    bed=(0.018*math.sin(2*math.pi*47*t)+0.012*math.sin(2*math.pi*71*t+0.7)
         +0.010*math.sin(2*math.pi*(0.18*t+0.03)*t*2*math.pi))
    swell=(0.5+0.5*math.sin(2*math.pi*t/7.5))**3
    s=bed+noise*0.055*swell
    # Sparse soft bubble-like transients, deliberately quiet.
    for center in (3.4,8.8,14.2,18.1):
        dt=t-center
        if 0 <= dt < .22:
            s += .035*math.sin(2*math.pi*95*dt)*math.exp(-dt*19)
    fade=min(1,t/1.2,(duration-t)/1.5)
    samples.append(max(-1,min(1,s*max(0,fade))))
path=os.path.join(OUT,"cell_ambience.wav")
with wave.open(path,"wb") as w:
    w.setnchannels(2); w.setsampwidth(2); w.setframerate(rate)
    frames=bytearray()
    for i,s in enumerate(samples):
        left=int(s*32767)
        right=int(s*32767*.96)
        frames.extend(struct.pack("<hh",left,right))
    w.writeframes(frames)
print("Created natural-style ambience:",path)
