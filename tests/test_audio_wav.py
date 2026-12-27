import runpy
import struct
import tempfile
import unittest
from pathlib import Path


def chunk(tag, payload):
    return tag + struct.pack("<I", len(payload)) + payload + b"\0" * (len(payload) % 2)


class WavReaderTest(unittest.TestCase):
    def test_metadata_before_format_and_pcm(self):
        fmt = chunk(b"fmt ", struct.pack("<HHIIHH", 1, 1, 16000, 32000, 2, 16))
        samples = struct.pack("<hhh", -1, 0, 1234)
        data = chunk(b"data", samples)
        junk = chunk(b"JUNK", b"123")
        info = chunk(b"LIST", b"INFO" + chunk(b"INAM", b"clip\0"))
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "clip.wav"
            for model in ("a2", "g1"):
                script = Path(__file__).resolve().parents[1] / "example" / model / "audio" / "wav.py"
                read_wav = runpy.run_path(str(script))["read_wav"]
                for before, after in [(b"", b""), (junk, b""), (b"", junk), (info + junk, info)]:
                    with self.subTest(model=model, before=before, after=after):
                        body = b"WAVE" + before + fmt + after + data
                        path.write_bytes(chunk(b"RIFF", body))
                        self.assertEqual(read_wav(path), (list(samples), 16000, 1, True))

                path.write_bytes(chunk(b"RIFF", b"WAVE" + data))
                self.assertEqual(read_wav(path), ([], -1, -1, False))
