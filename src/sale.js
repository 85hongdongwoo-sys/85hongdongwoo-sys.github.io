// Holiday sale: 50% off everything, two game bundles free, until Dec 20 23:59 KST.
// Polar discounts: HOLIDAY50 (all products, 50%) and FREEGAMES (two bundles, 100%), both expire at the same moment.
export const SALE = {
  end: Date.parse('2026-12-20T23:59:59+09:00'),
  pct: 50,
  code: 'HOLIDAY50', id: '15aa393f-8216-415f-abbe-11eda45f5260',
  freeCode: 'FREEGAMES', freeId: 'e224f1a0-6c22-4727-b1be-011cf4e310d7',
  free: ['christmas-party-games-bundle-printable', 'sage-greenery-baby-shower-games-bundle-printable'],
  validUntil: '2026-12-20',
};
export const saleLive = () => Date.now() < SALE.end;
export const isFree = (slug) => saleLive() && SALE.free.includes(slug);
export const salePrice = (slug, price) => !saleLive() ? price : isFree(slug) ? 0 : Math.round(price * 100 * (100 - SALE.pct) / 100) / 100;
const money = (v) => (v === 0 ? '0' : v.toFixed(2).replace(/\.00$/, ''));
const endTxt = (lang) => (lang === 'ko' ? '12월 20일까지' : lang === 'ja' ? '12月20日まで' : 'ends Dec 20');

// big price block on product pages
export function salePriceHtml(lang, slug, price, cls = 'price') {
  const sp = salePrice(slug, price);
  const badge = (t, bg) => `<span style="display:inline-block;vertical-align:middle;font:700 13px Inter,system-ui,sans-serif;color:#fff;background:${bg};border-radius:6px;padding:3px 8px;margin-left:6px">${t}</span>`;
  if (isFree(slug)) return `<div class="${cls}" data-usd="0"><s style="color:#8a8fa8;font-weight:500;font-size:.62em;margin-right:8px">$${money(price)}</s>${lang === 'ko' ? '무료' : lang === 'ja' ? '無料' : 'FREE'}${badge((lang === 'ko' ? '무료 · ' : lang === 'ja' ? '無料 · ' : 'FREE · ') + endTxt(lang), '#2f8f5b')}</div>`;
  return `<div class="${cls}" data-usd="${sp}"><s style="color:#8a8fa8;font-weight:500;font-size:.62em;margin-right:8px">$${money(price)}</s>$${money(sp)}${badge(`-${SALE.pct}% · ${endTxt(lang)}`, '#e5376b')}</div>`;
}
// small price on product cards
export const saleCardPrice = (slug, price) => isFree(slug) ? `<s style="color:#8a8fa8;font-weight:400;margin-right:4px">$${money(price)}</s>FREE` : `<s style="color:#8a8fa8;font-weight:400;margin-right:4px">$${money(price)}</s>$${money(salePrice(slug, price))}`;
// note under buy buttons
export const saleNote = (lang, slug) => `<p class="small" style="margin:6px 0 0;color:#2f6b4a">🎁 ${isFree(slug)
  ? (lang === 'ko' ? `결제 화면에 코드 ${SALE.freeCode}가 자동으로 들어가서 $0으로 받아요. 이메일만 넣으면 돼요.` : `Code ${SALE.freeCode} is filled in automatically at checkout, so you pay $0. Just enter your email.`)
  : (lang === 'ko' ? `결제 화면에서 50% 할인(코드 ${SALE.code})이 자동으로 적용돼요.` : `50% off is applied automatically at checkout (code ${SALE.code}).`)}</p>`;
// append the right code to a static Polar checkout link
export const saleLink = (slug, url) => !url || !saleLive() || !/^https:\/\/buy\.polar\.sh\//.test(url) ? url : url + (url.includes('?') ? '&' : '?') + 'discount_code=' + (isFree(slug) ? SALE.freeCode : SALE.code);
// discount for API-created checkout sessions
export const saleDiscountId = () => (saleLive() ? SALE.id : null);

export function saleBanner(lang, L) {
  if (!saleLive()) return '';
  const t = lang === 'ko' ? '🎄 홀리데이 세일: 모든 상품 50% 할인 + 크리스마스·베이비샤워 게임 무료 · 12월 20일까지'
    : lang === 'ja' ? '🎄 ホリデーセール：全商品50%オフ＋ゲーム2種無料・12月20日まで'
      : '🎄 Holiday sale: 50% off everything + 2 party game bundles free · ends Dec 20';
  return `<a href="${L(lang, '/shop/christmas-party-games-bundle-printable')}" style="display:block;background:#2f3b8f;color:#fff;text-align:center;font:600 14px/1.4 Inter,'Noto Sans KR',system-ui,sans-serif;padding:8px 14px;text-decoration:none">${t} →</a>`;
}
export const saleOffer = (slug, price) => (saleLive() ? { price: salePrice(slug, price), priceValidUntil: SALE.validUntil } : {});
