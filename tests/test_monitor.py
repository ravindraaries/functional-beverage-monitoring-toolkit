import csv
import unittest
from pathlib import Path
from monitor import evaluate, load_profiles

ROOT = Path(__file__).resolve().parents[1]

class MonitoringTests(unittest.TestCase):
    def setUp(self):
        self.profiles = load_profiles(ROOT / 'examples/profiles.json')
        self.event = dict(event_id='E1', batch_id='B1', product='prebiotic_soda', timestamp='2026-12-07T09:00:00Z', metric='temperature', value='4.2', unit='C')

    def test_sample(self):
        with (ROOT/'examples/readings.csv').open(newline='') as f:
            self.assertEqual(evaluate(csv.DictReader(f),self.profiles)['summary'], dict(in_range=3,review=2,invalid=2,duplicate=1))

    def check(self, **changes):
        return evaluate([{**self.event, **changes}],self.profiles)['findings'][0]['status']

    def test_boundaries(self):
        self.assertEqual(self.check(value='2'),'in_range')
        self.assertEqual(self.check(value='7'),'in_range')
        self.assertEqual(self.check(value='7.1'),'review')
        self.assertEqual(self.check(value='1.9'),'review')

    def test_invalid_values(self):
        for value in ('NaN','inf','hello',''):
            self.assertEqual(self.check(value=value),'invalid')

    def test_invalid_timestamp_and_units(self):
        self.assertEqual(self.check(timestamp='2026-12-07T09:00:00'),'invalid')
        self.assertEqual(self.check(unit='F'),'invalid')
        self.assertEqual(self.check(metric='pressure'),'invalid')
        self.assertEqual(self.check(product='unknown'),'invalid')

    def test_duplicates_and_conflict(self):
        out=evaluate([self.event,self.event,{**self.event,'value':'5'}],self.profiles)
        self.assertEqual([x['status'] for x in out['findings']],['in_range','duplicate','invalid'])

    def test_batch_product_conflict(self):
        out=evaluate([self.event,{**self.event,'event_id':'E2','product':'probiotic_water'}],self.profiles)
        self.assertEqual(out['findings'][1]['status'],'invalid')

    def test_empty(self):
        self.assertEqual(sum(evaluate([],self.profiles)['summary'].values()),0)

if __name__ == '__main__':
    unittest.main()
