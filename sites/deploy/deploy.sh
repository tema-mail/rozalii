#!/bin/zsh
# Выкладка СТЕНДА сайтов Розалий: rozalii.deford.ru (розница) и opt.rozalii.deford.ru (опт) на FirstVDS Москва.
# Сборка – на маке (на сервере собирать нельзя: 07.12.2026 Astro-сборка уронила его), на сервер – готовые файлы.
# Сервер: /opt/rozalii (releases/<время>/{retail,opt}, current → действующая; server/ – приёмник заявок; leads-data/ – база),
# compose rozalii (rozalii-web, rozalii-leads), блок rozalii-stand в общем /opt/caddy/Caddyfile, nginx :80 – 301 на https.
# Пароль стенда – ~/.config/shop-stand/basic-auth (логин:пароль), рядом СВЕРХ админ (~/.config/sverh-admin/dostup.txt).
# Запуск: zsh sites/deploy/deploy.sh   (DNS один раз – python3 sites/deploy/dns.py)
set -euo pipefail

HOST="firstvds-msk"   # ~/.ssh/config: root@168.113.179.49, ключ ~/.ssh/firstvds_msk_ed25519
RETAIL="rozalii.deford.ru"
OPT="opt.rozalii.deford.ru"
DIR=/opt/rozalii
CRED="$HOME/.config/shop-stand/basic-auth"
SUPER_FILE="$HOME/.config/sverh-admin/dostup.txt"
HERE="$(cd "$(dirname "$0")" && pwd)"
SITES="$(cd "$HERE/.." && pwd)"
ROOT="$(cd "$SITES/.." && pwd)"
SSH=(ssh -o BatchMode=yes "$HOST")
RS=(rsync -az -e "ssh -o BatchMode=yes")
REL="$(date +%Y%m%d-%H%M%S)"

[[ -f "$CRED" ]] || { echo "Нет $CRED (логин:пароль стенда)" >&2; exit 1; }
[[ -f "$SUPER_FILE" ]] || { echo "Нет $SUPER_FILE – без СВЕРХ админа стенд не выкладываем" >&2; exit 1; }
USER_NAME="${$(<"$CRED")%%:*}"
PASS="${$(<"$CRED")#*:}"
"${SSH[@]}" "docker ps --format '{{.Names}}' | grep -qx caddy" || { echo "На сервере нет общего Caddy (/opt/caddy)" >&2; exit 1; }

# 1. Сборки стенда: noindex на всех страницах (PUBLIC_STAND), ссылки между сайтами – на адреса стенда, заявки – в свой приёмник
cd "$SITES"
export PUBLIC_STAND=1 PUBLIC_RETAIL_URL="https://$RETAIL" PUBLIC_OPT_URL="https://$OPT" PUBLIC_LEAD_URL=/api/lead
PUBLIC_SITE_URL="https://$RETAIL" npx astro build --root retail >/tmp/rozalii-build-retail.log 2>&1 || { tail -20 /tmp/rozalii-build-retail.log >&2; exit 1; }
PUBLIC_SITE_URL="https://$OPT" npx astro build --root opt >/tmp/rozalii-build-opt.log 2>&1 || { tail -20 /tmp/rozalii-build-opt.log >&2; exit 1; }
python3 "$ROOT/scripts/check-sitemap.py" retail/dist
python3 "$ROOT/scripts/check-sitemap.py" opt/dist
python3 "$ROOT/scripts/build-redirects.py" --check retail/dist
# в выдачу – только папка сборки: ни .env, ни карт исходников, ни служебных файлов (защита-сайта, «Сборка и выкладка»)
for d in retail/dist opt/dist; do
  bad="$(find "$d" \( -name '.*' -o -name '*.map' -o -name '*.env' -o -name '*.bak' -o -name '*.zip' -o -name '*.sql' \) | head -3)"
  [[ -z "$bad" ]] || { echo "В сборке служебные файлы: $bad" >&2; exit 1; }
done
grep -q "https://$RETAIL/" retail/dist/index.html || { echo "Сборка розницы не на адресе стенда" >&2; exit 1; }
grep -q "https://$OPT/" opt/dist/index.html || { echo "Сборка опта не на адресе стенда" >&2; exit 1; }

# 2. Файлы на сервер: новая сборка рядом с прежними (по ссылкам на неизменённые файлы), приёмник, настройки
"${SSH[@]}" "set -e; mkdir -p $DIR/releases/$REL $DIR/deploy $DIR/server $DIR/leads-data
  chown 10520:10520 $DIR/leads-data && chmod 700 $DIR/leads-data
  [ -f $DIR/leads.env ] || { printf 'STAND=1\n' > $DIR/leads.env; chmod 600 $DIR/leads.env; }"
