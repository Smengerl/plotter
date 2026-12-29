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
STEP, PAUSE = 70, 1600      # ms per picture, ms at both ends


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
        px, py = to_pixel(info["frames"][frame]["anchors"][text])
        draw.line((x, y, px, py), fill="#1565c0", width=2)
        draw.ellipse((px - 5, py - 5, px + 5, py + 5), fill="#1565c0", outline="white")
    for text, (x, y) in info["text"].items():
        box = draw.textbbox((x, y), text, font=font, anchor="mm")
        draw.rounded_rectangle((box[0] - 7, box[1] - 5, box[2] + 7, box[3] + 6), 5, fill="white", outline="#1565c0", width=2)
        draw.text((x, y), text, font=font, anchor="mm", fill="#222")
    for x, y in map(to_pixel, info["frames"][frame].get("arrows", [])):     # hands that press from above
        draw.polygon([(x, y - 4), (x - 20, y - 34), (x - 8, y - 34), (x - 8, y - 80), (x + 8, y - 80), (x + 8, y - 34), (x + 20, y - 34)], fill="#ef6c00", outline="white")
        draw.text((x, y - 94), "press", font=font, anchor="mm", fill="#ef6c00", stroke_width=3, stroke_fill="white")
    caption = info["frames"][frame].get("caption")
    if caption:
        draw.rectangle((0, picture.height - 44, picture.width, picture.height), fill="#1565c0")
        draw.text((picture.width / 2, picture.height - 22), caption, font=ImageFont.load_default(25), anchor="mm", fill="white")


def pictures(folder, info):
    for i, path in enumerate(sorted(folder.glob("*.png"))):
        source = Image.open(path).convert("RGBA")
        picture = Image.new("RGB", source.size, "white")
        picture.paste(source, mask=source)
        label(picture, info, i)
        yield picture.resize((WIDTH, WIDTH * source.height // source.width), Image.LANCZOS)


def read(folder):
    info = json.loads((folder / "labels.json").read_text(encoding="utf-8"))
    return info, list(pictures(folder, info))


def below(top, side):
    """Side view under the picture, without its empty edges. The caption moves to the bottom."""
    sixth, bar = side.height // 6, 33
    both = Image.new("RGB", (WIDTH, top.height + 4 * sixth), "white")
    both.paste(top.crop((0, 0, WIDTH, top.height - bar)))
    both.paste(side.crop((0, sixth, WIDTH, 5 * sixth)), (0, top.height - bar))
    both.paste(top.crop((0, top.height - bar, WIDTH, top.height)), (0, both.height - bar))
    ImageDraw.Draw(both).line((0, top.height - bar, WIDTH, top.height - bar), fill="#1565c0", width=2)
    return both


def make(folder, target):
    info, frames = read(folder)
    side = folder.with_name(folder.name + "_side")
    if side.is_dir():
        frames = [below(a, b) for a, b in zip(frames, read(side)[1])]
    pauses = [f.get("pause", i in (0, len(frames) - 1)) for i, f in enumerate(info["frames"])]
    both = Image.new("RGB", (WIDTH, 2 * frames[0].height + 80), "#ef6c00")      # keep the orange of arrows and mark
    both.paste(frames[0])
    both.paste(frames[-1], (0, frames[0].height))
    palette = both.quantize(64, dither=Image.Dither.NONE)
    frames = [f.quantize(palette=palette, dither=Image.Dither.NONE) for f in frames]
    there_and_back = frames + frames[-2:0:-1]
    times = [PAUSE if p else STEP for p in pauses + pauses[-2:0:-1]]
    there_and_back[0].save(target, save_all=True, append_images=there_and_back[1:], duration=times, loop=0, optimize=True)
    print(target.name, len(there_and_back), "pictures", target.stat().st_size // 1024, "KB")


if __name__ == "__main__":
    source = Path(sys.argv[1]) if len(sys.argv) > 1 else HERE / "frames"
    for folder in sorted(p for p in source.iterdir() if p.is_dir() and not p.name.endswith("_side")):
        make(folder, HERE / f"{folder.name}.gif")
