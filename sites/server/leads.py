"""Приём заявок Розалий (розница rozalii.ru и опт opt.rozalii.ru): POST /api/lead → копия в leads.jsonl + база leads.db
+ уведомление в Telegram. Образец – приёмник kitaccess (~/Sites/kitaccess/deploy/leads/server.py), стандарт site-lead
«Заявки и данные»: заявка с товарами и категорией, источник, страница, согласие проверяет сервер.

Стандартный Python, без пакетов (образ python:3.12-alpine). Настройки – переменные окружения (файл /opt/rozalii/leads.env):
  DATA_DIR            – leads.jsonl, leads.db, tg_chats.json, tg_offset (по умолчанию /data)
  TELEGRAM_BOT_TOKEN  – токен бота заявок. На СТЕНДЕ не задаётся: стенд не пишет в чат клиента (Артём 22.12.2026)
  TELEGRAM_API_BASE   – https://api.telegram.org:8443 (туннель сервера: из Москвы api.telegram.org закрыт)
  ALLOWED_USERNAMES   – ники Telegram через запятую: только они подключаются к заявкам по /start
  STAND               – «1» на стенде: заявка помечается тестовой
Админка (скилл admin-builder) читает таблицу leads этой базы.
"""
import html
import json
import os
import re
import sqlite3
import threading
import time
import urllib.error
import urllib.parse
import urllib.request
from datetime import datetime, timedelta, timezone
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

DATA = os.environ.get("DATA_DIR", "/data")
PORT = int(os.environ.get("PORT", "8081"))
TOKEN = os.environ.get("TELEGRAM_BOT_TOKEN", "").strip()
TG_API = os.environ.get("TELEGRAM_API_BASE", "https://api.telegram.org").rstrip("/")
ALLOWED = {u.strip().lstrip("@").lower() for u in os.environ.get("ALLOWED_USERNAMES", "").split(",") if u.strip()}
STAND = os.environ.get("STAND") == "1"
MSK = timezone(timedelta(hours=3))
MAX_BODY = 64 * 1024
RATE_N, RATE_WINDOW = 8, 600  # не больше 8 заявок с одного адреса за 10 минут
KINDS = {"order": "Заказ из корзины", "opt": "Заявка опта", "price": "Запрос прайса",
         "service": "Заявка на услугу", "question": "Вопрос"}
SITES = {"retail": "rozalii.ru", "opt": "opt.rozalii.ru"}

LEADS = os.path.join(DATA, "leads.jsonl")
DB = os.path.join(DATA, "leads.db")
CHATS = os.path.join(DATA, "tg_chats.json")
OFFSET = os.path.join(DATA, "tg_offset")
lock = threading.Lock()
hits: dict[str, list[float]] = {}


def log(msg):
    print(datetime.now(MSK).strftime("%F %T"), msg, flush=True)


def read_json(path, default):
    try:
        with open(path, encoding="utf-8") as f:
            return json.load(f)
    except (OSError, ValueError):
        return default