for k in retail opt; do
  LINK=()
  "${SSH[@]}" "test -d $DIR/releases/current/$k" && LINK=(--link-dest="$DIR/releases/current/$k/")
  "${RS[@]}" "${LINK[@]}" "$k/dist/" "$HOST:$DIR/releases/$REL/$k/"
done
# nginx.conf смонтирован в контейнер ОДНИМ файлом: --inplace пишет в тот же файл (новый файл контейнер не увидит)
"${RS[@]}" --inplace "$HERE/compose.yml" "$HERE/nginx.conf" "$HOST:$DIR/deploy/"
"${RS[@]}" --delete --exclude __pycache__ "$SITES/server/" "$HOST:$DIR/server/"

# 3. Переключение сборки и контейнеры; старые сборки – кроме трёх последних – удаляются
"${SSH[@]}" "set -e; cd $DIR/releases
  ln -sfn $REL current.new && mv -T current.new current
  ls -1d 2* | head -n -3 | xargs -r rm -rf
  cd $DIR/deploy && docker compose up -d --remove-orphans >/dev/null
  docker restart rozalii-leads >/dev/null
  cmp -s $DIR/deploy/nginx.conf <(docker exec rozalii-web cat /etc/nginx/conf.d/default.conf) || docker restart rozalii-web >/dev/null
  docker exec rozalii-web nginx -t >/dev/null 2>&1 && docker exec rozalii-web nginx -s reload >/dev/null
  docker ps --filter name=rozalii --format '{{.Names}} {{.Status}}'"

# 4. http → https кодом 301 (не 308 Caddy: Яндекс не склеивает зеркала по 308) – порт 80 держит nginx сервера
"${SSH[@]}" "set -e
  cat > /etc/nginx/conf.d/rozalii-stand.conf <<NGX
