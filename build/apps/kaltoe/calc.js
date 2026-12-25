// 근무 일정 계산 (사이트 칼퇴시계와 같은 규칙): 퇴근 = 출근 + 일하는 시간 + 휴게, 야간조는 전날 근무로 이어서 셈
window.KT = (function () {
  function pHM(v) { var m = /^(\d{1,2}):(\d{2})$/.exec(v || ''); if (!m) return null; var h = +m[1], mi = +m[2]; return h < 24 && mi < 60 ? h * 60 + mi : null; }
  function sched(S, now) {
    var sm = pHM(S.start); if (sm == null) sm = 540;
    var st = new Date(now.getFullYear(), now.getMonth(), now.getDate(), Math.floor(sm / 60), sm % 60), len = (S.workMin + S.brk) * 60000, en = new Date(st.getTime() + len);
    var ys = new Date(st.getFullYear(), st.getMonth(), st.getDate() - 1, st.getHours(), st.getMinutes()), ye = new Date(ys.getTime() + len);
    var grace = Math.min(8 * 3600000, (st - ye) / 2); if (ye > now || (now < st && now - ye < grace)) { st = ys; en = ye; }
    return { st: st, en: en };
  }
  function state(S, now) {
    var sc = sched(S, now), t = now.getTime(), o = { sc: sc };
    var wd = now.getDay(); o.off = S.weekend && (wd === 0 || wd === 6) && !(t >= sc.st && t < sc.en);
    if (t < sc.st) { o.k = 'pre'; o.ms = sc.st - t; o.pct = 0; }
    else if (t < sc.en) { o.k = 'on'; o.ms = sc.en - t; o.pct = (t - sc.st) / (sc.en - sc.st); }
    else { o.k = 'over'; o.ms = t - sc.en; o.pct = 1; }
    return o;
  }
  function two(n) { return (n < 10 ? '0' : '') + n }
  function big(ms, sec) { var s = Math.max(0, Math.floor(ms / 1000)), h = Math.floor(s / 3600), m = Math.floor(s % 3600 / 60); return sec ? two(h) + ':' + two(m) + ':' + two(s % 60) : two(h) + ':' + two(m); }
  function clock(d, h24) { if (h24) return two(d.getHours()) + ':' + two(d.getMinutes()); var h = d.getHours(); return (h < 12 ? '오전 ' : '오후 ') + (h % 12 || 12) + ':' + two(d.getMinutes()); }
  return { pHM: pHM, sched: sched, state: state, big: big, clock: clock };
})();