def write_json(path, data):
    tmp = path + ".tmp"
    with open(tmp, "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=1)
    os.replace(tmp, path)


def db():
    conn = sqlite3.connect(DB, timeout=10)
    conn.row_factory = sqlite3.Row
    conn.execute("""CREATE TABLE IF NOT EXISTS leads (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        src_id TEXT UNIQUE, created_at TEXT, site TEXT, kind TEXT, name TEXT, phone TEXT, comment TEXT,
        items TEXT, page TEXT, landing TEXT, referrer TEXT, utm TEXT, channel TEXT, ip TEXT,
        test INTEGER DEFAULT 0, status TEXT DEFAULT 'new', archived INTEGER DEFAULT 0, deleted INTEGER DEFAULT 0)""")
    return conn


def s(v, n=300):
    return re.sub(r"[\x00-\x08\x0b\x0c\x0e-\x1f]", "", str(v or "")).strip()[:n]


def channel(src: dict) -> str:
    """Источник простыми словами – как в стандарте «источник заявки на всех проектах»."""
    utm, ref = src.get("utm") or {}, (src.get("referrer") or "").lower()
    if "yclid" in utm or utm.get("utm_source", "").lower() in ("yandex", "direct", "yandex_direct"):
        return "Яндекс: реклама"
    if "gclid" in utm:
        return "Google: реклама"
    if utm.get("utm_source"):
        return "Метка: " + s(utm["utm_source"], 60)
    if "yandex." in ref and ("maps" in ref or "/profile/" in ref):
        return "Яндекс: карты"
    if "yandex." in ref or "ya.ru" in ref:
        return "Яндекс: поиск"
    if "google." in ref:
        return "Google: поиск"
    if ref:
        try:
            host = urllib.parse.urlsplit(ref).hostname
        except ValueError:
            host = None
        return "Переход: " + s(host or ref, 80)
    return "Прямой заход"


def normalize(d: dict, ip: str):
    """Проверка и очистка. Возвращает (заявка, None) или (None, код ошибки)."""
    name, phone = s(d.get("name"), 120), s(d.get("phone"), 40)
    if not name:
        return None, "name"
    if len(re.sub(r"\D", "", phone)) < 11:
        return None, "phone"
    if d.get("consent") is not True:  # согласие на обработку ПД – обязательное (152-ФЗ), проверяет сервер
        return None, "consent"
    kind = d.get("kind") if isinstance(d.get("kind"), str) and d["kind"] in KINDS else "question"
    site = d.get("site") if isinstance(d.get("site"), str) and d["site"] in SITES else "retail"
    items = []
    raw_items = d.get("items") if isinstance(d.get("items"), list) else []
    for it in raw_items[:50]:
        if isinstance(it, dict):
            q = str(it.get("qty") or "1")
            items.append({k: s(it.get(k), 300) for k in ("title", "category", "sku", "url", "color", "ribbon")}
                         | {"qty": max(1, min(999, int(q))) if q.isascii() and q.isdigit() else 1})
    src = d.get("source") if isinstance(d.get("source"), dict) else {}
    utm = {s(k, 40): s(v, 200) for k, v in (src.get("utm") or {}).items()} if isinstance(src.get("utm"), dict) else {}
    src = {"utm": utm, "referrer": s(src.get("referrer"), 300), "landing": s(src.get("landing"), 300)}
    now = datetime.now(MSK)
    return {
        "src_id": now.strftime("%y%m%d-%H%M%S-") + os.urandom(2).hex(),
        "created_at": now.isoformat(timespec="seconds"), "site": site, "kind": kind,
        "name": name, "phone": phone, "comment": s(d.get("comment"), 2000), "items": items,
        "page": s(d.get("page"), 300), "landing": src["landing"], "referrer": src["referrer"], "utm": utm,
        "channel": channel(src), "ip": ip, "test": 1 if STAND else 0,
    }, None


def save(lead: dict):
    with lock:
        with open(LEADS, "a", encoding="utf-8") as f:  # копия первой: база упадёт – заявка не потеряется
            f.write(json.dumps(lead, ensure_ascii=False) + "\n")
    try:
        with db() as conn:
            conn.execute("""INSERT OR IGNORE INTO leads (src_id, created_at, site, kind, name, phone, comment, items, page,
                landing, referrer, utm, channel, ip, test) VALUES (?,?,?,?,?,?,?,?,?,?,?,?,?,?,?)""",
                         (lead["src_id"], lead["created_at"], lead["site"], lead["kind"], lead["name"], lead["phone"],
                          lead["comment"], json.dumps(lead["items"], ensure_ascii=False), lead["page"], lead["landing"],
                          lead["referrer"], json.dumps(lead["utm"], ensure_ascii=False), lead["channel"], lead["ip"],
                          lead["test"]))
    except sqlite3.Error as exc:
        log(f"база: {exc} – заявка {lead['src_id']} есть в leads.jsonl")


def ec(v, n: int) -> str:
    """Экранированный текст не длиннее n знаков: режем сырой текст, пока экранированный не влезет (& → &amp; раздувает)."""
    v = str(v or "")
    out = html.escape(v)
    while len(out) > n and v:
        v = v[: max(0, min(len(v) - 1, int(len(v) * n / len(out))))]
        out = html.escape(v) + "…"
    return out


def lead_text(l: dict) -> str:
    """Сообщение в Telegram. Режем сырые поля, а не готовую разметку: обрезка разметки ломает HTML, и Telegram
    отклоняет сообщение (ревью 22.12.2026). Итог – меньше 4000 знаков: лишние позиции заказа сворачиваются в строку."""
    head = ("🧪 ТЕСТ · " if l["test"] else "") + ("🛒 " if l["kind"] == "order" else "📩 ")
    top = [f"{head}<b>{KINDS[l['kind']]}</b> · {SITES[l['site']]}", "",
           f"<b>Имя:</b> {ec(l['name'], 150)}", f"<b>Телефон:</b> {ec(l['phone'], 60)}"]
    if l["comment"]:
        top.append(f"<b>Комментарий:</b> {ec(l['comment'], 900)}")
    tail = ["", f"<b>Источник:</b> {ec(l['channel'], 120)}", f"<b>Страница:</b> {ec(l['page'], 200)}"]
    if l["landing"] and l["landing"] != l["page"]:
        tail.append(f"<b>Вход:</b> {ec(l['landing'], 200)}")
    items = []
    for it in l["items"]:
        extra = ", ".join(x for x in (it.get("color"), it.get("ribbon") and "лента: " + it["ribbon"]) if x)
        items.append(f"• {ec(it['title'], 120)} × {it['qty']}" + (f" ({ec(extra, 100)})" if extra else "")
                     + (f" – {ec(it['category'], 60)}" if it.get("category") else ""))
    room = 3900 - len("\n".join(top + tail)) - 60
    shown = []
    for line in items:
        if len("\n".join(shown + [line])) > room:
            break
        shown.append(line)
    if len(shown) < len(items):
        shown.append(f"…и ещё позиций: {len(items) - len(shown)} – полностью в админке")
    return "\n".join(top + shown + tail)


def tg(method, params, timeout=15):
    req = urllib.request.Request(f"{TG_API}/bot{TOKEN}/{method}", data=urllib.parse.urlencode(params).encode())
    with urllib.request.urlopen(req, timeout=timeout) as r:
        return json.loads(r.read().decode())


def notify(text) -> str:
    if not TOKEN:
        return "Telegram выключен"
    res = []
    for cid in read_json(CHATS, {}):
        try:
            try:
                ok = tg("sendMessage", {"chat_id": cid, "text": text, "parse_mode": "HTML"}).get("ok")
            except urllib.error.HTTPError:  # разметку не приняли – тот же текст без разметки, лишь бы дошло
                ok = tg("sendMessage", {"chat_id": cid, "text": re.sub(r"<[^>]+>", "", html.unescape(text))[:4000]}).get("ok")
            res.append("ok" if ok else "отказ")
        except Exception as exc:  # сеть, туннель, бот заблокирован – копия уже сохранена
            res.append(f"ошибка {type(exc).__name__}")
    return ", ".join(res) or "получателей нет"


def poll_bot():
    """/start от разрешённого ника или бот в группе от разрешённого ника – получатель добавляется сам."""
    offset = int(read_json(OFFSET, 0) or 0)
    while True:
        try:
            r = tg("getUpdates", {"offset": offset, "timeout": 25, "allowed_updates": '["message","my_chat_member"]'}, timeout=35)
            for u in r.get("result", []):
                offset = u["update_id"] + 1
                m = u.get("message") or u.get("my_chat_member") or {}
                c, frm = m.get("chat") or {}, m.get("from") or {}
                cid, cur, user = str(c.get("id")), read_json(CHATS, {}), (frm.get("username") or "").lower()
                left = (u.get("my_chat_member") or {}).get("new_chat_member", {}).get("status") in ("left", "kicked")
                if left and cid in cur:
                    cur.pop(cid); write_json(CHATS, cur); log("получатель отключён")
                elif not left and user in ALLOWED and cid not in cur:
                    cur[cid] = c.get("title") or f"@{user}"; write_json(CHATS, cur); log(f"подключён к заявкам: {cur[cid]}")
                    tg("sendMessage", {"chat_id": cid, "text": "Подключено к заявкам сайтов Розалии."})
            write_json(OFFSET, offset)
        except Exception as exc:
            log(f"бот: {type(exc).__name__}")
            time.sleep(15)


def rate_ok(ip):
    now = time.time()
    with lock:
        h = [t for t in hits.get(ip, []) if now - t < RATE_WINDOW] + [now]
        hits[ip] = h
        if len(hits) > 5000:  # не копим адреса бесконечно
            for k in [k for k, v in hits.items() if now - v[-1] > RATE_WINDOW]:
                hits.pop(k, None)
        return len(h) <= RATE_N


class Handler(BaseHTTPRequestHandler):
    server_version = "rozalii-leads"
    timeout = 15  # медленный клиент не держит поток вечно

    def _send(self, code, obj):
        body = json.dumps(obj, ensure_ascii=False).encode()
        self.send_response(code)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Cache-Control", "no-store")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def log_message(self, *a):  # без журнала запросов: в заявках телефоны
        pass

    def do_GET(self):
        if self.path == "/api/health":
            return self._send(200, {"ok": True, "telegram": bool(TOKEN), "stand": STAND})
        self._send(404, {"ok": False})

    def do_POST(self):
        if self.path != "/api/lead":
            return self._send(404, {"ok": False})
        if not (self.headers.get("Content-Type") or "").startswith("application/json"):
            return self._send(415, {"ok": False, "error": "type"})
        try:
            n = int(self.headers.get("Content-Length") or 0)
        except ValueError:
            n = 0
        if n <= 0 or n > MAX_BODY:
            return self._send(413, {"ok": False, "error": "size"})
        try:
            data = json.loads(self.rfile.read(n).decode("utf-8"))
            assert isinstance(data, dict)
        except (ValueError, AssertionError):
            return self._send(400, {"ok": False, "error": "json"})
        ip = (self.headers.get("X-Forwarded-For") or self.client_address[0]).split(",")[0].strip()
        if data.get("website"):
            # ловушка для ботов: отвечаем «принято», но не в базу и не в Telegram. Копию держим в spam.jsonl –
            # если автозаполнение браузера когда-нибудь заполнит поле живому человеку, заявка не пропадёт бесследно
            with lock:
                with open(os.path.join(DATA, "spam.jsonl"), "a", encoding="utf-8") as f:
                    f.write(json.dumps({"at": datetime.now(MSK).isoformat(timespec="seconds"), "ip": ip,
                                        "data": {k: s(v, 300) for k, v in data.items()}}, ensure_ascii=False) + "\n")
            log("заявка-ловушка: в spam.jsonl")
            return self._send(201, {"ok": True})
        if not rate_ok(ip):
            return self._send(429, {"ok": False, "error": "rate"})
        try:
            lead, err = normalize(data, ip)
        except (TypeError, ValueError, AttributeError) as exc:
            log(f"кривая заявка: {type(exc).__name__}")
            return self._send(400, {"ok": False, "error": "data"})
        if err:
            return self._send(400, {"ok": False, "error": err})
        save(lead)
        log(f"заявка {lead['src_id']} {lead['site']}/{lead['kind']}{' (тест)' if lead['test'] else ''}: {notify(lead_text(lead))}")
        self._send(201, {"ok": True, "id": lead["src_id"]})


if __name__ == "__main__":
    os.makedirs(DATA, exist_ok=True)
    db().close()
    if TOKEN:
        threading.Thread(target=poll_bot, daemon=True).start()
    log(f"заявки слушают :{PORT}, стенд={STAND}, Telegram={'да' if TOKEN else 'нет'}")
    ThreadingHTTPServer(("0.0.0.0", PORT), Handler).serve_forever()
