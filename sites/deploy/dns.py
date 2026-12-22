"""DNS стенда Розалий: rozalii.deford.ru и opt.rozalii.deford.ru → 168.113.179.49 (FirstVDS Москва).
Зона deford.ru на reg.ru, доступ – ~/.config/regru/credentials.json (в вывод не печатается). Образец – shop-modules
deploy/alexkrown/dns.py. Запуск: python3 sites/deploy/dns.py (повтор не нужен – запись уже есть)."""
import json, os, subprocess, tempfile

IP = "168.113.179.49"
c = json.load(open(os.path.expanduser("~/.config/regru/credentials.json")))
for sub in ("rozalii", "opt.rozalii"):
    data = {"username": c["username"], "password": c["password"], "domains": [{"dname": "deford.ru"}],
            "subdomain": sub, "ipaddr": IP, "output_content_type": "plain"}
    with tempfile.NamedTemporaryFile("w", suffix=".json", delete=False) as f:
        json.dump(data, f)
    os.chmod(f.name, 0o600)
    try:
        r = subprocess.run(["curl", "-s", "-m", "30", "https://api.reg.ru/api/regru2/zone/add_alias",
                            "--data-urlencode", "input_format=json", "--data-urlencode", "input_data@" + f.name],
                           capture_output=True, text=True)
    finally:
        os.remove(f.name)
    j = json.loads(r.stdout or "{}")
    dom = (j.get("answer") or {}).get("domains") or [{}]
    print(f"{sub}.deford.ru:", j.get("result"), dom[0].get("result"), dom[0].get("error_text") or j.get("error_text") or "")
