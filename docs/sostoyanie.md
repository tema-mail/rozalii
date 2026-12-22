# Розалия – состояние проекта

Ход работ. Читать первым, решения Артёма вписывать сразу, в конце сессии – строка и коммит.

## Где что

- КП 02.11.2026: https://tema-mail.github.io/deford-kp/rozalii/ (~/Sites/deford-kp/rozalii)
- SEO-стратегия и план 27.10.2026: https://tema-mail.github.io/razbory/rozalii-eb51d75e/
- SEO-отчёт 22.11–21.12: https://tema-mail.github.io/razbory/seo-otchet-rozalii-2026-12-4abff65e/ – план выполнен на 4 из 13
- План январь–март 2027 клиенту: https://deford-studio.github.io/rozalii-plan-2027/ (~/Sites/klientam/rozalii-plan-2027)
- Копия сайта и админка: https://tema-mail.github.io/rozalii/ , /admin/

## Решения

- 22.12.2026, Артём: «с января начать делать всё и с клиентом всё согласовать». Старт 11.01.2027 по КП: перенос на код → opt.rozalii.ru и кабинет оптовика → размеры и города → статьи и Радоница (11.05.2027). Цены – как в КП: январь 50 000 ₽, ЯБ 15 000 + НДС, дальше 10–25 тыс./мес.

## Ход

