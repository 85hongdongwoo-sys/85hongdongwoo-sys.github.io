// 디데이 계산: count = 그날까지 D-n (지나면 D+n), since = 그날을 1일로 세기(사귄 지 N일), yearly = 해마다 돌아오는 날(생일·기념일)
window.DD = (function () {
  function day0(d) { return new Date(d.getFullYear(), d.getMonth(), d.getDate()); }
  function parse(s) { var p = s.split('-'); return new Date(+p[0], +p[1] - 1, +p[2]); }
  function diff(a, b) { return Math.round((day0(a) - day0(b)) / 864e5); }
  function next(it, now) { var d = parse(it.date); if (it.kind !== 'yearly') return d; var t = new Date(now.getFullYear(), d.getMonth(), d.getDate()); if (d.getMonth() === 1 && d.getDate() === 29 && t.getMonth() !== 1) t = new Date(now.getFullYear(), 1, 28); if (day0(t) < day0(now)) { t = new Date(now.getFullYear() + 1, d.getMonth(), d.getDate()); if (d.getMonth() === 1 && d.getDate() === 29 && t.getMonth() !== 1) t = new Date(now.getFullYear() + 1, 1, 28); } return t; }
  function info(it, now, countFirst) {
    now = now || new Date();
    if (it.kind === 'since') { var n = diff(now, parse(it.date)) + 1; return { n: n, label: n >= 1 ? n + '일째' : 'D-' + (1 - n), sort: n >= 1 ? 100000 + n : 1 - n, when: parse(it.date), past: n >= 1 }; }
    var t = next(it, now), k = diff(t, now);
    return { n: k, label: k === 0 ? 'D-DAY' : k > 0 ? 'D-' + k : 'D+' + (-k), sort: k >= 0 ? k : 100000 - k, when: t, past: k < 0 };
  }
  function fmt(d) { return d.getFullYear() + '. ' + (d.getMonth() + 1) + '. ' + d.getDate() + '. (' + '일월화수목금토'[d.getDay()] + ')'; }
  return { info: info, fmt: fmt, parse: parse, diff: diff };
})();
