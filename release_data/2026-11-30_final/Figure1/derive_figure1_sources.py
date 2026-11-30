#!/usr/bin/env python3
"""Derive Figure 1 source CSVs from the frozen 17-export evidence package.

Usage: python derive_figure1_sources.py --evidence /path/to/extracted/evidence --output .
Reads only the frozen source TSVs and the exact assembly-version linkage CSV.
This performs annotation-summary reproduction, not sequence reannotation.
"""
import argparse
import csv
import hashlib
import json
import re
from collections import Counter, defaultdict
from pathlib import Path

FOCAL = 'PDS000040355.84'
OXA = {'blaOXA-48', 'blaOXA-181', 'blaOXA-232'}

def complete(value):
    calls = set()
    for token in (value or '').split(','):
        if '=' in token:
            gene, status = token.rsplit('=', 1)
            if status.strip() == 'COMPLETE':
                calls.add(gene.strip())
    return calls

def target_symbols(genes):
    return {g for g in genes if g in OXA or re.fullmatch(r'bla(?:KPC|NDM)(?:-[A-Za-z0-9]+)?', g)}

def groups(genes):
    return tuple(name for name, present in [
        ('KPC', any(g == 'blaKPC' or g.startswith('blaKPC-') for g in genes)),
        ('NDM', any(g == 'blaNDM' or g.startswith('blaNDM-') for g in genes)),
        ('OXA', bool(genes & OXA))] if present)

def write_csv(path, rows):
    with path.open('w', encoding='utf-8', newline='') as handle:
        writer = csv.DictWriter(handle, fieldnames=list(rows[0]), lineterminator='\n')
        writer.writeheader()
        writer.writerows(rows)

