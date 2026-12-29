import json
import math
import tempfile
import unittest
from datetime import date, timedelta
from pathlib import Path
from unittest.mock import patch

import weekly


class Puzzles(unittest.TestCase):
    def test_library(self):
        seed = json.loads((weekly.ROOT/'seed.json').read_text())
        self.assertEqual({(p[1],p[2]) for p in seed}, {(t,d) for t in range(5) for d in range(4)})
        expected = [0.5*1.225*math.pi*20**2*8**3*0.4/1000,
                    50*math.erfc(math.sqrt(2)), 65536*64/16000, 960/8, 3*math.log2(101),
                    9/4, 100*190/582, 3300/4096, -5730*math.log2(.37), 1.75, 4,
                    math.sqrt(4.45), 115200//290, 7500/.7, 100*(1-.999**512),
                    (12*.98**3-3)*.9/(1+.98+.98**2),9,12,16/3,.55678]
        self.assertEqual(len(seed),len(expected))
        for row,value in zip(seed, expected):
            self.assertAlmostEqual(row[4],value,delta=0.0001)
        for key,rows in json.loads(weekly.ARCHIVE.read_text()).items():
            self.assertEqual(date.fromisoformat(key).weekday(),0)
            weekly.validate(rows)

    def test_rotation(self):
        for i in range(12):
            batch = weekly.build(date(2026,12,28)+timedelta(weeks=i),[80,85,90,95,100,105,110],[5.6]*64)
            weekly.validate(batch)
            self.assertIn(batch[3][4],[6,7,8])
            self.assertTrue(0 < batch[6][4] < 1)
            self.assertEqual(batch[1][4]%64,0)

    def test_repeat_and_failure(self):
        with tempfile.TemporaryDirectory() as folder, patch.object(weekly,'ARCHIVE',Path(folder)/'weeks.json'), patch.object(weekly,'observations') as source:
            source.return_value = ([81,85,90,100,120,130,105],[5.4]*57)
            weekly.run(date(2026,12,28))
            original = weekly.ARCHIVE.read_bytes()
            weekly.run(date(2027,1,3))
            source.assert_called_once()
            source.side_effect = ValueError('Source offline')
            with self.assertRaises(ValueError):
                weekly.run(date(2027,1,4))
            self.assertEqual(original,weekly.ARCHIVE.read_bytes())

    def test_reject_other_sources(self):
        with self.assertRaises(ValueError):
            weekly.get('https://example.org')
        links=weekly.Links()
        links.feed('<a href="https://example.org/4.5_week.csv">USGS</a>')
        self.assertFalse(links.found)