- 22.12.2026 – подняты КП и план, собрана страница согласования для клиента. Ждём: Артём отправляет клиенту, ответы и оплата до 30.12. Перед переносом – переснять копию (Тильду переопубликовали 14.12).
- 22.12.2026 – Артём: «собери сайт в их дизайне как надо, опт и розница со всеми коммерческими страницами, админку новую нормальную, ЛК опта не надо, опт отдельно – поддоменом?». Вывод по SEO: поддомен opt.rozalii.ru (регион Вебмастера на хост: розница МО, опт РФ). Карта – docs/karta-sayta-2027.md, страница https://tema-mail.github.io/razbory/rozalii-karta-2027-d8dde39b/ . Ждём «да» на карту, потом вёрстка.
- 22.12.2026 – «ДА» Артёма на карту 2027. Начата сборка в `sites/` (Astro 7.5 + Preact): `sites/retail` (rozalii.ru), `sites/opt` (opt.rozalii.ru), общее – `sites/shared` (алиас @shared; стиль `shared/styles/rozalii.css` – как их Тильда; контакты, адреса, меню – `shared/lib/site.ts`; каталог – `shared/data/catalog.json` + `scripts/build-catalog.py`; фото WebP – `retail/public/img`, у опта ссылка). Сборка: `cd sites && PUBLIC_STAND=1 npx astro build --root retail` (стенд закрыт от поиска). Просмотр – Playwright: ~/Sites/alex-krown-edinaya/node_modules/playwright.
  - Готово (84 стр. розницы): главная, каталог, 3 раздела, 4 размера, «Венки на кладбище», 69 карточек (SEO из docs/seo/seo-plan.json, Product без offers, пока нет цен), услуги – хаб + 4. Корзина-заявка, формы со скрытым источником и каналом сайта, cookie, Метрика только с PUBLIC_METRIKA_ID и после согласия, таб-бар, шапка прячется.
  - Осталось по рознице: /delivery/ + 4 города (география с Тильды: СП, Дмитров, Краснозаводск, Пушкино, Пересвет, Мытищи, Хотьково, Королёв, Александров, Ивантеевка, Переславль-Залесский, Орехово-Зуево; Москва – возложение к памятной дате; тексты доставки – ветка v-kod-po-karte src/pages/dostavka), /about/, /contacts/, /cart/ (islands/CartPage), /thank-you/, /404, /sitemap/, 3 юр. страницы (тексты shared/data/legal/*.txt), блог – хаб + 5 статей по карте, robots.txt, sitemap.xml, 301 (таблица docs/karta-sayta-2027.md + uid из docs/karta-2027-tovary.json) → файл для Caddy.
  - Потом (опт сделан 22.12, см. ниже): опт 12 стр. (`sites/opt/src/pages`, витрина ProductCard opt, /request/ – LeadForm kind=opt/price, /cooperation/ и прайс без условий клиента – noindex), проверки site-seo, site-tech, site-forms, site-shop, юр-проверка, защита; стенд rozalii.deford.ru / opt.rozalii.deford.ru / admin.rozalii.deford.ru на FirstVDS (DNS – API reg.ru, ~/Sites/shop-modules/deploy/alexkrown/dns.py; перед тяжёлым – pamyat-servera.sh); приёмник заявок на сервере (стенд – не в чат клиента); админка – скилл admin-builder по эталону Elite Rose, одна на оба сайта, розничная + оптовая цена в товаре, заявки с каналом, СВЕРХ админ.
  - Открытые вопросы клиенту (кроме страницы согласования): какой телефон и адрес главные (шапка Тильды vs «Контакты»), все ли венки из искусственных цветов, свои мессенджеры.
- 22.12.2026 – переезд в новый чат, выжимка ~/.claude/vyzhimki/rozalii-sayty-2027-2026-12-22.md
- 22.12.2026 (новый чат) – розница дособрана до 95 индексируемых страниц: доставка – хаб + 4 города (Москва – только возложение, как на Тильде; самовывоз – с производства в Воронцово, как на «Контактах» Тильды), «О компании», «Контакты» (все 3 телефона, VK/TG Тильды – чужие HoliFlori, не ставим; реквизиты – после клиента), корзина, «Спасибо», 404, 3 юр. страницы (`shared/components/LegalPage.astro`: заглушки «[НУЖНО …]» подсвечены на стенде, боевая сборка с ними падает), /sitemap/, sitemap.xml и robots из `shared/lib/pages.ts`, сверка `scripts/check-sitemap.py`, 301 для Caddy – `scripts/build-redirects.py --check sites/retail/dist` → `sites/retail/deploy/redirects.caddy` (17 страниц + 69 товаров по uid через map; синтаксис – `caddy validate` на сервере, на маке caddy нет). Битых внутренних ссылок 0. Блог – отдельным этапом через главреда, «Статьи» скрыты из меню до выхода.
  - Новые вопросы клиенту: сроки и цены доставки по городам, к каким кладбищам/моргам возят (без этого городские страницы тонкие); где самовывоз – Воронцово или магазин на Инженерной; данные оператора для юр. документов (ИП/ООО, ИНН, ОГРН, адрес); способы оплаты.
  - Нет цели Метрики на отправку формы – добавить при проверке site-forms.
- 22.12.2026 – опт opt.rozalii.ru собран: главная, каталог + 3 раздела (CatalogPage opt: артикул, фото окном, без карточек), /delivery/, /production/, /contacts/, /request/ (форма kind=price), /cooperation/ и /price-list/ – noindex до условий и цен клиента, политика и согласие (текст розницы с адресом опта), «Спасибо», 404, robots, sitemap.xml (8 адресов, `optGroups` в shared/lib/pages.ts). /components/ не делали – ждём ответа, делают ли. Тексты – shared/data/opt.ts с Тильды /corparate. Base помечает noindex страницы `data-page-noindex` – по нему check-sitemap отличает служебные от noindex стенда. Сборка: розница 98, опт 15 страниц; битых ссылок 0; Playwright 1440/iPhone – без прокрутки вбок и ошибок.
  - Страница-итог: https://tema-mail.github.io/razbory/rozalii-sayty-2027-b1d41cbf/
  - Следующий шаг: стенд на FirstVDS (pamyat-servera.sh, DNS reg.ru, Caddy с import redirects.caddy и handle_errors для 404, caddy validate), приёмник заявок (стенд – не в чат клиента), цель Метрики на отправку формы, затем проверки site-seo/tech/forms/shop, юр, защита; потом админка (admin-builder, эталон Elite Rose).
- 22.12.2026 – переезд в новый чат, выжимка ~/.claude/vyzhimki/rozalii-sayty-2027-stend-2026-12-22.md
