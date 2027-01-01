"""Cut the Blender frame sequence into one 1080x1920 clip per scene (for s.clip)."""
import json, subprocess, os, sys
HERE = os.path.dirname(os.path.abspath(__file__))
TL = json.load(open(os.path.join(HERE, 'build/timeline.json')))
FPS = 24
FR = os.path.join(HERE, 'out3d/frames')
os.makedirs(os.path.join(HERE, 'assets/clips'), exist_ok=True)
for s in TL['scenes']:
    a = int(round(s['start'] * FPS)) + 1
    n = int(round(s['dur'] * FPS))
    out = os.path.join(HERE, f"assets/clips/{s['id']}.mp4")
    subprocess.run(['ffmpeg', '-y', '-v', 'error', '-framerate', str(FPS), '-start_number', str(a), '-i', os.path.join(FR, '%05d.png'),
                    '-frames:v', str(n), '-vf', "format=gbrp,split[a][b];[b]curves=all='0/0 0.72/0 1/1',gblur=sigma=14[bl];[a][bl]blend=all_mode=screen:all_opacity=0.3,colorbalance=rs=-0.04:bs=0.05:rh=0.05:bh=-0.04,eq=contrast=1.05:saturation=1.1:brightness=0.025,vignette=PI/9,format=yuv420p,scale=1080:1920:flags=lanczos", '-c:v', 'libx264', '-preset', 'veryfast',
                    '-crf', '17', out], check=True)
    print(s['id'], a, n)
