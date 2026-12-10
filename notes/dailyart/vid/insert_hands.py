# Replace short segments of a Daily art render with full-screen "real hand painting" Flow clips (cross-dissolve in/out)
# usage: python3 insert_hands.py in.mp4 out.mp4 T1:clip1.webm T2:clip2.webm ...
import sys, subprocess, numpy as np, cv2
src, dst = sys.argv[1], sys.argv[2]
ins = [(float(a.split(':')[0]), a.split(':')[1]) for a in sys.argv[3:]]
W, H, FPS, XF = 1920, 1080, 30, 0.45
def load(p):
    c = cv2.VideoCapture(p); fr = []
    while True:
        ok, f = c.read()
        if not ok: break
        h, w = f.shape[:2]; z = 1.045                      # slight zoom hides the tiny corner mark
        cw, ch = int(w / z), int(h / z); x0, y0 = (w - cw) // 2, (h - ch) // 2
        fr.append(cv2.resize(f[y0:y0 + ch, x0:x0 + cw], (W, H), interpolation=cv2.INTER_CUBIC))
    return fr
clips = [(t, load(p)) for t, p in ins]
cap = cv2.VideoCapture(src)
p = subprocess.Popen(['ffmpeg', '-y', '-loglevel', 'error', '-f', 'rawvideo', '-pix_fmt', 'bgr24', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-',
                      '-c:v', 'libx264', '-preset', 'veryfast', '-crf', '17', '-pix_fmt', 'yuv420p', dst], stdin=subprocess.PIPE)
i = 0
while True:
    ok, f = cap.read()
    if not ok: break
    t = i / FPS
    for t0, fr in clips:
        d = len(fr) / FPS
        if t0 <= t < t0 + d:
            c = fr[min(int((t - t0) * FPS), len(fr) - 1)]
            a = min(1.0, (t - t0) / XF, (t0 + d - t) / XF)
            f = cv2.addWeighted(c, a, f, 1 - a, 0)
    p.stdin.write(f.tobytes()); i += 1
p.stdin.close(); p.wait(); print('frames', i)
