"""python sheet.py <video> <out.jpg> t0 t1 step [cols] [width] — labelled contact sheet."""
import subprocess, sys, io
from PIL import Image, ImageDraw, ImageFont
src, out, t0, t1, step = sys.argv[1], sys.argv[2], float(sys.argv[3]), float(sys.argv[4]), float(sys.argv[5])
cols = int(sys.argv[6]) if len(sys.argv) > 6 else 4
w = int(sys.argv[7]) if len(sys.argv) > 7 else 640
ts, t = [], t0
while t <= t1 + 1e-6: ts.append(round(t, 3)); t += step
ims = []
font = ImageFont.truetype('arial.ttf', 26)
for t in ts:
    png = subprocess.run(['ffmpeg', '-v', 'error', '-ss', str(t), '-i', src, '-frames:v', '1', '-vf', 'scale=%d:-1' % w, '-f', 'image2pipe', '-vcodec', 'png', '-'], capture_output=True).stdout
    im = Image.open(io.BytesIO(png)).convert('RGB')
    d = ImageDraw.Draw(im); d.rectangle([0, 0, 110, 32], fill='white'); d.text((5, 2), '%.2f' % t, fill='red', font=font)
    ims.append(im)
W, H = ims[0].size
rows = (len(ims) + cols - 1) // cols
sh = Image.new('RGB', (W * cols, H * rows), 'black')
for i, im in enumerate(ims): sh.paste(im, ((i % cols) * W, (i // cols) * H))
sh.save(out, quality=85)
print(out, len(ims))
