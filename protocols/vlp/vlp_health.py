#!/usr/bin/env python3
"""VLP prototype: local Apple Health export -> monthly sample summaries.
No network, third-party packages, raw records, or participant identifier in output.
Review output before sharing. Not a clinical measurement or full privacy guarantee.
"""
import argparse
import datetime as dt
import json
import math
import os
from pathlib import Path
import tempfile
import xml.etree.ElementTree as ET
import zipfile
from collections import Counter
from contextlib import contextmanager

# Exact HealthKit types and accepted unit conversions to canonical units.
# Only quantities for which observation-level summary is meaningful here.
METRICS = {
    'Height': ('body.height', 'cm', {'cm': 1, 'm': 100, 'in': 2.54}),
    'BodyMass': ('body.weight', 'kg', {'kg': 1, 'g': .001, 'lb': .45359237}),
    'BodyMassIndex': ('body.bmi', 'kg/m2', {'count': 1, 'kg/m2': 1}),
    'BodyFatPercentage': ('body.fat_percentage', '%', {'%': 1}),
    'WaistCircumference': ('body.waist', 'cm', {'cm': 1, 'm': 100, 'in': 2.54}),
    'HeartRate': ('heart.rate', 'count/min', {'count/min': 1}),
    'RestingHeartRate': ('heart.resting_rate', 'count/min', {'count/min': 1}),
    'HeartRateVariabilitySDNN': ('heart.hrv.sdnn', 'ms', {'ms': 1, 's': 1000}),
    'OxygenSaturation': ('blood.oxygen_saturation', '%', {'%': 1}),
    'RespiratoryRate': ('respiratory.rate', 'count/min', {'count/min': 1}),
}
PREFIX = 'HKQuantityTypeIdentifier'

@contextmanager
def open_export(path):
    if zipfile.is_zipfile(path):
        with zipfile.ZipFile(path) as z:
            candidates = [n for n in z.namelist() if n.rsplit('/', 1)[-1] == 'export.xml' and not n.startswith('__MACOSX/')]
            if len(candidates) != 1:
                raise ValueError('ZIP must contain exactly one export.xml')
            with z.open(candidates[0]) as f:
                yield f
    else:
        with open(path, 'rb') as f:
            yield f

class Stats:
    def __init__(self):
        self.n = 0
        self.mean = self.m2 = self.total = 0.0
        self.lo = math.inf
        self.hi = -math.inf
    def add(self, x):
        self.n += 1
        delta = x - self.mean
        self.mean += delta / self.n
        self.m2 += delta * (x - self.mean)
        self.total += x
        self.lo = min(self.lo, x)
        self.hi = max(self.hi, x)
    def result(self):
        return dict(count=self.n, sum=self.total, mean=self.mean, m2=max(0.0, self.m2), min=self.lo, max=self.hi)

def process(path):
    groups = {}
    counts = Counter()
    with open_export(path) as f:
        stack = []
        for event, elem in ET.iterparse(f, events=('start', 'end')):
            if event == 'start':
                stack.append(elem)
                if len(stack) == 1 and elem.tag != 'HealthData':
                    raise ValueError('Expected Apple Health HealthData root')
                continue
            if len(stack) == 2 and elem.tag == 'Record':
                counts['records_seen'] += 1
                a = elem.attrib
                t = a.get('type', '')
                spec = METRICS.get(t[len(PREFIX):]) if t.startswith(PREFIX) else None
                if spec is None:
                    counts['excluded_type'] += 1
                else:
                    metric, unit, factors = spec
                    try:
                        x = float(a['value']) * factors[a['unit']]
                        date = dt.datetime.strptime(a['startDate'], '%Y-%m-%d %H:%M:%S %z')
                        if not math.isfinite(x) or x < 0 or (unit == '%' and x > 100) or x > 1e8:
                            raise ValueError('invalid numeric value')
                    except (ValueError, KeyError, OverflowError):
                        counts['rejected_value_unit_or_date'] += 1
                    else:
                        period = date.strftime('%Y-%m') # recorded local calendar, no timezone output
                        groups.setdefault((metric, unit, period), Stats()).add(x)
                        counts['accepted_records'] += 1
            # Drop each completed element from its parent, including route and metadata elements.
            stack.pop()
            if stack:
                stack[-1].remove(elem)
            elem.clear()
    summaries = [dict(metric_id=m, unit=u, month=p, **s.result()) for (m,u,p),s in sorted(groups.items())]
    return {'schema_version':'vlp.monthly.sample-summary/0.1',
            'method':'apple_health_export_record_samples_unweighted',
            'period_basis':'recorded_local_calendar_month',
            'comparison_status':'unvalidated_source_protocol',
            'limitations':['No deduplication or device/method equivalence verification',
                'Sample statistics, not time-weighted or person-weighted averages',
                'No raw records, locations, timestamps, source names or identifiers emitted',
                'Small groups and monthly timing may still reveal private information; review before sharing'],
            'summaries': summaries}, dict(counts)

def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('input', type=Path, help='Apple Health export ZIP or export.xml')
    parser.add_argument('-o', '--output', type=Path, default=Path('vlp-summary.json'))
    args = parser.parse_args()
    if args.input.resolve() == args.output.resolve():
        parser.error('Input and output must be different')
    result, counts = process(args.input)
    # Atomic output: no partial file if parsing or serialization fails.
    temp = None
    try:
        with tempfile.NamedTemporaryFile(mode='w', encoding='utf-8', dir=args.output.parent, delete=False) as f:
            temp = f.name
            json.dump(result, f, indent=2, allow_nan=False)
            f.write('\n')
        os.replace(temp, args.output)
    finally:
        if temp and os.path.exists(temp):
            os.unlink(temp)
    print(json.dumps({'local_processing_counts': counts, 'summary_rows': len(result['summaries']), 'input_bytes': args.input.stat().st_size, 'output_bytes': args.output.stat().st_size}, indent=2))
    print('Local output only. Review before publication.')

if __name__ == '__main__':
    main()
