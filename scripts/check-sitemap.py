#!/usr/bin/env python3
"""Сверка сборки с sitemap.xml: каждая страница без noindex – в карте, в карте – только существующие страницы.
Запуск после боевой сборки: python3 scripts/check-sitemap.py sites/retail/dist. Код 1 – расхождение."""
import pathlib, re, sys
from urllib.parse import urlparse

dist = pathlib.Path(sys.argv[1] if len(sys.argv) > 1 else 'sites/retail/dist')
xml = (dist / 'sitemap.xml').read_text(encoding='utf-8')
in_map = {urlparse(u).path for u in re.findall(r'<loc>([^<]+)</loc>', xml)}
built, noindex = set(), set()
for f in dist.rglob('index.html'):
    path = '/' + str(f.parent.relative_to(dist)).replace('.', '').strip('/') + '/'
    path = '/' if path == '//' else path
    html = f.read_text(encoding='utf-8', errors='ignore')
    (noindex if re.search(r'<meta name="robots" content="noindex', html) else built).add(path)
if not built:  # стенд: noindex стоит на всём – служебные берём списком
    built, noindex = noindex - {'/cart/', '/thank-you/'}, {'/cart/', '/thank-you/'}
legal = {'/privacy-policy/', '/user-agreement/', '/personal-data-consent/', '/sitemap/'}
miss = sorted(built - in_map - legal)
dead = sorted(in_map - built - noindex)
for p in miss: print('нет в sitemap.xml:', p)
for p in dead: print('в sitemap.xml, но страницы нет:', p)
print(f'страниц {len(built)}, в карте {len(in_map)}, noindex {len(noindex)}')
sys.exit(1 if miss or dead else 0)
