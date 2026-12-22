// Отправка заявок в свой приёмник (PUBLIC_LEAD_URL, на сервере – /api/lead, код server/leads.py). Без адреса (сборка для
// Pages) заявка не уходит, а сохраняется в браузере.
import { phoneOk } from './phone';
import { SITE } from './site';

export interface Lead {
  kind: 'order' | 'opt' | 'price' | 'service' | 'question';
  /** Какой сайт: розница rozalii.ru или опт opt.rozalii.ru – канал заявки в админке. */
  site?: 'retail' | 'opt';
  /** Скрытый источник: utm-метки, реферер и страница входа первого визита (правило «источник заявки на всех проектах»). */
  source?: { utm: Record<string, string>; referrer: string; landing: string; at: string };
  name: string; phone: string; comment?: string; consent: boolean;
  items?: { title: string; category: string; sku: string; url: string; color: string; qty: number; ribbon: string }[];
  page: string;
  /** Поле-ловушка для ботов: человек его не видит, заполненное – сервер молча отбрасывает заявку. */
  website?: string;
}

const URL_ = import.meta.env.PUBLIC_LEAD_URL as string | undefined;
export const isStand = !URL_;

export function validate(l: Lead): string | null {
  if (!l.name.trim()) return 'Укажите имя';
  if (!phoneOk(l.phone)) return 'Укажите телефон полностью';
  if (!l.consent) return 'Нужно согласие на обработку персональных данных';
  return null;
}

const SRC_KEY = 'rz_src';

/** Запоминаем источник первого визита сессии: utm, реферер, страница входа. Вызывается из Base на каждой странице. */
export function captureSource() {
  try {
    if (sessionStorage.getItem(SRC_KEY)) return;
    const q = new URLSearchParams(location.search);
    const utm: Record<string, string> = {};
    for (const [k, v] of q) if (/^(utm_|yclid|gclid)/.test(k)) utm[k] = v.slice(0, 200);
    sessionStorage.setItem(SRC_KEY, JSON.stringify({ utm, referrer: document.referrer.slice(0, 300), landing: location.pathname + location.search, at: new Date().toISOString() }));
  } catch { /* приватный режим */ }
}

function readSource(): Lead['source'] {
  try { return JSON.parse(sessionStorage.getItem(SRC_KEY) || 'null') || undefined; } catch { return undefined; }
}

/** Цели Метрики после ответа сервера 2xx (не по клику): «lead» – любая заявка, «order» – заказ из корзины,
 *  «opt_request» – заявка опта. Счётчик есть только в бою и после согласия на cookie – без него молча ничего. */
function goal(l: Lead) {
  const id = Number(import.meta.env.PUBLIC_METRIKA_ID);
  const ym = (window as unknown as { ym?: (...a: unknown[]) => void }).ym;
  if (!id || typeof ym !== 'function') return;
  const params = { kind: l.kind, site: l.site };
  try {
    ym(id, 'reachGoal', 'lead', params);
    if (l.kind === 'order') ym(id, 'reachGoal', 'order', params);
    if (l.site === 'opt') ym(id, 'reachGoal', 'opt_request', params);
  } catch { /* счётчик не должен ломать отправку */ }
}

export async function sendLead(l: Lead): Promise<void> {
  const err = validate(l);
  if (err) throw new Error(err);
  l = { ...l, site: (import.meta.env.PUBLIC_KIND as Lead['site']) || 'retail', source: readSource() };
  if (URL_) {
    // 15 секунд на ответ: завис приёмник – человек видит ошибку с телефоном, а не вечное «Отправляем…»
    const fail = `Не получилось отправить – позвоните нам: ${SITE.phone.text}`;
    const ctl = new AbortController();
    const t = setTimeout(() => ctl.abort(), 15000);
    let r: Response;
    try {
      r = await fetch(URL_, { method: 'POST', headers: { 'Content-Type': 'application/json' }, body: JSON.stringify(l), signal: ctl.signal });
    } catch { throw new Error(fail); } finally { clearTimeout(t); }
    if (!r.ok) throw new Error(r.status === 429 ? `Слишком много заявок подряд – позвоните нам: ${SITE.phone.text}` : fail);
    goal(l);
    return;
  }
  try {
    const all = JSON.parse(localStorage.getItem('rz_leads') || '[]');
    all.push({ ...l, at: new Date().toISOString() });
    localStorage.setItem('rz_leads', JSON.stringify(all));
  } catch { /* стенд без хранилища – просто идём дальше */ }
}
