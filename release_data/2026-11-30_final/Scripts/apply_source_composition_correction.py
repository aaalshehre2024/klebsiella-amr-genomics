#!/usr/bin/env python3
"""Apply the documented location-missingness correction to a copied T01b table.

All original data archives remain unchanged. Only explicit-missing and reported-
location count columns are updated from a regenerated T16 composition table.
"""
import argparse
import csv
import hashlib
import json
from pathlib import Path


def read(path):
    with path.open(encoding='utf-8-sig', newline='') as f:
        r = csv.DictReader(f)
        return r.fieldnames, list(r)


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('--original-file', required=True, type=Path)
    p.add_argument('--composition', required=True, type=Path)
    p.add_argument('--output', required=True, type=Path)
    args = p.parse_args()
    assert args.original_file.resolve() != args.output.resolve(), 'Preserve the original file.'
    fields, original = read(args.original_file)
    _, composition = read(args.composition)
    new = {r['collection']: r for r in composition}
    assert len(new) == len(original) == 17
    changed, result = [], []
    for old in original:
        row = dict(old)
        comp = new[old['collection']]
        assert old['records'] == comp['PDT_records']
        assert old['location_blank'] == comp['location_blank']
        for field in ['location_explicit_missing_text', 'location_reported_values']:
            row[field] = comp[field]
            if row[field] != old[field]:
                changed.append({'collection':old['collection'], 'field':field,
                                'old':old[field], 'new':row[field]})
        assert sum(int(row[k]) for k in ['location_blank','location_explicit_missing_text',
                   'location_reported_values']) == int(row['records'])
        result.append(row)
    assert len(changed) == 8
    args.output.parent.mkdir(parents=True, exist_ok=True)
    with args.output.open('w', encoding='utf-8', newline='') as f:
        w = csv.DictWriter(f, fieldnames=fields, lineterminator='\n')
        w.writeheader()
        w.writerows(result)
    report = {'status':'PASS', 'reason':"Recognize literal 'missing:' location values as explicit missingness.",
        'changed_cells':changed,'reclassified_records':29,
        'other_table_cells_unchanged':True,
        'input_sha256':hashlib.sha256(args.original_file.read_bytes()).hexdigest(),
        'composition_sha256':hashlib.sha256(args.composition.read_bytes()).hexdigest(),
        'output_sha256':hashlib.sha256(args.output.read_bytes()).hexdigest()}
    args.output.with_suffix('.correction.json').write_text(json.dumps(report,indent=2)+'\n')
    print(json.dumps(report,indent=2))


if __name__=='__main__':
    main()
