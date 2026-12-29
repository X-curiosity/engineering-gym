import json
from io import BytesIO
import unittest
from datetime import timedelta
from unittest.mock import patch

import harvest
import weekly


class Exercises(unittest.TestCase):
    @patch('harvest.download')
    def test_course_pdf_extraction(self, download):
        from pypdf import PdfWriter
        writer = PdfWriter()
        writer.add_blank_page(width=100,height=100)
        data = BytesIO()
        writer.write(data)
        root = harvest.COURSES['math'][2]
        href = f'/courses/{root}/fixture.pdf'
        link = f'<a class="download-file" href="{href}">PDF</a>'
        license_tag = '<a href="https://creativecommons.org/licenses/by-nc-sa/4.0/">License</a>'
        download.side_effect = [link.encode(),(link+license_tag).encode(),data.getvalue()]
        with self.assertRaises(ValueError):
            harvest.document('math','no-license')
        self.assertEqual(harvest.document('math','fixture'), ('https://ocw.mit.edu'+href,['']))

    def test_published_sources_and_stable_ids(self):
        seed = json.loads((weekly.ROOT / 'seed.json').read_text())
        ids = [r[12] if len(r) == 13 else f'p{i}' for i, r in enumerate(seed)]
        keys = set()
        for date, rows in json.loads(weekly.ARCHIVE.read_text()).items():
            self.assertEqual(len({r[1] for r in rows}), 7)
            for i, row in enumerate(rows):
                ref = row[11]
                if isinstance(ref, dict):
                    self.assertNotIn(ref['key'], keys)
                    keys.add(ref['key'])
                    ids.append(f'{date}-s{i}')
                else:
                    ids.append(f'{date}-{i}')
        self.assertEqual(len(set(ids)), len(ids))
        self.assertTrue(all(f'2026-12-28-{i}' in ids for i in range(7)))

    @patch('harvest.document')
    def test_course_values_must_match(self, read):
        def statement(n):
            return (harvest.OCW+'example.pdf', [f'four-sided dice rolling a 2 and a {n}'])
        read.return_value = statement(3)
        row = harvest.mit_exercise(1, harvest.MIT[1][1])
        weekly.validate_row(row)
        self.assertEqual(row[4], 12.5)
        read.return_value = statement(4)
        with self.assertRaises(ValueError):
            harvest.mit_exercise(1, harvest.MIT[1][1])

    @patch('harvest.download')
    def test_physics_needs_problem_and_solution(self, download):
        record = harvest.PHYSICS[12][0]
        xml = ('<document><exercise id="fs-id'+record[1]+'"><problem>100.0 J of work '
               'and 50.0 J of heat</problem>{}</exercise></document>')
        download.return_value = xml.format('<solution>0.667</solution>').encode()
        row = harvest.physics_exercise(12, record)
        weekly.validate_row(row)
        self.assertAlmostEqual(row[4], 100*100/150)
        download.return_value = xml.format('').encode()
        with self.assertRaises(ValueError):
            harvest.physics_exercise(12, record)

    @patch('harvest.download')
    def test_engineering_uses_the_worksheet_numbers(self, download):
        download.return_value = br'''% Creative Commons Attribution License International 4.0
        \subsection{Voltage, Current, and Resistance calculations}
        \item Voltage = 9 Volts, Resistance = 450 Ohms
        \item Voltage = 3.3 Volts, Resistance = 120 Ohms
        \vfil'''
        first = harvest.choose(8, set())
        second = harvest.choose(8, {first[11]['key']})
        for row in (first,second):
            weekly.validate_row(row)
        self.assertAlmostEqual(first[4], .02)
        self.assertAlmostEqual(second[4], .0275)
        self.assertIn('3.3 V', second[3])

    @patch('harvest.download', return_value=b'/resources/mit6_041f10_assn03/ /resources/mit6_041f10_assn03_sol/')
    @patch('harvest.document')
    def test_paired_documents(self, read, download):
        question = '1. Define the probability of rolling two dice.'
        doc = (harvest.OCW+'set.pdf',[question])
        read.side_effect = [doc,(harvest.OCW+'answers.pdf',['1. Unrelated question'])]
        self.assertIsNone(harvest.paired(1, set()))
        read.side_effect = [doc,(harvest.OCW+'answers.pdf',['Cover',question+' Solution.'])]
        row = harvest.paired(1, set())
        weekly.validate_row(row)
        self.assertTrue(row[11]['solution'].endswith('#page=2'))
        row[11]['solution']='https://example.org/answers.pdf'
        with self.assertRaises(ValueError):
            weekly.validate_row(row)

    def test_only_approved_origins(self):
        for url in ['http://ocw.mit.edu/', 'https://ocw.mit.edu.example.org/',
                    'https://ocw.mit.edu/../test', 'https://example.org']:
            with self.assertRaises(ValueError):
                harvest.download(url)
        self.assertIsNone(harvest.DirectOnly().redirect_request(None))

    @patch('weekly.print')
    def test_every_three_weeks_including_source_outages(self, output):
        archive = {}
        seen = set()
        def next_exercise(topic, used):
            if topic % 3 == 1:
                raise ValueError('Source format changed')
            if topic % 3 == 2:
                return None
            key = f'{topic}/{len(archive)}'
            self.assertEqual(used, seen)
            seen.add(key)
            ref = harvest.source(key,'MIT OCW',harvest.OCW+'problem.pdf','Example','Instructor')
            return [key,topic,1,'Exercise '+key,1,'V','Hint','Formula','Steps','Topic','Voltage',ref]

        with patch('harvest.choose',side_effect=next_exercise):
            for i in range(15):
                date = weekly.START + timedelta(weeks=i)
                rows = weekly.mixed_set(date,[82,89,92,91,96,110,108],[5.6]*64,archive)
                weekly.validate(rows)
                self.assertEqual(len({r[1] for r in rows}),7)
                archive[str(date)] = rows
                if i >= 2:
                    recent = list(archive.values())[-3:]
                    self.assertEqual({r[1] for batch in recent for r in batch},set(range(15)))
        self.assertEqual({row[1] for batch in archive.values() for row in batch[5:]}, set(range(15)))
