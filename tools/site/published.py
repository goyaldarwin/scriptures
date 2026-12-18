"""Check the site GitHub Pages publishes (_config.yml): every file the app reads is there, byte for byte, and nothing we only
work with (tools, sources, notes); and say how big it is.

    python3 tools/site/published.py <the folder the Pages build made>     (the `published` job of .github/workflows/check.yml)
"""
import os, subprocess, sys
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
TOP = ('index.html', 'sw.js', 'manifest.json', 'privacy.html', '.well-known/assetlinks.json', 'get/index.html')
MOST = 700e6   # GitHub's limit for a site is 1 GB; past this, make the library's files smaller before adding to it (docs/PLAYBOOK.md §9)
def main(site):
    files = subprocess.run(['git', 'ls-files'], cwd=ROOT, capture_output=True, text=True, check=True).stdout.split('\n')
    want = [f for f in files if f.startswith(('app/', 'library/')) or f in TOP]; bad = [f'{t}: not in the repository' for t in TOP if t not in files]
    for f in want:
        p = os.path.join(site, f)
        if not os.path.exists(p): bad.append(f'{f}: not published')
        elif open(p, 'rb').read() != open(os.path.join(ROOT, f), 'rb').read(): bad.append(f'{f}: published changed')
    got = {os.path.relpath(os.path.join(d, f), site): os.path.getsize(os.path.join(d, f)) for d, _, fs in os.walk(site) for f in fs}
    bad += [f'{f}: published, and no page reads it' for f in got if f.split('/')[0] in ('tools', 'docs', 'apps', 'dist', '.github')]
    size = sum(got.values())
    if size > MOST: bad.append(f'the site is {size / 1e6:.0f} MB, over {MOST / 1e6:.0f}')
    for b in bad[:30]: print('FAIL', b)
    print(f'published: {len(got)} files, {size / 1e6:.0f} MB; {len(want)} the app reads, {len(bad)} failures'); return not bad
if __name__ == '__main__': sys.exit(0 if main(sys.argv[1]) else 1)
