// Отправка заявок. Приёмник на сервере появится при выводе в бой (PUBLIC_LEAD_URL); до этого – тестовый стенд:
// заявка не уходит, а сохраняется в браузере, и страница «Спасибо» честно это говорит.
import { phoneOk } from './phone';

export interface Lead {
  kind: 'order' | 'opt' | 'price' | 'service' | 'question';
  /** Какой сайт: розница rozalii.ru или опт opt.rozalii.ru – канал заявки в админке. */
  site?: 'retail' | 'opt';
  /** Скрытый источник: utm-метки, реферер и страница входа первого визита (правило «источник заявки на всех проектах»). */
  source?: { utm: Record<string, string>; referrer: string; landing: string; at: string };
  name: string; phone: string; comment?: string; consent: boolean;
  items?: { title: string; category: string; sku: string; url: string; color: string; qty: number; ribbon: string }[];
  page: string;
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

export async function sendLead(l: Lead): Promise<void> {
  const err = validate(l);
  if (err) throw new Error(err);
  l = { ...l, site: (import.meta.env.PUBLIC_KIND as Lead['site']) || 'retail', source: readSource() };
  if (URL_) {
    const r = await fetch(URL_, { method: 'POST', headers: { 'Content-Type': 'application/json' }, body: JSON.stringify(l) });
    if (!r.ok) throw new Error('Не получилось отправить – позвоните нам, пожалуйста');
    return;
  }
  try {
    const all = JSON.parse(localStorage.getItem('rz_leads') || '[]');
    all.push({ ...l, at: new Date().toISOString() });
    localStorage.setItem('rz_leads', JSON.stringify(all));
  } catch { /* стенд без хранилища – просто идём дальше */ }
}
