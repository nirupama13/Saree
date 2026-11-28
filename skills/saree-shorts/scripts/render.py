#!/usr/bin/env python3
"""Create a full-frame branded product Short without editing source files."""
import argparse
import re
import subprocess
import tempfile
from pathlib import Path

import imageio_ffmpeg
from PIL import Image, ImageDraw, ImageFont, ImageOps

FFMPEG = imageio_ffmpeg.get_ffmpeg_exe()
ASSETS = Path(__file__).resolve().parent.parent / 'assets'


def run(args):
    subprocess.run(args, check=True)


def key(path):
    return [int(part) if part.isdigit() else part.lower() for part in re.split(r'(\d+)', path.name)]


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('folder', type=Path)
    p.add_argument('output', type=Path)
    p.add_argument('--price', type=int, required=True)
    p.add_argument('--seconds', type=float, default=2)
    p.add_argument('--static-indices', default='', help='Comma-separated 1-based image indices')
    p.add_argument('--focus', default='', help='Static image positions, e.g. 26:0.75,31:0.5')
    p.add_argument('--cover-bottom', default='', help='Image indices whose bottom text must be covered')
    args = p.parse_args()
    if args.seconds <= 0 or args.price <= 0:
        p.error('Price and duration must be positive')
    photos = sorted((x for x in args.folder.iterdir() if x.suffix.lower() in {'.jpg', '.jpeg', '.png'}), key=key)
    if not photos:
        p.error('No images found')
    static = {int(x) for x in args.static_indices.split(',') if x.strip()}
    focused = {int(a): float(b) for a, b in (item.split(':') for item in args.focus.split(',') if item)}
    if any(v < 0 or v > 1 for v in focused.values()):
        p.error('Focus positions must be between 0 and 1')
    cover_bottom = {int(x) for x in args.cover_bottom.split(',') if x.strip()}
    args.output.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(prefix='saree-shorts-') as tmp:
        work = Path(tmp)
        tag = Image.new('RGBA', (308, 145))
        draw = ImageDraw.Draw(tag)
        draw.polygon([(0, 72), (64, 3), (305, 3), (305, 142), (64, 142)], fill='#ed101f')
        draw.ellipse((21, 58, 47, 84), fill=(0, 0, 0, 0), outline='white', width=3)
        font = ImageFont.truetype('/System/Library/Fonts/Kohinoor.ttc', 66, index=1)
        draw.text((181, 72), f'₹{args.price:,}', font=font, fill='white', anchor='mm')
        tag.save(work / 'price-tag.png')
        overlay = Image.new('RGBA', (1080, 1920))
        overlay.alpha_composite(Image.open(ASSETS / 'logo.png').convert('RGBA'), (30, 30))
        overlay.save(work / 'overlay.png')
        segments = []
        for i, path in enumerate(photos):
            with Image.open(path) as opened:
                photo = ImageOps.exif_transpose(opened).convert('RGB')
            if i + 1 in static or i + 1 in focused:
                photo = ImageOps.fit(photo, (1080, 1920), Image.Resampling.LANCZOS, centering=(focused.get(i+1, 0.5), 0.5))
                crop = 'crop=1080:1920:0:0'
            else:
                scale = max(1080 / photo.width, 1920 / photo.height)
                w, h = max(1080, round(photo.width * scale)), max(1920, round(photo.height * scale))
                w += w % 2
                h += h % 2
                photo = photo.resize((w, h), Image.Resampling.LANCZOS)
                progress = f't/{args.seconds}' if i % 2 == 0 else f'1-t/{args.seconds}'
                crop = f"crop=1080:1920:x='(iw-1080)*({progress})':y='(ih-1920)*({progress})'"
            photo_path = work / f'{i:04}.jpg'
            photo.save(photo_path, quality=95)
            segment = work / f'{i:04}.mp4'
            cover = ',drawbox=x=0:y=1810:w=1080:h=110:color=0x4b0810:t=fill' if i + 1 in cover_bottom else ''
            run([FFMPEG, '-loglevel', 'error', '-y', '-loop', '1', '-framerate', '30', '-i', str(photo_path),
                 '-vf', crop + ',setsar=1' + cover, '-t', str(args.seconds), '-c:v', 'libx264', '-preset', 'ultrafast',
                 '-crf', '17', '-pix_fmt', 'yuv420p', str(segment)])
            segments.append(segment)
        manifest = work / 'segments.txt'
        manifest.write_text(''.join(f"file '{str(path).replace(chr(39), chr(39)+chr(92)+chr(39)+chr(39))}'\n" for path in segments))
        run([FFMPEG, '-loglevel', 'error', '-y', '-f', 'concat', '-safe', '0', '-i', str(manifest),
             '-loop', '1', '-framerate', '30', '-i', str(work / 'overlay.png'),
             '-loop', '1', '-framerate', '30', '-i', str(ASSETS / 'contact.png'),
             '-loop', '1', '-framerate', '30', '-i', str(work / 'price-tag.png'),
             '-filter_complex', '[0:v][1:v]overlay=0:0:shortest=1[branded];[branded][2:v]overlay=x=222:y=1320+6*sin(2*PI*t/3):shortest=1[contact];[contact][3:v]overlay=x=748+6*sin(2*PI*t/3):y=1060:shortest=1',
             '-t', str(args.seconds * len(photos)), '-c:v', 'libx264', '-preset', 'medium', '-crf', '19',
             '-pix_fmt', 'yuv420p', '-movflags', '+faststart', str(args.output)])
    print(f'Created {args.output} from {len(photos)} photos at ₹{args.price:,}.')


if __name__ == '__main__':
    main()
