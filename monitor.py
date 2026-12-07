"""Validate synthetic beverage telemetry against user-supplied demo profiles."""
import argparse
import csv
import json
import math
from datetime import datetime, timezone
from pathlib import Path

FIELDS = ('event_id', 'batch_id', 'product', 'timestamp', 'metric', 'value', 'unit')


def load_profiles(path):
    profiles = json.loads(Path(path).read_text(encoding='utf-8'))
    if not isinstance(profiles, dict) or not profiles:
        raise ValueError('profiles must be a nonempty JSON object')
    for product, metrics in profiles.items():
        if not isinstance(metrics, dict) or not metrics:
            raise ValueError(f'invalid metrics for {product}')
        for metric, rule in metrics.items():
            if not isinstance(rule, dict) or not isinstance(rule.get('unit'), str) or not rule['unit']:
                raise ValueError(f'invalid rule: {product}/{metric}')
            limits = [rule.get('min'), rule.get('max')]
            if not all(isinstance(x, (int, float)) and not isinstance(x, bool) and math.isfinite(x) for x in limits) or limits[0] > limits[1]:
                raise ValueError(f'invalid bounds: {product}/{metric}')
    return profiles


def evaluate(rows, profiles):
    """Return event-level findings and counts; never infer batch safety."""
    seen, batches, findings, counts = {}, {}, [], {}
    for line, raw in enumerate(rows, 2):
        event = {k: str(raw.get(k) or '').strip() for k in FIELDS}
        status, reason = 'invalid', 'missing required field'
        if all(event.values()):
            eid = event['event_id']
            if eid in seen:
                status, reason = ('duplicate', 'identical event already received') if seen[eid] == event else ('invalid', 'conflicting event ID')
            else:
                seen[eid] = event.copy()
                try:
                    stamp = datetime.fromisoformat(event['timestamp'].replace('Z', '+00:00'))
                    if stamp.tzinfo is None:
                        raise ValueError('timezone required')
                    stamp.astimezone(timezone.utc)
                    value = float(event['value'])
                    if not math.isfinite(value):
                        raise ValueError('nonfinite measurement')
                except (ValueError, OverflowError):
                    status, reason = 'invalid', 'invalid timestamp or numeric value'
                else:
                    product, batch = event['product'], event['batch_id']
                    rule = profiles.get(product, {}).get(event['metric'])
                    if batch in batches and batches[batch] != product:
                        status, reason = 'invalid', 'batch mapped to multiple products'
                    elif rule is None:
                        status, reason = 'invalid', 'unknown product or metric'
                    elif event['unit'] != rule['unit']:
                        status, reason = 'invalid', 'unit mismatch'
                    else:
                        batches[batch] = product
                        if not rule['min'] <= value <= rule['max']:
                            status, reason = 'review', 'outside illustrative configured range'
                        else:
                            status, reason = 'in_range', 'within illustrative configured range'
        counts[status] = counts.get(status, 0) + 1
        findings.append({'line': line, **event, 'status': status, 'reason': reason})
    return {'summary': {k: counts.get(k, 0) for k in ('in_range','review','invalid','duplicate')}, 'findings': findings, 'disclaimer': 'Demo checks only; not a food safety or batch release decision.'}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--input', required=True, help='CSV readings file')
    parser.add_argument('--profiles', required=True, help='JSON demo rules')
    parser.add_argument('--output', required=True, help='JSON findings output')
    args = parser.parse_args()
    try:
        profiles = load_profiles(args.profiles)
        with open(args.input, encoding='utf-8-sig', newline='') as handle:
            reader = csv.DictReader(handle)
            if not reader.fieldnames or not set(FIELDS).issubset(reader.fieldnames):
                raise ValueError('CSV is missing required columns')
            result = evaluate(reader, profiles)
        if Path(args.output).resolve() in (Path(args.input).resolve(), Path(args.profiles).resolve()):
            raise ValueError('output must not overwrite an input')
        Path(args.output).write_text(json.dumps(result, indent=2, allow_nan=False) + '\n', encoding='utf-8')
    except (OSError, ValueError, TypeError) as exc:
        parser.exit(2, f'Error: {exc}\n')
    print(json.dumps(result['summary'], sort_keys=True))


if __name__ == '__main__':
    main()
