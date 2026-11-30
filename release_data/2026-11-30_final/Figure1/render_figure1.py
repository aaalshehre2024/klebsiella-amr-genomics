#!/usr/bin/env python3
"""Render publication Figure 1 solely from the four packaged panel CSVs.

Usage: python render_figure1.py [--sources PATH] [--output PATH]
Requires Python 3 and matplotlib. It does not download data or edit source files.
"""
import argparse
import csv
from pathlib import Path
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.patches import Rectangle
from matplotlib.ticker import PercentFormatter

INK = '#18232c'
MUTED = '#53606a'
GRID = '#dbe1e5'
MAGENTA = '#a33b70'
PALE = '#f5eaf0'
TEAL = '#167882'
PANEL_BG = '#f4f6f7'

def read(path):
    with path.open(encoding='utf-8', newline='') as handle:
        return list(csv.DictReader(handle))

def title(ax, letter, text, subtitle=None, left=0, gap=0.075):
    ax.text(left, 1.15, letter, transform=ax.transAxes, va='bottom', ha='left', fontsize=10.4, fontweight='bold', color=INK)
    ax.text(left + gap, 1.15, text, transform=ax.transAxes, va='bottom', ha='left', fontsize=8.4, fontweight='bold', color=INK)
    if subtitle:
        ax.text(left, 1.075, subtitle, transform=ax.transAxes, va='bottom', ha='left', fontsize=7.1, color=MUTED)

def clean_bar_axis(ax, xmax):
    ax.set_xlim(0, xmax)
    ax.xaxis.grid(True, color=GRID, linewidth=0.55)
    ax.set_axisbelow(True)
    for side in ['top', 'right', 'left']:
        ax.spines[side].set_visible(False)
    ax.spines['bottom'].set_color(GRID)
    ax.tick_params(axis='y', length=0, pad=5)
    ax.tick_params(axis='x', colors=MUTED, length=2.5, width=0.6)
    ax.xaxis.set_major_formatter(PercentFormatter(xmax=100, decimals=0))

