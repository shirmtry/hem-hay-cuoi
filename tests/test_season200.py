"""Guard the actual 200-episode Mít and Mơ continuation and its authored sources."""
import copy
import sys
import unittest
from pathlib import Path

ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'studio'))
from series import season
from produce200 import source_signature


class ContinuationTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.episodes=season()

    def test_149_complete_original_scripts(self):
        self.assertEqual([n for n in sorted(self.episodes) if n<=200],list(range(21,201)))
        self.assertEqual(len({e.title for e in self.episodes.values()}),380)
        authored=[self.episodes[n] for n in range(52,201)]
        self.assertEqual(len({source_signature(e) for e in authored}),149)
        for e in authored:
            with self.subTest(episode=e.n):
                self.assertEqual(len(e.lines),8)
                self.assertEqual({line.actor for line in e.lines},{'mit','mo'})
                self.assertEqual(len(e.cues),8)
                self.assertEqual(len({line.words for line in e.lines}),8)
                self.assertTrue(all(line.words.strip() for line in e.lines))
                self.assertTrue({'insert','action','punch'}.issubset(cue[2] for cue in e.cues))

    def test_changed_dialogue_or_staging_invalidates_proof(self):
        episode=self.episodes[200]
        edited=copy.deepcopy(episode)
        edited.lines[0]=edited.lines[0]._replace(words='Lời thoại đã thay đổi.')
        self.assertNotEqual(source_signature(episode),source_signature(edited))
        edited=copy.deepcopy(episode)
        edited.prop='phone'
        self.assertNotEqual(source_signature(episode),source_signature(edited))

    def test_synopses_and_sources_cover_every_new_episode(self):
        synopsis={int(row.split('\t',1)[0]) for row in (ROOT/'scripts/synopses.tsv').read_text('utf8').splitlines()}
        self.assertEqual(synopsis,set(range(21,401)))
        numbers=[int(row.split('\t',1)[0]) for p in (ROOT/'scripts').glob('season200-*.tsv')
                 for row in p.read_text('utf8').splitlines() if row.strip()]
        self.assertEqual(sorted(numbers),list(range(52,201)))


if __name__=='__main__':
    unittest.main()
