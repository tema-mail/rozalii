# Карта сайтов Розалии – розница rozalii.ru + опт opt.rozalii.ru (22.12.2026)

Задача Артёма 22.12: сайт на коде в дизайне их Тильды, розница и опт со всеми коммерческими страницами, новая админка, ЛК опта не нужен, опт отдельно. Адреса – английскими словами, транслит только для имён («amur», «sergiev-posad»). Карточки 69 товаров – docs/karta-2027-tovary.json (uid → старый → новый адрес).

## rozalii.ru – розница, регион Вебмастера «Москва и Московская область»

```
/                                         Главная
├── /catalog/                             Хаб «Общий каталог»
│   ├── /catalog/funeral-wreaths/         Каталог «Ритуальные венки» (58)
│   │   ├── /catalog/funeral-wreaths/90-cm/    Каталог «Венки 90 см» (9)
│   │   ├── /catalog/funeral-wreaths/110-cm/   Каталог «Венки 110 см» (25)
│   │   ├── /catalog/funeral-wreaths/125-cm/   Каталог «Венки 125 см» (11)
│   │   ├── /catalog/funeral-wreaths/140-cm/   Каталог «Венки 140 см» (13: элитные + под заказ)
│   │   └── /catalog/funeral-wreaths/<имя>-<размер>-cm/   Карточки (58)
│   ├── /catalog/cemetery-wreaths/        Каталог «Венки на кладбище» – подборка 90–110 см, к памятным датам и Радонице
│   ├── /catalog/funeral-baskets/         Каталог «Ритуальные корзины» (8) → /basket-NN/
│   └── /catalog/potted-arrangements/     Каталог «Композиции в горшках» (3) → /arrangement-NN/
├── /services/                            Хаб «Услуги»
│   ├── /services/delivery-to-farewell/   Доставка к месту прощания
│   ├── /services/memorial-date/          Возложение к памятной дате
│   ├── /services/farewell-hall/          Оформление зала прощания
│   └── /services/mourning-ribbons/       Траурные ленты с надписью
├── /delivery/                            Хаб «Доставка и оплата» – таблица городов, сроков, цен
│   ├── /delivery/sergiev-posad/          Страница города
│   ├── /delivery/moscow/
│   ├── /delivery/pushkino/
│   └── /delivery/mytishchi/
├── /blog/                                Хаб «Статьи»
│   ├── /blog/how-to-choose-funeral-wreath/
│   ├── /blog/what-to-write-on-mourning-ribbon/
│   ├── /blog/wreath-size-guide/
│   ├── /blog/cemetery-wreath-for-memorial-day/
│   └── /blog/radonitsa-2027/
├── /about/  /contacts/                   Страницы
├── /privacy-policy/  /user-agreement/    Юридические
└── техн.: /cart/ /thank-you/ /404 /sitemap/ /sitemap.xml /robots.txt; админка – admin.rozalii.ru
```

В шапке и подвале – «Оптовикам» → opt.rozalii.ru.

## opt.rozalii.ru – опт, регион Вебмастера «Россия»

```
/                                Главная «Ритуальные венки оптом от производителя»
├── /catalog/                    Хаб «Оптовый каталог» – сетка с оптовой ценой и артикулом, без своих карточек
│   ├── /catalog/wreaths/        Каталог «Венки оптом»
│   ├── /catalog/baskets/        Каталог «Корзины оптом»
│   └── /catalog/pots/           Каталог «Композиции в горшках оптом»
├── /price-list/                 Прайс-лист: таблица на странице + PDF
├── /cooperation/                Условия: минимальный заказ, скидки от объёма, оплата юрлиц, отсрочка, договор
├── /delivery/                   Доставка по России: свой транспорт по области, ТК
│   └── /delivery/<регион>/      Только регионы, куда реально отгружают (по ответу клиента)
├── /production/                 Производство: цех, объёмы, сроки
├── /components/                 Комплектующие оптом (ёрш, фоны, каркасы) – если делают
├── /contacts/
├── /privacy-policy/
└── техн.: /request/ (запрос прайса и заказ), /thank-you/, /404, /sitemap.xml, /robots.txt
```

Оптовые карточки товара не делаем: те же 69 фото и текстов на втором домене – дубли. Подробности товара – окном в каталоге.

## 301 со старых адресов Тильды

| Старый | Новый |
|---|---|
| /catalog | /catalog/ |
| /catalog/ritual_wreaths | /catalog/funeral-wreaths/ |
| /catalog/ritual_baskets | /catalog/funeral-baskets/ |
| /catalog/pot | /catalog/potted-arrangements/ |
| /catalog/compositions | /catalog/ |
| /additional_services | /services/ |
| /additional_services/to_the_place_of_farewell | /services/delivery-to-farewell/ |
| /additional_services/the_memorable_date | /services/memorial-date/ |
| /additional_services/farewell_hall | /services/farewell-hall/ |
| /corparate | https://opt.rozalii.ru/ |
| /deliveri, /delivery | /delivery/ |
| /about | /about/ |
| /contact | /contacts/ |
| /policy | /privacy-policy/ |
| /agreement | /user-agreement/ |
| /thankpage | /thank-you/ |
| /page231453409.html, /page231454909.html | / |
| /sitemap-store.xml | /sitemap.xml |
| `*/tproduct/<uid>-*` | новый адрес по uid из docs/karta-2027-tovary.json |
