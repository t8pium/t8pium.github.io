# TOPIUM — portfolio v2

[Live site](https://t8pium.github.io/) · [Research platform](https://github.com/t8pium/fvg-predictive-strength)

A personal site for Python tools, robotics prototypes, market research, and personal writing. Plain HTML, CSS, and small vanilla-JavaScript enhancements. There are **no runtime package dependencies, remote font requests, or analytics**. The contact page submits messages through FormSubmit with a native POST flow and a local confirmation page.

## Run locally

From the repository root:

```sh
python -m http.server 8000
```

Open `http://localhost:8000`. Use a web server; asset paths are relative to the site root. Deep links are ordinary directories with `index.html`, so refreshing a project or experiment page works without a router.

## Check and build

Python 3.10+ and Node.js are sufficient; no dependency installation is needed.

```sh
python -m unittest discover -s tests -v
node --check script.js
python scripts/build_site.py
```

The build validates all pages and exports production assets to `_site/`. For deployment, select **Settings → Pages → GitHub Actions** once. The workflow validates pushes and pull requests. Only a push to `main` can deploy `_site/`. Verify the published sitemap, the 16 reference CSVs and the simulator links. Requests for `/scripts/build_site.py` and `/README.md` should return 404. Research source remains available through the GitHub links. To roll back, revert the affected commit through a reviewed PR and let the workflow deploy the previous export.

## Editing guide

- `index.html` — home, selected projects, academics, writings, contact entry point.
- `contact/` — on-site email composer, contact-specific styles, native FormSubmit POST handling, and a local confirmation page.
- `style.css` — shared tokens, navigation, home, project notes, legal pages, responsive rules.
- `research.css` — study tables, experiment links, commands and evidence summaries.
- `report.css` — the long-form standalone research report.
- `script.js` — progressive enhancements for mobile navigation, section indication, the Studio diagram, horizontal gallery and project filters. All entries and links are readable with JavaScript disabled.
- `projects/` — seven software/hardware case studies plus the FVG study and ten methodology/experiment pages.
- `writing/` — three listed working outlines. Three additional outlines and their illustrations remain in source only. To list another, update LISTED_WRITINGS in scripts/check_export.py, the home shelf, related links, sitemap and tests.
- `fvg-predictive-strength/` — static MNQ report and separate public Nasdaq replication status.
- `assets/` — local project artwork, a generated editorial collage in two WebP sizes, six geometric writing covers, a social preview and self-hosted Manrope, IBM Plex Mono and Newsreader with their OFL licenses. The collage is illustrative. The Studio screenshot, prototype photos and plotted results provide project evidence.
- `assets/topium-loop.webm` and its MP4 counterpart are the only video files included in the export. The home page plays the muted clip inline on a continuous loop.
- `assets/theme.js` — before first paint, read the local `topium.theme` preference or follow the device setting. Only a manual selection writes that key. Keep the loader before the first stylesheet.
- `scripts/`, `tests/` — static export and regression checks. Edit shared navigation in `scripts/sync_layout.py`, run it and commit the resulting static HTML. CI checks for drift.
- The first three cards lead the desktop gallery. The same list becomes a complete grid at `#archive` or when JavaScript is disabled. Add a project directory, a card with matching filter fields, the sitemap URL and a case study with evidence and limitations. Check the count link. Update version-specific copy and evidence tests together.
- The diagram in the Studio case study uses 246 SVG units per metre and Studio’s 69°, −86°, −43° home pose. Its elbow-only sweep rotates the last two links around J2, with fixed J1 and J3. Housings are illustrative. The simulator remains a separate deployment.
- Both MNQ charts use frozen one-minute touch differences × 100. Tests compare every label and the width on a 3.1 percentage-point scale against the CSV.
- `docs/PORTFOLIO_AUDIT.md` — audit decisions, validation, and limitations.

Keep each page's title, description, canonical and social metadata accurate when editing it. Update `sitemap.xml` when adding a route. Check every viewport after changing shared CSS, especially research tables and long titles.

## Content and evidence

Project claims come from the existing portfolio and linked source repositories. The keyboard tool remains private. The robotics page is a prototype write-up with a system diagram, not a substitute for a demo video. Academic scores remain as previously supplied; the site does not imply independent verification.

Published MNQ results and the unfinished public Nasdaq replication are separate. Historical research scripts and CSVs in `reproducibility/` are preserved snapshots. Use the maintained [research repository](https://github.com/t8pium/fvg-predictive-strength) for supported setup and reruns. This portfolio does not host the raw market dataset or run the experiments in the browser.
