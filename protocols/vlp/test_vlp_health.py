import unittest, tempfile, zipfile, json, math
from pathlib import Path
from vlp_health import process

XML = '''<HealthData><Me name="SECRET"/><Record type="HKQuantityTypeIdentifierHeartRate" unit="count/min" value="60" startDate="2026-12-01 00:00:00 +0800" sourceName="SECRET"><MetadataEntry key="GPS" value="SECRET"/></Record><Record type="HKQuantityTypeIdentifierHeartRate" unit="count/min" value="80" startDate="2026-12-02 00:00:00 +0800"/><Record type="HKQuantityTypeIdentifierBodyMass" unit="lb" value="100" startDate="2026-12-02 00:00:00 +0800"/><Record type="HKQuantityTypeIdentifierHeartRate" unit="wrong" value="80" startDate="2026-12-02 00:00:00 +0800"/><Record type="HKQuantityTypeIdentifierHeartRate" unit="count/min" value="NaN" startDate="2026-12-02 00:00:00 +0800"/><Record type="HKQuantityTypeIdentifierStepCount" unit="count" value="42" startDate="2026-12-02 00:00:00 +0800"/><Workout><WorkoutRoute><FileReference path="SECRET.gpx"/></WorkoutRoute></Workout></HealthData>'''
class Test(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory(); self.addCleanup(self.tmp.cleanup)
        self.p = Path(self.tmp.name)/'export.xml'; self.p.write_text(XML)
    def test_summary(self):
        data, counts = process(self.p); s = next(x for x in data['summaries'] if x['metric_id']=='heart.rate')
        self.assertEqual((s['count'],s['sum'],s['mean'],s['m2'],s['min'],s['max']), (2,140,70,200,60,80))
        self.assertEqual(counts, dict(records_seen=6,accepted_records=3,rejected_value_unit_or_date=2,excluded_type=1))
    def test_units(self):
        data,_=process(self.p); s=next(x for x in data['summaries'] if x['metric_id']=='body.weight'); self.assertAlmostEqual(s['mean'],45.359237)
    def test_privacy(self):
        data,_=process(self.p); out=json.dumps(data); self.assertNotIn('SECRET',out); self.assertNotIn('+0800',out); self.assertNotIn('2026-12-01',out)
    def test_zip(self):
        p=Path(self.tmp.name)/'export.zip'
        with zipfile.ZipFile(p,'w') as z: z.writestr('apple_health_export/export.xml',XML); z.writestr('workout-routes/secret.gpx','SECRET')
        self.assertEqual(process(p),process(self.p))
    def test_healthkit_percent_fractions(self):
        self.p.write_text('<HealthData><Record type="HKQuantityTypeIdentifierBodyFatPercentage" unit="%" value="0.27" startDate="2026-12-01 00:00:00 +0800"/><Record type="HKQuantityTypeIdentifierOxygenSaturation" unit="%" value="0.95" startDate="2026-12-01 00:00:00 +0800"/><Record type="HKQuantityTypeIdentifierOxygenSaturation" unit="%" value="95" startDate="2026-12-01 00:00:00 +0800"/></HealthData>')
        data, counts = process(self.p)
        self.assertEqual({r['metric_id']: r['mean'] for r in data['summaries']}, {'body.fat_percentage': 27, 'blood.oxygen_saturation': 95})
        self.assertEqual(counts['rejected_value_unit_or_date'], 1)
    def test_bad_xml(self):
        self.p.write_text('<HealthData><Record>'); self.assertRaises(Exception,process,self.p)
    def test_ambiguous_zip(self):
        p=Path(self.tmp.name)/'export.zip'
        with zipfile.ZipFile(p,'w') as z: z.writestr('a/export.xml',XML); z.writestr('b/export.xml',XML)
        self.assertRaises(ValueError,process,p)
if __name__=='__main__': unittest.main()
