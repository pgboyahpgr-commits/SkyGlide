import importlib.util
from pathlib import Path
import tempfile
import unittest
import wave

spec = importlib.util.spec_from_file_location("compare_speech", Path(__file__).resolve().parents[1] / "tools/compare-speech.py")
compare = importlib.util.module_from_spec(spec)
spec.loader.exec_module(compare)


class SpeechComparison(unittest.TestCase):
    def test_words(self):
        self.assertEqual(compare.words("WHERE’S, తెలుగు?"), ["where's", "తెలుగు"])
        self.assertEqual(compare.words("चलो!"), ["चलो"])

    def test_edit_distance(self):
        words = compare.words
        score = lambda a, b: compare.word_errors(words(a), words(b))
        self.assertEqual(score("Open Notepad.", "open notepad"), 0)
        self.assertEqual(score("Open Notepad", "snap"), 2)
        self.assertEqual(score("open", ""), 1)
        self.assertEqual(score("open", "please open the window"), 3)

    def test_wav(self):
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder)/"sample.wav"
            for rate, count, valid in [(16000, 3200, True), (8000, 3200, False), (16000, 240001, False)]:
                with wave.open(str(path), "wb") as wav:
                    wav.setparams((1, 2, rate, 0, "NONE", "not compressed"))
                    wav.writeframes(bytes(count*2))
                if valid:
                    self.assertEqual(len(compare.pcm16(path)), 6400)
                else:
                    with self.assertRaises(ValueError):
                        compare.pcm16(path)


if __name__ == "__main__":
    unittest.main()
