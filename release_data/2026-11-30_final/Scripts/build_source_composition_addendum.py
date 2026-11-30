#!/usr/bin/env python3
"""Summarize frozen source composition; correct explicit missing-location tokens.

Reads an extracted 8-Nov-2026 evidence package. Writes only to --output.
Does not query NCBI, infer retrieval dates, impute metadata, or change inputs.
Country/territory labels are the exact trimmed prefix before ':' in Location;
synonyms remain separate. Collection-year bounds preserve interval endpoints.
"""
import argparse
import csv
import datetime as dt
import hashlib
import json
import re
from collections import Counter
from pathlib import Path


def read_csv(path, delimiter=','):
    with path.open(encoding='utf-8-sig', newline='') as f:
        reader = csv.DictReader(f, delimiter=delimiter)
        return [{k.removeprefix('#'): v for k, v in row.items()} for row in reader]


def write_csv(path, rows, fields=None):
    with path.open('w', encoding='utf-8', newline='') as f:
        w = csv.DictWriter(f, fieldnames=fields or list(rows[0]), lineterminator='\n')
        w.writeheader()
        w.writerows(rows)


TOKENS = {'not collected', 'not provided', 'restricted access', 'not applicable',
          'unknown', 'missing', 'n/a', 'na', 'null', 'none'}


def missing_kind(value):
    s = value.strip()
    if not s:
        return 'blank'
    if s.lower() in TOKENS or s.lower().startswith('missing:'):
        return 'explicit_missing_text'
    return 'reported_value'


def date_bounds(value):
    """Validate observed ISO partial dates, dates, timestamps, or date intervals.

    No absent month/day is supplied. Returns only years already present.
    """
    if missing_kind(value) != 'reported_value':
        return None
    endpoints = value.strip().split('/')
    if len(endpoints) not in {1, 2}:
        raise ValueError('Unsupported collection date: ' + value)
    ys = []
    for endpoint in endpoints:
        if re.fullmatch(r'\d{4}', endpoint):
            year = int(endpoint)
            if not 1 <= year <= 9999:
                raise ValueError(endpoint)
        elif re.fullmatch(r'\d{4}-\d{2}', endpoint):
            year, month = map(int, endpoint.split('-'))
            if not 1 <= month <= 12:
                raise ValueError(endpoint)
        elif re.fullmatch(r'\d{4}-\d{2}-\d{2}', endpoint):
            year = dt.date.fromisoformat(endpoint).year
        elif re.fullmatch(r'\d{4}-\d{2}-\d{2}T\d{2}:\d{2}:\d{2}Z', endpoint):
            year = dt.datetime.fromisoformat(endpoint.replace('Z', '+00:00')).year
        else:
            raise ValueError('Unsupported collection date: ' + value)
        ys.append(year)
    if ys[-1] < ys[0]:
        raise ValueError('Reversed year interval: ' + value)
    return min(ys), max(ys)


