"""Labels the pictures from fusion_frames.py and turns them into animations.

    python docs/mechanisms/make_gifs.py [folder with the frames]

Needs Pillow.
"""

import json
import sys
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

HERE = Path(__file__).parent
WIDTH = 720                 # of the finished animation
STEP, PAUSE = 70, 1100      # ms per picture, ms at both ends


def projector(eye, target, size, width, height):
    """Parallel view: point of the design (mm) -> pixel."""
    sub = lambda a, b: [x - y for x, y in zip(a, b)]
    dot = lambda a, b: sum(x * y for x, y in zip(a, b))
    cross = lambda a, b: [a[1] * b[2] - a[2] * b[1], a[2] * b[0] - a[0] * b[2], a[0] * b[1] - a[1] * b[0]]
    unit = lambda a: [x / dot(a, a) ** 0.5 for x in a]
    forward = unit(sub(target, eye))
    right = unit(cross(forward, [0, 0, 1]))
    up = cross(right, forward)
    scale = height / size
    return lambda p: (width / 2 + dot(sub(p, target), right) * scale, height / 2 - dot(sub(p, target), up) * scale)


def label(picture, info, frame):
    draw, font = ImageDraw.Draw(picture), ImageFont.load_default(22)
    to_pixel = projector(info["eye"], info["target"], info["size"], *picture.size)
    for text, (x, y) in info["text"].items():
        px, py = to_pixel(info["anchors"][frame][text])
        draw.line((x, y, px, py), fill="#1565c0", width=2)
        draw.ellipse((px - 5, py - 5, px + 5, py + 5), fill="#1565c0", outline="white")
    for text, (x, y) in info["text"].items():
        box = draw.textbbox((x, y), text, font=font, anchor="mm")
        draw.rounded_rectangle((box[0] - 7, box[1] - 5, box[2] + 7, box[3] + 6), 5, fill="white", outline="#1565c0", width=2)
        draw.text((x, y), text, font=font, anchor="mm", fill="#222")


def pictures(folder):
    info = json.loads((folder / "labels.json").read_text(encoding="utf-8"))
    for i, path in enumerate(sorted(folder.glob("*.png"))):
        source = Image.open(path).convert("RGBA")
        picture = Image.new("RGB", source.size, "white")
        picture.paste(source, mask=source)
        label(picture, info, i)
        yield picture.resize((WIDTH, WIDTH * source.height // source.width), Image.LANCZOS)


def make(folder, target):
    frames = list(pictures(folder))
    palette = frames[0].quantize(96, dither=Image.Dither.NONE)
    frames = [f.quantize(palette=palette, dither=Image.Dither.NONE) for f in frames]
    there_and_back = frames + frames[-2:0:-1]
    times = [STEP] * len(there_and_back)
    times[0] = times[len(frames) - 1] = PAUSE
    there_and_back[0].save(target, save_all=True, append_images=there_and_back[1:], duration=times, loop=0, optimize=True)
    print(target.name, len(there_and_back), "pictures", target.stat().st_size // 1024, "KB")


if __name__ == "__main__":
    source = Path(sys.argv[1]) if len(sys.argv) > 1 else HERE / "frames"
    for folder in sorted(p for p in source.iterdir() if p.is_dir()):
        make(folder, HERE / f"{folder.name}.gif")
