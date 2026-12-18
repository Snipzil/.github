"""Draw the last 365 days of Snipzil's GitHub contribution calendar."""
from datetime import date, timedelta
from itertools import groupby
from pathlib import Path
import json
import sys

colors = ['#202433', '#234958', '#287b86', '#43b9bb', '#90fff1']


def render(counts):
    end = max(counts)
    start = end - timedelta(days=364)
    days = [start + timedelta(days=i) for i in range(365)]
    values = [counts[d] for d in days]  # Reject incomplete responses.
    active = sorted(n for n in values if n)
    longest = max((len(list(run)) for flag, run in groupby(values, bool) if flag), default=0)
    stats = [(sum(values), 'Contributions'), (len(active), 'Active days'), (longest, 'Best streak')]
    svg = ['<svg xmlns="http://www.w3.org/2000/svg" width="900" height="328" viewBox="0 0 900 328">',
           f'<title>{start} to {end}: {sum(values)} contributions, {len(active)} active days, longest streak {longest} days</title>',
           '<rect width="900" height="328" rx="22" fill="#0d101b"/>',
           '<g font-family="Arial, sans-serif" text-anchor="middle">']
    for (number, label), x, tint in zip(stats, (150, 450, 750), ('#90fff1', '#ad9cff', '#ff78af')):
        suffix = 'd' if label == 'Best streak' else ''
        svg.append(f'<text x="{x}" y="55" font-size="44" font-weight="bold" fill="{tint}">{number:,}{suffix}</text>')
        svg.append(f'<text x="{x}" y="87" font-size="25" fill="#ecedf5">{label}</text>')
    svg.append('</g><g font-family="Arial, sans-serif" font-size="19" fill="#b4bbcf">')
    offset = (start.weekday() + 1) % 7
    last_label = -70
    paths = [[] for _ in colors]
    for i, (day, n) in enumerate(zip(days, values)):
        col, row = divmod(i + offset, 7)
        x, y = 27 + col * 16, 144 + row * 16
        if (day.day == 1 or (i == 0 and day.day <= 7)) and x - last_label >= 55 and x <= 840:
            svg.append(f'<text x="{x}" y="130">{day:%b}</text>')
            last_label = x
        level = 0 if not n else 1 + sum(n > active[len(active)*q//4] for q in (1, 2, 3))
        paths[level].append(f'M{x} {y}h13v13h-13Z')
    for color, path in zip(colors, paths):
        if path:
            svg.append(f'<path fill="{color}" d="{"".join(path)}"/>')
    svg.append(f'<text x="27" y="299">{start:%d %b %Y} – {end:%d %b %Y}</text>')
    svg.append('<text x="665" y="299">Less</text><text x="819" y="299">More</text>')
    for i, color in enumerate(colors):
        svg.append(f'<rect x="{715+20*i}" y="284" width="16" height="16" rx="3" fill="{color}"/>')
    return '\n'.join(svg + ['</g></svg>', ''])


if __name__ == '__main__':
    calendar = json.load(sys.stdin)['data']['user']['contributionsCollection']['contributionCalendar']
    counts = {date.fromisoformat(d['date']): d['contributionCount']
              for week in calendar['weeks'] for d in week['contributionDays']}
    Path('profile/assets/activity.svg').write_text(render(counts), encoding='utf-8')
