#!/usr/bin/env python3
"""honglife.co.kr: rewrite search snippets (title + meta description + og/twitter) of pages Google already shows.
Same rule as honglifecalc build/patch_titles.py (2026-12-12, user): lead with the short phrase people actually type,
keep "계산기/Calculator" only where it is itself the main search; title <=34 chars (ko) / <=60 (en); description <=160,
numbers only from the page itself. H1 and body are never touched.
Run at deploy after patch_nav.py:  python3 build/patch_titles_kr.py _site"""
import html, pathlib, re, sys

SITE = pathlib.Path(sys.argv[1] if len(sys.argv) > 1 else "_site")

T = {
    # 2026-12-12 batch
    'convert/srt-shift.html': (
        '자막 싱크 맞추기, SRT·VTT 시간 조정',
        '영상과 자막이 안 맞을 때 SRT·VTT 자막 시간을 0.1초 단위로 앞당기거나 늦춰요. 점점 어긋나는 자막은 두 지점을 맞춰 고치고, 파일은 서버로 보내지 않아요.'),
    'en/qr/wifi-qr.html': (
        'Wi-Fi QR Code Generator: Printable Guest Sign',
        'Enter your network name and password to make a QR code guests scan to join, plus a printable PNG sign. The password never leaves your browser.'),
    'en/net/speed-test.html': (
        'Internet Speed Test: Download Mbps, Ping, Jitter',
        'Test the download speed, ping and jitter of your Wi-Fi, wired or mobile connection in the browser. No sign-up; results stay on this device to compare.'),
    'en/text/dedupe-lines.html': (
        'Remove Duplicate Lines from a List, Keep Order',
        'Paste a list to drop duplicate lines and keep the original order, ignore case or spaces, or count how often each line appears. Nothing leaves the browser.'),
    'en/dev/json-format.html': (
        'JSON Formatter and Validator: Find the Error Line',
        'Paste JSON to pretty-print it or minify it, and if it is invalid see the exact line and character that is wrong. Your data never leaves the browser.'),
}


def esc(x):
    return html.escape(x, quote=True)


def patch(p, title, desc):
    s = p.read_text(encoding="utf-8")
    o = s
    full = title if "Hong Life" in title else title
    s = re.sub(r"<title>.*?</title>", lambda m: f"<title>{esc(full)}</title>", s, count=1, flags=re.S)
    for pat, val in ((r'(<meta name="description" content=")[^"]*', desc),
                     (r'(<meta property="og:title" content=")[^"]*', title),
                     (r'(<meta property="og:description" content=")[^"]*', desc),
                     (r'(<meta name="twitter:title" content=")[^"]*', title),
                     (r'(<meta name="twitter:description" content=")[^"]*', desc)):
        s = re.sub(pat, lambda m: m.group(1) + esc(val), s, count=1)
    if s != o:
        p.write_text(s, encoding="utf-8")
        return True
    return False


n = 0
for rel, (t, d) in T.items():
    p = SITE / rel
    if p.exists() and patch(p, t, d):
        n += 1
print("titles patched:", n, "/", len(T))
