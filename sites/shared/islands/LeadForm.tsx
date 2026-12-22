import { useEffect, useRef, useState } from 'preact/hooks';
import { maskPhone } from '../lib/phone';
import { sendLead, validate, type Lead } from '../lib/forms';
import { readCart, writeCart } from '../lib/cart';
import { u } from '../lib/url';
import { R } from '../lib/site';

interface Props { kind: Lead['kind']; button?: string; withCart?: boolean; placeholder?: string }

// Форма заявки: имя, телефон с маской, комментарий, ПУСТАЯ галочка согласия (кнопка неактивна до отметки – КоАП 13.11).
// withCart – заявка из корзины: товары уходят в заявке, корзина очищается после отправки.
export default function LeadForm({ kind, button = 'Отправить заявку', withCart = false, placeholder = 'Что нужно, дата, адрес' }: Props) {
  // Поля неуправляемые: значения читаются из формы при отправке. Иначе ввод до оживления острова терялся – комментарий
  // сбрасывался в пустую строку, отмеченная галочка не включала кнопку (site-forms, 22.12.2026).
  const ref = useRef<HTMLFormElement>(null);
  const [consent, setConsent] = useState(false);
  const [err, setErr] = useState('');
  const [busy, setBusy] = useState(false);
  useEffect(() => {
    const f = ref.current;
    if (!f) return;
    const box = f.querySelector<HTMLInputElement>('input[name=consent]');
    if (box?.checked) setConsent(true);
    const ph = f.querySelector<HTMLInputElement>('input[name=phone]');
    if (ph?.value) ph.value = maskPhone(ph.value);
  }, []);

  const submit = async (e: Event) => {
    e.preventDefault();
    const f = ref.current!;
    const val = (n: string) => ((f.elements.namedItem(n) as HTMLInputElement | null)?.value || '');
    const items = withCart ? readCart().map(({ title, category = '', sku = '', url, color, qty, ribbon }) => ({ title, category, sku, url: location.origin + u(url), color, qty, ribbon })) : undefined;
    const lead: Lead = { kind, name: val('name'), phone: val('phone'), comment: val('comment'), consent: !!f.querySelector<HTMLInputElement>('input[name=consent]')?.checked,
      items, page: location.pathname, website: val('website') };
    const bad = validate(lead) || (withCart && !items?.length ? 'В заявке нет товаров' : null);
    if (bad) { setErr(bad); return; }
    setBusy(true); setErr('');
    try {
      await sendLead(lead);
      if (withCart) writeCart([]);
      location.href = u(R.thanks);
    } catch (x) { setErr((x as Error).message); setBusy(false); }
  };

  return (
    <form ref={ref} onSubmit={submit} noValidate>
      <label class="field"><span>Имя</span>
        <input name="name" autoComplete="name" required />
      </label>
      <label class="field"><span>Телефон</span>
        <input name="phone" type="tel" autoComplete="tel" inputMode="tel" placeholder="+7 (___) ___-__-__"
          onInput={(e) => { const el = e.target as HTMLInputElement; el.value = maskPhone(el.value); }} required />
      </label>
      <label class="field"><span>Комментарий</span>
        <textarea name="comment" rows={3} placeholder={placeholder} />
      </label>
      {/* ловушка для ботов: вне экрана, без табуляции и автозаполнения */}
      <input name="website" class="trap" tabIndex={-1} autoComplete="off" aria-hidden="true" />
      <label class="check">
        <input type="checkbox" name="consent" onChange={(e) => setConsent((e.target as HTMLInputElement).checked)} />
        <span>Согласен(-на) на <a href={u(R.consent)} target="_blank">обработку персональных данных</a> по <a href={u(R.policy)} target="_blank">политике конфиденциальности</a></span>
      </label>
      {err && <div class="err" role="alert">{err}</div>}
      <button type="submit" class="btn btn--wide" disabled={!consent || busy}>{busy ? 'Отправляем…' : button}</button>
    </form>
  );
}
