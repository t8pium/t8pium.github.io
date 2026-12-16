"""Keep the static navigation and footer in sync. Run after editing this file."""
import re
from check_site import site_files, ROOT

def layout(path, text):
    home = path == ROOT / 'index.html'
    prefix = '' if home else '/'
    links = [('work', 'Work'), ('quant', 'Research'), ('about', 'Profile'),
             ('writing', 'Notes'), ('social', 'Contact')]
    current = {'projects': 'work', 'writing': 'writing', 'contact': 'social'}.get(path.relative_to(ROOT).parts[0])
    if 'fvg-predictive-strength' in path.parts:
        current = 'quant'
    items = []
    for anchor, title in links:
        marker = ' aria-current="location"' if current == anchor else ''
        items.append(f'        <li><a href="{prefix}#{anchor}"{marker}>{title}</a></li>')
    menu = '\n'.join(items)
    header = f"""<header class="site-header" id="siteHeader">
    <nav aria-label="Primary navigation" class="nav shell">
      <a aria-label="TOPIUM home" class="brand" href="/"><img alt="" width="36" height="36" src="/assets/logo-mark.svg">TOPIUM</a>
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
    text = re.sub(r'<header class="site-header".*?</header>', header, text, flags=re.S)
    return re.sub(r'<footer class="footer".*?</footer>', footer, text, flags=re.S)

if __name__ == '__main__':
    for path in site_files():
        if path.suffix == '.html':
            before = path.read_text()
            after = layout(path, before)
            if before != after:
                path.write_text(after)