def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--sources', type=Path, default=Path(__file__).resolve().parent)
    parser.add_argument('--output', type=Path, default=Path(__file__).resolve().parent)
    args = parser.parse_args()
    args.output.mkdir(parents=True, exist_ok=True)
    a = read(args.sources / 'panel_A_collections.csv')
    b = read(args.sources / 'panel_B_allele_profiles.csv')
    c = read(args.sources / 'panel_C_accessory_markers.csv')
    d = read(args.sources / 'panel_D_triple_records.csv')
    plt.rcParams.update({'font.family': 'DejaVu Sans', 'font.size': 7.4,
                         'text.color': INK, 'axes.labelcolor': MUTED,
                         'xtick.labelsize': 6.9, 'ytick.labelsize': 7.0,
                         'pdf.fonttype': 42, 'ps.fonttype': 42, 'svg.fonttype': 'path',
                         'savefig.facecolor': 'white'})
    fig = plt.figure(figsize=(180 / 25.4, 154 / 25.4), facecolor='white')
    # Custom axes reserve enough space for accession labels and long table entries.
    ax_a = fig.add_axes([0.18, 0.59, 0.30, 0.285])
    ax_b = fig.add_axes([0.55, 0.575, 0.425, 0.298])
    ax_c = fig.add_axes([0.18, 0.145, 0.30, 0.265])
    ax_d = fig.add_axes([0.55, 0.115, 0.425, 0.291])

    # A: proportions in each export containing any NDM/selected-OXA co-detection.
    title(ax_a, 'A', 'NDM/selected-OXA co-detection', left=-0.51, gap=0.11)
    pct = [float(row['percent']) for row in a]
    ax_a.barh(range(5), pct, color=[MAGENTA] + ['#c16a94'] * 4, height=0.56, zorder=3)
    ax_a.set_yticks(range(5), [row['pds'] for row in a])
    ax_a.set_ylim(4.7, -0.7)
    clean_bar_axis(ax_a, 100)
    ax_a.set_xticks([0, 25, 50, 75, 100])
    ax_a.set_xlabel('Co-positive / all records', fontsize=7.2, labelpad=5)
    for index, row in enumerate(a):
        value = float(row['percent'])
        label = f"{int(row['co_positive']):,}/{int(row['all_records']):,} ({value:.1f}%)"
        if index == 0:
            ax_a.text(value - 2.2, index, label, ha='right', va='center', color='white', fontsize=7.1)
        else:
            ax_a.text(value + 2.8, index, label, ha='left', va='center', fontsize=7.1)

    # B: exact selected-target allele combinations, including generic NDM calls.
    ax_b.set_axis_off()
    title(ax_b, 'B', 'Two-group allele profiles', 'PDS000040355.84 | n = 317')
    ax_b.text(0.015, 0.94, 'Selected target alleles', fontsize=7.5, fontweight='bold', va='center')
    ax_b.text(0.98, 0.94, 'n (%)', fontsize=7.5, fontweight='bold', ha='right', va='center')
    ax_b.plot([0, 1], [0.895, 0.895], color=GRID, lw=0.8)
    ys = [0.81, 0.655, 0.50, 0.345, 0.19]
    for index, (y, row) in enumerate(zip(ys, b)):
        n, denom = int(row['records']), int(row['denominator'])
        if index == 0:
            ax_b.add_patch(Rectangle((0, y - 0.069), 1.0, 0.138, facecolor=PALE, edgecolor='none'))
        label = row['profile']
        if label == 'Family-level NDM + OXA-181':
            label = 'Family-level NDM\n+ OXA-181'
        elif label == 'NDM-1 + NDM-4 + OXA-181':
            label = 'NDM-1 + NDM-4\n+ OXA-181'
        ax_b.text(0.015, y, label, fontsize=7.3, va='center', linespacing=1.2,
                  fontweight='bold' if index == 0 else 'normal')
        ax_b.text(0.98, y, f'{n:,} ({100*n/denom:.1f})', fontsize=7.3, ha='right', va='center',
                  fontweight='bold' if index == 0 else 'normal')
        ax_b.plot([0, 1], [y - 0.077, y - 0.077], color=GRID, lw=0.5)
    ax_b.text(0.015, 0.035, 'Total', fontsize=7.4, fontweight='bold', va='center')
    ax_b.text(0.98, 0.035, '317 (100.0)', fontsize=7.4, fontweight='bold', ha='right', va='center')
    ax_b.set_xlim(0, 1); ax_b.set_ylim(0, 1)

    # C: overlapping additional marker calls in the 306 dominant-profile records.
    title(ax_c, 'C', 'Additional COMPLETE calls', 'NDM-4 + OXA-181 subgroup | n = 306', left=-0.51, gap=0.11)
    cpct = [100 * int(row['complete_calls']) / int(row['denominator']) for row in c]
    ax_c.barh(range(3), cpct, color=TEAL, height=0.46, zorder=3)
    ax_c.set_yticks(range(3), [r'$\it{rmtB1}$', r'$\it{bla}_{\mathrm{CTX\!-\!M\!-\!15}}$', r'$\it{bla}_{\mathrm{OXA\!-\!23}}$'])
    ax_c.set_ylim(2.65, -0.65)
    clean_bar_axis(ax_c, 105)
    ax_c.set_xticks([0, 25, 50, 75, 100])
    ax_c.set_xlabel('Records with marker / 306', fontsize=7.2, labelpad=5)
    for index, row in enumerate(c):
        value = cpct[index]
        label = f"{int(row['complete_calls']):,}/{int(row['denominator']):,} ({value:.1f}%)"
        if value > 60:
            ax_c.text(value - 2.2, index, label, ha='right', va='center', color='white', fontsize=7.1)
        else:
            ax_c.text(value + 2.8, index, label, ha='left', va='center', fontsize=7.1)
    ax_c.text(-0.52, -0.30, 'Marker counts overlap. OXA-23 is outside the\nselected OXA-48 / OXA-181 / OXA-232 panel.',
              transform=ax_c.transAxes, ha='left', va='top', fontsize=6.9, color=MUTED, linespacing=1.5)

    # D: two exact record-to-assembly links; typing is shared, not a transmission claim.
    ax_d.set_axis_off()
    title(ax_d, 'D', 'Two three-group records', 'KPC-2 + NDM-4 + OXA-181')
    for top, row in zip([0.98, 0.60], d):
        ax_d.add_patch(Rectangle((0, top - 0.30), 1.0, 0.30, facecolor=PANEL_BG, edgecolor=GRID, lw=0.6))
        ax_d.text(0.025, top - 0.075, row['pdt'], ha='left', va='center', fontsize=7.8, fontweight='bold')
        ax_d.text(0.025, top - 0.16, row['assembly'], ha='left', va='center', fontsize=7.5)
        ax_d.text(0.025, top - 0.245, 'ST16  |  KL51  |  OL3γ', ha='left', va='center', fontsize=7.5, color=TEAL)
    ax_d.text(0, 0.205, 'Exact assembly-version links; K/O calls: Typeable.', fontsize=6.9, color=MUTED, va='top')
    ax_d.text(0, 0.115, r'Both also had COMPLETE $\it{rmtB1}$ and $\it{bla}_{\mathrm{CTX\!-\!M\!-\!15}}$.',
              fontsize=6.9, color=MUTED, va='top')
    ax_d.set_xlim(0, 1); ax_d.set_ylim(0, 1)

    # Save fixed physical dimensions; all layout is inside this canvas.
    metadata = {'Title': 'NDM/selected-OXA co-detection and assembly-linked ST16 context',
                'Creator': 'render_figure1.py', 'Author': 'Study authors'}
    fig.savefig(args.output / 'Figure_1_corrected.pdf', metadata=metadata)
    fig.savefig(args.output / 'Figure_1_corrected.svg', metadata={'Title': metadata['Title'], 'Creator': 'render_figure1.py'})
    fig.savefig(args.output / 'Figure_1_corrected.png', dpi=600)
    plt.close(fig)
    print('Saved Figure_1_corrected.pdf, Figure_1_corrected.svg and Figure_1_corrected.png')

if __name__ == '__main__':
    main()
