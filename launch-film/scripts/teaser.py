"""Render a five-second silent comparison in a square, wide or vertical frame."""
import argparse
import json
import math
from functools import lru_cache
from pathlib import Path

from PIL import Image, ImageColor, ImageDraw, ImageFont

DEFAULT = Path(__file__).resolve().parents[1] / 'assets' / 'teaser.json'


def ease(x):
    return 1 - (1 - max(0., min(1., x))) ** 3


def compose(data, size, face):
    w, h = size
    unit = min(size)
    ink, paper, accent = [data[key] for key in ('ink', 'paper', 'accent')]
    stroke = max(1, round(unit / 520))
    center = w / 2
    # Keep the same optical axis for the two states, even with unequal text.
    spread = min(w * .85, unit * 1.41)
    left, right = center - spread / 2, center + spread / 2

    @lru_cache(maxsize=120)
    def font(px):
        return ImageFont.truetype(face, px) if face else ImageFont.load_default(size=px)

    @lru_cache(maxsize=100)
    def fitted(strings, nominal, width):
        px = round(unit * nominal)
        while px >= unit * .028:
            f = font(px)
            if all(f.getlength(s) <= width for s in strings):
                return f
            px -= 1
        raise ValueError('Shorten the copy for this frame: ' + max(strings, key=len))

    def label(draw, text, y, scale, color, *, x=center, align='mm', width=spread,
              match=(), bold=False):
        f = fitted(match or (text,), scale, width)
        weight = max(1, round(f.size * .016)) if bold else 0
        draw.text((round(x), round(y)), text, fill=color, font=f, anchor=align,
                  stroke_width=weight, stroke_fill=color)

    def frame(t):
        # A direct contrast cut lands as the new digits come into the selection.
        second = t >= .92
        bg, fg = (ink, paper) if second else (paper, ink)
        if 1.7 <= t < 2.5:
            bg, fg = accent, ink
        im = Image.new('RGB', size, bg)
        d = ImageDraw.Draw(im)
        if t < 1.7:
            state = data['after' if second else 'before']
            # One continuous roll across the palette cut. Both labels move
            # in the same direction, exactly one selected row apart.
            p = max(0., min(1., (t - .73) / .38))
            roll = p * p * (3 - 2 * p)
            top, bottom = h / 2 - .15 * unit, h / 2 + .15 * unit
            rule = tuple(round(a * .86 + b * .14) for a, b in
                         zip(ImageColor.getrgb(bg), ImageColor.getrgb(fg)))
            for x in (left, right):
                d.line((x, 0, x, h), fill=rule, width=stroke)
            for y in (top - .17 * unit, top, bottom, bottom + .105 * unit):
                d.line((0, y, w, y), fill=rule, width=stroke)
            label(d, data['tag'], top - .225 * unit, .034, fg, x=right, align='rm',
                  width=spread * .45)
            label(d, state['title'], top - .09 * unit, .075, fg,
                  width=spread * .93, bold=True)
            # The selection stays still. Only the value rolls through its mask.
            band = Image.new('RGB', (w, round(bottom - top)), bg)
            values = tuple(data[key]['value'] for key in ('before', 'after'))
            for row, value in enumerate(values):
                y = band.height * (.5 + row - roll)
                label(ImageDraw.Draw(band), value, y, .203, fg,
                      width=spread * .88, match=values, bold=True)
            im.paste(band, (0, round(top)))
            d.rectangle((left, top, right, bottom), outline=accent, width=2 * stroke)
            r = round(unit * .011)
            d.rectangle((right-r, bottom-r, right+r, bottom+r), fill=accent)
            label(d, state['source'], bottom + .054 * unit, .041, fg, width=spread * .94)
            if second:
                x = left + .1 * spread
                d.line((x, bottom - .038*unit, x + .8*spread*ease((t-1.12)/.34),
                        bottom - .046*unit), fill=accent, width=3*stroke)
        elif t < 2.5:
            p = ease((t - 1.7) / .22)
            label(d, data['question'], h/2 + unit*.068*(1-p), .122, fg, bold=True)
            # A closing aperture leads into the mark on the end card.
            if t > 2.29:
                r = .51 * math.hypot(w, h) * ease((t-2.29)/.21)
                d.ellipse((center-r,h/2-r,center+r,h/2+r),fill=ink)
        else:
            k = ease((t-2.5)/.37)
            for i in range(24):
                a = (i / 12 + .32*(1-k)) * math.pi
                offsets = [(.045+.12*(1-k))*unit, (.095+.17*(1-k))*unit]
                points = [(center + math.cos(a)*r, h/2 - unit*.17 + math.sin(a)*r)
                          for r in offsets]
                d.line(points, fill=accent, width=3*stroke)
            label(d, data['product'], h/2 + (.035 + .055*(1-k))*unit, .106,
                  paper, bold=True)
            if t >= 2.85:
                p = ease((t-2.85)/.29)
                label(d, data['action'], h/2 + (.17 + .06*(1-p))*unit, .061, accent)
        return im

    return frame


def main():
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument('output', type=Path, help='new .mp4 or preview .gif')
    cli.add_argument('--brief', type=Path, default=DEFAULT)
    cli.add_argument('--size', default='1080x1080')
    cli.add_argument('--font', help='local TTF or OTF with glyphs for your copy')
    args = cli.parse_args()
    dst = args.output
    if dst.exists() or dst.suffix.lower() not in ('.gif', '.mp4'):
        cli.error('Choose a new .mp4 or .gif path')
    try:
        w, h = [int(i) for i in args.size.lower().split('x')]
        if min(w, h) < 240 or max(w, h) > 4096 or w % 2 or h % 2:
            raise ValueError('Use even dimensions between 240 and 4096')
        data = json.loads(args.brief.read_text(encoding='utf-8'))
        render = compose(data, (w, h), args.font)
        for t in (0, 1.4, 2, 4):
            render(t)  # Validate both states, copy lengths and font before writing.
    except (KeyError, TypeError, ValueError, OSError) as e:
        cli.error(str(e))
    if dst.suffix.lower() == '.gif':
        if w * h > 960 * 540:
            cli.error('Use --size 480x480 or another small preview size for GIF')
        # Repeat once, then settle on the action.
        render(0).save(dst, save_all=True, duration=100, optimize=True, loop=1,
                       append_images=[render(i / 10) for i in range(1, 50)])
    else:
        import av
        with av.open(str(dst), 'w', options={'movflags': '+faststart'}) as out:
            video = out.add_stream('libx264', rate=30)
            video.width, video.height, video.pix_fmt = w, h, 'yuv420p'
            video.options = {'crf': '16', 'preset': 'fast'}
            for i in range(150):
                frame = av.VideoFrame.from_image(render(i / 30))
                frame.pts = i
                for packet in video.encode(frame):
                    out.mux(packet)
            for packet in video.encode():
                out.mux(packet)


if __name__ == '__main__':
    main()
