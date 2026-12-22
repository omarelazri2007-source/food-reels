"""Contact sheets of candidate videos, to choose by eye."""
import json, subprocess, io, concurrent.futures as cf
from PIL import Image, ImageDraw, ImageFont
C = json.load(open("pick/cand.json"))
def get(c):
    u = f"https://cdn.pixabay.com/video/{c[1]}_tiny.jpg"
    r = subprocess.run(["curl", "-fsSL", "--retry", "3", "-A", "Mozilla/5.0", u], capture_output=True)
    try: return c, Image.open(io.BytesIO(r.stdout)).convert("RGB")
    except Exception: return c, None
with cf.ThreadPoolExecutor(6) as p: R = list(p.map(get, C))
print("missing", [c[0] for c, i in R if i is None])
R = [x for x in R if x[1]]
f = ImageFont.load_default(size=20)
for n in range(0, len(R), 63):
    S = Image.new("RGB", (9 * 206, 7 * 172), "white"); d = ImageDraw.Draw(S)
    for j, (c, im) in enumerate(R[n:n + 63]):
        im.thumbnail((202, 144)); x, y = j % 9 * 206, j // 9 * 172
        S.paste(im, (x + 2, y + 24)); d.text((x + 3, y), f"{c[0]} {c[3]}s", fill="black", font=f)
    S.save(f"sheet{n // 63}.jpg", quality=82)