# Розалии (стенд): http → https 301; ставит sites/deploy/deploy.sh репозитория tema-mail/rozalii
server { listen 80; listen [::]:80; server_name $RETAIL; location /.well-known/acme-challenge/ { return 404; } location / { return 301 https://$RETAIL\\\$request_uri; } }
server { listen 80; listen [::]:80; server_name $OPT; location /.well-known/acme-challenge/ { return 404; } location / { return 301 https://$OPT\\\$request_uri; } }
NGX
  if nginx -t >/tmp/nginx-rozalii.log 2>&1; then systemctl reload nginx; rm -f /tmp/nginx-rozalii.log
  else rm -f /etc/nginx/conf.d/rozalii-stand.conf; tail -5 /tmp/nginx-rozalii.log >&2; echo 'nginx :80 – ошибка, файл убран' >&2; exit 1; fi"

# 5. Блок в общем Caddy: только своя метка; копия файла, проверка, запись ТЕМ ЖЕ файлом (cat >, не mv/sed -i), при ошибке – откат
HASH="$(print -r -- "$PASS" | "${SSH[@]}" "docker exec -i caddy caddy hash-password" | tail -1)"
[[ "$HASH" == '$2'* ]] || { echo "Не получился хеш пароля стенда" >&2; exit 1; }
SUPER="$(sed -n 's/^логин: //p' "$SUPER_FILE") $(sed -n 's/^пароль: //p' "$SUPER_FILE" | "${SSH[@]}" "docker exec -i caddy caddy hash-password" | tail -1)"
[[ "$SUPER" == *' $2'* ]] || { echo "Не получился хеш СВЕРХ админа" >&2; exit 1; }
BLOCK="$(mktemp)"
python3 - "$HERE/stand.caddy" "$SITES/retail/deploy/redirects.caddy" "$BLOCK" "$RETAIL" "$OPT" "$USER_NAME" "$HASH" "$SUPER" <<'PY'
import sys
tpl, red, out, retail, opt, user, h, sup = sys.argv[1:]
r = open(red, encoding="utf-8").read().replace("https://opt.rozalii.ru/", f"https://{opt}/")
r = "\n".join("\t" + l if l.strip() else "" for l in r.splitlines())
s = open(tpl, encoding="utf-8").read()
for k, v in {"__RETAIL__": retail, "__OPT__": opt, "__USER__": user, "__HASH__": h, "__SUPER__": sup, "__REDIRECTS__": r}.items():
    s = s.replace(k, v)
open(out, "w", encoding="utf-8").write(s)
PY
"${SSH[@]}" '
  set -e
  F=/opt/caddy/Caddyfile
  NEW=/tmp/Caddyfile.rozalii.new
  BAK="$F.bak-rozalii-$(date +%Y%m%d%H%M%S)"
  cp "$F" "$BAK"
  awk "/^# >>> rozalii-stand/{skip=1} !skip{print} /^# <<< rozalii-stand/{skip=0}" "$F" > "$NEW"
  cat >> "$NEW"
  if docker exec -i caddy caddy validate --adapter caddyfile --config /dev/stdin < "$NEW" >/tmp/caddy-validate-rozalii.log 2>&1; then
    cat "$NEW" > "$F"
    if docker exec caddy caddy reload --config /etc/caddy/Caddyfile --adapter caddyfile; then
      if [ "$(sha256sum "$F" | cut -d" " -f1)" = "$(docker exec caddy sha256sum /etc/caddy/Caddyfile | cut -d" " -f1)" ]; then
        echo "Caddy: блок Розалий применён"
      else
        echo "Caddy читает старую копию файла – нужен docker restart caddy (спросить Артёма)" >&2; exit 1
      fi
    else
      cat "$BAK" > "$F"; docker exec caddy caddy reload --config /etc/caddy/Caddyfile --adapter caddyfile || true
      echo "Caddy: перезагрузка не прошла, прежний файл возвращён" >&2; exit 1
    fi
  else
    echo "Caddy: проверка не прошла, файл не изменён" >&2; tail -8 /tmp/caddy-validate-rozalii.log >&2; exit 1
  fi
  rm -f "$NEW" /tmp/caddy-validate-rozalii.log
  ls -1t /opt/caddy/Caddyfile.bak-rozalii-* 2>/dev/null | tail -n +6 | xargs -r rm -f' < "$BLOCK"
rm -f "$BLOCK"

# 6. Проверка снаружи (с мака, адрес сервера задан явно – не зависим от кэша DNS)
R=(--resolve "$RETAIL:443:168.113.179.49" --resolve "$OPT:443:168.113.179.49")
code() { curl -s -o /dev/null -w '%{http_code}' -m 20 "${R[@]}" "$@"; }
fail=0
chk() { local want="$1" got="$2" what="$3"; [[ "$got" == "$want" ]] && echo "ОК  $what – $got" || { echo "НЕТ $what – $got (ждали $want)"; fail=1; }; }
chk 401 "$(code "https://$RETAIL/")" "розница без пароля"
chk 200 "$(code -u "$USER_NAME:$PASS" "https://$RETAIL/")" "розница с паролем стенда"
SL="$(sed -n 's/^логин: //p' "$SUPER_FILE")"; SP="$(sed -n 's/^пароль: //p' "$SUPER_FILE")"
chk 200 "$(code -u "$SL:$SP" "https://$RETAIL/")" "розница со СВЕРХ админом"
chk 200 "$(code -u "$SL:$SP" "https://$OPT/")" "опт со СВЕРХ админом"
chk 200 "$(code -u "$USER_NAME:$PASS" "https://$OPT/catalog/")" "опт: каталог"
chk 404 "$(code -u "$USER_NAME:$PASS" "https://$RETAIL/net-takoy-stranicy/")" "404 с кодом 404"
chk 301 "$(code -u "$USER_NAME:$PASS" "https://$RETAIL/contact")" "301 со старого адреса Тильды"
chk 401 "$(code "https://$RETAIL/contact")" "301 не отдаётся без пароля"
chk 301 "$(code -u "$USER_NAME:$PASS" "https://$RETAIL/about")" "301 на адрес со слэшем"
chk 404 "$(code -u "$USER_NAME:$PASS" "https://$RETAIL/.env")" "/.env закрыт"
chk 301 "$(code -u "$USER_NAME:$PASS" "https://$RETAIL/catalog/index.html")" "/index.html → 301"
chk 200 "$(code -u "$USER_NAME:$PASS" "https://$RETAIL/catalog/")" "каталог отвечает (index без петли)"
chk 200 "$(code "https://$RETAIL/robots.txt")" "robots.txt"
chk 200 "$(code -u "$USER_NAME:$PASS" "https://$RETAIL/api/health")" "приёмник заявок жив"
curl -s -m 20 "${R[@]}" "https://$RETAIL/robots.txt" | grep -q 'Disallow: /' && echo "ОК  robots закрыт" || { echo "НЕТ robots открыт"; fail=1; }
curl -sI -m 20 "${R[@]}" -u "$USER_NAME:$PASS" "https://$RETAIL/" | grep -qi '^x-robots-tag: noindex' && echo "ОК  X-Robots-Tag noindex" || { echo "НЕТ X-Robots-Tag"; fail=1; }
H="$(curl -sI -m 10 "http://$RETAIL/" --resolve "$RETAIL:80:168.113.179.49" | tr -d '\r')"
[[ "$H" == *"301"* && "$H" == *"https://$RETAIL/"* ]] && echo "ОК  http → https 301" || { echo "НЕТ http → https"; fail=1; }
echo "Сборка $REL – https://$RETAIL/ и https://$OPT/"
exit $fail