def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--evidence', required=True, type=Path)
    parser.add_argument('--output', type=Path, default=Path(__file__).resolve().parent)
    args = parser.parse_args()
    args.output.mkdir(parents=True, exist_ok=True)
    files = sorted((args.evidence / 'Inputs/current').glob('*.tsv'))
    assert len(files) == 17
    rows, manifest = [], []
    for path in files:
        manifest.append({'relative_path': str(path.relative_to(args.evidence)),
                         'sha256': hashlib.sha256(path.read_bytes()).hexdigest(),
                         'bytes': path.stat().st_size})
        with path.open(encoding='utf-8-sig', newline='') as handle:
            for row in csv.DictReader(handle, delimiter='\t'):
                row = {key.lstrip('#'): value for key, value in row.items()}
                row['_complete'] = complete(row['AMR genotypes core'])
                row['_symbols'] = target_symbols(row['_complete'])
                row['_groups'] = groups(row['_complete'])
                rows.append(row)
    assert len(rows) == len({row['Isolate'] for row in rows}) == 20341
    by_collection = defaultdict(list)
    for row in rows:
        by_collection[row['SNP cluster']].append(row)
    panel_a = []
    for pds, collection in by_collection.items():
        positive = [row for row in collection if {'NDM', 'OXA'} <= set(row['_groups'])]
        if positive:
            panel_a.append({'pds': pds, 'co_positive': len(positive),
                            'all_records': len(collection),
                            'percent': 100 * len(positive) / len(collection)})
    panel_a.sort(key=lambda row: (-row['percent'], row['pds']))
    assert len(panel_a) == 5 and sum(row['co_positive'] for row in panel_a) == 352
    focal = by_collection[FOCAL]
    dual = [row for row in focal if row['_groups'] == ('NDM', 'OXA')]
    assert len(dual) == 317
    categories = [
        ('NDM-4 + OXA-181', {'blaNDM-4', 'blaOXA-181'}),
        ('Family-level NDM + OXA-181', {'blaNDM', 'blaOXA-181'}),
        ('NDM-4 + OXA-48', {'blaNDM-4', 'blaOXA-48'}),
        ('NDM-1 + NDM-4 + OXA-181', {'blaNDM-1', 'blaNDM-4', 'blaOXA-181'}),
        ('NDM-1 + OXA-181', {'blaNDM-1', 'blaOXA-181'})]
    panel_b = [{'profile': label, 'target_gene_symbols': ';'.join(sorted(symbols)),
                'records': sum(row['_symbols'] == symbols for row in dual),
                'denominator': len(dual)} for label, symbols in categories]
    assert [row['records'] for row in panel_b] == [306, 5, 3, 2, 1]
    dominant = [row for row in dual if row['_symbols'] == {'blaNDM-4', 'blaOXA-181'}]
    panel_c = [{'gene': gene, 'complete_calls': sum(gene in row['_complete'] for row in dominant),
                'denominator': len(dominant)} for gene in ['rmtB1', 'blaCTX-M-15', 'blaOXA-23']]
    assert [row['complete_calls'] for row in panel_c] == [306, 266, 2]
    link_path = args.evidence / 'Tables/linkage/new_PDT_to_native_assembly_links.csv'
    manifest.append({'relative_path': str(link_path.relative_to(args.evidence)),
                     'sha256': hashlib.sha256(link_path.read_bytes()).hexdigest(),
                     'bytes': link_path.stat().st_size})
    with link_path.open(encoding='utf-8', newline='') as handle:
        links = {row['pdt']: row for row in csv.DictReader(handle)}
    triple = sorted((row for row in focal if row['_groups'] == ('KPC', 'NDM', 'OXA')), key=lambda row: row['Isolate'])
    assert len(triple) == 2
    panel_d = []
    for row in triple:
        link = links[row['Isolate']]
        assert link['assembly'] == row['Assembly']
        assert row['_symbols'] == {'blaKPC-2', 'blaNDM-4', 'blaOXA-181'}
        assert (link['native_ST'], link['native_K_locus'], link['native_O_locus']) == ('ST16', 'KL51', 'OL3γ')
        assert link['native_K_typeable'] == link['native_O_typeable'] == 'Typeable'
        assert {'rmtB1', 'blaCTX-M-15'} <= row['_complete']
        panel_d.append({'pds': FOCAL, 'pdt': row['Isolate'], 'assembly': row['Assembly'],
                        'target_gene_symbols': ';'.join(sorted(row['_symbols'])),
                        'native_ST': link['native_ST'], 'native_K_locus': link['native_K_locus'],
                        'native_O_locus': link['native_O_locus'],
                        'native_K_confidence': link['native_K_typeable'],
                        'native_O_confidence': link['native_O_typeable'],
                        'rmtB1_COMPLETE': 1, 'blaCTX-M-15_COMPLETE': 1,
                        'BioSample': row['BioSample'], 'BioProject': row['BioProject']})
    assert [(row['pdt'], row['assembly']) for row in panel_d] == [
        ('PDT002808658.1', 'GCA_059218415.1'),
        ('PDT002808970.1', 'GCA_059215615.1')]
    for filename, data in [('panel_A_collections.csv', panel_a), ('panel_B_allele_profiles.csv', panel_b),
                           ('panel_C_accessory_markers.csv', panel_c), ('panel_D_triple_records.csv', panel_d)]:
        write_csv(args.output / filename, data)
    write_csv(args.output / 'input_manifest.csv', manifest)
    membership = []
    for row in rows:
        if row['SNP cluster'] == FOCAL and {'NDM', 'OXA'} <= set(row['_groups']):
            membership.append({'pds': row['SNP cluster'], 'pdt': row['Isolate'],
                               'assembly': row['Assembly'], 'target_groups': ';'.join(row['_groups']),
                               'target_gene_symbols': ';'.join(sorted(row['_symbols'])),
                               'dominant_306_subgroup': int(row in dominant),
                               'rmtB1_COMPLETE': int('rmtB1' in row['_complete']),
                               'blaCTX-M-15_COMPLETE': int('blaCTX-M-15' in row['_complete']),
                               'blaOXA-23_COMPLETE': int('blaOXA-23' in row['_complete'])})
    write_csv(args.output / 'focal_record_membership.csv', membership)
    provenance = {'source_repository_commit': 'd618942a6e0e218621cd1cf6741e11fbab1367fa',
                  'source_scope': 'Frozen 17 NCBI exports and retained exact assembly-version crosswalk',
                  'primary_records': len(rows), 'focal_collection': FOCAL,
                  'focal_co_positive_records': len(membership), 'focal_two_group_records': len(dual),
                  'dominant_selected_target_profile_records': len(dominant),
                  'all_calls': 'Literal exported COMPLETE status in AMR genotypes core',
                  'selected_OXA_symbols': sorted(OXA),
                  'interpretation': 'Selected-panel annotations and archived exact-link typing; no sequence reanalysis or phenotypic inference.'}
    (args.output / 'source_provenance.json').write_text(json.dumps(provenance, indent=2) + '\n')
    print(json.dumps(provenance, indent=2))

if __name__ == '__main__':
    main()
