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
        self.assertEqual({(p[1],p[2]) for p in seed}, {(t,d) for t in range(15) for d in range(4)})
        expected = [0.5*1.225*math.pi*20**2*8**3*0.4/1000,
                    50*math.erfc(math.sqrt(2)), 65536*64/16000, 960/8, 3*math.log2(101),
                    9/4, 100*190/582, 3300/4096, -5730*math.log2(.37), 1.75, 4,
                    math.sqrt(4.45), 115200//290, 7500/.7, 100*(1-.999**512),
                    (12*.98**3-3)*.9/(1+.98+.98**2),9,12,16/3,.55678]
        expected += [
            2.2, 25, 60, .5, 50, 2, sum(2000/1.08**i for i in range(1,5))-6000, 40,
            36, 56, 1800, 100*(1-(2/3)**2)/(1-(2/3)**5), 8, 7, -math.log(.4), 12.5,
            6, .125, 3, None, None, None, None, None,
            40, 24, math.sqrt(39.24), math.sqrt(75), 125.4, 60, 8.314*600*math.log(3),
            290*(1+(6**(2/7)-1)/.8), 100*(1-math.exp(-1)), .9,
            math.log(10)/math.hypot(math.log(10),math.pi), 30, 7, 2.7, 1/3, 1.64/.36**3]
        for retired in seed[len(expected):]:
            weekly.validate_row(retired[:12])
            self.assertRegex(retired[12],r'^2026-12-28-[0-4]$')
        self.assertEqual(len(seed),len(expected)+5)
        for row,value in zip(seed, expected):
            for step in row[8].split('|'):
                self.assertTrue(step.endswith('.'), row[0])
            if value is None:
                self.assertEqual(row[5], 'proof')
                self.assertGreaterEqual(len(row[8].split('|')),3)
            else:
                self.assertAlmostEqual(row[4],value,delta=0.0001)
        for key,rows in json.loads(weekly.ARCHIVE.read_text()).items():
            self.assertEqual(date.fromisoformat(key).weekday(),0)
            weekly.validate(rows)

    def test_rotation(self):
        previous = set()
        subjects = set()
        for i in range(12):
            args = (date(2026,12,28)+timedelta(weeks=i),[80,85,90,95,100,105,110],[5.6]*64)
            batch = weekly.build(*args)
            subjects.update(row[1] for row in batch)
            weekly.validate(batch)
            titles = {row[0].split(' · ')[0] for row in batch}
            self.assertLessEqual(len(titles & previous), 1)
            previous = titles
            self.assertAlmostEqual(weekly.base_set(*args)[3][4], [6,100*(1-.995**64),20480/math.log2(1+10**1.5)][i%3], places=6)
            self.assertTrue(0 < batch[6][4] < (100 if batch[6][5] == "%" else 1))
            self.assertAlmostEqual(batch[1][4], [576000,412.5,5632][i%3], places=6)

        self.assertEqual(subjects, set(range(15)))

    @patch('weekly.harvest.choose',return_value=None)
    def test_repeat_and_failure(self, fetch):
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
