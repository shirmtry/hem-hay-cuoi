"""Regression gates for retired numbering, distinct stories and source-bound renders."""
import copy
import sys
import unittest
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'studio'))
from series import season
from produce200 import source_signature
from release400 import normal, NUMBERS
from library_sources import read, WEB

class Season400Tests(unittest.TestCase):
    def test_retirement_preserves_numbers(self):
        entries=read(WEB/'episodes.json')
        self.assertEqual([e['n'] for e in entries],NUMBERS)
        self.assertEqual([e['id'] for e in entries],[f'HHC{n:02}' for n in NUMBERS])
        self.assertEqual(len({e['sha256'] for e in entries}),380)
        self.assertTrue(all(e['video'].startswith('https://huggingface.co/datasets/SHIRMTRY/hem-hay-cuoi/resolve/main/videos/') for e in entries))
        self.assertTrue(all(e['localVideo'].startswith('media/videos/') for e in entries))

    def test_200_authored_stories(self):
        episodes=season()
        self.assertEqual(sorted(episodes),NUMBERS)
        authored=[episodes[n] for n in range(201,401)]
        self.assertEqual(len({normal(' '.join(l.words for l in e.lines)) for e in authored}),200)
        self.assertEqual(len({normal(e.title) for e in episodes.values()}),380)
        for e in authored:
            with self.subTest(n=e.n):
                self.assertEqual(len(e.lines),8)
                self.assertEqual({l.actor for l in e.lines},{'mit','mo'})
                self.assertEqual(len({l.words for l in e.lines}),8)
                self.assertTrue({'insert','action','punch'}.issubset(c[2] for c in e.cues))

    def test_every_new_video_bound_to_script(self):
        episodes=season()
        for n in range(201,401):
            with self.subTest(n=n):
                row=read(ROOT/f'evidence/season400/episodes/HHC{n}.json')
                self.assertEqual(row['source_signature'],source_signature(episodes[n]))
                self.assertEqual(row['technical_qa'],'PASS')
                self.assertEqual(row['cues'],8)
        edited=copy.deepcopy(episodes[400])
        edited.lines[0]=edited.lines[0]._replace(words='Một lời thoại mới.')
        self.assertNotEqual(source_signature(edited),source_signature(episodes[400]))

if __name__=='__main__':
    unittest.main()