def pct(n, d):
    return round(100 * n / d, 3) if d else ''


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('--evidence', required=True, type=Path)
    p.add_argument('--output', required=True, type=Path)
    args = p.parse_args()
    root = args.evidence.resolve()
    out = args.output.resolve()
    out.mkdir(parents=True, exist_ok=True)
    linkpath = root / 'Tables/linkage/new_PDT_to_native_assembly_links.csv'
    linkrows = read_csv(linkpath)
    links = {r['pdt']: r for r in linkrows}
    assert len(links) == len(linkrows) == 16026
    sources = []
    rows_by_collection = {}
    for f in sorted((root / 'Inputs/current').glob('*.tsv')):
        rows = read_csv(f, '\t')
        ids = {r['SNP cluster'] for r in rows}
        assert len(ids) == 1
        collection = next(iter(ids))
        assert collection not in rows_by_collection
        rows_by_collection[collection] = rows
        b = f.read_bytes()
        sources.append({'source': str(f.relative_to(root)), 'bytes': len(b),
                        'sha256': hashlib.sha256(b).hexdigest()})
    all_rows = [r for rows in rows_by_collection.values() for r in rows]
    assert len(rows_by_collection) == 17
    assert len(all_rows) == len({r['Isolate'] for r in all_rows}) == 20341
    assert all(re.fullmatch(r'PRJ[A-Z]+\d+', r['BioProject']) for r in all_rows)
    by_id = {r['Isolate']: r for r in all_rows}
    assert set(links) <= set(by_id)
    assert all(by_id[pdt]['Assembly'] == link['assembly'] for pdt, link in links.items())
    b = linkpath.read_bytes()
    sources.append({'source': str(linkpath.relative_to(root)), 'bytes': len(b),
                    'sha256': hashlib.sha256(b).hexdigest()})

    integrated, locations, countries, projects, dates, missing, affected = [], [], [], [], [], [], []
    corrections = []
    for collection, rows in sorted(rows_by_collection.items()):
        n = len(rows)
        loc_kind = Counter(missing_kind(r['Location']) for r in rows)
        loc = Counter(r['Location'] for r in rows)
        country = Counter(r['Location'].split(':', 1)[0].strip()
                          for r in rows if missing_kind(r['Location']) == 'reported_value')
        project = Counter(r['BioProject'] for r in rows)
        date = Counter(r['Collection date'] for r in rows)
        years = [date_bounds(r['Collection date']) for r in rows
                 if missing_kind(r['Collection date']) == 'reported_value']
        date_kind = Counter(missing_kind(r['Collection date']) for r in rows)
        leader_country, country_n = sorted(country.items(), key=lambda x: (-x[1], x[0]))[0]
        leader_project, project_n = sorted(project.items(), key=lambda x: (-x[1], x[0]))[0]
        valid = sum(bool(re.fullmatch(r'GC[AF]_\d+\.\d+', r['Assembly'])) for r in rows)
        linked = sum(r['Isolate'] in links for r in rows)
        vir = sum(bool(r.get('Virulence genotypes', '').strip()) for r in rows)
        count_new = sum(r['Location'].strip().lower().startswith('missing:') for r in rows)
        if count_new:
            corrections.append({'collection': collection,
                'location_blank_unchanged': loc_kind['blank'],
                'old_explicit_missing_text': loc_kind['explicit_missing_text'] - count_new,
                'corrected_explicit_missing_text': loc_kind['explicit_missing_text'],
                'old_reported_location_values': loc_kind['reported_value'] + count_new,
                'corrected_reported_location_values': loc_kind['reported_value'],
                'reclassified_records': count_new,
                'reclassified_literal': 'missing: data agreement established pre-2023'})
        integrated.append({'collection': collection, 'PDT_records': n,
            'valid_assembly_versions': valid, 'exact_native_links': linked,
            'exact_link_percent_all_records': pct(linked,n),
            'exact_link_percent_valid_assemblies': pct(linked,valid),
            'core_AMR_populated': sum(bool(r['AMR genotypes core'].strip()) for r in rows),
            'virulence_populated': vir, 'virulence_unavailable': n-vir,
            'virulence_populated_percent': pct(vir,n),
            'location_blank': loc_kind['blank'],
            'location_explicit_missing_text': loc_kind['explicit_missing_text'],
            'location_reported_values': loc_kind['reported_value'],
            'distinct_country_territory_labels_as_exported': len(country),
            'dominant_country_territory_label': leader_country,
            'dominant_country_territory_records': country_n,
            'dominant_country_percent_reported_locations': pct(country_n,loc_kind['reported_value']),
            'dominant_country_percent_all_records': pct(country_n,n),
            'collection_date_blank': date_kind['blank'],
            'collection_date_explicit_missing_text': date_kind['explicit_missing_text'],
            'collection_date_reported_records': len(years),
            'minimum_reported_collection_year': min(a for a,b in years),
            'maximum_reported_collection_year': max(b for a,b in years),
            'collection_date_interval_records': sum('/' in r['Collection date'] for r in rows),
            'BioProject_populated': n, 'distinct_BioProjects': len(project),
            'dominant_BioProject': leader_project, 'dominant_BioProject_records': project_n,
            'dominant_BioProject_percent_all_records': pct(project_n,n)})
        for val,k in sorted(loc.items()):
            locations.append({'collection': collection,'Location_as_exported': val,
                              'classification': missing_kind(val),'records':k})
            if missing_kind(val) != 'reported_value':
                missing.append({'collection': collection,'field':'Location','literal_value':val,
                                'classification':missing_kind(val),'records':k})
        for val,k in sorted(country.items(),key=lambda x:(-x[1],x[0])):
            countries.append({'collection':collection,'country_territory_label_as_exported':val,
                              'records':k,'denominator_reported_locations':loc_kind['reported_value']})
        for val,k in sorted(project.items(),key=lambda x:(-x[1],x[0])):
            projects.append({'collection':collection,'BioProject':val,'records':k,
                             'denominator_all_records':n})
        for val,k in sorted(date.items()):
            yr = date_bounds(val)
            dates.append({'collection':collection,'collection_date_as_exported':val,'records':k,
                          'minimum_reported_year':yr[0] if yr else '',
                          'maximum_reported_year':yr[1] if yr else ''})
        for r in rows:
            if r['Location'].strip().lower().startswith('missing:'):
                affected.append({'collection':collection,'PDT':r['Isolate'],'BioSample':r['BioSample'],
                                 'assembly':r['Assembly'],'BioProject':r['BioProject'],
                                 'Location_as_exported':r['Location'],
                                 'old_classification':'reported_value',
                                 'corrected_classification':'explicit_missing_text'})

    assert len(affected) == 29
    assert sum(r['location_blank'] for r in integrated) == 990
    assert sum(r['location_explicit_missing_text'] for r in integrated) == 137
    assert sum(r['location_reported_values'] for r in integrated) == 19214
    assert sum(r['collection_date_blank'] for r in integrated) == 2637
    assert sum(r['collection_date_explicit_missing_text'] for r in integrated) == 0
    assert sum(r['collection_date_reported_records'] for r in integrated) == 17704
    assert sum(r['exact_native_links'] for r in integrated) == 16026
    assert sum(r['virulence_populated'] for r in integrated) == 16409
    assert len({r['BioProject'] for r in all_rows}) == 1168
    outputs = {'T16_integrated_source_composition.csv': integrated,
        'T16a_location_value_counts.csv': locations,
        'T16b_country_territory_counts.csv': countries,
        'T16c_BioProject_counts.csv': projects,
        'T16d_collection_date_values.csv': dates,
        'T16e_missing_location_values.csv': missing,
        'T16f_missingness_cell_corrections.csv': corrections,
        'T16g_reclassified_missing_location_records.csv': affected,
        'INPUT_MANIFEST.csv': sources}
    for name, values in outputs.items():
        write_csv(out/name, values)
    country_all = Counter(r['Location'].split(':',1)[0].strip() for r in all_rows
                          if missing_kind(r['Location']) == 'reported_value')
    report = {'status':'PASS','scope':'Frozen metadata source composition and explicit-missingness correction',
        'primary_records':20341,'collections':17,'linked_records':16026,
        'location_blank':990,'location_explicit_missing':137,'location_reported':19214,
        'additional_explicit_missing_records':29,
        'location_missing_literals':dict(Counter(r['Location'] for r in all_rows
            if missing_kind(r['Location']) == 'explicit_missing_text')),
        'reported_collection_date_records':17704,'collection_date_blank':2637,
        'collection_date_explicit_missing':0,
        'minimum_reported_year':min(r['minimum_reported_collection_year'] for r in integrated),
        'maximum_reported_year':max(r['maximum_reported_collection_year'] for r in integrated),
        'distinct_BioProjects':len({r['BioProject'] for r in all_rows}),
        'top_country_territory_labels':country_all.most_common(10),
        'country_label_rule':"Trimmed source prefix before first colon; synonyms and territories are not standardized.",
        'date_rule':"Years present in ISO partial dates, dates, timestamps and both interval endpoints; no imputation.",
        'missingness_rule':"Blank versus explicit missingness tokens or any case-insensitive 'missing:' prefix versus reported value.",
        'unchanged_endpoints':'AMR/virulence and typing summaries are unaffected by location recategorization.',
        'limitations':['Collection-year bounds are metadata bounds, not retrieval dates or evidence of continuous sampling.',
                       'Metadata composition does not establish a sampling frame or representative populations.',
                       'No metadata value was inferred from geography, project labels, dates, or biological outcomes.']}
    (out/'SOURCE_COMPOSITION_VERIFICATION.json').write_text(json.dumps(report,indent=2)+'\n')
    manifest=[]
    for f in sorted(out.iterdir()):
        if f.is_file() and f.name!='OUTPUT_SHA256SUMS.txt':
            manifest.append(hashlib.sha256(f.read_bytes()).hexdigest()+'  '+f.name)
    (out/'OUTPUT_SHA256SUMS.txt').write_text('\n'.join(manifest)+'\n')
    print(json.dumps(report,indent=2))


if __name__=='__main__':
    main()
