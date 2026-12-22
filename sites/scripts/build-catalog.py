#!/usr/bin/env python3
"""Каталог 2027: адреса карточек и разделов по-английски (карта docs/karta-sayta-2027.md, согласована 22.12.2026).

Вход: shared/data/catalog.json (данные и фото из ветки v-kod-po-karte, 26.10) + docs/karta-2027-tovary.json (uid → новый адрес).
Выход: тот же shared/data/catalog.json – поля slug, section, sectionName, url, size, oldUrl. Запуск повторный – безопасен.
"""
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
CAT = ROOT / 'shared/data/catalog.json'
MAP = ROOT.parent / 'docs/karta-2027-tovary.json'

SECTION = {  # старый slug раздела → новый
    'ritualnye-venki': ('funeral-wreaths', 'Ритуальные венки'),
    'ritualnye-korziny': ('funeral-baskets', 'Ритуальные корзины'),
    'kompozitsii-v-gorshkakh': ('potted-arrangements', 'Композиции в горшках'),
}

data = json.loads(CAT.read_text())
by_uid = {str(x['uid']): x for x in json.loads(MAP.read_text())}
seen = set()
for p in data['products']:
    m = by_uid[str(p['uid'])]
    url = m['new']
    parts = url.strip('/').split('/')
    if p['section'] in SECTION:
        p['section'], p['sectionName'] = SECTION[p['section']]
    assert parts[1] == p['section'], (url, p['section'])
    p['slug'] = parts[2]
    p['url'] = url
    p['oldUrl'] = m['old']
    assert url not in seen, url
    seen.add(url)
CAT.write_text(json.dumps(data, ensure_ascii=False, indent=1))
print(len(data['products']), 'товаров,', len(seen), 'адресов')
