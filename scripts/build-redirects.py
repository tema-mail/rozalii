#!/usr/bin/env python3
"""301 со старых адресов Тильды на сайт 2027 – файл для Caddy: sites/retail/deploy/redirects.caddy
(подключается внутри блока сайта: import redirects.caddy). Источник – таблица docs/karta-sayta-2027.md
и товары docs/karta-2027-tovary.json (Тильда открывает товар по …/tproduct/<uid>-… под любым разделом).
С --check DIST: каждый новый адрес должен быть страницей сборки, иначе код 1."""
import json, pathlib, sys

ROOT = pathlib.Path(__file__).resolve().parent.parent
OPT = 'https://opt.rozalii.ru/'
PAGES = {  # старый путь Тильды → новый (таблица 301 карты 2027)
    '/catalog': '/catalog/',
    '/delivery': '/delivery/',
    '/about': '/about/',
    '/catalog/ritual_wreaths': '/catalog/funeral-wreaths/',
    '/catalog/ritual_baskets': '/catalog/funeral-baskets/',
    '/catalog/pot': '/catalog/potted-arrangements/',
    '/catalog/compositions': '/catalog/',
    '/additional_services': '/services/',
    '/additional_services/to_the_place_of_farewell': '/services/delivery-to-farewell/',
    '/additional_services/the_memorable_date': '/services/memorial-date/',
    '/additional_services/farewell_hall': '/services/farewell-hall/',
    '/corparate': OPT,
    '/deliveri': '/delivery/',
    '/contact': '/contacts/',
    '/policy': '/privacy-policy/',
    '/agreement': '/user-agreement/',
    '/thankpage': '/thank-you/',
    '/page231453409.html': '/',
    '/page231454909.html': '/',
    '/sitemap-store.xml': '/sitemap.xml',
}

def build():
    goods = json.loads((ROOT / 'docs/karta-2027-tovary.json').read_text(encoding='utf-8'))
    out = ['# 301 со старых адресов Тильды – собрано scripts/build-redirects.py, руками не править.', '']
    for i, (old, new) in enumerate(PAGES.items(), 1):
        paths = [old] + ([old + '/'] if not old.endswith(('.html', '.xml')) and old + '/' != new else [])
        assert new not in paths, f'петля 301: {old} → {new}'
        out.append(f'redir {" ".join(paths)} {new} 301' if len(paths) == 1 else
                   f'@old{i} path {" ".join(paths)}\nredir @old{i} {new} 301')
    out += ['', '# товары: …/tproduct/<uid>-<что угодно> под любым разделом; неизвестный uid – в каталог',
            '@tproduct path_regexp tp ^/(?:[^?]*/)?tproduct/(\\d+)',
            'map {re.tp.1} {tp_new} {']
    out += [f'\t{g["uid"]} {g["new"]}' for g in goods]
    out += ['\tdefault /catalog/', '}', 'redir @tproduct {tp_new} 301', '']
    return '\n'.join(out), goods

def check(dist, goods):
    dist = pathlib.Path(dist)
    def exists(p):
        return p.startswith('https://') or (dist / p.lstrip('/') / 'index.html').exists() or (dist / p.lstrip('/')).is_file()
    bad = [(o, n) for o, n in list(PAGES.items()) + [(g['old'], g['new']) for g in goods] if not exists(n)]
    for o, n in bad: print('нет страницы для 301:', o, '→', n)
    print(f'правил страниц {len(PAGES)}, товаров {len(goods)}, без цели {len(bad)}')
    return not bad

text, goods = build()
dest = ROOT / 'sites/retail/deploy/redirects.caddy'
dest.write_text(text, encoding='utf-8')
print('записано', dest.relative_to(ROOT))
if '--check' in sys.argv and not check(sys.argv[sys.argv.index('--check') + 1], goods):
    sys.exit(1)
