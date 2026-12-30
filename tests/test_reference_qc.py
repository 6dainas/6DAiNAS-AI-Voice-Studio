import tempfile, unittest, wave, struct
from pathlib import Path
from reference_qc import inspect

class ReferenceTest(unittest.TestCase):
    def make(self,p,rate=24000,amplitude=0):
        with wave.open(str(p),"wb") as f:
            f.setnchannels(1); f.setsampwidth(2); f.setframerate(rate)
            f.writeframes(struct.pack("<h",amplitude)*rate)
    def test_silence(self):
        with tempfile.TemporaryDirectory() as d:
            p=Path(d)/"a.wav"; self.make(p)
            r=inspect(p)
            self.assertIn("very_quiet",r["flags"]); self.assertIn("short_reference",r["flags"])
            self.assertTrue(r["human_review_required"])
    def test_reject_wrong_rate_and_flag_clipping(self):
        with tempfile.TemporaryDirectory() as d:
            p=Path(d)/"a.wav"; self.make(p,16000)
            with self.assertRaises(ValueError): inspect(p)
            self.make(p,24000,32767)
            self.assertIn("clipping",inspect(p)["flags"])
