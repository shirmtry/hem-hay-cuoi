"""Fast regression tests for the catalog gates, conversion and single-range requests."""
import copy
import sys
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'studio'))
from build_library import converted_vtt, local_copy
from library_proofs import captions, unique, corrected_proof
from library_sources import SNAP, WORK, read, table, digest
from reconcile_library import cross_check, checks
from serve_library import byte_range


class LibraryTests(unittest.TestCase):
    def test_ranges(self):
        for spec, expected in [('0-',(0,7)),('0-0',(0,0)),('5-7',(5,7)),('-3',(5,7)),
                               ('5-99',(5,7)),('-99',(0,7))]:
            self.assertEqual(byte_range('bytes='+spec,8),expected)
        for spec in ['8-','3-2','-0','1-5,6-7','-', '1.5-4']:
            with self.assertRaises(ValueError):
                byte_range('bytes='+spec,8)

    def test_caption_conversion(self):
        with tempfile.TemporaryDirectory() as work:
            path = Path(work)/'clip.srt'
            vtt = path.with_suffix('.vtt')
            path.write_text('1\n00:00:00,012 --> 00:00:00,872\nChào, Đốm!\n\n2\n00:00:01,001 --> 00:00:02,123\nXin chào!\n','utf8')
            vtt.write_bytes(converted_vtt(path))
            self.assertEqual(captions(path,3),captions(vtt,3))
            self.assertIn('Chào, Đốm!',vtt.read_text('utf8'))
            with self.assertRaises(ValueError):
                captions(vtt,1)
            vtt.write_text(vtt.read_text('utf8').replace('00:00:01.001','00:00:00.300'),'utf8')
            with self.assertRaises(ValueError):
                captions(vtt,3)

    def test_existing_asset_protected(self):
        with tempfile.TemporaryDirectory() as work:
            p = Path(work)/'first'
            q = Path(work)/'second'
            p.write_bytes(b'original')
            q.write_bytes(b'edited')
            with self.assertRaises(ValueError):
                local_copy(p,q,digest(p))
            self.assertEqual(q.read_bytes(),b'edited')

    def test_unique_ids(self):
        with self.assertRaises(ValueError):
            unique([dict(id='HHC01'),dict(id='HHC01')],'id')

    @unittest.skipUnless((WORK/'verified.json').is_file(),'Requires the verified production snapshot')
    def test_visual_duplicate_rejected(self):
        first,second = read(WORK/'verified.json')[:2]
        second['video_hashes'] = first['video_hashes']
        with self.assertRaisesRegex(ValueError,'Visual duplicate'):
            cross_check([first,second])

    @unittest.skipUnless((WORK/'verified.json').is_file(),'Requires the verified production snapshot')
    def test_short_decode_rejected(self):
        first = read(WORK/'verified.json')[0]
        data = read(Path(first['decode_evidence']))
        data['frames_decoded']-=1
        with patch('reconcile_library.read',return_value=data),self.assertRaisesRegex(ValueError,'Frame or sample loss'):
            checks(first,{})

    @unittest.skipUnless((SNAP/'dom.json').is_file(),'Requires DOM sources')
    def test_no_proof_no_inclusion(self):
        film = read(SNAP/'dom.json')['films'][0]
        key = film['episode_id']
        queue = read(SNAP/'queue.json')
        prod = unique(table(SNAP/'catalog.csv'),'episode_id')
        audit = unique(table(SNAP/'independent.csv'),'episode_id')
        sums = {Path(film['local_path']).name:film['sha256']}
        for field in ['status','additional','technical','checksum','sha256','proof_sha256']:
            with self.subTest(field=field):
                changed = copy.deepcopy(queue[key])
                changed[field]='MISSING'
                with self.assertRaises(ValueError):
                    corrected_proof(film,{key:changed},prod,audit,sums)


if __name__=='__main__':
    unittest.main()
