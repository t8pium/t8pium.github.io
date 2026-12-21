"""Regression gates for broken navigation and accidental evidence changes."""
import csv
import hashlib
import json
from pathlib import Path
import sys
import unittest
import re
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'scripts'))
from check_site import ROOT, Page, audit, resolve_local
from check_export import LISTED_WRITINGS, unlisted

class SiteTests(unittest.TestCase):
    def test_all_routes_and_assets(self):
        errors,count=audit()
        self.assertGreaterEqual(count,24)
        self.assertEqual(errors,[],'\n'.join(errors))
    def test_relative_links_resolve_from_nested_routes(self):
        source=ROOT/'projects/fvg-predictive-strength/experiments/01-raw-fill/index.html'
        self.assertEqual(resolve_local(source,'../../')[0],ROOT/'projects/fvg-predictive-strength/index.html')
    def test_project_deployment_boundary(self):
        source=ROOT/'index.html'
        origin='https://t8pium.github.io'
        demo=origin+'/topium-manipulator-studio/'
        self.assertIsNone(resolve_local(source,demo))
        standalone=demo+'TOPIUM-Manipulator-Studio.html'
        self.assertIsNone(resolve_local(source,standalone))
        case=(ROOT/'projects/manipulator-studio/index.html').read_text(encoding='utf-8')
        self.assertIn('href="'+standalone+'" download="TOPIUM-Manipulator-Studio.html"',case)
        self.assertIn('v1.2.0',case)
        self.assertIn('73.2 mm',case)
        self.assertEqual(resolve_local(source,origin+'/projects/manipulator-studio/')[0],
                         ROOT/'projects/manipulator-studio/index.html')
        for invalid in (demo+'missing.html',origin+'/topium-manipulator-studi0/'):
            target,_=resolve_local(source,invalid)
            self.assertFalse(target.is_file())
    def test_manipulator_studio_links_and_evidence(self):
        demo='https://t8pium.github.io/topium-manipulator-studio/'
        repo='https://github.com/t8pium/topium-manipulator-studio'
        for name in ('index.html','projects/manipulator-studio/index.html'):
            page=(ROOT/name).read_text(encoding='utf-8')
            parsed=Page(page)
            links=[a.get('href') for tag,a in parsed.tags if tag=='a']
            self.assertEqual(links.count(demo),1)
            self.assertIn(repo,links)
            self.assertIn('Live Demo',page)
            self.assertNotIn('manipulator-studio-cover.svg',page)
            self.assertNotIn('deployment pending',page.lower())
            images={a['src']:a for tag,a in parsed.tags if tag=='img'}
            files=['studio'] if name=='index.html' else ['studio','planning','workspace','mobile','behind','carry']
            for file in files:
                src='/assets/manipulator-studio/'+file+'.png'
                self.assertTrue(images[src].get('alt'))
                png=(ROOT/src.lstrip('/')).read_bytes()
                self.assertEqual(png[:8],bytes.fromhex('89504e470d0a1a0a'))
                for offset,attr in [(16,'width'),(20,'height')]:
                    self.assertEqual(int(images[src][attr]),int.from_bytes(png[offset:offset+4],'big'))
    def test_published_snapshots_have_not_changed(self):
        manifest=json.loads((ROOT/'docs/research-snapshot-sha256.json').read_text())
        for name,digest in manifest.items():
            self.assertEqual(hashlib.sha256((ROOT/name).read_bytes()).hexdigest(),digest,name)
    def test_homepage_numbers_match_published_evidence(self):
        with (ROOT/'reproducibility/fvg-predictive-strength/reference_results/deep1m_main_results.csv').open() as handle:
            rows=list(csv.DictReader(handle))
        values={r['test']:float(r['Difference'])*100 for r in rows}
        self.assertEqual(f"{values['touch_5']:.2f}",'3.03')
        self.assertEqual(f"{values['touch_60']:.2f}",'0.58')
        self.assertEqual(f"{values['touch_1380']:.3f}",'0.003')
        homepage=(ROOT/'index.html').read_text()
        for value in ['+3.03','+0.58','+0.003']:self.assertIn(value,homepage)
        for name in ['index.html', 'projects/fvg-predictive-strength/index.html']:
            text=(ROOT/name).read_text()
            bars=re.findall(r'data-horizon="(\d+)".*?--size:([.\d]+)%.*?<strong>([+.\d]+)</strong>',text)
            self.assertEqual([h for h,_,_ in bars],['5','15','30','60','240','1380'])
            for horizon, width, label in bars:
                difference=values['touch_'+horizon]
                self.assertAlmostEqual(float(width), difference / 3.1 * 100, places=4)
                self.assertEqual(label, f'{difference:+.3f}' if horizon=='1380' else f'{difference:+.2f}')

    def test_project_index_and_notes(self):
        home=(ROOT/'index.html').read_text()
        entries=re.findall(r'<li data-fields="([a-z ]+)"[^>]*>.*?<h3><a href="([^"]+)"',home,re.S)
        targets={'/projects/'+p.parent.name+'/' for p in (ROOT/'projects').glob('*/index.html')}
        self.assertEqual({href for _,href in entries},targets)
        self.assertEqual(len(entries),len(targets))
        self.assertGreaterEqual(len(entries),7)
        groups={g for fields,_ in entries for g in fields.split()}
        self.assertEqual(groups|{'all'},set(re.findall(r'data-filter="([a-z]+)"',home)))
        for note in (ROOT/'writing').glob('*/index.html'):
            self.assertEqual('/writing/'+note.parent.name+'/' in home,note.parent.name in LISTED_WRITINGS)
        self.assertNotIn('aria-roledescription="carousel"',home)

    def test_preference_loads_before_paint(self):
        from check_site import site_files
        for path in site_files():
            if path.suffix != '.html': continue
            text=path.read_text()
            self.assertLess(text.index('/assets/theme.js'),text.index('rel="stylesheet"'))
            self.assertEqual(Page(text).ids.count('theme'),1)
            self.assertEqual(Page(text).ids.count('backgroundLoop'), int(path == ROOT/'index.html'))
            self.assertNotIn('backgroundToggle',text)
        script=(ROOT/'assets/theme.js').read_text()
        self.assertIn('prefers-color-scheme',script)
        self.assertEqual(script.count('localStorage.setItem'),1)
        self.assertIn('topium.theme',(ROOT/'privacy/index.html').read_text())

    def test_project_media_and_writing_covers(self):
        home=(ROOT/'index.html').read_text()
        self.assertNotIn('id="elbow"',home)
        self.assertIn('id="elbow"',(ROOT/'projects/manipulator-studio/index.html').read_text())
        cards=re.findall(r'<li data-fields=.*?</li>',home,re.S)
        self.assertEqual(len(cards),8)
        for card in cards:
            self.assertRegex(card,r'<img |<figure class="result"')
            self.assertIn('class="chips"',card)
        self.assertEqual(home.count('<article>'),3)
        self.assertEqual(home.count('<span>Outline</span>'),3)
        for note in (ROOT/'writing').glob('*/index.html'):
            image='assets/editorial/'+note.parent.name+'.svg'
            self.assertIn('/'+image,note.read_text())
            self.assertEqual('/'+image in home,note.parent.name in LISTED_WRITINGS)
            self.assertEqual(unlisted(Path(image)),unlisted(note.relative_to(ROOT)))

    def test_public_writings(self):
        self.assertEqual(LISTED_WRITINGS,{'character-psychology','decision-making','story-structure'})
        for slug in ['systems-thinking','technical-notes','build-logs']:
            archived=Path('writing')/slug/'index.html'
            self.assertTrue((ROOT/archived).is_file())
            self.assertTrue(unlisted(archived))
            for path in [ROOT/'sitemap.xml',ROOT/'index.html',*(ROOT/'writing'/name/'index.html' for name in LISTED_WRITINGS)]:
                self.assertNotIn('/writing/'+slug+'/',path.read_text())

    def test_personal_profile_and_motion(self):
        home=(ROOT/'index.html').read_text()
        profile=home.split('id="about"')[1].split('</section>')[0]
        for url in ('github.com/t8pium','www.instagram.com/t8pium','www.tiktok.com/@t8pium'):
            self.assertIn('href="https://'+url+'"',profile)
        self.assertNotIn('/projects/',profile)
        for text in ['id="print"','https://x.com/','https://twitter.com/','backgroundToggle','watermark']:
            self.assertNotIn(text,home)
        video, = [attrs for tag,attrs in Page(home).tags if tag == 'video']
        for attr in ('autoplay','muted','loop','playsinline'):
            self.assertIn(attr,video)
        self.assertNotIn('controls',video)
        for ext in ('webm','mp4'):
            filename='assets/topium-loop.'+ext
            self.assertIn('/'+filename,home)
            self.assertLess((ROOT/filename).stat().st_size,100000)
        css=(ROOT/'style.css').read_text()
        self.assertNotIn('logo-spin',css)
        self.assertNotIn('topium-turn.gif',css)

    def test_visible_results(self):
        profile=(ROOT/'index.html').read_text().split('id="academics"')[1].split('</section>')[0]
        self.assertNotIn('<details',profile)
        self.assertNotIn('hidden',profile)
        for number in ('98.3','1390','8.0','680','710','8.0 / 9.0','7.5 / 7.0'):
            self.assertIn(number,profile)
        self.assertEqual(profile.count('5 / 5'),4)
        self.assertEqual(profile.count('4 / 5'),1)

    def test_layout_stays_synchronised(self):
        from sync_layout import layout, site_files
        for path in site_files():
            if path.suffix=='.html':
                text=path.read_text()
                self.assertEqual(text,layout(path,text),str(path))

    def test_publication_boundaries(self):
        case=ROOT/'projects'
        self.assertIn('original source and calibration records are missing',(case/'robotic-hand/index.html').read_text())
        self.assertIn('Physical Windows acceptance',(case/'automatic-keyboard-presser/index.html').read_text())
        self.assertIn('replication unfinished',(case/'fvg-predictive-strength/index.html').read_text())
        for path in [ROOT/'index.html',*case.glob('*/index.html')]:
            self.assertNotIn('github.com/t8pium/automatic-keyboard-presser',path.read_text())
            self.assertNotRegex(path.read_text(),r'href="[^"]+\.exe"')

    def test_current_project_evidence(self):
        home=(ROOT/'index.html').read_text()
        case=(ROOT/'projects/manipulator-studio/index.html').read_text()
        for page in (home,case):
            self.assertIn('v1.2.0',page)
        self.assertIn('135 engine and component tests and 22 Chromium tests',case)
        self.assertIn('49218580845',case)
        usb=(ROOT/'projects/usb-intro/index.html').read_text()
        self.assertIn('v0.2.0-beta.1',usb)
        self.assertIn('Physical testing pending',usb)
        self.assertIn('/projects/usb-intro/',home)
        self.assertIn('/projects/usb-intro/',(ROOT/'sitemap.xml').read_text())

    def test_office_to_pdf_lite_project(self):
        case=(ROOT/'projects/office-to-pdf-lite/index.html').read_text()
        home=(ROOT/'index.html').read_text()
        self.assertIn('View all 8 projects',home)
        self.assertIn('/projects/office-to-pdf-lite/',home)
        self.assertIn('https://github.com/t8pium/office-to-pdf-lite',case)
        self.assertIn('DOCX and XLSX originals are always preserved',case)
        self.assertIn('still need local verification',case)
        self.assertIn('/projects/office-to-pdf-lite/',(ROOT/'sitemap.xml').read_text())

    def test_deep_links_preserved(self):
        ids=Page((ROOT/'index.html').read_text()).ids
        for anchor in ['home','work','quant','about','academics','writing','social']: self.assertIn(anchor,ids)
    def test_primary_navigation_exists_without_javascript(self):
        home=Page((ROOT/'index.html').read_text())
        hrefs={a.get('href') for tag,a in home.tags if tag=='a'}
        self.assertTrue({'#work','#about','#writing','#social'}<=hrefs)
        css=(ROOT/'style.css').read_text()
        self.assertIn('.nav-ready .nav-menu',css)
        self.assertNotIn('.js .reveal',css)
    def test_no_runtime_service_or_reveal_dependency(self):
        script=(ROOT/'script.js').read_text()
        for forbidden in ['fetch(', 'localStorage', 'setInterval(', 'innerHTML']:
            self.assertNotIn(forbidden,script)
    def test_fonts_and_social_card_exist(self):
        for name in ['assets/fonts/manrope-latin.woff2','assets/fonts/ibm-plex-mono-latin.woff2','assets/social-preview.png']:
            self.assertGreater((ROOT/name).stat().st_size,1000)

if __name__=='__main__':unittest.main()
