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
{
  if ('serviceWorker' in navigator) addEventListener('load', () => navigator.serviceWorker.register('/sw.js').catch(() => {}));
  const L = (document.documentElement.lang || 'en').slice(0, 2);
  const M = {
    en: ['Install the Arttrip app', 'iPhone / iPad: tap the Share button (square with an arrow) at the bottom of Safari, then “Add to Home Screen”.', 'In your browser menu (⋮), choose “Install app” or “Add to Home screen”.', 'Close'],
    ko: ['아트트립 앱 설치', '아이폰·아이패드: 사파리 아래쪽 공유 버튼(네모에 화살표)을 누르고 “홈 화면에 추가”를 누르세요.', '브라우저 메뉴(⋮)에서 “앱 설치” 또는 “홈 화면에 추가”를 누르세요.', '닫기'],
    ja: ['Arttripアプリをインストール', 'iPhone・iPad：Safari下部の共有ボタン（四角に矢印）をタップし、「ホーム画面に追加」を選んでください。', 'ブラウザのメニュー（⋮）から「アプリをインストール」または「ホーム画面に追加」を選んでください。', '閉じる'],
    de: ['Arttrip-App installieren', 'iPhone / iPad: Tippe unten in Safari auf „Teilen“ (Quadrat mit Pfeil) und dann auf „Zum Home-Bildschirm“.', 'Wähle im Browsermenü (⋮) „App installieren“ oder „Zum Startbildschirm hinzufügen“.', 'Schließen'],
    fr: ['Installer l’app Arttrip', 'iPhone / iPad : touchez le bouton Partager (carré avec une flèche) en bas de Safari, puis « Sur l’écran d’accueil ».', 'Dans le menu du navigateur (⋮), choisissez « Installer l’application » ou « Ajouter à l’écran d’accueil ».', 'Fermer'],
    es: ['Instalar la app de Arttrip', 'iPhone / iPad: toca el botón Compartir (cuadrado con una flecha) abajo en Safari y luego «Añadir a pantalla de inicio».', 'En el menú del navegador (⋮), elige «Instalar aplicación» o «Añadir a pantalla de inicio».', 'Cerrar'],
  }[L] || null;
  const T = M || ['Install the Arttrip app', 'iPhone / iPad: tap Share, then “Add to Home Screen”.', 'In your browser menu (⋮), choose “Install app”.', 'Close'];
  const standalone = matchMedia('(display-mode: standalone)').matches || navigator.standalone;
  const ios = /iphone|ipad|ipod/i.test(navigator.userAgent) || (navigator.platform === 'MacIntel' && navigator.maxTouchPoints > 1);
  let dp = null;
  const show = () => { if (!standalone) document.querySelectorAll('.appdl').forEach((b) => { b.hidden = false; }); };
  addEventListener('beforeinstallprompt', (e) => { e.preventDefault(); dp = e; show(); });
  addEventListener('appinstalled', () => document.querySelectorAll('.appdl').forEach((b) => { b.hidden = true; }));
  if (ios || /android/i.test(navigator.userAgent)) show();
  document.addEventListener('click', async (e) => {
    const b = e.target.closest('.appdl'); if (!b) return;
    if (dp) { dp.prompt(); try { await dp.userChoice; } catch (er) { } dp = null; return; }
    let m = document.querySelector('.appmod');
    if (!m) { m = document.createElement('div'); m.className = 'appmod'; m.setAttribute('role', 'dialog'); m.setAttribute('aria-modal', 'true');
      m.innerHTML = '<div><img src="/app/icon-192.png" alt="" width="64" height="64"><h2></h2><p></p><button type="button"></button></div>'; document.body.appendChild(m);
      m.addEventListener('click', (ev) => { if (ev.target === m || ev.target.tagName === 'BUTTON') m.classList.remove('on'); }); }
    m.querySelector('h2').textContent = T[0]; m.querySelector('p').textContent = ios ? T[1] : T[2]; m.querySelector('button').textContent = T[3];
    m.classList.add('on'); m.querySelector('button').focus();
  });
}
