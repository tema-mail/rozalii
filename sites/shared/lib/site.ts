// Одно место для контактов, адресов страниц и меню обоих сайтов – розницы rozalii.ru и опта opt.rozalii.ru.
// Карта – docs/karta-sayta-2027.md (согласована Артёмом 22.12.2026).
// Контакты: шапка Тильды – +7 977 090-73-44 и «ул. Инженерная, 21»; страница «Контакты» – два других номера, почта
// и «д. Воронцово, 41с2». Расхождение не решено клиентом (docs/РЕШЕНИЯ.md №8): главным ставим номер из шапки Тильды,
// на «Контактах» – все. Мессенджеры Тильды вели на чужой магазин (HoliFlori) – не переносим, пока клиент не даст свои.

export const RETAIL_URL = import.meta.env.PUBLIC_RETAIL_URL || 'https://rozalii.ru';
export const OPT_URL = import.meta.env.PUBLIC_OPT_URL || 'https://opt.rozalii.ru';

export const SITE = {
  brand: 'Розалии',
  legal: 'Розалии – производство ритуальных венков',
  city: 'Сергиев Посад',
  phone: { text: '+7 (977) 090-73-44', href: 'tel:+79770907344' },
  phones: [
    { text: '+7 (977) 090-73-44', href: 'tel:+79770907344' },
    { text: '+7 (926) 267-79-99', href: 'tel:+79262677999' },
    { text: '+7 (926) 128-33-38', href: 'tel:+79261283338' },
  ],
  email: 'venkisp@yandex.ru',
  addressHead: 'г. Сергиев Посад, ул. Инженерная, 21',
  address: 'Московская обл., Сергиево-Посадский г. о., д. Воронцово, 41с2',
  hours: 'Ежедневно 09:00–21:00, заявки принимаем круглосуточно',
};

/** Адреса страниц розницы (английские слова, со слешем на конце). */
export const R = {
  home: '/',
  catalog: '/catalog/',
  wreaths: '/catalog/funeral-wreaths/',
  cemetery: '/catalog/cemetery-wreaths/',
  baskets: '/catalog/funeral-baskets/',
  pots: '/catalog/potted-arrangements/',
  services: '/services/',
  delivery: '/delivery/',
  blog: '/blog/',
  about: '/about/',
  contacts: '/contacts/',
  cart: '/cart/',
  thanks: '/thank-you/',
  sitemap: '/sitemap/',
  policy: '/privacy-policy/',
  agreement: '/user-agreement/',
  consent: '/personal-data-consent/',
};

/** Адреса страниц опта. */
export const O = {
  home: '/',
  catalog: '/catalog/',
  wreaths: '/catalog/wreaths/',
  baskets: '/catalog/baskets/',
  pots: '/catalog/pots/',
  price: '/price-list/',
  cooperation: '/cooperation/',
  delivery: '/delivery/',
  production: '/production/',
  components: '/components/',
  contacts: '/contacts/',
  request: '/request/',
  thanks: '/thank-you/',
  policy: '/privacy-policy/',
  consent: '/personal-data-consent/',
};

export const SECTIONS = [
  { key: 'funeral-wreaths', opt: 'wreaths', name: 'Ритуальные венки', short: 'Венки', img: '/img/s/cat-venki' },
  { key: 'funeral-baskets', opt: 'baskets', name: 'Ритуальные корзины', short: 'Корзины', img: '/img/s/cat-korziny' },
  { key: 'potted-arrangements', opt: 'pots', name: 'Композиции в горшках', short: 'Композиции', img: '/img/s/cat-kompozitsii' },
] as const;

/** Размеры венков – отдельные страницы каталога (/catalog/funeral-wreaths/110-cm/). */
export const SIZES = [
  { cm: '90', slug: '90-cm', use: 'небольшой венок для возложения на могилу и к памятной дате' },
  { cm: '110', slug: '110-cm', use: 'самый ходовой размер: на прощание от семьи или коллектива' },
  { cm: '125', slug: '125-cm', use: 'крупный венок для церемонии прощания и зала' },
  { cm: '140', slug: '140-cm', use: 'элитные и большие венки, в том числе под заказ' },
] as const;

export const SERVICES = [
  { slug: 'delivery-to-farewell', name: 'Доставка к месту прощания', img: '/img/s/k-mestu',
    text: 'Привезём венок или корзину в морг, крематорий, храм или к месту церемонии к согласованному времени.' },
  { slug: 'memorial-date', name: 'Доставка и возложение к памятной дате', img: '/img/s/pamyatnaya-data',
    text: 'Если не можете приехать лично, доставим и возложим венок на месте захоронения и пришлём фотоотчёт.' },
  { slug: 'farewell-hall', name: 'Оформление зала прощания', img: '/img/s/zal',
    text: 'Оформим зал венками и композициями под формат церемонии.' },
  { slug: 'mourning-ribbons', name: 'Траурные ленты с надписью', img: '/img/s/lenta-nadpis',
    text: 'Напечатаем ленту с вашим текстом и закрепим на венке или корзине.' },
] as const;

export const CITIES = [
  { slug: 'sergiev-posad', name: 'Сергиев Посад', in: 'в Сергиевом Посаде', to: 'в Сергиев Посад' },
  { slug: 'moscow', name: 'Москва', in: 'в Москве', to: 'в Москву' },
  { slug: 'pushkino', name: 'Пушкино', in: 'в Пушкино', to: 'в Пушкино' },
  { slug: 'mytishchi', name: 'Мытищи', in: 'в Мытищах', to: 'в Мытищи' },
] as const;

export type MenuItem = { name: string; href: string; sub?: { name: string; href: string }[] };

export const RETAIL_MENU: MenuItem[] = [
  { name: 'Каталог', href: R.catalog, sub: [
    ...SECTIONS.map((s) => ({ name: s.name, href: `/catalog/${s.key}/` })),
    ...SIZES.map((z) => ({ name: `Венки ${z.cm} см`, href: `${R.wreaths}${z.slug}/` })),
    { name: 'Венки на кладбище', href: R.cemetery },
  ] },
  { name: 'Услуги', href: R.services, sub: SERVICES.map((s) => ({ name: s.name, href: `${R.services}${s.slug}/` })) },
  { name: 'Доставка и оплата', href: R.delivery, sub: CITIES.map((c) => ({ name: c.name, href: `${R.delivery}${c.slug}/` })) },
  // «Статьи» (R.blog) – вернуть в меню, когда выйдут статьи блога (этап статей, через главреда); пока ссылка вела бы в 404.
  { name: 'О компании', href: R.about },
  { name: 'Контакты', href: R.contacts },
];

export const OPT_MENU: MenuItem[] = [
  { name: 'Оптовый каталог', href: O.catalog, sub: SECTIONS.map((s) => ({ name: `${s.short} оптом`, href: `/catalog/${s.opt}/` })) },
  { name: 'Прайс-лист', href: O.price },
  { name: 'Условия', href: O.cooperation },
  { name: 'Доставка по России', href: O.delivery },
  { name: 'Производство', href: O.production },
  { name: 'Контакты', href: O.contacts },
];
