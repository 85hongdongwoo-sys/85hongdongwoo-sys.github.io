{
  const toast = (m) => { let t = document.querySelector('.toast'); if (!t) { t = document.createElement('div'); t.className = 'toast'; document.body.appendChild(t); } t.textContent = m; t.classList.add('on'); clearTimeout(t._h); t._h = setTimeout(() => t.classList.remove('on'), 1400); };
  document.addEventListener('click', (e) => {
    const b = e.target.closest('[data-copy]'); if (!b) return;
    const v = b.dataset.copy; (navigator.clipboard ? navigator.clipboard.writeText(v) : Promise.reject()).then(() => toast((document.documentElement.lang === 'ko' ? '복사됨 ' : 'Copied ') + v), () => toast(v));
  });
}
{
  const get = () => { try { return JSON.parse(localStorage.getItem('atcart') || '[]'); } catch (e) { return []; } };
  window.atCartBadge = () => { const n = get().length; document.querySelectorAll('.cartic .cb').forEach((b) => { b.hidden = !n; b.textContent = n; }); };
  atCartBadge();
  const ko = document.documentElement.lang === 'ko', ja = document.documentElement.lang === 'ja';
  document.addEventListener('click', (e) => {
    const b = e.target.closest('.addcart'); if (!b) return;
    let x; try { x = JSON.parse(b.dataset.cart); } catch (er) { return; }
    const c = get(); const had = c.some((y) => y.s === x.s);
    if (!had) { c.push(x); try { localStorage.setItem('atcart', JSON.stringify(c)); } catch (er) { } }
    atCartBadge();
    let t = document.querySelector('.ctoast'); if (!t) { t = document.createElement('div'); t.className = 'ctoast'; t.setAttribute('role', 'status'); document.body.appendChild(t); }
    const href = document.querySelector('.cartic') ? document.querySelector('.cartic').getAttribute('href') : '/cart';
    t.innerHTML = '<span>' + (had ? (ko ? '이미 장바구니에 있어요' : ja ? 'すでにカートにあります' : 'Already in your cart') : (ko ? '장바구니에 담았어요' : ja ? 'カートに入れました' : 'Added to cart')) + '</span><a href="' + href + '">' + (ko ? '장바구니 보기' : ja ? 'カートを見る' : 'View cart') + ' ›</a>';
    t.classList.add('on'); clearTimeout(t._h); t._h = setTimeout(() => t.classList.remove('on'), 3200);
  });
}
