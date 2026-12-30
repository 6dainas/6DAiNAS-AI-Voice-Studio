import json, subprocess, sys, tempfile, unittest
from pathlib import Path
from studio import prepare_profile
from measure_run import measure

ROOT = Path(__file__).resolve().parent.parent
PROFILE = {"schema_version":1,"profile_name":"My voice","reference_language":"ta","reference_filename":"reference.webm",
           "reference_transcript":"வணக்கம்","script":"இது ஒரு சோதனை","rights_confirmed":True,"voice_clone_verified":False}

class ProfileTest(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory(); self.addCleanup(tmp.cleanup)
        self.dir = Path(tmp.name)
        self.audio = self.dir/"reference.webm"
        subprocess.run(["ffmpeg","-v","error","-f","lavfi","-i","sine=frequency=440:duration=4","-c:a","libopus",str(self.audio)],check=True)
    def profile(self, **changes):
        p = self.dir/"voice-profile.json"
        p.write_text(json.dumps({**PROFILE, **changes}), encoding="utf-8")
        return p
    def test_builds_adapter_inputs(self):
        out = self.dir/"out"
        report = prepare_profile(self.profile(), self.audio, out)
        self.assertEqual(report["adapter"], "voice_indicf5.py")
        self.assertFalse(report["voice_clone_verified"])
        self.assertEqual(report["reference_quality"]["flags"], [])
        self.assertEqual((out/"reference.txt").read_text(encoding="utf-8"), "வணக்கம்\n")
        self.assertEqual({p.name for p in out.iterdir()}, {"reference.wav","reference.txt","script.txt","manifest.json"})
        with self.assertRaises(FileExistsError): prepare_profile(self.profile(), self.audio, out)
        self.assertTrue((out/"reference.wav").exists())
    def test_rejects_bad_profiles(self):
        for change in ({"rights_confirmed":False},{"rights_confirmed":"yes"},{"schema_version":2},
                       {"reference_language":"fr"},{"script":"  "},{"reference_transcript":None}):
            with self.subTest(change=change), self.assertRaises(ValueError):
                prepare_profile(self.profile(**change), self.audio, self.dir/"bad")
            self.assertFalse((self.dir/"bad").exists())
    def test_failed_audio_leaves_nothing(self):
        broken = self.dir/"broken.webm"; broken.write_bytes(b"not audio")
        with self.assertRaises(subprocess.CalledProcessError):
            prepare_profile(self.profile(), broken, self.dir/"bad")
        self.assertFalse((self.dir/"bad").exists())
    def test_flags_reused_script(self):
        report = prepare_profile(self.profile(script=" வணக்கம் "), self.audio, self.dir/"same")
        self.assertIn("script_matches_reference_transcript", report["reference_quality"]["flags"])
    def test_measure(self):
        wav = self.dir/"new.wav"
        cmd = [sys.executable, str(ROOT/"studio.py"), "prepare-reference", "--input", str(self.audio), "--output", str(wav)]
        r = measure(cmd, wav, "smoke")
        self.assertAlmostEqual(r["audio_seconds"], 4, delta=0.1)
        self.assertGreater(r["real_time_factor"], 0)
        self.assertNotIn(str(self.dir), json.dumps(r))
        with self.assertRaises(FileExistsError): measure(cmd, wav, "again")
