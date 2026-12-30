import unittest
from caption_draft import cues,serialize

class Captions(unittest.TestCase):
    def test_unicode_and_formats(self):
        items=cues([{"start":0,"end":0.7,"text":"வணக்கம்"},{"start":0.8,"end":1.4,"text":"World"}],2)
        self.assertEqual(items,[(0,1400,"வணக்கம் World")])
        self.assertIn("00:00:00,000 --> 00:00:01,400",serialize(items))
        self.assertIn("WEBVTT\n\n00:00:00.000 --> 00:00:01.400",serialize(items,True))
    def test_invalid(self):
        for words in ([],[{"start":float("nan"),"end":1,"text":"x"}],[{"start":0,"end":3,"text":"x"}],
                      [{"start":0,"end":1,"text":"x"},{"start":0.2,"end":1.2,"text":"y"}]):
            with self.subTest(words=words), self.assertRaises(ValueError): cues(words,2)
    def test_gap_and_markup(self):
        items=cues([{"start":0,"end":0.5,"text":"<b>"},{"start":2,"end":3,"text":"next"}],4)
        self.assertEqual(len(items),2)
        self.assertIn("&lt;b&gt;",serialize(items))
    def test_joined_fragments_stay_one_word(self):
        items=cues([{"start":0,"end":0.5,"text":"voice","join":False},{"start":0.5,"end":0.9,"text":"over","join":True},
                    {"start":1,"end":1.4,"text":"studio","join":False}],2)
        self.assertEqual(items,[(0,1400,"voiceover studio")])
