"""Keep the static navigation and footer in sync. Run after editing this file."""
import re
from check_site import site_files, ROOT

def layout(path, text):
    home = path == ROOT / 'index.html'
    prefix = '' if home else '/'
    links = [('work', 'Projects'), ('about', 'About'), ('writing', 'Writings'), ('social', 'Contact')]
    current = {'projects': 'work', 'writing': 'writing', 'contact': 'social'}.get(path.relative_to(ROOT).parts[0])
    items = []
    for anchor, title in links:
        marker = ' aria-current="location"' if current == anchor else ''
        items.append(f'        <li><a href="{prefix}#{anchor}"{marker}>{title}</a></li>')
    menu = '\n'.join(items)
    motion = """
      <button hidden id="backgroundToggle" type="button" aria-label="Pause background rotation" title="Pause background rotation">
        <svg aria-hidden="true" width="20" height="20" viewBox="0 0 24 24" fill="currentColor">
          <path class="pause" d="M6 4h4v16H6zm8 0h4v16h-4z"/>
          <path class="play" d="M6 3v18l14-9z"/>
        </svg>
      </button>""" if home else ""
    header = f"""<header class="site-header" id="siteHeader">
    <nav aria-label="Primary navigation" class="nav shell">
      <a aria-label="TOPIUM home" class="brand" href="/"><img alt="" width="36" height="36" src="/assets/logo-mark.svg">TOPIUM</a>
      <button hidden id="theme" type="button" aria-pressed="false" aria-label="Dark theme"><svg class="moon" aria-hidden="true" viewBox="0 0 24 24" width="22" height="22" stroke="currentColor" stroke-linejoin="round" stroke-linecap="round" stroke-width="1.75" fill="none"><path d="M21 13A9 9 0 0 1 11 3a9 9 0 1 0 10 10Z"/></svg><svg class="sun" aria-hidden="true" viewBox="0 0 24 24" width="22" height="22" stroke="currentColor" stroke-linejoin="round" stroke-linecap="round" stroke-width="1.75" fill="none"><circle cx="12" cy="12" r="4"/><path d="M12 2v2m0 16v2M2 12h2m16 0h2M5 5l1.4 1.4M17.6 17.6 19 19M5 19l1.4-1.4M17.6 6.4 19 5"/></svg></button>{motion}
      <button aria-controls="navMenu" aria-expanded="false" class="nav-toggle" hidden id="navToggle" type="button">Menu</button>
      <ul class="nav-menu" id="navMenu">
{menu}
      </ul>
    </nav>
  </header>"""
    footer = f"""<footer class="footer"><div class="shell footer-inner">
    <p>TOPIUM · Dubai, UAE</p>
    <nav aria-label="Footer" class="footer-links">
      <a href="https://github.com/t8pium/t8pium.github.io">Site source</a>
      <a href="/privacy/">Privacy</a><a href="/terms/">Terms</a>
      <a href="{prefix}#home">{'Back to top' if home else 'Portfolio'}</a>
    </nav>
  </div></footer>"""
    # Load the preference before the first stylesheet or visible content.
    if '/assets/theme.js' not in text:
        text = text.replace('<meta charset="utf-8" />', '<meta charset="utf-8" />\n    <script src="/assets/theme.js?v=31"></script>')
    text = re.sub(r'<header class="site-header".*?</header>', header, text, flags=re.S)
    return re.sub(r'<footer class="footer".*?</footer>', footer, text, flags=re.S)

if __name__ == '__main__':
    for path in site_files():
        if path.suffix == '.html':
            before = path.read_text()
            after = layout(path, before)
            if before != after:
                path.write_text(after)
