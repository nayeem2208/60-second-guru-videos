import os, shutil, json
FR = 'out3d/frames'
n = int(round(json.load(open('build/timeline.json'))['duration'] * 24)) + 1
last = None
for i in range(1, n + 1):
    p = f'{FR}/{i:05d}.png'
    if os.path.exists(p):
        last = p
    elif last:
        shutil.copy(last, p)
print('filled to', n)
