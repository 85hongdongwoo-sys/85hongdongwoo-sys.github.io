import { EmailMessage } from 'cloudflare:email';
// Custom orders ("made for you"): product pages, order form with photo upload, Polar checkout,
// a private order page with chat, previews, revisions, final files and completion — plus Telegram
// notifications and replies for the shop owner. Orders live in KV (VIDS) under co:*.
const enc = new TextEncoder();
const DAY = 864e5;
const MAX_IMG = 10 * 1024 * 1024;

async function sig(env, msg, n = 32) {
  const k = await crypto.subtle.importKey('raw', enc.encode('co:' + (env.POLAR_TOKEN || env.PK_HASH || 'x')), { name: 'HMAC', hash: 'SHA-256' }, false, ['sign']);
  return Array.from(new Uint8Array(await crypto.subtle.sign('HMAC', k, enc.encode(msg)))).map((b) => b.toString(16).padStart(2, '0')).join('').slice(0, n);
}
const ckey = (env, id) => sig(env, 'c|' + id, 24);
const okey = (env, id) => sig(env, 'o|' + id, 24);
export const ownerAll = (env) => sig(env, 'owner-all', 24);
const rid = () => Array.from(crypto.getRandomValues(new Uint8Array(5))).map((b) => b.toString(36).padStart(2, '0')).join('').slice(0, 8).toUpperCase();
const esc0 = (s) => String(s ?? '').replace(/[&<>"']/g, (c) => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' }[c]));

// ---------- products ----------
// set true once every product has its sample images (then pages are indexed and listed in the sitemap)
export const CUSTOM_READY = true; // products are indexed once they have sample images (c.imgs)
export const CUSTOM = [
  {
    s: 'custom-paint-by-numbers-from-photo', title: 'Custom Paint by Numbers from Your Photo | Arttrip Studio', desc: 'Turn your pet, family or travel photo into a printable paint-by-numbers pattern. Preview in 1 business day, 2 revisions, Letter/A4/A3. $8.90.', p: 8.9, days: 1, rev: 2, photos: [1, 3], ic: '🎨',
    imgs: [['/custom/pbn-photo-1.jpg', 'Your photo turned into a numbered paint-by-numbers pattern'], ['/custom/pbn-photo-2.jpg', 'Easy 12, medium 24 or detailed 36 colors from the same photo'], ['/custom/pbn-photo-3.jpg', 'Numbered outline, color key with mixing notes and finished-look preview']],
    name: 'Custom Paint by Numbers from Your Photo',
    short: 'Send a photo of your pet, family or favorite place — get a printable paint-by-numbers pattern made from it.',
    kw: 'custom paint by numbers from photo, personalized paint by numbers, pet portrait paint by numbers, photo to paint by numbers printable',
    opts: [['level', 'Difficulty', ['Easy — about 12 colors, big areas', 'Medium — about 24 colors', 'Detailed — about 36 colors']]],
    inc: ['Numbered outline in US Letter, A4 and A3 (print and paint on paper, or trace onto canvas)', 'Color key with mixing notes for each number', 'Finished-look preview to paint against', 'Two difficulty versions if you are unsure — just ask', 'Print-ready PDF + PNG files'],
    better: ['Every pattern is cleaned up before you see it: tiny specks merged, eyes and faces kept clear', 'Preview before the final files, with 2 revisions included', 'US Letter, A4 and A3 sizes all included in one order'],

    seo: [
      ['Pet portrait paint by numbers', 'Dogs, cats, horses, rabbits — pets make wonderful custom paint-by-numbers subjects. We keep the eyes, nose and fur direction readable so the finished painting still looks like your pet, not a blur of shapes. Close-up photos where the face fills the frame give the best result.'],
      ['Family, couple and wedding photos', 'Faces need more care than landscapes, so we merge tiny shadow specks on skin and keep clear outlines around eyes and smiles. Pick “Detailed” for adult portraits and “Medium” for group photos.'],
      ['Houses, travel and landscape photos', 'A photo of your home, a favorite beach or a holiday street turns into a relaxing pattern with large sky and water areas. These work well even at “Easy”.'],
      ['Printable pattern vs. a boxed kit', 'Boxed custom kits ship a pre-printed canvas and paint pots and usually cost $25–$40 plus shipping. Our printable pattern is a digital file: you print it at home or at a print shop, trace it onto canvas if you like, and use paints you already own — and you can print it again as often as you like for your family.'],
      ['What you need to paint it', 'Acrylic or gouache paints, a few small brushes and paper or canvas. The color key names the exact tubes (usually about 15 plus white) and how to mix each number — ask in the chat and we can limit it to a basic 12-color set. Colored pencils and markers also work on the paper print.'],
    ],
    faq: [
      ['What photo works best?', 'A sharp, well-lit photo where the subject fills most of the frame. Phone photos are fine. Avoid heavy filters, very dark photos or tiny faces in a crowd.'],
      ['Do I get paint or a canvas?', 'No — this is a digital, printable pattern. Print it at home or at a print shop, or trace it onto canvas. Any acrylic, gouache or even colored pencils work.'],
      ['How long does it take?', 'You get a preview within 1 business day after payment. Final files follow as soon as you approve.'],
      ['Can I change the colors or detail?', 'Yes. Two revisions are included — for example fewer colors, a brighter background or a different crop.'],
      ['Who owns the finished pattern?', 'It is for your personal use and gifts. You keep all rights to your photo; we only use it to make your pattern.'],
      ['Can I paint it on canvas?', 'Yes. Print the outline at the size you want and trace it onto canvas with a light box or window, or have a print shop print the outline directly onto canvas.'],
      ['Can I get a Procreate or iPad version?', 'Yes — ask in your order chat and we add a transparent PNG line layer you can import into Procreate or any drawing app.'],
      ['Can you remove a background or combine two pets?', 'Simple background clean-ups are included. Combining several photos into one scene counts as one revision; just describe it in the notes.'],
      ['Is my photo kept private?', 'Yes. Only you and the designer see your order page. Uploaded photos are deleted automatically 60 days after upload.'],
    ],
  },
  {
    s: 'personalized-name-coloring-book', title: 'Personalized Coloring Book with Child’s Name | Arttrip', desc: 'Printable coloring book with your child’s name in every page title, name tracing and their favorite themes. 24 pages, preview in 1 business day. $11.50.', p: 11.5, days: 1, rev: 2, photos: [0, 0], ic: '🖍️',
    imgs: [['/custom/name-coloring-1.jpg', 'Personalized coloring book cover with the child’s name and themed pages'], ['/custom/name-coloring-2.jpg', 'Name in every page title, name tracing page and this-book-belongs-to page'], ['/custom/name-coloring-3.jpg', 'Pages chosen around what your child loves']],
    name: 'Personalized Coloring Book with Your Child’s Name',
    short: 'A printable coloring book starring your child: their name on the cover and pages built around what they love.',
    kw: 'personalized coloring book, custom name coloring pages, kids coloring book with name, personalized birthday activity book printable',
    opts: [['age', 'Age', ['2–4 (big simple shapes)', '5–7', '8–10 (more detail)']], ['paper', 'Paper size', ['US Letter', 'A4']]],
    inc: ['Full-color cover with your child’s name', '24 coloring pages from their favorite themes, each with a colorable title using their name', 'Name tracing practice page', '“This book belongs to” page', 'Birthday or holiday title page on request', 'Print-ready PDF for US Letter or A4'],
    better: ['Pages chosen around your child — not one stock book with a name pasted on the cover', 'Their name is part of every page title, in bubble letters they can color', 'Preview of the cover and 3 pages before the full book, 2 revisions included'],
    seo: [
      ['A coloring book with your child’s name on every page', 'Kids light up when they see their own name. Every coloring page title is personalized (“Mia’s dino friends”, “Mia swims with fish”) in thick bubble letters that are part of the coloring fun.'],
      ['Personalized birthday and Christmas gift', 'A personalized coloring book is a thoughtful last-minute gift: order today, get the preview within a business day and print it at home or at a copy shop. Ask for a birthday or holiday title page with their age or the date.'],
      ['Themes we can include', 'Dinosaurs, ocean animals, pets, farm, zoo, robots, sweets, music, gardens, seasons, Christmas, Halloween, counting and the alphabet. Mention a pet’s name and we add it to a pet page title.'],
      ['Right level for their age', 'Ages 2–4 get bold, simple shapes with big spaces; ages 5–7 get more scenes; ages 8–10 get finer details. Tell us their age and we choose pages that fit.'],
      ['Printable PDF — print again anytime', 'You receive a print-ready PDF for US Letter or A4. Print the whole book, or just the pages they want today, as often as you like for your family.'],
    ],
    faq: [
      ['What do you need from me?', 'Your child’s first name, age, and 2–4 things they love — for example dinosaurs, the ocean, farm animals or a pet’s name. We match them to our 25+ illustrated themes.'],
      ['Is it printed and shipped?', 'No — you get a PDF to print at home or at a copy shop, as many times as you like for your family.'],
      ['How fast?', 'Preview within 1 business day; the full book follows after you approve.'],
      ['Can I order for siblings?', 'Yes — order once per child so each book gets its own name and themes.'],
      ['Can I print it as a bound book?', 'Yes. Any copy shop or online printer can print and spiral-bind the PDF. Most families simply print it at home.'],
      ['Is the name spelled exactly as I type it?', 'Yes — we copy it exactly, including accents. The preview lets you check the spelling before the final book.'],
      ['What if my child does not like a page?', 'Use one of your 2 revisions to swap pages or change a theme.'],
      ['Do you need a photo of my child?', 'No. The book uses our own illustrations; only the name, age and favorite things are needed.'],
    ],
  },
  {
    s: 'logo-business-card-sticker-design', title: 'Custom Logo + Business Card + Sticker Design | Arttrip', desc: 'A clean small-business logo with 3 concepts, a matching business card and a Cricut-ready sticker sheet. 2 revisions, SVG/PNG/PDF files. $39.', p: 39, days: 3, rev: 2, photos: [0, 3], ic: '✳️',
    imgs: [['/custom/logo-bundle-1.jpg', 'Three logo concepts: wordmark, symbol with name, and badge'], ['/custom/logo-bundle-2.jpg', 'Matching business card front and back and a print-then-cut sticker sheet'], ['/custom/logo-bundle-3.jpg', 'Final logo files in color, black, reversed and icon versions with brand colors and fonts']],
    name: 'Logo + Business Card + Sticker Design Bundle',
    short: 'A simple, clean logo for your small business, with a matching business card and a print-then-cut sticker sheet.',
    kw: 'custom logo design small business, logo and business card design, logo sticker design, minimalist logo design, bakery logo, etsy shop logo',
    opts: [['style', 'Logo style you lean toward', ['Not sure — show me all three', 'Wordmark (name in a styled font)', 'Symbol + name', 'Badge / emblem']], ['vibe', 'Feel', ['Clean & modern', 'Warm & handmade', 'Bold & playful', 'Elegant & premium']], ['card', 'Business card size', ['US 3.5 × 2 in', 'EU 85 × 55 mm']]],
    inc: ['3 logo concepts (wordmark, symbol + name, badge), then your favorite refined', 'Final logo files: SVG, PNG with transparent background, PDF and JPG', 'Color, black and reversed (for dark backgrounds) versions, plus an icon-only version for profile pictures', 'Business card front and back, print-ready PDF with bleed and crop marks', 'Sticker sheet with your logo and a thank-you sticker, as a PNG for Cricut Print Then Cut and a Silhouette PDF with registration marks', 'Mini brand guide: color codes (HEX) and font names'],
    better: ['Logo, card and stickers designed together, so everything matches', '3 concepts to choose from, plus 2 revisions that cover the logo, card and stickers', 'Free commercial-use fonts only, so you can use your logo anywhere'],
    seo: [
      ['A logo for a small business, Etsy shop or side hustle', 'Bakeries, cafés, candle and soap makers, salons, cleaners, photographers and Etsy shops — simple logos that read clearly on a sign, a sticker or a phone screen. Tell us what you sell and who buys it, and we design around that.'],
      ['Wordmark, symbol or badge?', 'A wordmark is your name in a distinctive font — clean and easy to read. A symbol + name adds a small icon you can also use alone as a social profile picture. A badge puts your name in a round or shield shape, which looks great on stickers, packaging and stamps. Not sure? We show all three.'],
      ['Business cards and stickers that match', 'Your card uses the same colors and fonts as the logo, laid out front and back with your contact details. The sticker sheet comes as a transparent PNG for Cricut Print Then Cut plus a Silhouette-ready PDF with registration marks, so you can print and cut packaging stickers at home.'],
      ['Files you can use anywhere', 'SVG and PDF scale to any size for signs and printing; transparent PNGs drop onto your website, Etsy banner, Instagram and product photos. You own the final logo and can use it commercially.'],
    ],
    faq: [
      ['Will my logo be unique?', 'It is designed for your business from scratch and never copied from existing logos, but we cannot guarantee trademark registration — please check with your local trademark office if you plan to register it.'],
      ['What do you need from me?', 'Your business name, what you sell, who your customers are, colors you like or dislike, and any logos you admire (for direction only). Upload an existing sketch or old logo if you have one.'],
      ['How long does it take?', 'Concepts arrive on your order page within 3 business days. Final files follow 1–2 business days after you choose and approve.'],
      ['Can I print the business cards myself?', 'Yes — the PDF has bleed and crop marks for any local print shop or online printer (Vistaprint, Moo and others). Choose US or EU size in the order form.'],
      ['What if I don’t love any of the concepts?', 'Use a revision to tell us what to change; we can push one concept in a new direction or mix elements from two.'],
      ['Do I get the rights to the logo?', 'Yes. Once the order is complete you own the final design and can use it for your business, including commercial use.'],
      ['Can you design a mascot or detailed illustration?', 'This bundle covers clean, simple logos. Detailed mascots and illustrated characters are not included.'],
    ],
  },
  {
    s: 'custom-printable-invitation', title: 'Custom Printable Invitation — Birthday, Shower, Wedding | Arttrip', desc: 'Your event details designed into a 5×7 printable and a phone version to text, plus a matching thank-you card. Preview in 1 business day. $13.50.', p: 13.5, days: 1, rev: 2, photos: [0, 2], ic: '💌',
    imgs: [['/custom/invitation-1.jpg', 'Sample custom invitations: kids birthday, baby shower and save the date'], ['/custom/invitation-2.jpg', '5×7 printable invitation next to the phone version for texting'], ['/custom/invitation-3.jpg', 'Matching thank-you card and the details we need for your order']],
    name: 'Custom Printable Invitation (Birthday, Baby Shower, Wedding)',
    short: 'Your event details designed into a printable 5×7 invitation and a phone-friendly version — matching thank-you card included.',
    kw: 'custom printable invitation, personalized birthday invitation, baby shower invitation printable, save the date printable, digital invitation for text message, editable invitation alternative',
    opts: [['event', 'Event', ['Kids birthday', 'Adult birthday', 'Baby shower', 'Bridal shower', 'Wedding / Save the date', 'Graduation', 'Other']], ['style', 'Style', ['Cute & colorful', 'Botanical / greenery', 'Modern minimal', 'Classic elegant', 'Not sure — surprise me']], ['size', 'Print size', ['5×7 in (US)', 'A5 148 × 210 mm (EU)']]],
    inc: ['Printable invitation in your size (5×7 in or A5): PDF with bleed plus a high-resolution JPG', '2-per-sheet letter (or A4) PDF for printing at home', 'Phone version to text, email or post (1080×1350 PNG)', 'Matching thank-you card (landscape, same style)', 'Up to 2 of your photos placed in the design, if you like', 'Print release for photo counters and print shops', 'Preview on your order page within 1 business day, then 2 rounds of changes'],
    better: ['Print and phone versions in one order — no extra fee for the digital invite', 'Matching thank-you card included', 'Typed and proofread for you — no template editor to learn, and you approve before final files'],
    seo: [
      ['A custom invitation without the template editor', 'Most printable invitations are templates you edit yourself, fighting with fonts and alignment. Here you send the details and we lay them out: names, date, time, address and RSVP, spaced and checked for you.'],
      ['Birthday, baby shower, bridal shower and wedding', 'Cute and colorful for kids’ birthdays, soft greenery for baby and bridal showers, and clean, elegant layouts for save the dates and weddings. Tell us your theme or party colors and we match them.'],
      ['Print at home or at a photo counter', 'Print at home on card stock — a 2-per-sheet letter (or A4) PDF is included — or order photo prints at Walmart, CVS, Walgreens or Staples. A print release is included, the PDF has bleed for print shops, and the JPG is ready for photo kiosks.'],
      ['A phone version to text and share', 'Many guests RSVP from their phone, so every order includes a 1080×1350 image sized for texts, WhatsApp, email, Facebook events and Instagram.'],
    ],
    faq: [
      ['What do you need from me?', 'The event type, names, date, time, address and RSVP details (who to contact and by when), plus the style you like. Photos are optional — up to 2.'],
      ['How fast will I see it?', 'A preview appears on your order page within 1 business day after payment. Final files follow as soon as you approve.'],
      ['Can I print it at Walmart, CVS or Staples?', 'Yes. Order 5×7 photo prints from the JPG, or bring the PDF to a print shop. A print release is included in case the store asks for one. At home, use the 2-per-sheet letter or A4 PDF on card stock.'],
      ['Can I change the wording after I see the preview?', 'Yes — 2 rounds of changes are included, such as wording, colors or layout. Please double-check names, dates and addresses before you approve.'],
      ['Do you mail printed invitations?', 'No. This is a digital order: you receive files to print or share yourself.'],
      ['Can you use a character or team logo?', 'We cannot use trademarked characters, brands or team logos. We can design an original theme with similar colors and feel.'],
      ['Is the thank-you card included?', 'Yes, a matching thank-you card in the same style comes with every order.'],
    ],
  },
];
export const customItem = (s) => CUSTOM.find((x) => x.s === s);

const CSS = `<style>
.cu{max-width:1120px;margin:0 auto;padding:28px 20px 60px}.cu h1{font:700 clamp(28px,3.4vw,40px)/1.15 Inter,'Noto Sans KR',sans-serif;margin:6px 0 10px;color:#1b1b3a}
.cu .lede{font-size:18px;color:#4a4a66;max-width:720px}.cu .crumb{font-size:14px;color:#6e6e8a}.cu .crumb a{color:#3730a3}
.cgrid{display:grid;grid-template-columns:repeat(auto-fill,minmax(250px,1fr));gap:18px;margin-top:24px}
.ccard{display:flex;flex-direction:column;gap:8px;padding:22px;border:1px solid #e6e8f2;border-radius:18px;color:#1b1b3a;text-decoration:none;transition:transform .2s,box-shadow .2s}.ccard:hover{transform:translateY(-4px);box-shadow:0 12px 28px rgba(27,27,58,.08)}
.ccard .ic{font-size:34px}.ccard b{font-size:18px;line-height:1.3}.ccard span{color:#4a4a66;font-size:15px}.ccard em{font-style:normal;font-weight:700;color:#3730a3;margin-top:auto}
.gal{margin:18px 0 6px}.gal .main{width:100%;aspect-ratio:1/1;object-fit:cover;border-radius:18px;border:1px solid #e6e8f2;display:block}.gal .th{display:flex;gap:10px;margin-top:10px}.gal .th button{padding:0;border:2px solid transparent;border-radius:12px;background:none;cursor:pointer;width:86px;height:86px;overflow:hidden}.gal .th button.on{border-color:#4f46e5}.gal .th img{width:100%;height:100%;object-fit:cover;display:block}
.mjump{display:none;font-size:17px;color:#1b1b3a}.mjump a{color:#4f46e5;font-weight:700;white-space:nowrap}
.cpd{display:grid;grid-template-columns:minmax(0,1fr) 380px;gap:32px;align-items:start;margin-top:18px}
.cbox{position:sticky;top:90px;border:1px solid #e6e8f2;border-radius:18px;padding:22px;background:#fff}
.cbox .pr{font:700 30px Inter,sans-serif}.cbox .meta{display:flex;gap:14px;flex-wrap:wrap;color:#4a4a66;font-size:14px;margin:6px 0 14px}
.cbox label{display:block;font-weight:600;font-size:14px;margin:12px 0 5px}.cbox input,.cbox select,.cbox textarea{width:100%;box-sizing:border-box;border:1px solid #d5d8ec;border-radius:10px;padding:10px 12px;font:15px Inter,'Noto Sans KR',sans-serif}
.cbox textarea{min-height:90px}.cbox .chk{display:flex;gap:8px;font-weight:400;font-size:13px;color:#4a4a66;align-items:flex-start}.cbox .chk input{appearance:auto;-webkit-appearance:checkbox;width:16px;height:16px;flex:none;margin-top:2px;padding:0}
.cbtn{display:flex;justify-content:center;align-items:center;width:100%;height:50px;border:0;border-radius:12px;background:#4f46e5;color:#fff;font:700 16px Inter,sans-serif;cursor:pointer;margin-top:14px;transition:filter .2s}.cbtn:hover{filter:brightness(.92)}.cbtn:disabled{background:#b9bce0;cursor:default}
.csec{margin-top:34px}.csec h2{font:700 24px Inter,'Noto Sans KR',sans-serif;margin:0 0 12px}.csec ul{padding-left:20px;line-height:1.7}
.steps{display:grid;grid-template-columns:repeat(auto-fit,minmax(180px,1fr));gap:10px;counter-reset:s}.steps div{border:1px solid #e6e8f2;border-radius:14px;padding:14px;font-size:14px;color:#4a4a66}.steps div b{display:block;color:#1b1b3a;font-size:15px;margin-bottom:4px}
.steps div::before{counter-increment:s;content:counter(s);display:inline-grid;place-items:center;width:26px;height:26px;border-radius:50%;background:#eef0ff;color:#3730a3;font-weight:700;margin-bottom:6px}
.faq details{border-bottom:1px solid #e6e8f2;padding:14px 0}.faq summary{font-weight:600;cursor:pointer}.faq p{color:#4a4a66;margin:8px 0 0}
.oc{max-width:860px;margin:0 auto;padding:28px 20px 60px}.ost{display:flex;gap:6px;flex-wrap:wrap;margin:12px 0 18px}.ost span{padding:6px 12px;border-radius:999px;background:#f1f2f7;color:#6e6e8a;font-size:13px;font-weight:600}.ost span.on{background:#4f46e5;color:#fff}.ost span.done{background:#eef0ff;color:#3730a3}
.chat{border:1px solid #e6e8f2;border-radius:18px;padding:16px;display:flex;flex-direction:column;gap:12px;max-height:620px;overflow-y:auto;background:#fafbff}
.msg{max-width:78%;padding:10px 14px;border-radius:14px;background:#fff;border:1px solid #e6e8f2;white-space:pre-wrap;word-break:break-word}.msg.me{align-self:flex-end;background:#eef0ff;border-color:#d9dcff}.msg small{display:block;color:#8a8da3;font-size:12px;margin-top:4px}
.msg .mtag{display:inline-block;font:700 11px Inter,sans-serif;background:#c2410c;color:#fff;border-radius:999px;padding:1px 8px;margin-bottom:6px}.msg img{max-width:100%;border-radius:10px;margin-top:6px;display:block}.msg a.f{display:block;margin-top:6px;color:#3730a3;font-weight:600}
.send{display:flex;flex-direction:column;gap:8px;margin-top:12px}.send textarea{border:1px solid #d5d8ec;border-radius:12px;padding:12px;min-height:80px;font:15px Inter,'Noto Sans KR',sans-serif}
.send .orow{align-self:stretch}.orow{display:flex;gap:8px;flex-wrap:wrap;align-items:center}.orow .cbtn{width:auto;padding:0 18px;margin:0}.cbtn.ghost{background:#fff;color:#1b1b3a;border:1px solid #d5d8ec}
.note{background:#f7f8fc;border-radius:12px;padding:12px 14px;color:#4a4a66;font-size:14px;margin:10px 0}
@media(max-width:860px){.mjump{display:block}.cpd{grid-template-columns:1fr}.cbox{position:static}.steps{grid-template-columns:1fr 1fr}.msg{max-width:92%}}
</style>`;

const STEPS = [['Order', 'Choose options, add your details (and photos), pay securely.'], ['Preview', 'We send a preview to your private order page.'], ['Revise', 'Ask for changes in the chat — revisions included.'], ['Files', 'Download the final print-ready files.'], ['Done', 'Approve, or it completes 7 days after delivery.']];

// ---------- hub + product pages ----------
export function customHub(lang, h) {
  const { layout, html, L } = h;
  const body = `${CSS}<div class="cu"><p class="crumb"><a href="${L(lang, '/')}">Home</a> › Made for you</p>
<h1>Made for you — custom printables</h1><p class="lede">Personal designs made from your photos, names and event details. Order in a minute, see a preview in your private order page, ask for changes in the chat, then download print-ready files. No calls, no app to install.</p>
<div class="cgrid">${CUSTOM.map((c) => `<a class="ccard" href="${L(lang, '/custom/' + c.s)}">${c.imgs ? `<img src="${c.imgs[0][0]}" alt="" loading="lazy" style="width:100%;aspect-ratio:1/1;object-fit:cover;border-radius:12px">` : `<span class="ic" aria-hidden="true">${c.ic}</span>`}<b>${esc0(c.name)}</b><span>${esc0(c.short)}</span><em>$${c.p.toFixed(2)} · preview in ${c.days} business day${c.days > 1 ? 's' : ''}</em></a>`).join('')}</div>
<section class="csec"><h2>How custom orders work</h2><div class="steps">${STEPS.map(([a, b]) => `<div><b>${a}</b>${b}</div>`).join('')}</div></section></div>`;
  const ld = { '@context': 'https://schema.org', '@type': 'CollectionPage', name: 'Custom printables made for you', url: 'https://arttripstudio.com/custom', hasPart: CUSTOM.map((c) => ({ '@type': 'Service', name: c.name, url: 'https://arttripstudio.com/custom/' + c.s })) };
  return html(layout(lang, { title: 'Custom Printables Made for You | Arttrip Studio', desc: 'Custom printables: paint by numbers from your photo, personalized coloring books, logo bundles and invitations. Preview first, 2 revisions included.', path: '/custom', body, jsonld: ld, noindex: !CUSTOM_READY }));
}

export function customPage(lang, c, h, err) {
  const { layout, html, L } = h;
  const opts = c.opts.map(([k, lab, vals]) => `<label for="o_${k}">${lab}</label><select id="o_${k}" name="o_${k}">${vals.map((v) => `<option>${esc0(v)}</option>`).join('')}</select>`).join('');
  const ph = c.photos[1] ? `<label for="ph">Photos ${c.photos[0] ? `(${c.photos[0]}–${c.photos[1]})` : `(optional, up to ${c.photos[1]})`}</label><input id="ph" name="ph" type="file" onchange="if(this.form.rights)this.form.rights.required=this.files.length>0" accept="image/jpeg,image/png,image/webp,image/heic" multiple ${c.photos[0] ? 'required' : ''}>` : '';
  const box = `<form class="cbox" id="order" method="post" action="${L(lang, '/custom/' + c.s + '/order')}" enctype="multipart/form-data">
<div class="pr">$${c.p.toFixed(2)}</div><div class="meta"><span>⏱ Preview in ${c.days} business day${c.days > 1 ? 's' : ''}</span><span>✎ ${c.rev} revisions</span><span>⬇ Digital files</span></div>
${err ? `<div class="note" role="alert" style="color:#b42318">${esc0(err)}</div>` : ''}
${opts}${ph}<label for="nt">${c.s.includes('coloring') ? 'Name, age and favorite things' : c.s.includes('invitation') ? 'Event details (names, date, time, place, RSVP)' : c.s.includes('logo') ? 'Business name and what you sell' : 'Anything we should know'}</label><textarea id="nt" name="notes" required maxlength="3000"></textarea>
<label for="em">Email (for order updates)</label><input id="em" name="email" type="email" required autocomplete="email">
${c.photos[1] ? `<label class="chk"><input type="checkbox" name="rights"${c.photos[0] ? ' required' : ''}> Any files I upload are mine or I have permission to use them (reference images are for inspiration only).</label>` : ''}
<label class="chk"><input type="checkbox" name="terms" required> I understand this is a custom digital item: no refunds once the preview is sent, except if we cannot deliver.</label>
<button class="cbtn" type="submit">Continue to secure checkout</button><p class="note" style="margin-top:10px">Pay with card, Apple Pay or Google Pay. Your order page and chat open right after payment.</p></form>`;
  const body = `${CSS}<div class="cu"><p class="crumb"><a href="${L(lang, '/')}">Home</a> › <a href="${L(lang, '/custom')}">Made for you</a> › ${esc0(c.name)}</p>
<div class="cpd"><div><h1>${esc0(c.name)}</h1><p class="lede">${esc0(c.short)}</p><p class="mjump"><b>$${c.p.toFixed(2)}</b> · preview in ${c.days} business day${c.days > 1 ? 's' : ''} · <a href="#order">Order now ↓</a></p>${c.imgs ? `<div class="gal"><img class="main" src="${c.imgs[0][0]}" alt="${esc0(c.imgs[0][1])}" width="1200" height="1200"><div class="th">${c.imgs.map(([u, a], i) => `<button type="button" class="${i ? '' : 'on'}" aria-label="${esc0(a)}" onclick="var g=this.closest('.gal');g.querySelector('.main').src='${u}';g.querySelector('.main').alt=this.getAttribute('aria-label');g.querySelectorAll('.th button').forEach(function(b){b.classList.remove('on')});this.classList.add('on')"><img src="${u}" alt="${esc0(a)}" loading="lazy"></button>`).join('')}</div></div>` : ''}
<section class="csec"><h2>What you get</h2><ul>${c.inc.map((x) => `<li>${esc0(x)}</li>`).join('')}</ul></section>
<section class="csec"><h2>Why order here</h2><ul>${c.better.map((x) => `<li>${esc0(x)}</li>`).join('')}</ul></section>
${(c.seo || []).map(([h, t]) => `<section class="csec"><h2>${esc0(h)}</h2><p class="lede" style="font-size:16px">${esc0(t)}</p></section>`).join('')}
<section class="csec"><h2>How it works</h2><div class="steps">${STEPS.map(([a, b]) => `<div><b>${a}</b>${b}</div>`).join('')}</div></section>
<section class="csec faq"><h2>Questions</h2>${c.faq.map(([q, a]) => `<details><summary>${esc0(q)}</summary><p>${esc0(a)}</p></details>`).join('')}</section>
<section class="csec"><h2>Privacy</h2><p class="lede" style="font-size:16px">${c.photos[1] ? 'Your photos and details are used only to make your order. Uploaded files are stored privately and deleted automatically 60 days after upload.' : 'Your details are used only to make your order and are never shared.'} Only you and the designer can see your order page.</p></section></div>${box}</div></div>`;
  const ld = [{ '@context': 'https://schema.org', '@type': 'Service', name: c.name, description: c.short, serviceType: c.name, provider: { '@type': 'Organization', name: 'Arttrip Studio', url: 'https://arttripstudio.com' }, areaServed: 'Worldwide', ...(c.imgs ? { image: c.imgs.map((x) => 'https://arttripstudio.com' + x[0]) } : {}), offers: { '@type': 'Offer', price: c.p.toFixed(2), priceCurrency: 'USD', availability: 'https://schema.org/InStock', url: 'https://arttripstudio.com/custom/' + c.s } },
    { '@context': 'https://schema.org', '@type': 'FAQPage', mainEntity: c.faq.map(([q, a]) => ({ '@type': 'Question', name: q, acceptedAnswer: { '@type': 'Answer', text: a } })) }];
  return html(layout(lang, { title: c.title || `${c.name} | Arttrip Studio`, desc: c.desc || c.short, path: '/custom/' + c.s, body, jsonld: ld, img: c.imgs ? c.imgs[0][0] : undefined, noindex: !c.imgs, head: `<meta name="keywords" content="${esc0(c.kw)}">` }));
}

// ---------- storage ----------
const getO = (env, id) => env.VIDS.get('co:' + id, { type: 'json' });
const putO = (env, o) => env.VIDS.put('co:' + o.id, JSON.stringify(o), { expirationTtl: 400 * 86400 });
async function putFile(env, id, file) {
  const n = 'f' + Date.now().toString(36) + Math.random().toString(36).slice(2, 5);
  await env.VIDS.put(`co:f:${id}:${n}`, await file.arrayBuffer(), { expirationTtl: 60 * 86400, metadata: { t: file.type || 'application/octet-stream', name: String(file.name || n).slice(0, 80) } });
  return { n, name: String(file.name || n).slice(0, 80), t: file.type || '' };
}

// ---------- Telegram ----------
async function tg(env, method, body) {
  if (!env.TG_TOKEN) return null;
  const r = await fetch(`https://api.telegram.org/bot${env.TG_TOKEN}/${method}`, { method: 'POST', headers: { 'content-type': 'application/json' }, body: JSON.stringify(body) }).catch(() => null);
  return r && r.ok ? r.json().catch(() => null) : null;
}
const b64 = (str) => { const u = enc.encode(str); let bin = ''; for (let i = 0; i < u.length; i++) bin += String.fromCharCode(u[i]); return btoa(bin); };
async function mail(env, subject, text) {
  if (!env.MAIL) return;
  const id = Date.now().toString(36) + Math.random().toString(36).slice(2, 8);
  const raw = [`From: Arttrip Orders <orders@arttripstudio.com>`, `To: 85hongdongwoo@gmail.com`, `Subject: =?UTF-8?B?${b64(subject)}?=`, `Message-ID: <${id}@arttripstudio.com>`, `Date: ${new Date().toUTCString()}`, 'MIME-Version: 1.0', 'Content-Type: text/plain; charset=UTF-8', 'Content-Transfer-Encoding: base64', '', b64(text).replace(/.{76}/g, '$&\r\n')].join('\r\n');
  try { await env.MAIL.send(new EmailMessage('orders@arttripstudio.com', '85hongdongwoo@gmail.com', raw)); } catch (e) { console.log('mail', String(e).slice(0, 200)); }
}
async function notify(env, origin, o, text) {
  const link = `${origin}/order/${o.id}?o=${await okey(env, o.id)}`;
  await mail(env, `[Arttrip #${o.id}] ${text.split('\n')[0].slice(0, 80)}`, `${o.name}\n\n${text}\n\nOpen the order (reply, send preview or final files):\n${link}\n\nAll orders: ${origin}/orders?o=${await ownerAll(env)}`);
  const chat = await env.VIDS.get('co:tg');
  if (!chat || !env.TG_TOKEN) return;
  await tg(env, 'sendMessage', { chat_id: chat, text: `#${o.id} · ${o.name}\n${text}\n\nReply to this message to answer the customer.\nTo send files: send a photo or file with caption "#${o.id} preview" or "#${o.id} final".\n${link}`, disable_web_page_preview: true });
}

// ---------- order creation ----------
export async function customOrder(req, env, url, c) {
  let fd; try { fd = await req.formData(); } catch { return null; }
  const email = String(fd.get('email') || '').trim().slice(0, 200), notes = String(fd.get('notes') || '').trim().slice(0, 3000);
  if (!/^[^\s@]+@[^\s@]+\.[^\s@]+$/.test(email) || !notes || !fd.get('terms')) return { err: 'Please fill in your email and details, and tick the agreement box.' };
  const files = fd.getAll('ph').filter((f) => f && typeof f === 'object' && f.size > 0);
  if (files.length && !fd.get('rights')) return { err: 'Please confirm you may use the files you uploaded.' };
  if (files.length < c.photos[0]) return { err: `Please add at least ${c.photos[0]} photo${c.photos[0] > 1 ? 's' : ''}.` };
  if (files.length > c.photos[1]) return { err: `Please add at most ${c.photos[1]} photos.` };
  if (files.some((f) => f.size > MAX_IMG || !/^image\//.test(f.type || 'image/'))) return { err: 'Photos must be images under 10 MB each.' };
  const id = rid(), opts = {};
  for (const [k, lab, vals] of c.opts) { const v = String(fd.get('o_' + k) || ''); opts[lab] = vals.includes(v) ? v : vals[0]; }
  const up = []; for (const f of files) up.push(await putFile(env, id, f));
  const now = Date.now();
  const o = { id, s: c.s, name: c.name, p: c.p, rev: c.rev, used: 0, email, opts, st: 'unpaid', at: now, msgs: [{ by: 'c', at: now, t: notes, f: up }] };
  await putO(env, o);
  if (!env.POLAR_TOKEN || !env.POLAR_CART_PID) return { err: 'Checkout is temporarily unavailable. Please try again in a few minutes.' };
  const ck = await ckey(env, id);
  const r = await fetch('https://api.polar.sh/v1/checkouts/', { method: 'POST', headers: { authorization: 'Bearer ' + env.POLAR_TOKEN, 'content-type': 'application/json' }, body: JSON.stringify({ products: [env.POLAR_CART_PID], prices: { [env.POLAR_CART_PID]: [{ amount_type: 'fixed', price_amount: Math.round(c.p * 100), price_currency: 'usd' }] }, metadata: { co: id }, customer_email: email, success_url: `${url.origin}/order/${id}?k=${ck}&checkout_id={CHECKOUT_ID}`, allow_discount_codes: true }) }).catch(() => null);
  const j = r && r.ok ? await r.json().catch(() => null) : null;
  if (!j || !j.url) return { err: 'Checkout is temporarily unavailable. Please try again in a few minutes.' };
  o.cid = j.id; await putO(env, o);
  return { go: j.url };
}

async function paidCheck(env, o, cid) {
  const id = cid || o.cid; if (!id || !/^[0-9a-f-]{36}$/.test(id) || !env.POLAR_TOKEN) return false;
  const r = await fetch('https://api.polar.sh/v1/checkouts/' + id, { headers: { authorization: 'Bearer ' + env.POLAR_TOKEN, accept: 'application/json' } }).catch(() => null);
  const c = r && r.ok ? await r.json().catch(() => null) : null;
  return !!c && ['succeeded', 'confirmed'].includes(c.status) && c.metadata && c.metadata.co === o.id;
}

// ---------- order page ----------
const ST = [['paid', 'Paid'], ['work', 'In progress'], ['preview', 'Preview sent'], ['final', 'Files delivered'], ['done', 'Completed']];
const stIdx = (s) => Math.max(0, ST.findIndex((x) => x[0] === s));

export async function orderPage(req, env, url, id, h) {
  const { layout, html } = h;
  const o = await getO(env, id); if (!o) return null;
  const k = url.searchParams.get('k') || '', ow = url.searchParams.get('o') || '';
  const isO = ow && ow === (await okey(env, id)), isC = k && k === (await ckey(env, id));
  if (!isO && !isC) return new Response('Not found', { status: 404 });
  const who = isO ? 'o' : 'c', auth = isO ? 'o=' + ow : 'k=' + k;
  if (o.st === 'unpaid' && (await paidCheck(env, o, url.searchParams.get('checkout_id')))) {
    o.st = 'paid'; o.paidAt = Date.now(); await putO(env, o);
    await notify(env, url.origin, o, `🆕 New paid order $${Number(o.p).toFixed(2)} — ${Object.entries(o.opts).map(([a, b]) => a + ': ' + b).join(' · ')}\n\n${o.msgs[0].t.slice(0, 600)}`);
  }
  if (o.st === 'final' && o.finalAt && Date.now() - o.finalAt > 7 * DAY) { o.st = 'done'; o.doneAt = Date.now(); await putO(env, o); }
  if (req.method === 'POST') {
    let fd; try { fd = await req.formData(); } catch { fd = null; }
    if (fd && o.st !== 'unpaid') {
      const act = String(fd.get('act') || 'msg'), t = String(fd.get('t') || '').trim().slice(0, 4000);
      const files = fd.getAll('f').filter((f) => f && typeof f === 'object' && f.size > 0 && f.size <= 25 * 1024 * 1024).slice(0, 5);
      const up = []; for (const f of files) up.push(await putFile(env, id, f));
      if (who === 'c' && act === 'approve') { o.st = 'done'; o.doneAt = Date.now(); o.msgs.push({ by: 'c', at: Date.now(), t: t || 'Approved — thank you!', kind: 'approve' }); await notify(env, url.origin, o, '✅ Customer approved and completed the order.'); }
      else if (who === 'c' && act === 'revise' && o.used < o.rev && (t || up.length)) { o.used++; o.st = 'work'; o.msgs.push({ by: 'c', at: Date.now(), t, f: up, kind: 'revise' }); await notify(env, url.origin, o, `✎ Revision request ${o.used}/${o.rev}:\n${t.slice(0, 1500)}`); }
      else if (t || up.length) {
        const kind = who === 'o' && (act === 'preview' || act === 'final') ? act : undefined;
        o.msgs.push({ by: who, at: Date.now(), t, f: up, kind });
        if (kind === 'preview') o.st = 'preview'; else if (kind === 'final') { o.st = 'final'; o.finalAt = Date.now(); } else if (who === 'o' && o.st === 'paid') o.st = 'work';
        if (who === 'c') await notify(env, url.origin, o, `💬 ${t.slice(0, 1500)}${up.length ? `\n(+${up.length} file${up.length > 1 ? 's' : ''})` : ''}`);
      }
      o.msgs = o.msgs.slice(-200); await putO(env, o);
    }
    return new Response(null, { status: 303, headers: { location: `/order/${id}?${auth}#end` } });
  }
  const si = stIdx(o.st);
  const fileHtml = (f) => (f || []).map((x) => /^image\//.test(x.t) ? `<a href="/order/${id}/file/${x.n}?${auth}" target="_blank" rel="noopener"><img src="/order/${id}/file/${x.n}?${auth}" alt="${esc0(x.name)}" loading="lazy"></a>` : `<a class="f" href="/order/${id}/file/${x.n}?${auth}&dl=1">⬇ ${esc0(x.name)}</a>`).join('');
  const tag = { preview: 'PREVIEW', final: 'FINAL FILES', revise: 'REVISION REQUEST', approve: 'APPROVED' };
  const msgs = o.msgs.map((m) => `<div class="msg${m.by === who ? ' me' : ''}">${m.kind ? `<span class="mtag">${tag[m.kind]}</span><br>` : ''}${esc0(m.t)}${fileHtml(m.f)}<small>${m.by === 'o' ? 'Arttrip Studio' : 'Customer'} · ${new Date(m.at).toISOString().slice(0, 16).replace('T', ' ')} UTC</small></div>`).join('');
  const left = o.rev - o.used;
  const canAct = o.st !== 'unpaid' && o.st !== 'done';
  const cActs = who === 'c' && ['preview', 'final'].includes(o.st) ? `<div class="orow"><button class="cbtn" name="act" value="approve">Approve &amp; complete</button><button class="cbtn ghost" name="act" value="revise" ${left > 0 ? '' : 'disabled'}>Request revision (${left} left)</button></div>` : '';
  const oActs = who === 'o' ? `<div class="orow"><button class="cbtn ghost" name="act" value="msg">Send message</button><button class="cbtn" name="act" value="preview">Send as preview</button><button class="cbtn" name="act" value="final">Send final files</button></div>` : `<button class="cbtn" name="act" value="msg" style="width:auto;padding:0 22px;align-self:flex-start">Send</button>`;
  const body = `${CSS}<div class="oc"><p class="crumb">Order #${o.id}${who === 'o' ? ' · owner view' : ''}</p><h1 style="font:700 28px Inter,sans-serif;margin:4px 0">${esc0(o.name)}</h1>
<p style="color:#4a4a66;margin:0">${Object.entries(o.opts).map(([a, b]) => `${esc0(a)}: <b>${esc0(b)}</b>`).join(' · ')} · $${Number(o.p).toFixed(2)}${who === 'o' ? ` · ${esc0(o.email)}` : ''}</p>
${o.st === 'unpaid' ? `<div class="note">Payment not confirmed yet. If you just paid, refresh in a moment. <a href="/custom/${o.s}">Back to the product</a></div>` : `<div class="ost">${ST.map(([, n], i) => `<span class="${i === si ? 'on' : i < si ? 'done' : ''}">${n}</span>`).join('')}</div>`}
${who === 'c' && o.st !== 'unpaid' ? `<div class="note"><b>Bookmark this page</b> — it is your private order link, and previews and files appear here. <button type=\"button\" onclick=\"navigator.clipboard&&navigator.clipboard.writeText(location.href.split('#')[0]);this.textContent='Link copied'\" style=\"margin-left:6px;border:1px solid #d5d8ec;background:#fff;border-radius:8px;padding:3px 10px;cursor:pointer\">Copy link</button></div>` : ''}
<div class="chat">${msgs}<span id="end"></span></div>
${canAct || who === 'o' ? `<form class="send" method="post" enctype="multipart/form-data"><textarea name="t" placeholder="${who === 'o' ? 'Message to the customer…' : 'Write a message or describe the changes you want…'}" maxlength="4000"></textarea><input type="file" name="f" multiple>${cActs}${oActs}</form>` : `<div class="note">This order is completed. Your files stay available here for 60 days.</div>`}</div>`;
  return html(layout('en', { title: `Order #${o.id} — Arttrip Studio`, desc: 'Private order page', path: '/order/' + id, body, noindex: true }));
}

export async function orderFile(env, url, id, n) {
  const k = url.searchParams.get('k') || '', ow = url.searchParams.get('o') || '';
  if (!(ow && ow === (await okey(env, id))) && !(k && k === (await ckey(env, id)))) return new Response('Not found', { status: 404 });
  const r = await env.VIDS.getWithMetadata(`co:f:${id}:${n}`, { type: 'arrayBuffer' });
  if (!r || !r.value) return new Response('Gone', { status: 404 });
  const m = r.metadata || {};
  return new Response(r.value, { headers: { 'content-type': m.t || 'application/octet-stream', 'cache-control': 'private, max-age=3600', 'x-robots-tag': 'noindex', ...(url.searchParams.get('dl') ? { 'content-disposition': `attachment; filename="${String(m.name || n).replace(/[^\w.-]/g, '_')}"` } : {}) } });
}

// ---------- owner tools ----------
export async function ownerList(env, url, h) {
  if ((url.searchParams.get('o') || '') !== (await ownerAll(env))) return new Response('Not found', { status: 404 });
  const l = await env.VIDS.list({ prefix: 'co:', limit: 1000 });
  const ids = l.keys.map((x) => x.name).filter((n) => /^co:[A-Z0-9]{6,10}$/.test(n)).map((n) => n.slice(3));
  const os = (await Promise.all(ids.map((i) => getO(env, i)))).filter((o) => o && o.st !== 'unpaid').sort((a, b) => b.at - a.at);
  const rows = await Promise.all(os.map(async (o) => `<tr><td><a href="/order/${o.id}?o=${await okey(env, o.id)}">#${o.id}</a></td><td>${esc0(o.name)}</td><td>${o.st}</td><td>$${Number(o.p).toFixed(2)}</td><td>${new Date(o.at).toISOString().slice(0, 10)}</td></tr>`));
  const tgOn = !!env.TG_TOKEN, chat = await env.VIDS.get('co:tg');
  const body = `${CSS}<div class="oc"><h1 style="font:700 28px Inter,sans-serif">Custom orders</h1>
<div class="note">Telegram: ${!tgOn ? 'add the TG_TOKEN secret in Cloudflare first.' : chat ? 'connected ✅' : `<a href="/tg/setup?o=${url.searchParams.get('o')}">connect now</a>`}</div>
<table style="width:100%;border-collapse:collapse" cellpadding="8"><tr style="text-align:left;border-bottom:1px solid #e6e8f2"><th>Order</th><th>Item</th><th>Status</th><th>Price</th><th>Date</th></tr>${rows.join('') || '<tr><td colspan="5">No paid orders yet.</td></tr>'}</table></div>`;
  return h.html(h.layout('en', { title: 'Custom orders', desc: 'Owner', path: '/orders', body, noindex: true }));
}

export async function tgSetup(env, url) {
  if ((url.searchParams.get('o') || '') !== (await ownerAll(env)) || !env.TG_TOKEN) return new Response('Not found', { status: 404 });
  const hook = await sig(env, 'tg-hook', 24), code = await sig(env, 'tg-start', 12);
  await tg(env, 'setWebhook', { url: `${url.origin}/tg/hook/${hook}`, allowed_updates: ['message'] });
  const me = await tg(env, 'getMe', {});
  const u = me && me.result && me.result.username;
  return Response.redirect(u ? `https://t.me/${u}?start=${code}` : `${url.origin}/orders?o=${url.searchParams.get('o')}`, 302);
}

export async function tgHook(req, env, url, key) {
  if (key !== (await sig(env, 'tg-hook', 24)) || req.method !== 'POST') return new Response('no', { status: 404 });
  const u = await req.json().catch(() => null), m = u && u.message; if (!m) return new Response('ok');
  const chat = String(m.chat && m.chat.id), saved = await env.VIDS.get('co:tg');
  const text = String(m.text || m.caption || '');
  if (text.startsWith('/start ') && text.slice(7).trim() === (await sig(env, 'tg-start', 12))) { await env.VIDS.put('co:tg', chat); await tg(env, 'sendMessage', { chat_id: chat, text: 'Connected ✅ New custom orders and customer messages will arrive here.' }); return new Response('ok'); }
  if (!saved || chat !== saved) return new Response('ok');
  const ref = String((m.reply_to_message && (m.reply_to_message.text || m.reply_to_message.caption)) || '');
  const mm = text.match(/^#([A-Z0-9]{6,10})\b\s*(preview|final)?\s*([\s\S]*)$/i) || ref.match(/^#([A-Z0-9]{6,10})\b/);
  if (!mm) { await tg(env, 'sendMessage', { chat_id: chat, text: 'Reply to an order message, or start with #ORDERID.' }); return new Response('ok'); }
  const o = await getO(env, mm[1].toUpperCase()); if (!o) return new Response('ok');
  const kind = text.startsWith('#') && mm[2] ? mm[2].toLowerCase() : undefined;
  const body = text.startsWith('#') ? (mm[3] || '').trim() : text.trim();
  const up = [];
  const fileId = (m.document && m.document.file_id) || (m.photo && m.photo.length && m.photo[m.photo.length - 1].file_id);
  if (fileId) {
    const gf = await tg(env, 'getFile', { file_id: fileId });
    const fp = gf && gf.result && gf.result.file_path;
    if (fp) { const r = await fetch(`https://api.telegram.org/file/bot${env.TG_TOKEN}/${fp}`).catch(() => null); if (r && r.ok) { const b = await r.blob(); const name = (m.document && m.document.file_name) || fp.split('/').pop(); up.push(await putFile(env, o.id, new File([b], name, { type: (m.document && m.document.mime_type) || 'image/jpeg' }))); } }
  }
  if (!body && !up.length) return new Response('ok');
  o.msgs.push({ by: 'o', at: Date.now(), t: body, f: up, kind });
  if (kind === 'preview') o.st = 'preview'; else if (kind === 'final') { o.st = 'final'; o.finalAt = Date.now(); } else if (o.st === 'paid') o.st = 'work';
  await putO(env, o);
  await tg(env, 'sendMessage', { chat_id: chat, text: `Sent to #${o.id}${kind ? ' as ' + kind : ''} ✅` });
  return new Response('ok');
}
