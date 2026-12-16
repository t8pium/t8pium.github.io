"""Check the complete deployment artifact, including frozen evidence."""
from pathlib import Path
import hashlib
import json
import xml.etree.ElementTree as ET

ROOT = Path(__file__).resolve().parents[1]
manifest = json.loads((ROOT / 'docs/research-snapshot-sha256.json').read_text())
reference_csvs = {k: v for k, v in manifest.items() if k.endswith('.csv')}


# Retain the other outlines and their covers in the source tree for future editing.
LISTED_WRITINGS = {'character-psychology', 'decision-making', 'story-structure'}


def unlisted(path):
    if path.parts[0] == 'writing':
        return len(path.parts) < 3 or path.parts[1] not in LISTED_WRITINGS
    return (path.parts[:2] == ('assets', 'editorial') and path.suffix == '.svg'
            and (ROOT / 'writing' / path.stem).is_dir() and path.stem not in LISTED_WRITINGS)


def verify(root):
    files = {p.relative_to(root).as_posix() for p in root.rglob('*') if p.is_file()}
    if not reference_csvs or {s for s in files if s.endswith('.csv')} != set(reference_csvs):
        raise ValueError('Published CSV list differs from the approved snapshot')
    for name, expected in reference_csvs.items():
        if hashlib.sha256((root / name).read_bytes()).hexdigest() != expected:
            raise ValueError('Published CSV content changed')
    for name in files:
        p = Path(name)
        if unlisted(p):
            raise ValueError(f'Unlisted writing in export: {name}')
        if p.parts[0] in {'docs', 'tests', 'scripts', '.github'} or p.suffix in {'.md', '.py', '.map', '.zip', '.exe'}:
            raise ValueError(f'Unexpected development file in export: {name}')
    urls = [e.text for e in ET.parse(root / 'sitemap.xml').iterfind('.//{*}loc')]
    expected = {'https://t8pium.github.io/' + n.removesuffix('index.html')
                for n in files if n.endswith('index.html') and n != 'contact/sent/index.html'}
    if set(urls) != expected or len(set(urls)) != len(urls):
        raise ValueError(f'Sitemap mismatch: {set(urls) ^ expected}')
    print(f'Validated {len(files)} deployed files, {len(urls)} canonical routes and {len(reference_csvs)} CSVs.')


if __name__ == '__main__':
    verify(ROOT / '_site')
