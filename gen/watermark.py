"""Stamp the FABRITURE wordmark into the corner of the full-size work photos (docs/img/works/oNN-*.jpg, not the -s thumbs).
Each photo is stamped once: done names are kept in gen/watermarked.json. A replaced photo: delete its name there and run again.
Clean copies of the first 163 photos: commit d28c909. Run: python3 gen/watermark.py"""
import glob, json, os
from PIL import Image, ImageFilter
G = os.path.dirname(os.path.abspath(__file__)); W = os.path.join(G, '..', 'docs', 'img', 'works'); L = os.path.join(G, 'watermarked.json')
done = json.load(open(L)) if os.path.exists(L) else []
mark = Image.open(os.path.join(G, 'static', 'watermark.png')).getchannel('A')
for f in sorted(glob.glob(os.path.join(W, '*.jpg'))):
    n = os.path.basename(f)
    if n.endswith('-s.jpg') or n in done: continue
    im = Image.open(f).convert('RGB'); s = min(im.size); w = round(s * .2); m = mark.resize((w, round(w * mark.height / mark.width)), Image.LANCZOS); pad = round(s * .03)
    at = (im.width - w - pad, im.height - m.height - pad)
    a = Image.new('L', im.size); a.paste(m, at)
    im.paste((20, 16, 12), mask=a.filter(ImageFilter.GaussianBlur(s * .005)).point(lambda v: int(v * .55)))   # soft shadow keeps it readable on white fronts
    im.paste((255, 255, 255), mask=a.point(lambda v: int(v * .8)))
    im.save(f, quality=88, optimize=True, progressive=True); done.append(n)
json.dump(sorted(done), open(L, 'w'), indent=0); print(len(done), 'photos stamped')
