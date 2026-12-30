"""Build a contact sheet and check a local film's technical properties."""
import argparse
import json
import math
import sys
from pathlib import Path

import av
from PIL import Image, ImageDraw, ImageOps


def audio_peak(frame):
    """Return normalized peak sample amplitude without allocating an ndarray."""
    fmt = frame.format.name
    specs = {"u8": ("B", 128, True), "s16": ("h", 32768, False),
             "s32": ("i", 2147483648, False), "flt": ("f", 1, False),
             "dbl": ("d", 1, False)}
    base = fmt.replace("p", "")
    if base not in specs:
        raise ValueError("unsupported decoded audio format: " + fmt)
    code, scale, unsigned = specs[base]
    samples = frame.samples * (1 if frame.format.is_planar else len(frame.layout.channels))
    peak = 0.0
    for plane in frame.planes:
        # Skip uninitialized alignment bytes beyond the decoded samples.
        values = memoryview(plane).cast("B").cast(code)[:samples]
        if values:
            zero = 128 if unsigned else 0
            peak = max(peak, abs(max(values) - zero) / scale, abs(min(values) - zero) / scale)
    return peak


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("file", type=Path)
    p.add_argument("--at", default="0,.5,1,2,3,5,8,12,16,20")
    p.add_argument("--out", type=Path, default=Path("review.jpg"))
    p.add_argument("--expect-seconds", type=float)
    p.add_argument("--expect-size", help="Expected frame size, for example 1920x1080")
    p.add_argument("--require-audio", action="store_true")
    p.add_argument("--report", type=Path, help="Write a JSON technical report")
    p.add_argument("--cuts", help="Comma-separated cut times in seconds")
    p.add_argument("--cut-out", type=Path, help="Write before, on and after frames for each requested cut")
    args = p.parse_args()
    try:
        times = sorted(set(float(x) for x in args.at.split(",") if x.strip()))
    except ValueError:
        p.error("Supply comma-separated times in seconds")
    if not args.file.is_file() or args.out.exists():
        p.error("Choose a local input file and a new output path")
    if args.report and (args.report.exists() or args.report.resolve() == args.out.resolve()):
        p.error("Choose a new report path; existing QA outputs are never overwritten")
    if any(not math.isfinite(t) or t < 0 for t in times):
        p.error("Times must be finite, nonnegative seconds")
    if args.expect_seconds is not None and (not math.isfinite(args.expect_seconds) or args.expect_seconds <= 0):
        p.error("--expect-seconds must be finite and positive")
    if (args.cuts is None) != (args.cut_out is None):
        p.error("--cuts and --cut-out must be supplied together")
    cuts = []
    if args.cuts is not None:
        try:
            cuts = sorted(set(float(x) for x in args.cuts.split(",")))
            if not cuts or any(not math.isfinite(t) or t < 0 for t in cuts):
                raise ValueError()
        except ValueError:
            p.error("--cuts must be comma-separated finite nonnegative seconds")
        if args.cut_out.exists() or args.cut_out.resolve() == args.out.resolve() or (args.report and args.cut_out.resolve() == args.report.resolve()):
            p.error("Choose a new, distinct --cut-out path")
    expected_size = None
    if args.expect_size:
        try:
            w, h = (int(x) for x in args.expect_size.lower().split("x"))
            if w <= 0 or h <= 0:
                raise ValueError()
            expected_size = (w, h)
        except ValueError:
            p.error("--expect-size must be WIDTHxHEIGHT")

    report = {"file": args.file.name, "failures": []}
    frames = []
    cut_cues = {cut: [None, None, None] for cut in cuts}
    try:
        with av.open(str(args.file)) as clip:
            if not clip.streams.video:
                raise ValueError("No video stream")
            stream = clip.streams.video[0]
            stream.thread_type = "AUTO"
            report.update(width=stream.width, height=stream.height,
                          average_rate=str(stream.average_rate) if stream.average_rate else None,
                          audio_streams=len(clip.streams.audio))
            height = min(520, max(1, round(360 * stream.height / stream.width)))

            def tile(frame):
                return ImageOps.contain(frame.to_image(), (360, height))

            first = last = None
            last_interval = 0.0
            count = 0
            pending = list(times)
            for frame in clip.decode(stream):
                if frame.time is None:
                    continue
                if first is None:
                    first = frame.time
                t = frame.time - first
                count += 1
                if pending and t + 1e-6 >= pending[0]:
                    frames.append((t, tile(frame)))
                    while pending and t + 1e-6 >= pending[0]:
                        pending.pop(0)
                if cuts:
                    cue_image = None
                    for cut, cues in cut_cues.items():
                        if t + 1e-6 < cut or cues[2] is not None:
                            continue
                        if cue_image is None:
                            cue_image = tile(frame)
                        if cues[1] is None:
                            if last is not None:
                                cues[0] = (last.time - first, tile(last))
                            cues[1] = (t, cue_image)
                        else:
                            cues[2] = (t, cue_image)
                if last is not None:
                    last_interval = frame.time - last.time
                    if last_interval <= 0:
                        raise ValueError("Non-increasing presentation timestamps")
                last = frame
            if last is None:
                raise ValueError("No timestamped video frames")
            rate = float(stream.average_rate) if stream.average_rate else 0.
            final_span = (getattr(last, "duration", 0) or 0) * float(stream.time_base)
            duration = t + (final_span or last_interval or (1 / rate if rate else 0.))
            if not frames or t > frames[-1][0] + 1e-6:
                frames.append((t, tile(last)))
            report.update(decoded_frames=count, decoded_duration_seconds=duration,
                          last_frame_seconds=last.time - first,
                          frame_duration_seconds=(float(stream.average_rate.denominator / stream.average_rate.numerator)
                                                  if stream.average_rate else None),
                          unreached_times=pending)
            report["cut_times"] = {}
            for cut, cues in cut_cues.items():
                if any(cue is None for cue in cues):
                    report["failures"].append(f"Cut {cut:g}s lacks three surrounding timestamped frames")
                report["cut_times"][str(cut)] = [cue[0] if cue else None for cue in cues]
    except Exception as exc:
        report["failures"].append("Video decode failed: " + str(exc))

    report["audio_peak"] = None
    report["audio_silent"] = None
    if report.get("audio_streams", 0):
        try:
            peak = 0.0
            with av.open(str(args.file)) as clip:
                for frame in clip.decode(*clip.streams.audio):
                    peak = max(peak, audio_peak(frame))
            report["audio_peak"] = peak
            report["audio_silent"] = peak <= 1e-7
        except Exception as exc:
            report["failures"].append("Audio decode failed: " + str(exc))
    if expected_size and (report.get("width"), report.get("height")) != expected_size:
        report["failures"].append("Frame size does not match expected " + args.expect_size)
    if args.expect_seconds is not None and report.get("decoded_duration_seconds") is not None:
        frame_dur = report.get("frame_duration_seconds") or 0
        if abs(report["decoded_duration_seconds"] - args.expect_seconds) > frame_dur + 1e-6:
            report["failures"].append("Decoded duration differs from expected by more than one frame")
    if args.require_audio and (not report.get("audio_streams") or report.get("audio_silent") is True):
        report["failures"].append("Required audio is missing or digitally silent")

    if frames:
        cols = min(len(frames), 3)
        args.out.parent.mkdir(parents=True, exist_ok=True)
        board = Image.new("RGB", (cols * 368, math.ceil(len(frames) / cols) * (height + 30)), "#222222")
        draw = ImageDraw.Draw(board)
        for i, (t, tile_image) in enumerate(frames):
            x, y = (i % cols) * 368 + 4, (i // cols) * (height + 30) + 4
            board.paste(tile_image, (x + (360 - tile_image.width) // 2, y))
            draw.text((x, y + height + 3), f"{t:.3f} s", fill="white")
        board.save(args.out, quality=95)
    if args.cut_out and all(all(cue is not None for cue in cues) for cues in cut_cues.values()):
        rows = len(cuts)
        strip = Image.new("RGB", (3 * 368, rows * (height + 34)), "#222222")
        draw = ImageDraw.Draw(strip)
        for row, cut in enumerate(cuts):
            for col, (cue_time, cue_image) in enumerate(cut_cues[cut]):
                x, y = col * 368 + 4, row * (height + 34) + 4
                strip.paste(cue_image, (x + (360 - cue_image.width) // 2, y))
                draw.text((x, y + height + 3), f"{('before','at/after','next')[col]} {cue_time:.6f}s | cut {cut:g}s", fill="white")
        args.cut_out.parent.mkdir(parents=True, exist_ok=True)
        strip.save(args.cut_out, quality=95)
    if args.report:
        args.report.parent.mkdir(parents=True, exist_ok=True)
        with args.report.open("x", encoding="utf-8") as f:
            json.dump(report, f, indent=2)
            f.write("\n")
    print(json.dumps(report, indent=2))
    return 1 if report["failures"] else 0


if __name__ == "__main__":
    sys.exit(main())
