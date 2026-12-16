#!/usr/bin/env python3
"""Validate and export the static production site to _site (no packages needed)."""
from pathlib import Path
import shutil
from check_export import reference_csvs, unlisted
from check_site import ROOT, audit, site_files

PUBLISH_SUFFIXES={'.html','.css','.js','.svg','.png','.webp','.ico','.woff2','.csv'}

BACKGROUND_FILES = {'assets/topium-loop.webm', 'assets/topium-loop.mp4'}


def build():
    errors,count=audit()
    if errors: raise SystemExit('\n'.join(errors))
    output=ROOT/'_site'
    if output.exists(): shutil.rmtree(output)
    output.mkdir()
    for path in site_files():
        relative=path.relative_to(ROOT)
        if path.is_symlink():
            raise ValueError(f'Unexpected symlink: {relative}')
        if unlisted(relative):
            continue
        if relative.parts[0] not in {'assets','contact','fvg-predictive-strength','privacy','projects','reproducibility','terms','writing'} and relative.as_posix() not in {'index.html','404.html','robots.txt','sitemap.xml','script.js','style.css','report.css','research.css','.nojekyll'}:
            continue
        if path.suffix == '.csv' and relative.as_posix() not in reference_csvs:
            continue
        if relative.parts[0] == 'reproducibility' and relative.as_posix() not in reference_csvs:
            continue
        if (path.suffix not in PUBLISH_SUFFIXES and relative.as_posix() not in BACKGROUND_FILES
                and path.name not in {'robots.txt','sitemap.xml','.nojekyll'}
                and not path.name.endswith('-OFL.txt')):
            continue
        target=output/relative;target.parent.mkdir(parents=True,exist_ok=True);shutil.copy2(path,target)
    errors,count=audit(output)
    if errors: raise SystemExit('\n'.join(errors))
    print(f'Built {count} pages in {output}; zero runtime packages.')

if __name__=='__main__': build()
