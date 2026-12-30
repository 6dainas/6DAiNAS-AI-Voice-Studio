import tempfile, subprocess, unittest
from pathlib import Path
from studio import prepare_reference, probe

class VoiceTest(unittest.TestCase):
    def test_reference(self):
        with tempfile.TemporaryDirectory() as d:
            raw, ref = Path(d)/'raw.wav', Path(d)/'ref.wav'
            subprocess.run(['ffmpeg','-v','error','-f','lavfi','-i','sine=frequency=440:duration=0.6','-ar','44100',str(raw)],check=True)
            prepare_reference(raw,ref)
            s=probe(str(ref))['streams'][0]
            self.assertEqual(s['sample_rate'],'24000')
            self.assertEqual(s['channels'],1)
            with self.assertRaises(FileExistsError):
                prepare_reference(raw,ref)
