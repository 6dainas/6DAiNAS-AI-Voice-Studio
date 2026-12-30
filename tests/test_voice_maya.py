import os, sys, tempfile, types, unittest
from pathlib import Path
from unittest import mock
import voice_maya

class MayaOfflineTest(unittest.TestCase):
    def run_adapter(self, d, *flags):
        for name in ("ref.wav","ref.txt","script.txt"): (d/name).write_text("sample", encoding="utf-8")
        argv = ["voice_maya.py","--reference",str(d/"ref.wav"),"--reference-text-file",str(d/"ref.txt"),
                "--text-file",str(d/"script.txt"),"--output",str(d/"out.wav"),
                "--reference-language","ta","--language","ta",*flags]
        seen = {}
        class Engine:
            @classmethod
            def from_pretrained(cls, *a, **k):
                seen["offline"] = os.environ.get("HF_HUB_OFFLINE")
                return cls()
            def register_voice(self, *a, **k): pass
            def generate(self, *a, **k): return []
            def close(self): seen["closed"] = True
        fakes = {"maya3": types.SimpleNamespace(Maya3TTS=Engine),
                 "soundfile": types.SimpleNamespace(write=lambda p, audio, rate: Path(p).write_bytes(b"x"))}
        with mock.patch.dict(sys.modules, fakes), mock.patch.dict(os.environ), mock.patch.object(sys, "argv", argv):
            os.environ.pop("HF_HUB_OFFLINE", None)
            voice_maya.main()
        return seen
    def test_offline_before_load(self):
        with tempfile.TemporaryDirectory() as d:
            seen = self.run_adapter(Path(d), "--confirm-permission", "--confirm-reviewed-model-code")
            self.assertEqual(seen, {"offline":"1","closed":True})
            self.assertTrue((Path(d)/"out.wav").exists())
    def test_requires_both_confirmations(self):
        for flag in ("--confirm-permission","--confirm-reviewed-model-code"):
            with self.subTest(flag=flag), tempfile.TemporaryDirectory() as d, self.assertRaises(SystemExit):
                self.run_adapter(Path(d), flag)
