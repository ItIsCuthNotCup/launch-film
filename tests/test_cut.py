import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

import av
from PIL import Image

SCRIPT = Path(__file__).resolve().parents[1] / "launch-film" / "scripts" / "check_cut.py"


def make_video(path):
    with av.open(str(path), "w") as container:
        stream = container.add_stream("mpeg4", rate=2)
        stream.width, stream.height = 96, 64
        stream.pix_fmt = "yuv420p"
        for i in range(10):
            image = Image.new("RGB", (96, 64), (i * 20, 0, 255 - i * 20))
            frame = av.VideoFrame.from_image(image)
            for packet in stream.encode(frame):
                container.mux(packet)
        for packet in stream.encode():
            container.mux(packet)


class CutCueTests(unittest.TestCase):
    def setUp(self):
        directory = tempfile.TemporaryDirectory()
        self.addCleanup(directory.cleanup)
        self.root = Path(directory.name)
        self.video = self.root / "fixture.mp4"
        self.strip = self.root / "cuts.jpg"
        self.report = self.root / "report.json"
        make_video(self.video)

    def check(self, *args, code=0):
        cmd = [
            sys.executable, str(SCRIPT), str(self.video),
            "--at", "0", "--out", str(self.root / "review.jpg"),
            "--report", str(self.report), *map(str, args)
        ]
        result = subprocess.run(cmd, capture_output=True, text=True)
        self.assertEqual(result.returncode, code, result.stderr + result.stdout)
        if self.report.exists():
            return json.loads(self.report.read_text())

    def test_overlapping_and_fractional_cues(self):
        report = self.check("--cuts", "2,1.92,2.1", "--cut-out", self.strip)
        self.assertEqual(report["cut_times"]["2.0"], [1.5, 2.0, 2.5])
        self.assertEqual(report["cut_times"]["1.92"], [1.5, 2.0, 2.5])
        self.assertEqual(report["cut_times"]["2.1"], [2.0, 2.5, 3.0])
        with Image.open(self.strip) as image:
            self.assertEqual(image.size[0], 3 * 368)

    def test_both_boundaries_and_late_cut(self):
        report = self.check("--cuts", "0,4.5,6", "--cut-out", self.strip, code=1)
        self.assertEqual(len(report["failures"]), 3)
        self.assertEqual(report["cut_times"]["0.0"], [None, 0.0, 0.5])
        self.assertEqual(report["cut_times"]["4.5"], [4.0, 4.5, None])
        self.assertEqual(report["cut_times"]["6.0"], [None, None, None])
        self.assertFalse(self.strip.exists())

    def test_invalid_options(self):
        for args in [("--cuts", "1"), ("--cut-out", self.strip),
                     ("--cuts", "NaN", "--cut-out", self.strip),
                     ("--cuts", "1", "--cut-out", self.report)]:
            with self.subTest(args=args):
                self.check(*args, code=2)

    def test_existing_strip_is_untouched(self):
        self.strip.write_bytes(b"keep")
        self.check("--cuts", "2", "--cut-out", self.strip, code=2)
        self.assertEqual(self.strip.read_bytes(), b"keep")

    def test_ordinary_review_needs_no_cuts(self):
        report = self.check("--expect-size", "96x64", "--expect-seconds", "5")
        self.assertEqual(report["decoded_frames"], 10)
        self.assertEqual(report["cut_times"], {})
        self.assertEqual(report["failures"], [])


if __name__ == "__main__":
    unittest.main()
