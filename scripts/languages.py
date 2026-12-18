"""Render the combined GitHub language bytes of the two featured projects."""
from collections import Counter
from html import escape
import json
from pathlib import Path
import sys


def render(reports):
    counts = Counter()
    for report in reports:
        if not report or not all(isinstance(n, int) and n > 0 for n in report.values()):
            raise ValueError("Expected positive language byte counts")
        counts.update(report)
    total = sum(counts.values())
    rows = counts.most_common(3)
    remainder = total - sum(n for _, n in rows)
    if remainder:
        rows.append(('Other', remainder))
    colors = ['#679eff', '#aa85ff', '#ffcf65', '#ff649b']
    svg = ['<svg xmlns="http://www.w3.org/2000/svg" width="900" height="148" viewBox="0 0 900 148">',
           '<title>GitHub language bytes across sxPanel and Snipz Admin Menu</title>',
           '<rect width="900" height="148" rx="20" fill="#0d101b"/>',
           '<clipPath id="bar"><rect x="30" y="21" width="840" height="16" rx="8"/></clipPath>',
           '<g font-family="Arial, sans-serif" font-size="30">']
    start = 30
    cumulative = 0
    for i, (name, size) in enumerate(rows):
        cumulative += size
        end = 30 + round(840 * cumulative / total)
        x = 42 + 435 * (i % 2)
        y = 80 + 43 * (i // 2)
        svg.extend([
            f'<rect clip-path="url(#bar)" x="{start}" y="21" width="{end-start}" height="16" fill="{colors[i]}"/>',
            f'<circle cx="{x}" cy="{y-10}" r="10" fill="{colors[i]}"/>',
            f'<text x="{x+25}" y="{y}" fill="#eff2ff">{escape(name)}</text>',
            f'<text x="{x+390}" y="{y}" text-anchor="end" fill="{colors[i]}">{size/total:.1%}</text>',
        ])
        start = end
    return '\n'.join(svg + ['</g></svg>', ''])


if __name__ == '__main__':
    reports = [json.loads(Path(path).read_text()) for path in sys.argv[1:]]
    if len(reports) != 2:
        raise ValueError("Supply both featured projects' language reports")
    Path('profile/assets/languages.svg').write_text(render(reports))
