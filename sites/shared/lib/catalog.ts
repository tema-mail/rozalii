// Данные каталога для обеих витрин: 69 товаров (data/catalog.json, адреса – карта 2027).
// Цен у источника нет – «цена по запросу»; поле price появится из админки (розница) и priceOpt (опт).
import data from '../data/catalog.json';
import { SIZES } from './site';

export interface Variant { color: string; sku: string; photo: string | null }
export interface Product {
  uid: string; slug: string; url: string; section: string; sectionName: string; sub: string | null; subName?: string;
  size: string | null; title: string; placeholder: boolean; sku: string; photos: string[]; variants: Variant[];
  oldUrl: string; madeToOrder: boolean; descr?: string; text?: string; price?: number; priceOpt?: number;
}

export const PRODUCTS = (data as { products: Product[] }).products;

export const bySection = (key: string) => PRODUCTS.filter((p) => p.section === key);
export const bySize = (cm: string) => PRODUCTS.filter((p) => p.section === 'funeral-wreaths' && p.size === cm);
/** «Венки на кладбище» – небольшие венки 90 и 110 см: их берут к памятным датам и на Радоницу. */
export const cemeteryWreaths = () => PRODUCTS.filter((p) => p.section === 'funeral-wreaths' && (p.size === '90' || p.size === '110'));

export const priceText = (p: Product, opt = false) => {
  const v = opt ? p.priceOpt : p.price;
  return v ? `${opt ? '' : 'от '}${v.toLocaleString('ru-RU')} ₽` : 'Цена по запросу';
};
/** Минимальная цена набора – для «от … ₽» в заголовках; нет цен – null. */
export const minPrice = (list: Product[]) => {
  const v = list.map((p) => p.price).filter((x): x is number => !!x);
  return v.length ? Math.min(...v) : null;
};

export const sizeOf = (slug: string) => SIZES.find((s) => s.slug === slug)!;
export const colorsCount = (p: Product) => p.variants.length;
