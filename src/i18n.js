// UI strings, themes and products in English and Korean.
export const LANGS = ['en', 'ko', 'ja'];

export const T = {
  en: {
    site: 'Arttrip Studio', tagline: 'Masterpieces, ready to use.',
    nav: { col: 'Art & Photos', stories: 'Stories', art: 'Art', illus: 'Originals', studio: 'Studio', shop: 'Shop', account: 'Sign in', myAccount: 'My page', studio: 'Studio', pricing: 'Pricing' },
    heroTitle: 'Beautiful things to print and keep.', heroSub: 'Masterpieces, photographs, lettering and our own illustrations, made into calendars, posters, planners, puzzle books and templates you can use today.',
    browse: 'Browse the collection', shopNow: 'See the planners', themes: 'Themes', newIn: 'From the collection', allArt: 'All artworks',
    by: 'by', artworks: 'artworks', page: 'Page', prev: 'Previous', next: 'Next', related: 'More like this', sameArtist: 'More by',
    palette: 'Colour palette', paletteHint: 'Tap a colour to copy its code.', details: 'Details', artist: 'Artist', date: 'Date', medium: 'Medium', source: 'Source',
    sourceText: 'Art Institute of Chicago, public domain (CC0)', useIt: 'Make something with it', useItSub: 'Turn this artwork into a printable product in the Studio.',
    make: { calendar: 'Calendar', card: 'Greeting card', poster: 'Poster', wallpaper: 'Phone wallpaper' },
    download: 'High-resolution download', downloadSub: 'Print-ready files are included with a subscription.', subscribe: 'Subscribe',
    buy: 'Buy now', guest: 'No account needed', soon: 'Opening soon', instant: 'Instant download', price: 'Price', whatYouGet: 'What you get', products: 'Planners & printables',
    pricingTitle: 'One subscription. Every masterpiece.', pricingSub: 'Download print-ready files of every artwork and every printable. Cancel any time.',
    monthly: 'Monthly', yearly: 'Yearly', lifetime: 'Lifetime', perOnce: ' one-time', perMonth: '/month', perYear: '/year', bestValue: 'Best value',
    planPerks: ['Every artwork in high resolution', 'All planners, calendars and printables', 'Personal and small-shop commercial use', 'New artworks every week'],
    footer: 'Artworks are public-domain works from museum open-access collections. Designs and layouts © Arttrip Studio.',
    langName: 'English', switchTo: '한국어', notFound: 'Page not found', back: 'Back to home', copied: 'Copied',
    kindLabel: (k) => k, about: 'About', license: 'License', privacy: 'Privacy', terms: 'Terms',
  },
  ko: {
    site: '아트트립 스튜디오', tagline: '바로 쓰는 명화',
    nav: { col: '명화·사진', stories: '화가 이야기', art: '명화', illus: '오리지널', studio: '스튜디오', shop: '상품', account: '로그인', myAccount: '내 정보', studio: '스튜디오', pricing: '구독' },
    heroTitle: '인쇄하고 간직하는 아름다운 디자인', heroSub: '명화, 사진, 글씨, 그리고 우리가 직접 그린 일러스트로 만든 달력, 포스터, 플래너, 퍼즐북, 템플릿을 지금 바로 쓰세요.',
    browse: '명화 둘러보기', shopNow: '플래너 보기', themes: '주제별 보기', newIn: '컬렉션에서', allArt: '전체 작품',
    by: '', artworks: '점', page: '페이지', prev: '이전', next: '다음', related: '비슷한 작품', sameArtist: '같은 화가의 작품',
    palette: '색상 팔레트', paletteHint: '색을 누르면 코드가 복사돼요.', details: '작품 정보', artist: '화가', date: '연도', medium: '재료', source: '출처',
    sourceText: '시카고 미술관, 퍼블릭 도메인(CC0)', useIt: '이 그림으로 만들기', useItSub: '스튜디오에서 이 그림으로 인쇄용 상품을 만들 수 있어요.',
    make: { calendar: '달력', card: '카드', poster: '포스터', wallpaper: '폰 배경화면' },
    download: '고해상도 다운로드', downloadSub: '인쇄용 원본 파일은 구독에 포함돼 있어요.', subscribe: '구독하기',
    buy: '구매하기', soon: '곧 오픈', instant: '즉시 다운로드', price: '가격', whatYouGet: '구성', products: '플래너·인쇄물',
    pricingTitle: '구독 하나로 모든 명화를', pricingSub: '모든 작품과 인쇄물을 인쇄용 파일로 내려받으세요. 언제든 해지할 수 있어요.',
    monthly: '월간', yearly: '연간', lifetime: '평생 이용', perOnce: ' 한 번 결제', perMonth: '/월', perYear: '/년', bestValue: '가장 알뜰',
    planPerks: ['모든 작품 고해상도 원본', '모든 플래너·달력·인쇄물', '개인 및 소규모 상업적 이용', '매주 새 작품 추가'],
    footer: '작품은 미술관 오픈 액세스 컬렉션의 퍼블릭 도메인 작품입니다. 디자인과 레이아웃 © 아트트립 스튜디오.',
    langName: '한국어', switchTo: 'English', notFound: '페이지를 찾을 수 없어요', back: '홈으로', copied: '복사됨',
    kindLabel: (k) => ({ Painting: '회화', Print: '판화', Drawing: '드로잉', Textile: '직물', Book: '책' }[k] || k), about: '소개', license: '이용 범위', privacy: '개인정보', terms: '약관',
    payNote: '로그인 없이 바로 구매할 수 있어요. 해외 결제가 되는 국내 카드(비자·마스터)나 애플페이·구글페이로 결제하세요.',
    payKr: '국내 카드 결제', payKrNote: '국내 신용·체크카드 (원화)', payGlobal: '카드로 바로 구매', payGlobalNote: '비자·마스터 카드 · 애플페이 · 구글페이 (달러 결제)',
    guest: '회원가입 없이 구매 가능',
  },
  ja: {
    site: 'Arttrip Studio', tagline: 'すぐに使える名画',
    nav: { col: '名画・写真', stories: '画家の物語', art: '名画', illus: 'オリジナル', studio: 'スタジオ', shop: 'ショップ', account: 'ログイン', myAccount: 'マイページ', studio: 'スタジオ', pricing: '定額プラン' },
    heroTitle: '印刷して、ずっと楽しむ美しいデザイン', heroSub: '名画、写真、文字、そしてオリジナルのイラストでつくったカレンダー、ポスター、プランナー、パズル本、テンプレートを今すぐお使いいただけます。',
    browse: '名画を見る', shopNow: 'プランナーを見る', themes: 'テーマ', newIn: 'コレクションから', allArt: 'すべての作品',
    by: '', artworks: '点', page: 'ページ', prev: '前へ', next: '次へ', related: '似ている作品', sameArtist: '同じ画家の作品',
    palette: 'カラーパレット', paletteHint: '色をタップするとコードをコピーできます。', details: '作品情報', artist: '画家', date: '年', medium: '技法', source: '出典',
    sourceText: 'シカゴ美術館、パブリックドメイン（CC0）', useIt: 'この作品でつくる', useItSub: 'スタジオでこの作品を印刷用の商品にできます。',
    make: { calendar: 'カレンダー', card: 'カード', poster: 'ポスター', wallpaper: 'スマホ壁紙' },
    download: '高解像度ダウンロード', downloadSub: '印刷用の原寸ファイルは定額プランに含まれています。', subscribe: '定額プランに登録',
    buy: '今すぐ購入', guest: '会員登録なしで購入できます', soon: '近日公開', instant: 'すぐにダウンロード', price: '価格', whatYouGet: '内容', products: 'プランナー・印刷物',
    pricingTitle: 'ひとつのプランで、すべての名画を', pricingSub: 'すべての作品と印刷物を印刷用ファイルでダウンロード。いつでも解約できます。',
    monthly: '月額', yearly: '年額', lifetime: '永久ライセンス', perOnce: ' 買い切り', perMonth: '/月', perYear: '/年', bestValue: 'いちばんお得',
    planPerks: ['すべての作品を高解像度で', 'すべてのプランナー・カレンダー・印刷物', '個人利用と小規模な商用利用', '毎週新しい作品を追加'],
    footer: '作品は美術館のオープンアクセス・コレクションのパブリックドメイン作品です。デザインとレイアウト © Arttrip Studio。',
    langName: '日本語', switchTo: 'English', notFound: 'ページが見つかりません', back: 'ホームへ', copied: 'コピーしました',
    kindLabel: (k) => ({ Painting: '絵画', Print: '版画', Drawing: '素描', Textile: '染織', Book: '本' }[k] || k), about: '概要', license: 'ご利用範囲', privacy: 'プライバシー', terms: '利用規約',
  },
};

export const THEMES = {
  flowers: { en: 'Flowers', ko: '꽃' }, sea: { en: 'By the Sea', ko: '바다' }, landscapes: { en: 'Landscapes', ko: '풍경' },
  'japanese-prints': { en: 'Japanese Prints', ko: '일본 목판화' }, winter: { en: 'Winter', ko: '겨울' }, cats: { en: 'Cats', ko: '고양이' },
  birds: { en: 'Birds', ko: '새' }, horses: { en: 'Horses', ko: '말' }, 'still-life': { en: 'Still Life', ko: '정물' },
  portraits: { en: 'Portraits', ko: '초상화' }, textiles: { en: 'Patterns & Textiles', ko: '문양·직물' }, masterpieces: { en: 'Masterpieces', ko: '명작' },
};

// Original hand-drawn character illustrations (made with AI tools, finished by hand). Categories and their topics.
export const IL_CATS = {
  everyday: { en: 'Everyday Life', ko: '일상·라이프스타일', topics: [['Cafe girl', '카페 소녀'], ['Reading girl', '책 읽는 소녀'], ['Planner girl', '플래너 쓰는 여성'], ['Working from home', '재택근무'], ['Baking', '요리·베이킹'], ['Shopping day', '쇼핑·외출']] },
  family: { en: 'Family & Baby', ko: '가족·육아', topics: [['Mom and baby', '엄마와 아기'], ['Dad and child', '아빠와 아이'], ['Pregnancy', '임신부'], ['Family picnic', '가족 나들이'], ['Siblings', '형제자매']] },
  wedding: { en: 'Wedding & Love', ko: '결혼·연애', topics: [['Bride and groom', '신랑신부'], ['Proposal', '프러포즈'], ['Date day', '커플 데이트'], ['Bridesmaids', '신부 들러리']] },
  work: { en: 'Jobs & Careers', ko: '직업', topics: [['Teacher', '선생님'], ['Nurse', '간호사'], ['Doctor', '의사'], ['Chef', '셰프'], ['Hairstylist', '미용사'], ['Office worker', '사무직']] },
  wellness: { en: 'Health & Fitness', ko: '건강·운동', topics: [['Yoga', '요가'], ['Running', '러닝'], ['Gym', '헬스'], ['Meditation', '명상']] },
  seasons: { en: 'Seasons & Holidays', ko: '계절·명절', topics: [['Winter girl', '겨울 소녀'], ['Christmas', '크리스마스'], ['Halloween', '할로윈'], ['Spring girl', '봄 소녀'], ['Summer beach', '여름 해변'], ['Autumn girl', '가을 소녀']] },
  fashion: { en: 'Fashion & Beauty', ko: '패션·뷰티', topics: [['Boho woman', '보헤미안 여성'], ['Street style', '패션 소녀'], ['Skincare', '스킨케어']] },
  school: { en: 'Kids & School', ko: '아이·학교', topics: [['Back to school', '학교 가는 아이'], ['Study time', '공부하는 학생'], ['Graduation', '졸업생'], ['Birthday party', '생일 파티 아이']] },
  hobbies: { en: 'Hobbies & Pets', ko: '취미·반려동물', topics: [['Gardening', '정원 가꾸기'], ['Painting', '그림 그리기'], ['Traveler', '여행자'], ['Dog walk', '강아지 산책'], ['Girl with cat', '고양이와 소녀']] },
  diverse: { en: 'Diverse Women', ko: '다양성 세트', topics: [['All skin tones', '다양한 피부색 여성'], ['Curvy women', '다양한 체형'], ['Senior couple', '노년 커플']] },
};
export const IL_STYLES = { en: 'Marker · Coloured pencil · Digital hand-drawn', ko: '마카 · 색연필 · 디지털 손그림' };

// Products. checkout: name of the env var holding the Polar checkout link.
export const PRODUCTS = [
  { slug: '2027-masterpiece-digital-planner', img: '/p/planner-2027.jpg', price: 24, checkout: 'POLAR_PLANNER_2027', payapp: 'PAYAPP_PLANNER_2027', cat: 'planners',
    en: { name: '2027 Digital Planner with 12 Masterpieces', short: 'Hyperlinked iPad planner for GoodNotes and Notability.',
      body: ['A full-year planner with a different masterpiece every month — Hokusai, Monet, Renoir and more.', 'Tap the side tabs to jump to any month; tap a day to open its week.'],
      get: ['101-page hyperlinked PDF (iPad portrait)', 'Year at a glance and 12 monthly calendars', '53 weekly spreads with to-do lists', 'Monthly habit tracker and budget page', 'Notes and dot-grid pages'] },
    ko: { name: '명화 12점이 담긴 2027 디지털 플래너', short: '굿노트·노타빌리티용 하이퍼링크 아이패드 플래너',
      body: ['달마다 다른 명화가 들어간 1년 플래너예요. 호쿠사이, 모네, 르누아르 등.', '옆 탭을 누르면 원하는 달로, 날짜를 누르면 그 주로 바로 이동해요.'],
      get: ['하이퍼링크 PDF 101페이지 (아이패드 세로)', '연간 달력과 월간 달력 12장', '할 일 목록이 있는 주간 페이지 53장', '달마다 습관 트래커와 가계부', '노트·모눈 페이지'] } },
  { slug: '2027-adhd-digital-planner-goodnotes', img: '/p/2027-adhd-digital-planner-goodnotes-1.jpg', card: '/p/2027-adhd-digital-planner-goodnotes-1.jpg', gallery: ['/p/2027-adhd-digital-planner-goodnotes-2.jpg', '/p/2027-adhd-digital-planner-goodnotes-3.jpg', '/p/2027-adhd-digital-planner-goodnotes-4.jpg', '/p/2027-adhd-digital-planner-goodnotes-5.jpg'], price: 4.99, checkout: 'https://buy.polar.sh/polar_cl_XnQUMl68nxpvn229AcuC9OVlIClD6ebpOqnLl3wmyGO', cat: 'planners',
    en: { name: '2027 ADHD Digital Planner for GoodNotes & Notability — Hyperlinked iPad & Android Planner, Light & Dark Mode, Daily Weekly Monthly', short: '491-page hyperlinked 2027 ADHD digital planner for iPad and Android: daily pages with top 3, time blocks, brain dump and energy check-in, plus weeks, months, habit trackers, dopamine menu and 10 tools. Light & dark, Sunday or Monday start.',
      body: ['A calm, colorful 2027 planner made for busy brains. Every one of the 365 dated daily pages keeps things simple: just three top priorities, a time-block column from 6am to 10pm, a to-do list, a dotted brain dump to empty your head, quick energy, mood and water check-ins, a dopamine boost and one small win to end the day.',
        'Everything is hyperlinked, with more than 10,000 links. Tap the colored month tabs on the right or the YEAR, INDEX, TOOLS and NOTES buttons at the top. Tap any date in the year or month calendar to open that day, a WK button to open the week, and use Prev / Next on each daily page. Each month is color-coded, so you always know where you are.',
        'Ten undated tools sit beside the calendar: a brain dump, a dopamine menu, task triage, morning and evening routines, a focus session log, a weekly reset checklist, cleaning zones, a meal planner with grocery list, a budget page and a "When I\'m Stuck" restart page. There is also a 2027 goals page. Each month also has a habit tracker and a reflection page, and you get lined, dotted, grid and blank notes pages. You get four PDFs — light and dark mode, each with a Sunday or Monday week start.'],
      get: ['4 PDFs: light + dark mode, Sunday or Monday start', '491 hyperlinked pages, 10,000+ links, landscape for tablets', '365 daily, 53 weekly and 12 monthly pages for 2027', '10 tools: brain dump, dopamine menu, task triage, routines, "When I\'m Stuck" & more', 'Monthly habit trackers, reflections and 20 notes pages'],
      faq: [['Which apps does it work with?', 'Any PDF annotation app that supports links: GoodNotes, Notability, Noteshelf, Xodo, Samsung Notes, Flexcil, Penly and more, on iPad, Android tablets and computers. Import the PDF into the app and tap the tabs and dates to move around.'],
        ['Is this planner dated?', 'Yes. It covers January 1 to December 31, 2027, with 365 daily pages, 53 weekly spreads (the first starts in late December 2026) and 12 monthly calendars. The tools, habit trackers and notes pages are undated.'],
        ['What is the difference between the four files?', 'They have the same pages and links. Two are light mode and two are dark mode, and in each color you can choose a week that starts on Sunday or on Monday.'],
        ['What makes it ADHD-friendly?', 'Short daily lists (only 3 top priorities), a time-block column you can color in, a brain dump to get thoughts out of your head, color-coded months, a dopamine menu, task triage and a weekly reset. Everything is one or two taps away. It is a planning tool, not medical advice.'],
        ['Can I print it?', 'It is designed for tablets in landscape, but you can print any page on US Letter or A4 landscape with "fit to page".'],
        ['How do I import it into GoodNotes?', 'Download the PDF on your iPad, tap Share and choose GoodNotes (or open GoodNotes, tap + and Import). Choose "Create new document". The links work in reading and writing mode.'],
        ['Is this a physical product?', 'No. It is an instant digital download of four PDF files. Nothing is shipped.']] },
    ko: { name: '2027 ADHD 디지털 플래너 — 굿노트·노타빌리티용 하이퍼링크 아이패드 플래너, 라이트·다크 모드 (영어)', short: '491쪽 하이퍼링크 2027 ADHD 디지털 플래너. 매일 오늘의 3가지, 시간 블록, 브레인 덤프, 에너지 체크와 주간·월간, 습관 트래커, 도파민 메뉴, 도구 10종. 라이트·다크, 일요일·월요일 시작. 내용은 영어예요.',
      body: ['생각이 많고 바쁜 사람을 위한 차분하고 알록달록한 2027년 플래너예요. 날짜가 적힌 365일 데일리 페이지는 단순해요. 오늘의 우선순위 3가지, 오전 6시~밤 10시 시간 블록, 할 일 목록, 머릿속을 비우는 브레인 덤프, 에너지·기분·물 체크, 도파민 부스트, 오늘의 작은 성공 한 줄.',
        '1만 개가 넘는 하이퍼링크로 모든 페이지가 연결돼 있어요. 오른쪽 월 탭, 위쪽 YEAR·INDEX·TOOLS·NOTES 버튼, 연간·월간 달력의 날짜를 누르면 바로 이동해요. 달마다 색이 달라 지금 어디인지 한눈에 보여요.',
        '브레인 덤프, 도파민 메뉴, 할 일 분류, 아침·저녁 루틴, 집중 기록, 주간 리셋, 청소 구역, 식단표와 장보기 목록, 예산, 막혔을 때 다시 시작하는 페이지 같은 날짜 없는 도구 10종과 2027 목표 페이지와 매달 습관 트래커·돌아보기, 노트 페이지가 들어 있어요. 라이트·다크 모드와 일요일·월요일 시작 버전 PDF 4개를 드려요. 내용은 영어예요.'],
      get: ['PDF 4개: 라이트·다크, 일요일·월요일 시작', '하이퍼링크 491쪽, 링크 1만 개 이상, 태블릿 가로형', '2027년 데일리 365쪽, 주간 53쪽, 월간 12쪽', '도구 10종: 도파민 메뉴, 할 일 분류, 루틴, 집중 기록 등', '내용 언어: 영어'],
      faq: [['내용이 한국어인가요?', '아니요. 플래너 문구는 영어예요. 날짜와 요일도 영어로 적혀 있어요.'],
        ['어떤 앱에서 쓸 수 있나요?', '굿노트, 노타빌리티, 노트쉘프, 삼성 노트, 플렉슬 등 링크를 지원하는 PDF 필기 앱이면 돼요. 아이패드, 안드로이드 태블릿, 컴퓨터 모두 가능해요.'],
        ['파일 4개는 무엇이 다른가요?', '페이지와 링크는 같아요. 라이트·다크 색상과 주의 시작 요일(일요일·월요일)만 달라요.'],
        ['실물이 배송되나요?', '아니요. 바로 받는 디지털 파일(PDF 4개)이에요.']] } },
  { slug: '2027-printable-calendar-flowers', img: '/p/calendar-flowers.jpg', price: 6.5, checkout: 'POLAR_CAL_FLOWERS', payapp: 'PAYAPP_CAL_FLOWERS', cat: 'calendars',
    en: { name: '2027 Printable Wall Calendar — Flowers in Art', short: 'A4 + US Letter PDF, 12 floral masterpieces plus a cover.',
      body: ['Print at home or at a copy shop. Weekends are marked and weeks start on Sunday.'], get: ['14-page PDF in A4 and US Letter, 300 dpi', 'Cover + January–December', 'Artwork credits on every page'] },
    ko: { name: '2027 인쇄용 벽걸이 달력 — 꽃 명화', short: 'A4·레터 PDF, 꽃 명화 12점과 표지',
      body: ['집이나 인쇄소에서 바로 인쇄하세요. 주말 표시, 일요일 시작이에요.'], get: ['14페이지 PDF, A4·미국 레터 두 가지, 300dpi', '표지 + 1월~12월', '모든 페이지에 작품 정보'] } },
  { slug: '2027-printable-calendar-sea', img: '/p/calendar-sea.jpg', price: 6.5, checkout: 'POLAR_CAL_SEA', payapp: 'PAYAPP_CAL_SEA', cat: 'calendars',
    en: { name: '2027 Printable Wall Calendar — By the Sea', short: 'A4 + US Letter PDF, 12 seascapes plus a cover.', body: ['Monet, Homer, Manet and more, one coast for every month.'], get: ['14-page PDF in A4 and US Letter, 300 dpi', 'Cover + January–December'] },
    ko: { name: '2027 인쇄용 벽걸이 달력 — 바다 명화', short: 'A4·레터 PDF, 바다 명화 12점과 표지', body: ['모네, 호머, 마네 등 달마다 다른 바다 풍경이에요.'], get: ['14페이지 PDF, A4·미국 레터 두 가지, 300dpi', '표지 + 1월~12월'] } },
  { slug: 'seamless-patterns-flowers', img: '/p/patterns-flowers.jpg', price: 7, checkout: 'POLAR_PATTERNS_FLOWERS', payapp: 'PAYAPP_PATTERNS_FLOWERS', cat: 'patterns',
    en: { name: 'Seamless Patterns from Flower Masterpieces', short: '3000 px repeat tiles for paper, fabric and print-on-demand.', body: ['Made from public-domain flower paintings and woodblock prints.'], get: ['3000 × 3000 px JPG tiles, 300 dpi', 'Personal and small-shop commercial use'] },
    ko: { name: '꽃 명화 반복 패턴 모음', short: '포장지·원단·굿즈용 3000px 반복 패턴', body: ['저작권이 끝난 꽃 그림과 목판화로 만들었어요.'], get: ['3000×3000px JPG, 300dpi', '개인 및 소규모 상업적 이용'] } },
  { slug: 'cozy-cafe-girl-clipart', img: '/p/cafe-girl-clipart.jpg', price: 6.5, checkout: 'POLAR_CLIPART_CAFE_GIRL', payapp: 'PAYAPP_CLIPART_CAFE_GIRL', cat: 'illustrations', il: 'everyday', topic: 0,
    en: { name: 'Cozy Cafe Girl Clipart — 22 Hand-Drawn PNGs', short: 'One sweet character, 22 coffee-day poses. Transparent PNG.',
      body: ['Sipping lattes, reading at a cafe table, working on her laptop, writing in her planner, cuddling a cat and more.', 'Marker-style illustrations created with the help of AI tools, then cleaned and prepared by hand.'],
      get: ['22 transparent PNG files, 300 dpi', 'Personal and small-shop commercial use (up to 500 physical items)', 'Instant download (ZIP)'] },
    ko: { name: '카페 소녀 클립아트 — 손그림 PNG 22종', short: '한 인물의 커피 타임 22가지 동작, 배경 투명 PNG',
      body: ['라테 마시기, 카페에서 책 읽기, 노트북 작업, 플래너 쓰기, 고양이 안기 등 22가지 동작이에요.', 'AI 도구의 도움을 받아 그린 뒤 손으로 다듬은 마카 스타일 일러스트예요.'],
      get: ['배경 투명 PNG 22장, 300dpi', '개인 및 소규모 상업적 이용 (실물 500개까지)', '즉시 다운로드 (ZIP)'] } },
  { slug: 'cozy-cafe-girl-printable-stickers', img: '/p/cafe-girl-stickers.jpg', price: 4.5, checkout: 'POLAR_STICKERS_CAFE_GIRL', payapp: 'PAYAPP_STICKERS_CAFE_GIRL', cat: 'illustrations', il: 'everyday', topic: 0,
    en: { name: 'Cozy Cafe Girl Printable Stickers', short: '22 die-cut stickers to print at home, plus GoodNotes stickers.',
      body: ['Print on sticker paper or use Cricut Print Then Cut. Digital PNG stickers for planner apps are included.', 'Illustrations created with the help of AI tools.'],
      get: ['2 US Letter sticker sheets (PDF + PNG, 300 dpi)', '22 digital stickers for GoodNotes', 'Instant download'] },
    ko: { name: '카페 소녀 인쇄용 스티커', short: '집에서 인쇄하는 스티커 22개 + 굿노트 스티커',
      body: ['스티커 용지에 인쇄하거나 크리컷으로 잘라 쓰세요. 플래너 앱용 디지털 스티커도 들어 있어요.', 'AI 도구의 도움을 받아 그린 일러스트예요.'],
      get: ['레터 용지 스티커 시트 2장 (PDF + PNG, 300dpi)', '굿노트용 디지털 스티커 22개', '즉시 다운로드'] } },
  { slug: 'cozy-days-2027-calendar', img: '/p/calendar-cozy-days.jpg', price: 6.5, checkout: 'POLAR_CAL_COZY_DAYS', payapp: 'PAYAPP_CAL_COZY_DAYS', cat: 'illustrations', il: 'seasons', topic: 0,
    en: { name: 'Cozy Days 2027 — Coloured Pencil Wall Calendar', short: 'Twelve hand-drawn seasonal scenes. A4 + US Letter PDF, print at home.',
      body: ['A gentle year in coloured pencil: hot cocoa in January, cherry blossoms in April, sunflowers in August, a Christmas tree in December.', 'Illustrations created with the help of AI tools, then laid out and finished by hand.'],
      get: ['14-page PDF (cover + 12 months) in A4 and US Letter, 300 dpi', 'Weeks start on Sunday', 'Instant download'] },
    ko: { name: '코지 데이즈 2027 — 색연필 손그림 벽걸이 달력', short: '계절마다 다른 손그림 장면 12장, A4·레터 인쇄용 PDF',
      body: ['1월 코코아, 4월 벚꽃, 8월 해바라기, 12월 크리스마스 트리까지, 색연필로 그린 포근한 1년이에요.', 'AI 도구의 도움을 받아 그린 뒤 손으로 다듬어 만든 달력이에요.'],
      get: ['14페이지 PDF (표지 + 12개월), A4·미국 레터 두 가지, 300dpi', '일요일 시작', '즉시 다운로드'] } },
  { slug: 'masterpiece-word-search-large-print', img: '/p/word-search-large-print.jpg', price: 7, checkout: 'POLAR_WORD_SEARCH', cat: 'puzzles',
    en: { name: 'Masterpiece Word Search: Large Print (Color PDF)', short: '40 large-print puzzles, each paired with a full-page masterpiece. 98-page printable PDF.',
      body: ['Every puzzle faces a great painting, from Monet\'s water lilies to Hokusai\'s Great Wave. Each word list is written to match its picture, and a gentle Look Closer question invites you to notice more.', 'Large, clear letters and easy directions only (across, down and diagonal). No backwards words. Full solutions at the back.'],
      get: ['98-page PDF, US Letter (prints on A4 too)', '40 word search puzzles in large print (21 pt grid letters)', '40 full-page masterpieces in color with title, artist and date', 'Complete solutions', 'Print as many copies as you like for personal use'] },
    ko: { name: '명화 큰 글씨 낱말 찾기 (컬러 PDF)', short: '명화 한 점과 짝을 이룬 큰 글씨 낱말 찾기 40개. 98쪽 인쇄용 PDF.',
      body: ['퍼즐마다 모네의 수련부터 호쿠사이의 큰 파도까지, 명화 한 점이 마주 보고 있어요. 단어 목록은 그림에 맞춰 골랐고, "자세히 보기" 질문이 그림을 한 번 더 보게 해 줘요.', '글자가 크고 또렷하며, 방향은 가로·세로·대각선만 써요. 거꾸로 쓴 단어는 없어요. 정답은 책 뒤에 있어요. (퍼즐은 영어 단어예요)'],
      get: ['98쪽 PDF, 미국 레터 크기 (A4로도 인쇄 가능)', '큰 글씨 낱말 찾기 40개 (격자 글자 21pt)', '컬러 명화 40점 (제목·화가·연도)', '전체 정답', '개인용으로 원하는 만큼 인쇄'] } },
  { slug: 'korean-word-search-large-print', img: '/p/word-search-ko.jpg', price: 7, checkout: 'POLAR_WS_KO', cat: 'puzzles',
    en: { name: 'Korean Word Search: Large Print (Color PDF)', short: '30 Hangul word search puzzles in large print, each with a full-page painting. 76-page PDF.', body: ['A word search book written entirely in Korean: every grid is made of Hangul syllables, every list is themed, and each puzzle faces a painting with its Korean title.', 'Large, clear letters and easy directions only (across, down and diagonal). Full solutions at the back.'], get: ['76-page PDF, US Letter (prints on A4 too)', '30 Hangul word search puzzles (24 pt grid letters)', '30 full-page paintings in color', 'Complete solutions'] },
    ko: { name: '명화 낱말 찾기: 큰 글씨 (컬러 PDF)', short: '한글 낱말 찾기 30개와 명화 30점. 76쪽 인쇄용 PDF.', body: ['처음부터 끝까지 한글로 만든 낱말 찾기 책이에요. 글자판은 한글 음절로, 낱말 목록은 주제별로 골랐고, 퍼즐마다 한글 제목이 달린 명화가 마주 보고 있어요.', '글자가 크고 또렷하며, 방향은 가로·세로·대각선만 써요. 정답은 책 뒤에 있어요. 부모님, 어르신 선물로 좋아요.'], get: ['76쪽 PDF, 미국 레터 크기 (A4로도 인쇄 가능)', '한글 낱말 찾기 30개 (글자판 24pt)', '컬러 명화 30점', '전체 정답'] } },
  { slug: 'japanese-word-search-large-print', img: '/p/word-search-ja.jpg', price: 7, checkout: 'POLAR_WS_JA', cat: 'puzzles',
    en: { name: 'Japanese Word Search: Large Print (Color PDF)', short: '30 katakana word search puzzles in large print, each with a full-page painting. 76-page PDF.', body: ['A word search book written in Japanese: katakana grids, themed word lists and Japanese instructions, with a full-page painting facing every puzzle.', 'Great for Japanese learners and native readers alike. Easy directions only and full solutions at the back.'], get: ['76-page PDF, US Letter (prints on A4 too)', '30 katakana word search puzzles (24 pt grid letters)', '30 full-page paintings in color', 'Complete solutions'] },
    ko: { name: '일본어 낱말 찾기: 큰 글씨 (컬러 PDF)', short: '가타카나 낱말 찾기 30개와 명화 30점. 76쪽 인쇄용 PDF.', body: ['일본어로 만든 낱말 찾기 책이에요. 가타카나 글자판, 주제별 낱말 목록, 일본어 설명에 퍼즐마다 명화 한 점이 마주 보고 있어요.', '일본어를 공부하는 분에게도, 일본어가 모국어인 분에게도 좋아요. 정답은 책 뒤에 있어요.'], get: ['76쪽 PDF, 미국 레터 크기 (A4로도 인쇄 가능)', '가타카나 낱말 찾기 30개 (글자판 24pt)', '컬러 명화 30점', '전체 정답'] } },
  { slug: 'latin-word-search-large-print', img: '/p/word-search-la.jpg', price: 7, checkout: 'POLAR_WS_LA', cat: 'puzzles',
    en: { name: 'Latin Word Search: Large Print (Color PDF)', short: '30 Latin puzzles with English meanings and a painting for every theme. 76-page PDF.', body: ['Learn Latin one painting at a time. Every puzzle has a Latin theme, from the garden and the sea to the stars and the old myths, and every word comes with its English meaning.', 'Nearly 400 Latin words in large, clear type. Easy directions only and full solutions at the back.'], get: ['76-page PDF, US Letter (prints on A4 too)', '30 Latin word search puzzles with English meanings', '30 full-page paintings in color', 'Complete solutions'] },
    ko: { name: '라틴어 낱말 찾기: 큰 글씨 (컬러 PDF)', short: '영어 뜻이 달린 라틴어 퍼즐 30개와 명화 30점. 76쪽 인쇄용 PDF.', body: ['명화 한 점씩 보며 라틴어를 익혀요. 정원, 바다, 별, 신화까지 주제마다 라틴어 낱말이 있고, 낱말마다 영어 뜻이 함께 있어요.', '라틴어 낱말 약 400개를 큰 글씨로 담았어요. 정답은 책 뒤에 있어요. (설명은 영어예요)'], get: ['76쪽 PDF, 미국 레터 크기 (A4로도 인쇄 가능)', '영어 뜻이 달린 라틴어 낱말 찾기 30개', '컬러 명화 30점', '전체 정답'] } },
  { slug: 'scripture-lettering-posters-kjv', img: '/p/lettering-kjv.jpg', price: 6, checkout: 'POLAR_LT_KJV', cat: 'originals', line: 'lettering',
    en: { name: 'Scripture Lettering Posters (KJV), 12 Designs', short: 'Twelve beloved verses from the King James Version, set as calm typographic posters.', body: ['Psalm 23, Isaiah 40:31, Jeremiah 29:11, John 3:16 and eight more favorites, each set in a quiet, modern layout with a soft palette of cream, sage, blush, navy and terracotta.', 'Every file is vector, so the same design prints crisp as a small card or a large wall poster.'], get: ['12 poster designs', 'Vector PDFs in 5 frame ratios: 2x3, 3x4, 4x5, 11x14 and ISO A (A5 to A1)', 'Prints sharp at any size, from 4x6 to 24x36 in', 'Personal use'] },
    ko: { name: '성경 말씀 포스터 (KJV 영어), 12종', short: '킹제임스 영어 성경의 사랑받는 말씀 12구절을 차분한 글씨 포스터로.', body: ['시편 23편, 이사야 40:31, 예레미야 29:11, 요한복음 3:16 등 12구절을 크림, 세이지, 블러시, 네이비, 테라코타 색으로 담았어요.', '모두 벡터 파일이라 작은 카드부터 큰 벽 포스터까지 선명하게 인쇄돼요.'], get: ['포스터 디자인 12종', '5가지 액자 비율의 벡터 PDF: 2x3, 3x4, 4x5, 11x14, ISO A (A5~A1)', '엽서 크기부터 24x36인치 대형까지 선명하게 인쇄', '개인 사용'] } },
  { slug: 'korean-scripture-posters', img: '/p/lettering-kor.jpg', price: 6, checkout: 'POLAR_LT_KOR', cat: 'originals', line: 'lettering',
    en: { name: 'Korean Scripture Posters, 12 Designs', short: 'Twelve verses in Korean (Korean Revised Version, 1961), set as modern Hangul typography.', body: ['Psalm 23:1, Joshua 1:9, Matthew 11:28, 1 Thessalonians 5:16-18 and more, in the classic 1961 Korean translation, which is now in the public domain.', 'A thoughtful gift for Korean churches, families and friends anywhere in the world.'], get: ['12 poster designs', 'Vector PDFs in 5 frame ratios: 2x3, 3x4, 4x5, 11x14 and ISO A (A5 to A1)', 'Prints sharp at any size, from 4x6 to 24x36 in', 'Personal use'] },
    ko: { name: '한글 성경 말씀 포스터 (개역한글), 12종', short: '개역한글 성경 말씀 12구절을 요즘 감성의 한글 글씨 포스터로.', body: ['시편 23:1, 여호수아 1:9, 마태복음 11:28, 데살로니가전서 5:16-18 등 사랑받는 말씀을 개역한글판(1961) 본문 그대로 담았어요.', '교회, 가정, 선물용으로 좋아요. 벡터 파일이라 크게 인쇄해도 선명해요.'], get: ['포스터 디자인 12종', '5가지 액자 비율의 벡터 PDF: 2x3, 3x4, 4x5, 11x14, ISO A (A5~A1)', '엽서 크기부터 24x36인치 대형까지 선명하게 인쇄', '개인 사용'] } },
  { slug: 'latin-lettering-posters', img: '/p/lettering-latin.jpg', price: 6, checkout: 'POLAR_LT_LATIN', cat: 'originals', line: 'lettering',
    en: { name: 'Latin Lettering Posters, 12 Designs', short: 'Carpe diem, Amor vincit omnia, Per aspera ad astra and nine more classic Latin phrases.', body: ['Twelve timeless Latin phrases set in elegant classical type, each with a small English translation underneath.', 'Perfect for a study, a classroom or a reading corner.'], get: ['12 poster designs', 'Vector PDFs in 5 frame ratios: 2x3, 3x4, 4x5, 11x14 and ISO A (A5 to A1)', 'Prints sharp at any size, from 4x6 to 24x36 in', 'Personal use'] },
    ko: { name: '라틴어 글씨 포스터, 12종', short: 'Carpe diem, Amor vincit omnia, Per aspera ad astra 등 고전 라틴어 문구 12개.', body: ['오래 사랑받아 온 라틴어 문구 12개를 고전적인 글씨로 담고, 아래에 작은 영어 뜻을 달았어요.', '서재, 교실, 책 읽는 공간에 잘 어울려요.'], get: ['포스터 디자인 12종', '5가지 액자 비율의 벡터 PDF: 2x3, 3x4, 4x5, 11x14, ISO A (A5~A1)', '엽서 크기부터 24x36인치 대형까지 선명하게 인쇄', '개인 사용'] } },
  { slug: 'hangul-typography-posters', img: '/p/lettering-hangul.jpg', price: 6, checkout: 'POLAR_LT_HANGUL', cat: 'originals', line: 'lettering',
    en: { name: 'Hangul Typography Posters, 12 Designs', short: 'Twelve warm Korean phrases in Hangul-only typography, from bold modern to handwritten.', body: ['Phrases like "It is okay to go slowly" and "Thank you, I love you", designed with Hangul letters alone, so they read as both words and pattern.', 'A beautiful way to bring Korean lettering into any home.'], get: ['12 poster designs', 'Vector PDFs in 5 frame ratios: 2x3, 3x4, 4x5, 11x14 and ISO A (A5 to A1)', 'Prints sharp at any size, from 4x6 to 24x36 in', 'Personal use'] },
    ko: { name: '한글 타이포그래피 포스터, 12종', short: '"천천히 가도 괜찮아", "고마워 사랑해" 등 한글만으로 만든 따뜻한 글씨 포스터 12종.', body: ['한글만으로 디자인해서 글자이면서 무늬처럼 보이는 포스터예요. 굵은 고딕부터 손글씨까지 여러 느낌으로 만들었어요.', '집, 카페, 선물용으로 좋아요. 벡터 파일이라 크게 인쇄해도 선명해요.'], get: ['포스터 디자인 12종', '5가지 액자 비율의 벡터 PDF: 2x3, 3x4, 4x5, 11x14, ISO A (A5~A1)', '엽서 크기부터 24x36인치 대형까지 선명하게 인쇄', '개인 사용'] } },
  { slug: 'timeless-quotes-lettering-posters', img: '/p/lettering-quotes.jpg', price: 6, checkout: 'POLAR_LT_QUOTES', cat: 'originals', line: 'lettering',
    en: { name: 'Timeless Quotes Lettering Posters, 12 Designs', short: 'Emerson, Van Gogh, Shakespeare, Marie Curie, Keats and more, each signed with its author.', body: ['Twelve well-documented sayings from writers, artists and scientists who lived long ago, set in warm editorial type with the author\'s name beneath.', 'From "Love all, trust a few, do wrong to none" to "The mountains are calling and I must go." Lovely for a living room, a study or a gift.'], get: ['12 poster designs', 'Vector PDFs in 5 frame ratios: 2x3, 3x4, 4x5, 11x14 and ISO A (A5 to A1)', 'Prints sharp at any size, from 4x6 to 24x36 in', 'Personal use'] },
    ko: { name: '영어 명언 레터링 포스터, 12종', short: '에머슨, 반 고흐, 셰익스피어, 마리 퀴리, 키츠 등. 모든 포스터에 말한 사람의 이름을 넣었어요.', body: ['오래전 작가, 화가, 과학자들이 남긴 출처가 분명한 명언 12개를 따뜻한 글씨로 담고, 아래에 말한 사람의 이름을 적었어요.', '"모두를 사랑하되 소수를 믿어라"부터 "산이 부르고 있으니 나는 가야 한다"까지. 거실, 서재, 선물용으로 좋아요.'], get: ['포스터 디자인 12종', '5가지 액자 비율의 벡터 PDF: 2x3, 3x4, 4x5, 11x14, ISO A (A5~A1)', '엽서 크기부터 24x36인치 대형까지 선명하게 인쇄', '개인 사용'] } },
  { slug: 'korean-quotes-lettering-posters', img: '/p/lettering-koquotes.jpg', price: 6, checkout: 'POLAR_LT_KOQ', cat: 'originals', line: 'lettering',
    en: { name: 'Korean Classic Quotes Posters, 12 Designs', short: 'Kim Gu, Yun Dong-ju, Ahn Jung-geun, Admiral Yi, Confucius and more, in Korean type.', body: ['Twelve beloved lines in Korean: Kim Gu\'s wish for "the most beautiful nation", the opening of Yun Dong-ju\'s Prelude, Kim Sowol\'s mountain flowers and more, each with its source.', 'A meaningful gift for Korean families and Hangul lovers.'], get: ['12 poster designs', 'Vector PDFs in 5 frame ratios: 2x3, 3x4, 4x5, 11x14 and ISO A (A5 to A1)', 'Prints sharp at any size, from 4x6 to 24x36 in', 'Personal use'] },
    ko: { name: '한글 명언 포스터, 12종', short: '김구, 윤동주, 안중근, 이순신, 공자, 김소월 등. 출처까지 함께 적은 한글 명언 12종.', body: ['"나는 우리나라가 세계에서 가장 아름다운 나라가 되기를 원한다", "죽는 날까지 하늘을 우러러", "하루라도 책을 읽지 않으면" 같은 오래 사랑받은 문장을 담았어요.', '모든 포스터에 누구의 말인지, 어디에 나온 말인지 함께 적었어요. 거실, 공부방, 선물용으로 좋아요.'], get: ['포스터 디자인 12종', '5가지 액자 비율의 벡터 PDF: 2x3, 3x4, 4x5, 11x14, ISO A (A5~A1)', '엽서 크기부터 24x36인치 대형까지 선명하게 인쇄', '개인 사용'] } },
  { slug: 'buddhist-sutra-lettering-posters', img: '/p/lettering-sutra.jpg', price: 6, checkout: 'POLAR_LT_SUTRA', cat: 'originals', line: 'lettering',
    en: { name: 'Buddhist Sutra Lettering Posters, 13 Designs', short: 'Twelve sutra verses in Korean with the classical Chinese, plus the full Heart Sutra in 260 characters.', body: ['Verses from the Diamond Sutra, the Heart Sutra, the Avatamsaka Sutra, the Dhammapada and the Sutta Nipata, in calm Korean type with the original Chinese beneath.', 'Includes a bonus poster of the complete Heart Sutra (Xuanzang\'s Chinese text) set in a 13 x 20 grid, like a hand-copied sutra.'], get: ['13 poster designs', 'Vector PDFs in 5 frame ratios: 2x3, 3x4, 4x5, 11x14 and ISO A (A5 to A1)', 'Prints sharp at any size, from 4x6 to 24x36 in', 'Personal use'] },
    ko: { name: '불경 글씨 포스터, 13종', short: '금강경, 반야심경, 화엄경, 법구경, 숫타니파타 구절 12종과 반야심경 260자 전문 포스터.', body: ['"모든 것은 오직 마음이 짓는다", "머무는 곳 없이 그 마음을 내어라", "무소의 뿔처럼 혼자서 가라" 같은 구절을 고요한 한글 글씨로 담고, 아래에 한문 원문과 출처를 적었어요.', '보너스로 반야심경 260자 전문을 사경처럼 13×20 칸에 담은 포스터가 들어 있어요.'], get: ['포스터 디자인 13종', '5가지 액자 비율의 벡터 PDF: 2x3, 3x4, 4x5, 11x14, ISO A (A5~A1)', '엽서 크기부터 24x36인치 대형까지 선명하게 인쇄', '개인 사용'] } },
  { slug: 'stoic-wisdom-lettering-posters', img: '/p/lettering-stoic.jpg', price: 6, checkout: 'POLAR_LT_STOIC', cat: 'originals', line: 'lettering',
    en: { name: 'Stoic Wisdom Lettering Posters, 12 Designs', short: 'Marcus Aurelius, Seneca and Epictetus in calm editorial type, each signed with its source.', body: ['Twelve short lines of Stoic wisdom, from "Look within. Within is the fountain of good" to "We suffer more often in imagination than in reality", in our own plain-English renderings of the ancient texts.', 'Made for a desk, a study, an office or a gift for someone starting something new.'], get: ['12 poster designs', 'Vector PDFs in 5 frame ratios: 2x3, 3x4, 4x5, 11x14 and ISO A (A5 to A1)', 'Prints sharp at any size, from 4x6 to 24x36 in', 'Personal use'] },
    ko: { name: '스토아 명언 포스터 (영어), 12종', short: '마르쿠스 아우렐리우스, 세네카, 에픽테토스의 말을 차분한 영어 글씨로 담고 출처를 적었어요.', body: ['"안을 들여다보라. 선의 샘은 안에 있다", "우리는 현실보다 상상 속에서 더 자주 괴로워한다" 같은 스토아 철학의 짧은 문장 12개예요. 옛 원전을 우리가 직접 쉬운 영어로 옮겼어요.', '책상, 서재, 사무실에 좋고, 새 출발하는 분께 선물하기도 좋아요.'], get: ['포스터 디자인 12종', '5가지 액자 비율의 벡터 PDF: 2x3, 3x4, 4x5, 11x14, ISO A (A5~A1)', '엽서 크기부터 24x36인치 대형까지 선명하게 인쇄', '개인 사용'] } },
  { slug: 'hanja-idiom-lettering-posters', img: '/p/lettering-hanja.jpg', price: 6, checkout: 'POLAR_LT_HANJA', cat: 'originals', line: 'lettering',
    en: { name: 'Hanja Four-Character Idiom Posters, 12 Designs', short: 'Classic East Asian idioms in bold Hanja, with Korean reading and meaning beneath.', body: ['溫故知新, 大器晩成, 上善若水, 家和萬事成 and eight more, set in elegant Hanja with the Korean pronunciation and a short meaning.', 'A thoughtful gift for a graduation, a new home or a study room.'], get: ['12 poster designs', 'Vector PDFs in 5 frame ratios: 2x3, 3x4, 4x5, 11x14 and ISO A (A5 to A1)', 'Prints sharp at any size, from 4x6 to 24x36 in', 'Personal use'] },
    ko: { name: '사자성어 한자 포스터, 12종', short: '온고지신, 대기만성, 상선약수, 가화만사성 등. 한자 아래에 한글 독음과 뜻을 적었어요.', body: ['溫故知新, 大器晩成, 和而不同, 靑出於藍, 愚公移山, 家和萬事成 등 오래 사랑받은 사자성어 12개를 단정한 한자 글씨로 담았어요.', '졸업, 입학, 집들이, 공부방 선물로 좋아요.'], get: ['포스터 디자인 12종', '5가지 액자 비율의 벡터 PDF: 2x3, 3x4, 4x5, 11x14, ISO A (A5~A1)', '엽서 크기부터 24x36인치 대형까지 선명하게 인쇄', '개인 사용'] } },
  { slug: 'easy-large-print-coloring-book', img: '/p/easy-coloring-book.jpg', price: 6.99, checkout: 'POLAR_COLORING_EASY', cat: 'coloring',
    en: { name: 'Easy Large-Print Coloring Book for Adults & Seniors', short: '30 simple, bold pictures with thick lines and big spaces. Relaxing and easy on the eyes.', body: ['Flowers, a teacup, a cat, a lighthouse, a cozy house, a hot air balloon and more, drawn with thick, clear outlines and large open shapes that are easy to see and easy to fill.', 'Includes a "try your colors" page. Wonderful for seniors, beginners, low vision, memory care and group activities.'], get: ['30 coloring pages + intro and color test page', 'US Letter and A4 PDFs, plus a Korean-label A4 edition', 'One picture per page, print as many times as you like', 'Personal use, family and care-group printing'] },
    ko: { name: '큰 그림 쉬운 컬러링북 (어르신·초보자용)', short: '선이 굵고 칸이 넓은 쉬운 그림 30장. 눈이 편하고 칠하기 쉬워요.', body: ['꽃, 찻잔, 고양이, 등대, 작은 집, 열기구 등 30가지 그림을 굵고 또렷한 선과 넓은 칸으로 그렸어요. 잘 보이고, 금방 칠할 수 있어요.', '색 시험 페이지도 있어요. 어르신, 처음 하는 분, 눈이 불편한 분, 복지관·주간보호 프로그램에 좋아요.'], get: ['컬러링 그림 30장 + 안내·색 시험 페이지', '한글판 A4, 영문판 A4·US 레터 PDF', '한 장에 그림 하나, 원하는 만큼 인쇄', '개인용, 가족·복지관 모임 인쇄 가능'] } },
  { slug: 'christmas-coloring-book-for-kids', img: '/p/christmas-coloring-kids.jpg?v=3', price: 6.99, checkout: 'POLAR_COLORING_XMAS_KIDS', cat: 'coloring',
    en: { name: 'Christmas Coloring Book for Kids — 30 Pages', short: 'Santa, reindeer, snowmen, a Christmas train, gingerbread and more. Bold lines for ages 6 to 12.', body: ['Thirty festive pictures drawn with clear, bold outlines and big spaces to fill: Santa and his sleigh, a little reindeer, building a snowman, stockings by the fire, a nutcracker, carol singers, a cozy Christmas Eve and more.', 'Print the pages you like, as many times as you like. Great for home, classrooms, church groups and holiday parties.'], get: ['30 coloring pages + title and "this book belongs to" page', 'US Letter and A4 PDFs, plus a Korean-title A4 edition', 'One picture per page, print as often as you like', 'Personal, family and classroom use'] },
    ko: { name: '아이들을 위한 크리스마스 컬러링북 30장', short: '산타, 루돌프, 눈사람, 크리스마스 기차, 과자 집까지. 6~12세 아이가 칠하기 좋은 굵은 선.', body: ['산타와 썰매, 꼬마 루돌프, 눈사람 만들기, 벽난로와 양말, 호두까기 인형, 캐럴 부르는 아이들, 크리스마스이브 풍경 등 30가지 그림을 굵고 또렷한 선으로 그렸어요.', '마음에 드는 장을 원하는 만큼 인쇄해서 쓰세요. 집, 교실, 교회학교, 크리스마스 파티에 좋아요.'], get: ['컬러링 그림 30장 + 표지·이름 쓰는 페이지', '한글판 A4, 영문판 A4·US 레터 PDF', '한 장에 그림 하나, 원하는 만큼 인쇄', '개인·가정·교실용'] } },
  { slug: 'acrylic-paint-by-numbers-people-16', img: '/p/pbn-people-16.jpg?v=2', price: 12, checkout: 'POLAR_PBN_PEOPLE', cat: 'paint-by-numbers',
    en: { name: 'Acrylic Paint by Numbers — 16 Masterpiece Portraits & Figures (A3 & A2)', short: 'Renoir, Cassatt, Morisot, Manet, Seurat and more as printable paint-by-number patterns, matched to Liquitex BASICS and Winsor & Newton Galeria colours.', body: ['Sixteen famous paintings of people, turned into numbered outlines you can print and paint with your own acrylics: Renoir\'s Two Sisters and Lunch at the Restaurant Fournaise, Mary Cassatt\'s The Child\'s Bath, Berthe Morisot, Manet, Seurat, Gauguin, Pissarro, Homer and Sargent.', 'No kit to buy. Each pattern is a 2-page set: page 1 is the numbered outline only, page 2 shows the finished picture and a colour key that names the exact Liquitex BASICS and Winsor & Newton Galeria tubes, or a simple mix of two tubes and white.'], get: ['16 patterns × 2 pages (outline + colour key with finished preview)', 'A3 and A2 PDFs (print at 100% on 200 g/m² paper, or trace onto canvas)', 'Colours matched to Liquitex BASICS and Winsor & Newton Galeria acrylics', 'One flat colour per area, no layering or blending'] },
    ko: { name: '아크릴화 도안키트(범용) — 명화 인물 숫자 색칠 도안 16점 (A3·A2)', short: '르누아르, 커샛, 모리조, 마네, 쇠라의 인물 명화를 숫자 색칠 도안으로. 번호마다 리퀴텍스·윈저앤뉴튼 물감 이름을 적었어요.', body: ['사람이 나오는 유명 명화 16점을 번호 도안으로 만들었어요. 르누아르 「두 자매」와 「푸르네즈 식당의 점심」, 메리 커샛 「아이의 목욕」, 베르트 모리조, 마네, 쇠라, 고갱, 피사로, 호머, 사전트의 그림이 들어 있어요.', '키트를 살 필요 없이 인쇄해서 가지고 있는 아크릴 물감으로 칠하면 돼요. 도안마다 2장 한 세트예요. 1장은 번호 도안만, 2장은 완성작과 번호별 색 견본, 리퀴텍스 베이직스·윈저앤뉴튼 갤러리아 물감 이름(또는 두 물감과 흰색을 섞는 비율)이 있어요.'], get: ['인물 명화 도안 16점 × 2장 (도안 + 완성작·색 번호표)', 'A3·A2 PDF (200g 이상 종이에 100% 인쇄, 또는 캔버스에 옮겨 그리기)', '리퀴텍스 베이직스·윈저앤뉴튼 갤러리아 물감 색 이름 표기', '칸마다 한 가지 색만 칠하면 끝, 겹칠하기 없음'] } },
  { slug: 'acrylic-paint-by-numbers-landscapes-10', img: '/p/pbn-landscapes-10.jpg?v=2', price: 9, checkout: 'POLAR_PBN_LANDSCAPES', cat: 'paint-by-numbers',
    en: { name: 'Acrylic Paint by Numbers — 10 Masterpiece Landscapes & Seascapes (A3 & A2)', short: 'Monet\'s Water Lily Pond, Hokusai\'s Great Wave, Renoir, Cézanne and more as printable paint-by-number patterns with real paint colour names.', body: ['Ten famous landscapes and seascapes as numbered outlines: Monet\'s Water Lily Pond, Étretat and the beach at Sainte-Adresse, Bordighera and the cliff walk at Pourville, Hokusai\'s Great Wave, Renoir\'s Seascape, Cézanne\'s Auvers panorama, Hiroshige\'s Night Snow at Kanbara and more.', 'Each pattern is a 2-page set: page 1 is the numbered outline only, page 2 shows the finished picture and a colour key with Liquitex BASICS and Winsor & Newton Galeria colour names side by side.'], get: ['10 patterns × 2 pages (outline + colour key with finished preview)', 'A3 and A2 PDFs (print at 100% on 200 g/m² paper, or trace onto canvas)', 'Colours matched to Liquitex BASICS and Winsor & Newton Galeria acrylics', 'One flat colour per area, no layering or blending'] },
    ko: { name: '아크릴화 도안키트(범용) — 명화 풍경 숫자 색칠 도안 10점 (A3·A2)', short: '모네 「수련 연못」, 호쿠사이 「파도」, 르누아르, 세잔의 풍경을 숫자 색칠 도안으로. 실제 물감 이름을 적었어요.', body: ['유명한 풍경화와 바다 그림 10점을 번호 도안으로 만들었어요. 모네 「수련 연못」·「에트르타」·「생타드레스 해변」, 「보르디게라」·「푸르빌 절벽 산책」, 호쿠사이 「가나가와 해변의 높은 파도 아래」, 르누아르 「바다 풍경」, 세잔 「오베르 전경」, 히로시게 「간바라의 밤눈」 등이 들어 있어요.', '도안마다 2장 한 세트예요. 1장은 번호 도안만, 2장은 완성작과 번호별 색 견본, 리퀴텍스 베이직스·윈저앤뉴튼 갤러리아 물감 이름이 함께 있어요.'], get: ['풍경 명화 도안 10점 × 2장 (도안 + 완성작·색 번호표)', 'A3·A2 PDF (200g 이상 종이에 100% 인쇄, 또는 캔버스에 옮겨 그리기)', '리퀴텍스 베이직스·윈저앤뉴튼 갤러리아 물감 색 이름 표기', '칸마다 한 가지 색만 칠하면 끝, 겹칠하기 없음'] } },
  { slug: 'ocean-animals-coloring-book-for-kids', img: '/p/ocean-coloring-kids.jpg?v=3', price: 6.99, checkout: 'POLAR_COLORING_OCEAN_KIDS', cat: 'coloring',
    en: { name: 'Ocean Animals Coloring Book for Kids — 30 Big Pictures with Fun Facts', short: 'Whales, dolphins, sea turtles, octopus, sharks, narwhal and more, drawn big and bold. Every page has an ocean fact. Ages 8 to 12.', body: ['Thirty ocean friends drawn large with thick, clean outlines and big spaces to color: a mother whale and her calf, leaping dolphins, a smiling sea turtle, a friendly octopus, a narwhal under the ice, a pufferfish, a lighthouse and a treasure chest.', 'Each picture comes with a short fun fact about the sea, so kids learn something new while they color. Print the pages you like, as many times as you like.'], get: ['30 coloring pages with an ocean fact on each', 'US Letter and A4 PDFs, plus a Korean A4 edition (Korean titles and facts)', 'One big picture per page, print as often as you like', 'Personal, family and classroom use'] },
    ko: { name: '바다 동물 컬러링북 30장 — 재미있는 바다 상식과 함께', short: '고래, 돌고래, 바다거북, 문어, 상어, 일각고래까지 큼직하고 굵은 선으로. 장마다 바다 상식 한 줄. 8~12세 추천.', body: ['아기와 함께 헤엄치는 고래, 뛰어오르는 돌고래, 웃는 바다거북, 다정한 문어, 얼음 아래 일각고래, 복어, 등대와 보물상자까지 30가지 바다 친구를 크고 굵은 선으로 그렸어요.', '그림마다 짧은 바다 상식이 있어서 색칠하면서 새로운 것을 알게 돼요. 마음에 드는 장을 원하는 만큼 인쇄해서 쓰세요.'], get: ['컬러링 그림 30장 + 장마다 바다 상식', '한글판 A4(한글 제목·상식), 영문판 A4·US 레터 PDF', '한 장에 큰 그림 하나, 원하는 만큼 인쇄', '개인·가정·교실용'] } },
  { slug: 'dinosaur-coloring-book-for-kids', img: '/p/dinosaur-coloring-kids.jpg?v=3', price: 6.99, checkout: 'POLAR_COLORING_DINO_KIDS', cat: 'coloring',
    en: { name: 'Dinosaur Coloring Book for Kids — 30 Pages with Fun Facts', short: 'T. rex, Triceratops, sea reptiles, fossils and a young paleontologist. Every page has a dinosaur fact. Ages 8 to 12.', body: ['Thirty dinosaur scenes drawn with clean, bold outlines and plenty of space to color: a roaring T. rex, a Stegosaurus by the river, a baby Triceratops hatching, Pteranodons over the sea, a Mosasaurus leaping from the waves, a fossil dig and a museum visit.', 'Each picture comes with a short fun fact, so kids learn something new while they color. Print the pages you like, as many times as you like.'], get: ['30 coloring pages with a dinosaur fact on each', 'US Letter and A4 PDFs, plus a Korean A4 edition (Korean titles and facts)', 'One picture per page, print as often as you like', 'Personal, family and classroom use'] },
    ko: { name: '공룡 컬러링북 30장 — 재미있는 공룡 상식과 함께', short: '티라노사우루스, 트리케라톱스, 바다 파충류, 화석 발굴까지. 장마다 공룡 상식 한 줄. 8~12세 추천.', body: ['포효하는 티라노사우루스, 강가의 스테고사우루스, 알에서 깨어나는 아기 트리케라톱스, 바다 위를 나는 프테라노돈, 파도를 가르는 모사사우루스, 화석 발굴과 박물관 나들이까지 30가지 장면을 굵고 또렷한 선으로 그렸어요.', '그림마다 짧은 공룡 상식이 있어서 색칠하면서 새로운 것을 알게 돼요. 마음에 드는 장을 원하는 만큼 인쇄해서 쓰세요.'], get: ['컬러링 그림 30장 + 장마다 공룡 상식', '한글판 A4(한글 제목·상식), 영문판 A4·US 레터 PDF', '한 장에 그림 하나, 원하는 만큼 인쇄', '개인·가정·교실용'] } },
  { slug: 'christmas-story-coloring-book', img: '/p/christmas-story-santa-coloring.jpg?v=2', imgKo: '/p/christmas-story-santa-coloring-ko.jpg?v=2', price: 6.99, checkout: 'POLAR_COLORING_XMAS_STORY', cat: 'coloring',
    en: { name: 'The Christmas Story & Santa Coloring Book — 46 Pictures, Nativity with Bible Verses + Santa (102-Page Single-Sided Edition)', short: '17 Nativity pictures with short Bible verses plus 29 new Santa, Mrs. Claus, elf and reindeer scenes. Single-sided 102-page edition included. Ages 6 to 12.', body: ['Part 1 tells the first Christmas in order: the angel visits Mary, the road to Bethlehem, no room at the inn, Jesus in the manger, the shepherds and the angels, and the wise men following the star. Each page has a short verse from the King James Version.', 'Part 2 adds 29 detailed Christmas scenes: Santa reading letters and checking his big map, elves painting and testing toys, the candy cane factory, Mrs. Claus baking cookies and knitting by the fire, loading the sleigh, milk and cookies on Christmas Eve, Christmas morning, snowball fights, sled dogs, snow angels and Santa resting on the beach after Christmas.', 'Every picture is drawn with clean, bold outlines. The single-sided edition puts a blank page behind every picture so markers do not bleed through — 102 pages in total. The Korean edition uses the 개역한글 Bible.'], get: ['46 coloring pictures: 17 Nativity pages with Bible verses + 29 Santa & Christmas pages', 'Single-sided 102-page PDF (US Letter and A4) with blank backs', 'Compact 51-page PDFs (US Letter and A4, KJV) plus a Korean A4 edition (개역한글)', 'Personal, family, classroom, Sunday school and church use'] },
    ko: { name: '성탄 이야기 & 산타 컬러링북 — 그림 46장, 성경 말씀 + 산타 (단면 인쇄용 102페이지판)', short: '성경 구절이 있는 아기 예수 이야기 17장에 산타·산타 할머니·요정·순록 그림 29장을 더했어요. 단면 인쇄용 102페이지판 포함. 6~12세 추천.', body: ['1부는 첫 번째 크리스마스 이야기예요. 천사가 마리아를 찾아온 장면부터 베들레헴 가는 길, 여관에 방이 없던 밤, 구유에 누인 아기 예수, 목자들과 천사들, 별을 따라온 박사들까지 순서대로 색칠해요. 장마다 짧은 성경 구절(개역한글)이 있어요.', '2부에는 새로 그린 크리스마스 장면 29장이 들어 있어요. 편지를 읽고 세계 지도를 보는 산타, 장난감을 칠하고 시험하는 요정들, 사탕 지팡이 공장, 쿠키를 굽고 뜨개질하는 산타 할머니, 썰매에 선물 싣기, 크리스마스이브의 우유와 쿠키, 크리스마스 아침, 눈싸움, 썰매 개, 눈 천사, 크리스마스가 끝나고 바닷가에서 쉬는 산타까지 있어요.', '모든 그림은 굵고 깔끔한 선으로 그렸어요. 단면 인쇄용 판은 그림마다 뒷면을 비워 두어 마커가 배어도 괜찮아요(총 102페이지). 영문판은 킹제임스(KJV) 성경을 썼어요.'], get: ['컬러링 그림 46장: 성경 구절이 있는 성탄 이야기 17장 + 산타·크리스마스 29장', '뒷면을 비운 단면 인쇄용 102페이지 PDF (US 레터·A4)', '51페이지 기본 PDF (US 레터·A4, KJV) + 한글판 A4 (개역한글)', '개인·가정·교실·교회학교 사용 가능'] } },
  { slug: 'arttrip-original-seamless-patterns', img: '/p/patterns-originals.jpg', price: 8, checkout: 'POLAR_PATTERNS_ORIGINAL', cat: 'originals', line: 'patterns',
    en: { name: 'Arttrip Original Seamless Patterns — 36 Tiles', short: '12 hand-designed motifs in 3 palettes: daisies, tulips, gingham, art deco fans, terrazzo and more.', body: ['Our own retro-modern repeat patterns in three palettes: Terracotta Garden, Blue Willow and Matcha & Rose.', 'Each tile repeats perfectly in every direction. Use them for scrapbook paper, gift wrap, fabric, stickers, planners, phone cases and backgrounds.'], get: ['36 seamless tiles: 3600 × 3600 px JPG (12 in at 300 dpi)', 'The same 36 tiles as vector SVG', 'Personal and small-business products (up to 500 items per design)', 'Instant download (ZIP)'] },
    ko: { name: '아트트립 오리지널 반복 패턴 36종', short: '데이지, 튤립, 깅엄 체크, 아르데코 부채, 테라조 등 직접 디자인한 무늬 12가지 × 색 3가지.', body: ['아트트립이 직접 그린 레트로풍 반복 무늬예요. 테라코타 가든, 블루 윌로, 말차&로즈 세 가지 색으로 만들었어요.', '사방으로 끊김 없이 이어져서 포장지, 다이어리 속지, 원단, 스티커, 폰케이스, 배경에 바로 쓸 수 있어요.'], get: ['반복 패턴 36종: 3600×3600px JPG (300dpi 기준 30cm)', '같은 36종의 벡터 SVG', '개인용 및 소규모 판매 상품 제작 (디자인당 500개까지)', '즉시 다운로드 (ZIP)'] } },
  { slug: 'masterpiece-junk-journal-art-paper-kit', img: '/p/art-paper-kit.jpg', price: 8, checkout: 'POLAR_ART_PAPER_KIT', cat: 'planners', editor: 'botanical',
    en: { name: 'Masterpiece Junk Journal Art Paper Kit + Editor', short: '14 vintage art papers, stamps, tickets, tags and washi strips. Edit every page online.',
      body: ['Aged papers, museum tickets, postage stamps, tags, labels, postcards, journaling cards and printable washi strips, all made from public-domain masterpieces.', 'Every design opens in the Arttrip Editor: swap the paintings, add your own photos and words, change colours and paper, then download a print-ready PDF.'],
      get: ['14 designs × A4 and US Letter (28 pages, 300 dpi PDF)', 'Full-quality Arttrip Editor access (license key in your receipt)', 'Add your own photos and text, change any painting', 'Personal use and small craft projects'] },
    ko: { name: '명화 정크저널 아트페이퍼 키트 + 편집기', short: '빈티지 아트페이퍼, 우표, 티켓, 꼬리표, 마스킹 테이프 14종. 모든 페이지를 온라인에서 편집해요.',
      body: ['오래된 종이 질감의 아트페이퍼, 미술관 티켓, 우표, 꼬리표, 라벨, 엽서, 저널링 카드, 인쇄용 마스킹 테이프까지 모두 퍼블릭 도메인 명화로 만들었어요.', '모든 디자인은 아트트립 에디터에서 열려요. 그림을 바꾸고, 내 사진과 글을 넣고, 색과 종이를 바꾼 뒤 인쇄용 PDF로 받으세요.'],
      get: ['14가지 디자인 × A4·미국 레터 (28페이지, 300dpi PDF)', '아트트립 에디터 고화질 이용권 (영수증의 라이선스 키)', '내 사진·글 넣기, 그림 바꾸기 자유', '개인용·소규모 공예용'] } },
  { slug: 'year-in-review-2026-business-plan-powerpoint-template', img: '/p/year-in-review-ppt-1.jpg', card: '/p/year-in-review-ppt-1.jpg', gallery: ['/p/year-in-review-ppt-2.jpg', '/p/year-in-review-ppt-3.jpg', '/p/year-in-review-ppt-4.jpg', '/p/year-in-review-ppt-5.jpg', '/p/year-in-review-ppt-6.jpg'], price: 7.99, checkout: 'POLAR_PPT_YEAR_REVIEW', cat: 'ppt',
    en: { name: 'Year in Review 2026 & 2027 Business Plan PowerPoint Template — 43 Editable Slides, 4 Color Themes', short: 'An end-of-year business presentation: 2026 results, KPIs and wins, then your 2027 strategy, OKRs, roadmap and budget. 43 slides × 4 color themes with real editable PowerPoint charts and 3 video-ready slides.',
      body: ['Present your year with confidence. This PowerPoint template walks through a complete annual review and business plan in two parts. Part one looks back at 2026: the year at a glance, revenue by quarter, a KPI dashboard, revenue by segment, customer growth, quarter-by-quarter milestones, top five wins, project highlights, your team, client quotes, goals vs results, what worked and what didn’t, lessons learned and a SWOT analysis.',
        'Part two sets out your 2027 plan: vision, three big priorities, OKRs, 2027 targets, a revenue forecast, a quarterly roadmap, key initiatives, market size (TAM, SAM, SOM), a competitive map, budget allocation, a hiring plan, risks and mitigation, a marketing plan, a 90-day action plan, owners and deadlines, success metrics and key takeaways. It works for managing directors, team leaders, small business owners, agencies and annual board or staff meetings.',
        'Every chart is a real PowerPoint chart: right-click and choose Edit Data to type your numbers. All colors come from the theme, so you can switch to your brand colors in Design › Variants › Colors, or open one of the four ready-made color files (Navy, Violet, Forest, Terracotta). Each slide has a short presenter note. Three video-ready slides (a highlights reel, a team message and a 2027 vision film) have a 16:9 video box: in PowerPoint, click the icon in the box to insert your video. The file opens in PowerPoint, Keynote and Google Slides (in Google Slides, charts become images).'],
      get: ['4 PowerPoint files (.pptx), 43 slides each, 16:9', '3 video-ready slides with 16:9 insert boxes', 'Real charts and tables you can edit in PowerPoint & Keynote', 'Presenter notes on every slide', 'Quick-start guide (PDF) and free Google fonts'],
      faq: [['What slides are included?', 'Cover, agenda, a note from the leader, 2026 at a glance, a highlights video, revenue by quarter, KPI dashboard, revenue by segment, customer growth, milestones, top 5 wins, project highlights, team, a team video message, client quotes, goals vs results, what worked, lessons, SWOT, thank you, then the 2027 vision, a vision video, priorities, OKRs, targets, revenue forecast, quarterly roadmap, initiatives, market size, competition, budget, hiring plan, risks, marketing plan, 90-day plan, owners, success metrics, takeaways, Q&A and a closing slide.'],
        ['Can I edit the charts?', 'Yes, in PowerPoint and Keynote. Right-click a chart and choose Edit Data, then type your numbers and the chart updates. In Google Slides, charts are imported as pictures, so you would insert a new Google chart to edit them.'],
        ['Does it work in Google Slides and Keynote?', 'Yes. Upload the .pptx to Google Drive and open it with Google Slides, or open it directly in Keynote. Text, shapes, photos and tables stay editable.'],
        ['Can I use my company colors and logo?', 'Yes. In PowerPoint go to Design › Variants › Colors › Customize Colors and change the accent colors; every slide, table and chart updates at once. Add your logo to any slide or to the slide master.'],
        ['What fonts does it use?', 'DM Serif Display and DM Sans, both free Google Fonts. Google Slides has them built in; for PowerPoint and Keynote you can install them free from fonts.google.com. The quick-start guide explains how.'],
        ['Are the numbers real?', 'No. All numbers, names, quotes and photos are samples for a fictional company. Replace them with your own before presenting.'],
        ['How do I add a video?', 'Go to one of the three video slides. In PowerPoint, click the video icon in the 16:9 box and choose a file from your computer. In Keynote, drag the video file onto the box. In Google Slides, use Insert › Video to add a video from Google Drive or YouTube and place it over the frame.'],
        ['Is this a physical product?', 'No. It is an instant digital download: four .pptx files (one per color theme) and a PDF quick-start guide.']] },
    ko: { name: '2026 결산 & 2027 사업계획 파워포인트 템플릿 — 편집 가능한 슬라이드 43장, 4가지 색 (영어)', short: '2026 실적·KPI·성과부터 2027 전략·OKR·로드맵·예산까지 담은 연말 사업 발표 템플릿. 43장 × 4가지 색, 영상 슬라이드 3장, 진짜 파워포인트 차트로 숫자만 바꾸면 돼요. 슬라이드 문구는 영어예요.',
      body: ['연말 사업 발표를 한 파일로 끝내는 파워포인트 템플릿이에요. 1부는 2026 결산으로 한눈에 보는 실적, 분기별 매출, KPI 대시보드, 매출 구성, 고객 증가, 분기별 주요 성과, 성과 TOP 5, 프로젝트 하이라이트, 팀 소개, 고객 후기, 목표 대비 실적, 잘된 점·아쉬운 점, 교훈, SWOT가 들어 있어요.',
        '2부는 2027 사업계획으로 비전, 3대 우선순위, OKR, 목표 수치, 매출 전망, 분기 로드맵, 핵심 과제, 시장 규모(TAM·SAM·SOM), 경쟁 구도, 예산 배분, 채용 계획, 리스크 대응, 마케팅 계획, 첫 90일 실행 계획, 담당자·마감, 성과 지표, 핵심 요약까지 이어져요. 대표·팀장·소상공인·에이전시의 연간 회의에 맞춰 만들었어요.',
        '차트는 모두 진짜 파워포인트 차트라서 우클릭 › 데이터 편집으로 숫자만 넣으면 그래프가 바뀌어요. 색은 테마 색으로 되어 있어 디자인 › 적용 › 색에서 회사 색으로 한 번에 바꾸거나, 네이비·바이올렛·포레스트·테라코타 4가지 파일 중 골라 쓰면 돼요. 영상 슬라이드 3장(하이라이트 영상, 팀 메시지, 2027 비전 영상)에는 16:9 영상 칸이 있어 파워포인트에서 칸 안의 아이콘만 누르면 영상이 들어가요. 모든 슬라이드에 짧은 발표자 메모가 있고, 키노트와 구글 슬라이드에서도 열려요(구글 슬라이드에서는 차트가 그림으로 들어가요). 슬라이드 문구는 영어예요.'],
      get: ['파워포인트 파일(.pptx) 4개, 각 43장, 16:9', '16:9 영상 칸이 있는 영상 슬라이드 3장', '파워포인트·키노트에서 편집되는 진짜 차트와 표', '모든 슬라이드에 발표자 메모', '사용법 안내 PDF와 무료 구글 글꼴', '슬라이드 문구: 영어'],
      faq: [['한국어 슬라이드인가요?', '아니요. 샘플 문구는 영어예요. 모든 글자를 클릭해서 한국어로 바꿔 쓸 수 있어요. 한글이 들어가면 맑은 고딕이나 본고딕 같은 한글 글꼴로 바꿔 주세요.'],
        ['차트 숫자를 바꿀 수 있나요?', '네. 파워포인트와 키노트에서 차트를 우클릭 › 데이터 편집으로 숫자를 넣으면 그래프가 바로 바뀌어요. 구글 슬라이드에서는 차트가 그림으로 들어가요.'],
        ['회사 색으로 바꿀 수 있나요?', '네. 디자인 › 적용 › 색 › 색 사용자 지정에서 강조색을 바꾸면 모든 슬라이드·표·차트가 한 번에 바뀌어요.'],
        ['숫자가 실제 자료인가요?', '아니요. 가상의 회사를 위한 샘플이에요. 발표 전에 우리 회사 숫자로 바꿔 주세요.'],
        ['영상은 어떻게 넣나요?', '영상 슬라이드로 가서 파워포인트는 16:9 칸 안의 영상 아이콘을 눌러 파일을 고르면 돼요. 키노트는 영상 파일을 칸 위로 끌어다 놓고, 구글 슬라이드는 삽입 › 동영상에서 구글 드라이브나 유튜브 영상을 넣어 칸에 맞추면 돼요.'],
        ['실물이 배송되나요?', '아니요. 바로 받는 디지털 파일이에요. 색별 .pptx 파일 4개와 사용법 안내 PDF가 들어 있어요.']] } },
  { slug: 'minimal-year-in-review-2026-business-plan-powerpoint-template', img: '/p/minimal-year-in-review-ppt-1.jpg', card: '/p/minimal-year-in-review-ppt-1.jpg', gallery: ['/p/minimal-year-in-review-ppt-2.jpg', '/p/minimal-year-in-review-ppt-3.jpg', '/p/minimal-year-in-review-ppt-4.jpg', '/p/minimal-year-in-review-ppt-5.jpg', '/p/minimal-year-in-review-ppt-6.jpg'], price: 7.99, checkout: 'POLAR_PPT_MINIMAL_REVIEW', cat: 'ppt',
    en: { name: 'Minimal Year in Review 2026 & 2027 Business Plan PowerPoint Template — Black & White, 43 Editable Slides', short: 'A clean black and white annual review and business plan presentation with one accent color. 43 slides with editable charts, 3 video-ready slides and 4 accent colors (Red, Cobalt, Emerald, Orange).',
      body: ['A minimal, modern PowerPoint template for your end-of-year business presentation. Black and white slides with bold sans-serif type, black-and-white photos and a single accent color keep the focus on your numbers. Part one reviews 2026: the year at a glance, revenue by quarter, a KPI dashboard, revenue by segment, customer growth, milestones, top five wins, project highlights, your team, client quotes, goals vs results, what worked, lessons learned and a SWOT analysis.',
        'Part two sets out your 2027 plan: vision, three big priorities, OKRs, 2027 targets, a revenue forecast, a quarterly roadmap, key initiatives, market size (TAM, SAM, SOM), a competitive map, budget allocation, a hiring plan, risks and mitigation, a marketing plan, a 90-day action plan, owners and deadlines, success metrics and key takeaways. It suits managing directors, team leaders, startups, agencies and annual board or staff meetings.',
        'Three video-ready slides (a highlights reel, a team message and a 2027 vision film) have a 16:9 video box: in PowerPoint, click the icon in the box to insert your video. Every chart is a real PowerPoint chart: right-click and choose Edit Data to type your numbers. Open the file in the accent color you like, or set your brand color as Accent 1 in Design › Variants › Colors. Each slide has a short presenter note, and the file opens in PowerPoint, Keynote and Google Slides (in Google Slides, charts become images).'],
      get: ['4 PowerPoint files (.pptx), 43 slides each, 16:9', '3 video-ready slides with 16:9 insert boxes', 'Real charts and tables you can edit in PowerPoint & Keynote', 'Presenter notes on every slide', 'Quick-start guide (PDF) and the free Google font DM Sans'],
      faq: [['How is this different from your other Year in Review template?', 'The content and slide list are the same, but the design is different: this version is black and white with one accent color, a single bold sans-serif font and black-and-white photos. The other version uses a serif headline font, a cream background and full-color themes.'],
        ['What slides are included?', 'Cover, agenda, a note from the leader, a highlights video, 2026 at a glance, revenue by quarter, KPI dashboard, revenue by segment, customer growth, milestones, top 5 wins, project highlights, team, a team video message, client quotes, goals vs results, what worked, lessons, SWOT, then the 2027 vision, a vision video, priorities, OKRs, targets, revenue forecast, quarterly roadmap, initiatives, market size, competition, budget, hiring plan, risks, marketing plan, 90-day plan, owners, success metrics, takeaways, Q&A and a closing slide.'],
        ['How do I add a video?', 'Go to one of the three video slides. In PowerPoint, click the video icon in the 16:9 box and choose a file from your computer. In Keynote, drag the video file onto the box. In Google Slides, use Insert › Video to add a video from Google Drive or YouTube and place it over the frame.'],
        ['Can I use my brand color?', 'Yes. In PowerPoint go to Design › Variants › Colors › Customize Colors and change Accent 1. The accent details on every slide and chart update at once, and the rest stays black and white.'],
        ['Can I edit the charts?', 'Yes, in PowerPoint and Keynote. Right-click a chart and choose Edit Data (Edit Chart Data in Keynote), then type your numbers. In Google Slides, charts are imported as pictures.'],
        ['Are the numbers real?', 'No. All numbers, names, quotes and photos are samples for a fictional company. Replace them with your own before presenting.'],
        ['Is this a physical product?', 'No. It is an instant digital download: four .pptx files (one per accent color) and a PDF quick-start guide.']] },
    ko: { name: '미니멀 2026 결산 & 2027 사업계획 파워포인트 템플릿 — 흑백, 편집 가능한 슬라이드 43장 (영어)', short: '흑백에 포인트 색 하나만 쓴 깔끔한 연말 결산·사업계획 발표 템플릿. 편집되는 차트, 영상 슬라이드 3장, 포인트 색 4가지(레드·코발트·에메랄드·오렌지). 슬라이드 문구는 영어예요.',
      body: ['연말 사업 발표용 미니멀 파워포인트 템플릿이에요. 흑백 슬라이드에 굵은 고딕 글꼴, 흑백 사진, 포인트 색 하나만 써서 숫자에 눈이 가도록 만들었어요. 1부 2026 결산에는 한눈에 보는 실적, 분기별 매출, KPI 대시보드, 매출 구성, 고객 증가, 주요 성과, 성과 TOP 5, 프로젝트 하이라이트, 팀 소개, 고객 후기, 목표 대비 실적, 잘된 점, 교훈, SWOT가 들어 있어요.',
        '2부 2027 사업계획은 비전, 3대 우선순위, OKR, 목표 수치, 매출 전망, 분기 로드맵, 핵심 과제, 시장 규모(TAM·SAM·SOM), 경쟁 구도, 예산 배분, 채용 계획, 리스크 대응, 마케팅 계획, 첫 90일 실행 계획, 담당자·마감, 성과 지표, 핵심 요약까지 이어져요.',
        '영상 슬라이드 3장(하이라이트 영상, 팀 메시지, 2027 비전 영상)에는 16:9 영상 칸이 있어 파워포인트에서 칸 안의 아이콘만 누르면 영상이 들어가요. 차트는 모두 진짜 파워포인트 차트라 우클릭 › 데이터 편집으로 숫자를 넣으면 돼요. 원하는 포인트 색 파일을 열거나, 디자인 › 적용 › 색에서 강조 1을 회사 색으로 바꾸면 돼요. 키노트와 구글 슬라이드에서도 열려요(구글 슬라이드에서는 차트가 그림으로 들어가요). 슬라이드 문구는 영어예요.'],
      get: ['파워포인트 파일(.pptx) 4개, 각 43장, 16:9', '16:9 영상 칸이 있는 영상 슬라이드 3장', '파워포인트·키노트에서 편집되는 진짜 차트와 표', '모든 슬라이드에 발표자 메모', '사용법 안내 PDF와 무료 구글 글꼴 DM Sans', '슬라이드 문구: 영어'],
      faq: [['다른 결산 템플릿과 뭐가 다른가요?', '슬라이드 구성은 같고 디자인이 달라요. 이 버전은 흑백에 포인트 색 하나, 굵은 고딕 글꼴 하나, 흑백 사진을 써요. 다른 버전은 명조 제목 글꼴과 크림색 배경의 컬러 테마예요.'],
        ['영상은 어떻게 넣나요?', '영상 슬라이드로 가서 파워포인트는 16:9 칸 안의 영상 아이콘을 눌러 파일을 고르면 돼요. 키노트는 영상 파일을 칸 위로 끌어다 놓고, 구글 슬라이드는 삽입 › 동영상에서 구글 드라이브나 유튜브 영상을 넣어 칸에 맞추면 돼요.'],
        ['한국어 슬라이드인가요?', '아니요. 샘플 문구는 영어예요. 모든 글자를 클릭해서 한국어로 바꿔 쓸 수 있어요. 한글을 넣으면 맑은 고딕이나 본고딕 같은 한글 글꼴로 바꿔 주세요.'],
        ['회사 색으로 바꿀 수 있나요?', '네. 디자인 › 적용 › 색 › 색 사용자 지정에서 강조 1을 바꾸면 모든 슬라이드·차트의 포인트 색이 한 번에 바뀌어요.'],
        ['숫자가 실제 자료인가요?', '아니요. 가상의 회사를 위한 샘플이에요. 발표 전에 우리 회사 숫자로 바꿔 주세요.'],
        ['실물이 배송되나요?', '아니요. 바로 받는 디지털 파일이에요. 포인트 색별 .pptx 파일 4개와 사용법 안내 PDF가 들어 있어요.']] } },
  { slug: 'dark-year-in-review-2026-business-plan-powerpoint-template', img: '/p/dark-year-in-review-ppt-1.jpg', card: '/p/dark-year-in-review-ppt-1.jpg', gallery: ['/p/dark-year-in-review-ppt-2.jpg', '/p/dark-year-in-review-ppt-3.jpg', '/p/dark-year-in-review-ppt-4.jpg', '/p/dark-year-in-review-ppt-5.jpg', '/p/dark-year-in-review-ppt-6.jpg'], price: 7.99, checkout: 'POLAR_PPT_DARK_REVIEW', cat: 'ppt',
    en: { name: 'Dark Modern Year in Review 2026 & 2027 Business Plan PowerPoint Template — 43 Editable Slides', short: 'A sleek dark-mode annual review and business plan presentation: near-black slides, bold neon accents and big numbers. 43 slides with editable charts, 3 video-ready slides and 4 accent colors (Lime, Cyan, Coral, Amber).',
      body: ['A dark, modern PowerPoint template for your end-of-year business presentation. Near-black slides, a bold geometric headline font and one bright neon accent make your numbers pop on big screens and in dimmed meeting rooms. Part one reviews 2026: the year at a glance, revenue by quarter, a KPI dashboard, revenue by segment, customer growth, milestones, top five wins, project highlights, your team, client quotes, goals vs results, what worked, lessons learned and a SWOT analysis.', 'Part two sets out your 2027 plan: vision, three big priorities, OKRs, 2027 targets, a revenue forecast, a quarterly roadmap, key initiatives, market size (TAM, SAM, SOM), a competitive map, budget allocation, a hiring plan, risks and mitigation, a marketing plan, a 90-day action plan, owners and deadlines, success metrics and key takeaways.', 'Three video-ready slides (a highlights reel, a team message and a 2027 vision film) have a 16:9 video box: in PowerPoint, click the icon in the box to insert your video. Every chart is a real PowerPoint chart: right-click and choose Edit Data to type your numbers. Each slide has a short presenter note, and the file opens in PowerPoint, Keynote and Google Slides (in Google Slides, charts become images).'],
      get: ['4 PowerPoint files (.pptx), 43 slides each, 16:9', '3 video-ready slides with 16:9 insert boxes', 'Real charts and tables you can edit in PowerPoint & Keynote', 'Presenter notes on every slide', 'Quick-start guide (PDF) and the free Google fonts Space Grotesk and Manrope'],
      faq: [['How is this different from your other Year in Review templates?', 'The slides and content are the same; the design is different. This version is dark mode: near-black backgrounds, neon accents, Space Grotesk headlines and moody night-time photos. The other versions are light (cream with serif headlines, black and white minimal, or bright startup).'],
        ['How do I add a video?', 'Go to one of the three video slides. In PowerPoint, click the video icon in the 16:9 box and choose a file from your computer. In Keynote, drag the video file onto the slide and resize it over the box. In Google Slides, use Insert › Video to add a video from Google Drive or YouTube and place it over the frame.'],
        ['Can I use my brand colors?', 'Yes. In PowerPoint go to Design › Variants › Colors › Customize Colors and change the accent colors; every slide, table and chart updates at once.'],
        ['Can I edit the charts?', 'Yes, in PowerPoint and Keynote. Right-click a chart and choose Edit Data (Edit Chart Data in Keynote), then type your numbers. In Google Slides, charts are imported as pictures.'],
        ['Are the numbers and photos real?', 'No. All numbers, names and quotes are samples for a fictional company, and the photos are AI-generated stand-ins. Replace them with your own before presenting.'],
        ['Is this a physical product?', 'No. It is an instant digital download: four .pptx files (one per color) and a PDF quick-start guide.']] },
    ko: { name: '다크 모던 2026 결산 & 2027 사업계획 파워포인트 템플릿 — 편집 가능한 슬라이드 43장 (영어)', short: '검정 배경에 네온 포인트 색, 큰 숫자로 세련되게 보여 주는 다크 모드 연말 결산·사업계획 발표 템플릿. 편집되는 차트, 영상 슬라이드 3장, 포인트 색 4가지(라임·시안·코랄·앰버). 슬라이드 문구는 영어예요.',
      body: ['연말 사업 발표용 다크 모던 파워포인트 템플릿이에요. 거의 검정에 가까운 배경, 굵은 기하학적 제목 글꼴, 밝은 네온 포인트 색 하나로 큰 화면이나 어두운 회의실에서도 숫자가 또렷하게 보여요. 1부 2026 결산에는 한눈에 보는 실적, 분기별 매출, KPI 대시보드, 매출 구성, 고객 증가, 주요 성과, 성과 TOP 5, 프로젝트 하이라이트, 팀 소개, 고객 후기, 목표 대비 실적, 잘된 점, 교훈, SWOT가 들어 있어요.', '2부 2027 사업계획은 비전, 3대 우선순위, OKR, 목표 수치, 매출 전망, 분기 로드맵, 핵심 과제, 시장 규모(TAM·SAM·SOM), 경쟁 구도, 예산 배분, 채용 계획, 리스크 대응, 마케팅 계획, 첫 90일 실행 계획, 담당자·마감, 성과 지표, 핵심 요약까지 이어져요.', '영상 슬라이드 3장(하이라이트 영상, 팀 메시지, 2027 비전 영상)에는 16:9 영상 칸이 있어 파워포인트에서 칸 안의 아이콘만 누르면 영상이 들어가요. 차트는 모두 진짜 파워포인트 차트라 우클릭 › 데이터 편집으로 숫자를 넣으면 돼요. 키노트와 구글 슬라이드에서도 열려요(구글 슬라이드에서는 차트가 그림으로 들어가요). 슬라이드 문구는 영어예요.'],
      get: ['파워포인트 파일(.pptx) 4개, 각 43장, 16:9', '16:9 영상 칸이 있는 영상 슬라이드 3장', '파워포인트·키노트에서 편집되는 진짜 차트와 표', '모든 슬라이드에 발표자 메모', '사용법 안내 PDF와 무료 구글 글꼴 Space Grotesk·Manrope', '슬라이드 문구: 영어'],
      faq: [['다른 결산 템플릿과 뭐가 다른가요?', '슬라이드 구성은 같고 디자인이 달라요. 이 버전은 다크 모드로, 검정 배경·네온 포인트 색·Space Grotesk 제목·밤 분위기 사진을 써요. 다른 버전은 밝은 디자인(크림색 명조형, 흑백 미니멀형, 밝은 스타트업형)이에요.'],
        ['영상은 어떻게 넣나요?', '영상 슬라이드로 가서 파워포인트는 16:9 칸 안의 영상 아이콘을 눌러 파일을 고르면 돼요. 키노트는 영상 파일을 슬라이드에 끌어다 놓고 칸에 맞추고, 구글 슬라이드는 삽입 › 동영상에서 구글 드라이브나 유튜브 영상을 넣어 칸에 맞추면 돼요.'],
        ['한국어 슬라이드인가요?', '아니요. 샘플 문구는 영어예요. 모든 글자를 클릭해서 한국어로 바꿀 수 있어요. 한글을 넣으면 맑은 고딕이나 본고딕 같은 한글 글꼴로 바꿔 주세요.'],
        ['회사 색으로 바꿀 수 있나요?', '네. 디자인 › 적용 › 색 › 색 사용자 지정에서 강조색을 바꾸면 모든 슬라이드·표·차트가 한 번에 바뀌어요.'],
        ['숫자와 사진이 실제 자료인가요?', '아니요. 숫자·이름·후기는 가상의 회사 샘플이고, 사진은 AI로 만든 예시 사진이에요. 발표 전에 우리 회사 자료로 바꿔 주세요.'],
        ['실물이 배송되나요?', '아니요. 바로 받는 디지털 파일이에요. 색별 .pptx 파일 4개와 사용법 안내 PDF가 들어 있어요.']] } },
  { slug: 'startup-year-in-review-2026-business-plan-powerpoint-template', img: '/p/startup-year-in-review-ppt-1.jpg', card: '/p/startup-year-in-review-ppt-1.jpg', gallery: ['/p/startup-year-in-review-ppt-2.jpg', '/p/startup-year-in-review-ppt-3.jpg', '/p/startup-year-in-review-ppt-4.jpg', '/p/startup-year-in-review-ppt-5.jpg', '/p/startup-year-in-review-ppt-6.jpg'], price: 7.99, checkout: 'POLAR_PPT_STARTUP_REVIEW', cat: 'ppt',
    en: { name: 'Startup Year in Review 2026 & 2027 Business Plan PowerPoint Template — Bright, 43 Editable Slides', short: 'A bright, friendly startup-style annual review and business plan presentation: rounded cards, playful color blocks and cheerful photos. 43 slides with editable charts, 3 video-ready slides and 4 color themes (Indigo, Coral, Teal, Blue).',
      body: ['A bright, modern PowerPoint template for your end-of-year business presentation, in the style of today’s startup pitch decks: rounded cards, soft lilac backgrounds, playful color blocks and a clean sans-serif font. Part one reviews 2026: the year at a glance, revenue by quarter, a KPI dashboard, revenue by segment, customer growth, milestones, top five wins, project highlights, your team, client quotes, goals vs results, what worked, lessons learned and a SWOT analysis.', 'Part two sets out your 2027 plan: vision, three big priorities, OKRs, 2027 targets, a revenue forecast, a quarterly roadmap, key initiatives, market size (TAM, SAM, SOM), a competitive map, budget allocation, a hiring plan, risks and mitigation, a marketing plan, a 90-day action plan, owners and deadlines, success metrics and key takeaways.', 'Three video-ready slides (a highlights reel, a team message and a 2027 vision film) have a 16:9 video box: in PowerPoint, click the icon in the box to insert your video. Every chart is a real PowerPoint chart: right-click and choose Edit Data to type your numbers. Each slide has a short presenter note, and the file opens in PowerPoint, Keynote and Google Slides (in Google Slides, charts become images).'],
      get: ['4 PowerPoint files (.pptx), 43 slides each, 16:9', '3 video-ready slides with 16:9 insert boxes', 'Real charts and tables you can edit in PowerPoint & Keynote', 'Presenter notes on every slide', 'Quick-start guide (PDF) and the free Google font Plus Jakarta Sans'],
      faq: [['How is this different from your other Year in Review templates?', 'The slides and content are the same; the design is different. This version is bright and playful: rounded cards and photos, color blocks, Plus Jakarta Sans and sunny office photos. The other versions are cream with serif headlines, black and white minimal, or dark mode.'],
        ['How do I add a video?', 'Go to one of the three video slides. In PowerPoint, click the video icon in the 16:9 box and choose a file from your computer. In Keynote, drag the video file onto the slide and resize it over the box. In Google Slides, use Insert › Video to add a video from Google Drive or YouTube and place it over the frame.'],
        ['Can I use my brand colors?', 'Yes. In PowerPoint go to Design › Variants › Colors › Customize Colors and change the accent colors; every slide, table and chart updates at once.'],
        ['Can I edit the charts?', 'Yes, in PowerPoint and Keynote. Right-click a chart and choose Edit Data (Edit Chart Data in Keynote), then type your numbers. In Google Slides, charts are imported as pictures.'],
        ['Are the numbers and photos real?', 'No. All numbers, names and quotes are samples for a fictional company, and the photos are AI-generated stand-ins. Replace them with your own before presenting.'],
        ['Is this a physical product?', 'No. It is an instant digital download: four .pptx files (one per color) and a PDF quick-start guide.']] },
    ko: { name: '스타트업 2026 결산 & 2027 사업계획 파워포인트 템플릿 — 밝은 디자인, 편집 가능한 슬라이드 43장 (영어)', short: '둥근 카드, 경쾌한 색 블록, 밝은 사진으로 만든 스타트업 스타일 연말 결산·사업계획 발표 템플릿. 편집되는 차트, 영상 슬라이드 3장, 색 4가지(인디고·코랄·틸·블루). 슬라이드 문구는 영어예요.',
      body: ['요즘 스타트업 피치덱 스타일로 만든 밝은 연말 사업 발표 파워포인트 템플릿이에요. 둥근 카드, 연보라 배경, 경쾌한 색 블록, 깔끔한 고딕 글꼴을 썼어요. 1부 2026 결산에는 한눈에 보는 실적, 분기별 매출, KPI 대시보드, 매출 구성, 고객 증가, 주요 성과, 성과 TOP 5, 프로젝트 하이라이트, 팀 소개, 고객 후기, 목표 대비 실적, 잘된 점, 교훈, SWOT가 들어 있어요.', '2부 2027 사업계획은 비전, 3대 우선순위, OKR, 목표 수치, 매출 전망, 분기 로드맵, 핵심 과제, 시장 규모(TAM·SAM·SOM), 경쟁 구도, 예산 배분, 채용 계획, 리스크 대응, 마케팅 계획, 첫 90일 실행 계획, 담당자·마감, 성과 지표, 핵심 요약까지 이어져요.', '영상 슬라이드 3장(하이라이트 영상, 팀 메시지, 2027 비전 영상)에는 16:9 영상 칸이 있어 파워포인트에서 칸 안의 아이콘만 누르면 영상이 들어가요. 차트는 모두 진짜 파워포인트 차트라 우클릭 › 데이터 편집으로 숫자를 넣으면 돼요. 키노트와 구글 슬라이드에서도 열려요(구글 슬라이드에서는 차트가 그림으로 들어가요). 슬라이드 문구는 영어예요.'],
      get: ['파워포인트 파일(.pptx) 4개, 각 43장, 16:9', '16:9 영상 칸이 있는 영상 슬라이드 3장', '파워포인트·키노트에서 편집되는 진짜 차트와 표', '모든 슬라이드에 발표자 메모', '사용법 안내 PDF와 무료 구글 글꼴 Plus Jakarta Sans', '슬라이드 문구: 영어'],
      faq: [['다른 결산 템플릿과 뭐가 다른가요?', '슬라이드 구성은 같고 디자인이 달라요. 이 버전은 밝고 경쾌한 스타일로, 둥근 카드와 사진·색 블록·Plus Jakarta Sans 글꼴·밝은 사무실 사진을 써요. 다른 버전은 크림색 명조형, 흑백 미니멀형, 다크 모드형이에요.'],
        ['영상은 어떻게 넣나요?', '영상 슬라이드로 가서 파워포인트는 16:9 칸 안의 영상 아이콘을 눌러 파일을 고르면 돼요. 키노트는 영상 파일을 슬라이드에 끌어다 놓고 칸에 맞추고, 구글 슬라이드는 삽입 › 동영상에서 구글 드라이브나 유튜브 영상을 넣어 칸에 맞추면 돼요.'],
        ['한국어 슬라이드인가요?', '아니요. 샘플 문구는 영어예요. 모든 글자를 클릭해서 한국어로 바꿀 수 있어요. 한글을 넣으면 맑은 고딕이나 본고딕 같은 한글 글꼴로 바꿔 주세요.'],
        ['회사 색으로 바꿀 수 있나요?', '네. 디자인 › 적용 › 색 › 색 사용자 지정에서 강조색을 바꾸면 모든 슬라이드·표·차트가 한 번에 바뀌어요.'],
        ['숫자와 사진이 실제 자료인가요?', '아니요. 숫자·이름·후기는 가상의 회사 샘플이고, 사진은 AI로 만든 예시 사진이에요. 발표 전에 우리 회사 자료로 바꿔 주세요.'],
        ['실물이 배송되나요?', '아니요. 바로 받는 디지털 파일이에요. 색별 .pptx 파일 4개와 사용법 안내 PDF가 들어 있어요.']] } },
  { slug: 'new-years-eve-party-games-printable', img: '/p/new-years-eve-party-games-1.jpg', card: '/p/new-years-eve-party-games-1.jpg', gallery: ['/p/new-years-eve-party-games-2.jpg', '/p/new-years-eve-party-games-3.jpg', '/p/new-years-eve-party-games-4.jpg', '/p/new-years-eve-party-games-5.jpg', '/p/new-years-eve-party-games-6.jpg'], price: 5.99, checkout: 'POLAR_NYE_GAMES', cat: 'holiday',
    en: { name: 'New Year’s Eve Party Games 2027 — 20 Printable Games, 40 Bingo Cards & Trivia for Kids and Adults', short: 'A complete printable New Year’s Eve game bundle: trivia, bingo, would you rather, scavenger hunt, word search and 14 more, with answer keys. Black & gold or ink-saver, US Letter and A4.',
      body: ['Everything you need for a fun countdown in one instant download: 20 New Year’s Eve games and activities for family parties, friends’ nights and classrooms. Play New Year’s trivia, Would You Rather, Finish My Phrase, Word Scramble, Around the World, What’s on Your Phone, a scavenger hunt, Find Someone Who, This or That, Most Likely To, Categories and a word search, then fill in Year in Review, 2027 predictions, resolutions and a bucket list to keep.',
        'New Year’s bingo comes with 40 different cards (two per page) and a host calling list, so every guest gets a unique card. Six answer keys sit at the back of the file for the host. The countdown cards give you one activity to open every hour until midnight, and the team scorecard keeps track of the winners.',
        'Every page comes in two styles: Midnight Gold, a black and champagne-gold party look, and Ink Saver, a white version that uses far less ink. Both are included in US Letter and A4 sizes as print-ready PDFs (49 pages each). All games are family-friendly: no drinking games, so they work for kids, teens, adults and classrooms.'],
      get: ['20 games & activities, 49 pages', '40 unique bingo cards + calling list', '6 answer keys for the host', '2 styles (black & gold, ink saver) × US Letter and A4 PDFs'],
      faq: [['What games are included?', 'New Year’s Trivia (20 questions), Would You Rather, Finish My Phrase, Word Scramble, Around the World, What’s on Your Phone, Scavenger Hunt, Find Someone Who, This or That, Most Likely To, Categories, Word Search and Bingo, plus Year in Review, 2027 Predictions, Resolutions, Bucket List, Countdown Cards, Wish Cards and a Team Scorecard.'],
        ['Are the games OK for kids and a family party?', 'Yes. There are no drinking games and the questions are family-friendly, so they work for kids, teens, grandparents and classrooms. Younger children may need help reading the trivia.'],
        ['How many people can play?', 'As many as you like. Print one sheet per player or per team. Bingo has 40 different cards, enough for a big party, and most games can also be played in teams of 2 to 4.'],
        ['Do I have to print the black pages?', 'No. Every page also comes in an Ink Saver version with a white background that uses much less ink. Choose whichever you prefer.'],
        ['Can I print smaller cards or two pages per sheet?', 'Yes. Bingo cards already come two per page. For other games, choose “2 pages per sheet” (or “multiple”) in your printer settings.'],
        ['Is this a physical product?', 'No. It is an instant digital download: four PDF files (black & gold and ink saver, each in US Letter and A4) that you print at home or at a print shop.'],
        ['Can I use it in my classroom?', 'Yes. You may print as many copies as you need for your own family, party or classroom. Please don’t share or resell the files.']] },
    ko: { name: '새해 전야 파티 게임 2027 — 인쇄용 게임 20종·빙고 카드 40장·퀴즈 (영어)', short: '트리비아, 빙고, Would You Rather, 보물찾기, 단어 찾기 등 새해 전야 게임 20종과 정답지. 검정·골드 또는 잉크 절약판, 레터·A4. 내용은 영어예요.',
      body: ['가족 파티, 친구 모임, 교실에서 바로 쓰는 새해 전야 게임과 활동 20종을 한 번에 받아요. 새해 트리비아, Would You Rather, 문장 완성, 단어 섞기, 세계의 새해 풍습, 휴대폰 속 찾기, 보물찾기, 이런 사람 찾기, This or That, 가장 ~할 것 같은 사람, 카테고리, 단어 찾기에 올해 돌아보기, 2027 예측, 새해 다짐, 버킷리스트까지 들어 있어요.',
        '빙고는 서로 다른 카드 40장(한 장에 2개)과 진행자용 부르는 목록이 있어서 손님마다 다른 카드를 받아요. 정답지 6개는 파일 뒤쪽에 있고, 자정까지 한 시간마다 여는 카운트다운 카드와 팀 점수표도 들어 있어요.',
        '모든 페이지가 검정·샴페인 골드의 파티 느낌 버전과, 흰 바탕으로 잉크를 훨씬 덜 쓰는 잉크 절약판 두 가지로 들어 있고, 각각 미국 레터와 A4 크기의 인쇄용 PDF(각 49쪽)예요. 술 마시기 게임이 없어서 아이부터 어른, 교실까지 쓸 수 있어요. 게임 내용은 영어예요.'],
      get: ['게임·활동 20종, 49쪽', '서로 다른 빙고 카드 40장 + 부르는 목록', '진행자용 정답지 6개', '검정·골드 / 잉크 절약판 × 레터·A4 PDF', '내용 언어: 영어'],
      faq: [['어떤 게임이 들어 있나요?', '새해 트리비아(20문제), Would You Rather, 문장 완성, 단어 섞기, 세계의 새해 풍습, 휴대폰 속 찾기, 보물찾기, 이런 사람 찾기, This or That, 가장 ~할 것 같은 사람, 카테고리, 단어 찾기, 빙고와 올해 돌아보기, 2027 예측, 새해 다짐, 버킷리스트, 카운트다운 카드, 소원 카드, 팀 점수표예요.'],
        ['내용이 한국어인가요?', '아니요. 게임 내용은 모두 영어예요. 영어 수업이나 영어로 노는 파티에 좋아요.'],
        ['아이들과 해도 되나요?', '네. 술 마시기 게임이 없어서 아이부터 어르신, 교실까지 함께할 수 있어요.'],
        ['검정 페이지를 꼭 인쇄해야 하나요?', '아니요. 흰 바탕의 잉크 절약판도 함께 들어 있어요.'],
        ['실물이 배송되나요?', '아니요. 바로 받는 디지털 파일이에요. PDF 4개(검정·골드, 잉크 절약판 × 레터·A4)를 집이나 인쇄소에서 인쇄하면 돼요.'],
        ['교실에서 써도 되나요?', '네. 내 가족, 파티, 교실에 필요한 만큼 인쇄할 수 있어요. 파일 공유나 재판매는 안 돼요.']] } },
  { slug: 'new-years-eve-powerpoint-game-show', img: '/p/new-years-eve-powerpoint-game-show-1.jpg', card: '/p/new-years-eve-powerpoint-game-show-1.jpg', gallery: ['/p/new-years-eve-powerpoint-game-show-2.jpg', '/p/new-years-eve-powerpoint-game-show-3.jpg', '/p/new-years-eve-powerpoint-game-show-4.jpg', '/p/new-years-eve-powerpoint-game-show-5.jpg'], price: 5.99, checkout: 'https://buy.polar.sh/polar_cl_7U54Pu0YrVQVXwRKa9yKrnv36KF8dar2YTU0h0SRdFE', cat: 'holiday',
    en: { name: "New Year's Eve PowerPoint Game Show 2027 — Editable Survey Game + Trivia Quiz for Family, Office & Zoom Parties", short: "Editable New Year's Eve game show for PowerPoint: Survey Showdown with 20 click-to-reveal rounds, strikes and team scores, plus 40-question Countdown Trivia with answer reveal and fun facts. 67 slides + printable host guide.",
      body: ["Turn your New Year's Eve party into a TV-style game show. Plug a laptop into the TV, start the slide show and play two games in teams: Survey Showdown, where players guess the most popular answers to 20 New Year questions (\"Name something people do at the stroke of midnight\"), and Countdown Trivia, 40 multiple-choice questions about New Year traditions around the world, from Times Square to Spain's 12 grapes.",
        "In Survey Showdown, the host clicks a numbered bar to reveal that answer and its points, and clicks an X box for every wrong guess. Three strikes and the other team can steal. In Countdown Trivia, teams lock in A, B, C or D, then one click on REVEAL shows the right answer and a fun fact. A menu slide lets you jump to either game, and a scoreboard and a Happy New Year 2027 slide finish the night.",
        "Everything is editable in PowerPoint: change any question, answer or point value, or add your own rounds. The navy and gold midnight design looks great on a big screen. A printable host guide PDF is included with the answer key for every round and question and a scoresheet, so you can also play without a screen. Family-friendly, no drinking games."],
      get: ['67-slide PowerPoint game show (16:9): 2 games, menu & scoreboard', 'Survey Showdown: 20 rounds × 6 answers, strikes and team scores', 'Countdown Trivia: 40 questions with answer reveal and fun facts', 'Printable host guide PDF: answer keys + scoresheet', 'Fully editable · navy & gold New Year design'],
      faq: [['What do I need to play?', 'Microsoft PowerPoint on Windows or Mac (2016 or newer, or Microsoft 365). Connect the laptop to your TV and start Slide Show (F5). The click-to-reveal answers work in PowerPoint Slide Show.'],
        ['Does it work in Google Slides or Keynote?', 'The file opens in Google Slides and Keynote, but the click-to-reveal animations do not carry over, so all answers show at once. In that case read the answers from the printable host guide instead.'],
        ['How does the survey game work?', 'Teams guess the most popular answers to a question. The host clicks a numbered bar to reveal an answer and its points, and clicks an X box for each wrong guess. After three strikes, the other team gets one guess to steal the points.'],
        ['Are the survey answers from a real survey?', 'No. The answers and points are pre-filled with popular party answers to make the game fun. You can change any answer or point value in PowerPoint.'],
        ['Can I edit the questions?', 'Yes. Every question, answer, point value and team name is editable in Normal view. You can also duplicate a round slide to add your own questions.'],
        ['How many people can play?', 'Any number. Split the room into two teams (or more) and pick a host to run the slides. It works for family parties, office parties, classrooms, church groups and Zoom or Teams calls with screen sharing.'],
        ['How do we keep score?', 'Use the printable scoresheet in the host guide, or type totals into the team boxes and the scoreboard slide in Normal view.'],
        ['Is this a physical product?', 'No. It is an instant digital download: one PowerPoint file (.pptx) and one PDF host guide. Nothing is shipped.']] },
    ko: { name: '새해 전야 파워포인트 게임쇼 2027 — 수정 가능한 설문 맞히기 게임 + 퀴즈 (가족·회사·온라인 파티, 영어)', short: '파워포인트용 새해 전야 게임쇼예요. 클릭하면 정답이 열리는 설문 맞히기 20라운드(스트라이크·팀 점수)와 정답·재미있는 상식이 나오는 퀴즈 40문제. 67장 + 인쇄용 진행자 가이드. 내용은 영어예요.',
      body: ['새해 전야 파티를 TV 게임쇼처럼 즐겨 보세요. 노트북을 TV에 연결하고 슬라이드 쇼를 시작한 뒤 팀을 나눠 두 가지 게임을 해요. "자정에 사람들이 하는 일" 같은 새해 질문 20개의 인기 답을 맞히는 설문 맞히기와, 타임스스퀘어부터 스페인의 포도 12알까지 세계의 새해 풍습을 다룬 4지선다 퀴즈 40문제예요.',
        '설문 맞히기에서는 진행자가 번호 막대를 클릭하면 답과 점수가 나타나고, 틀릴 때마다 X 칸을 클릭해요. 세 번 틀리면 상대 팀이 답을 가로챌 수 있어요. 퀴즈는 팀이 A~D를 고른 뒤 REVEAL을 누르면 정답과 재미있는 상식이 나와요. 메뉴, 점수판, 새해 인사 슬라이드도 들어 있어요.',
        '파워포인트에서 질문, 답, 점수를 모두 고치거나 새 라운드를 추가할 수 있어요. 남색과 금색의 새해 디자인이라 큰 화면에서 보기 좋아요. 모든 정답과 점수표가 담긴 인쇄용 진행자 가이드 PDF도 함께 드려요. 게임 내용은 영어예요.'],
      get: ['파워포인트 게임쇼 67장 (16:9): 게임 2종, 메뉴, 점수판', '설문 맞히기 20라운드 × 답 6개, 스트라이크·팀 점수', '퀴즈 40문제, 정답 공개와 재미있는 상식', '인쇄용 진행자 가이드 PDF: 정답지 + 점수표', '모두 수정 가능 · 내용 언어: 영어'],
      faq: [['내용이 한국어인가요?', '아니요. 게임 내용은 모두 영어예요. 영어 수업, 국제학교, 외국인 친구들과의 파티에 좋아요. 파워포인트에서 한국어로 바꿔 쓸 수도 있어요.'],
        ['무엇이 필요한가요?', '윈도우나 맥의 마이크로소프트 파워포인트(2016 이후 또는 Microsoft 365)가 필요해요. 클릭하면 정답이 열리는 기능은 파워포인트 슬라이드 쇼에서 작동해요.'],
        ['구글 슬라이드나 키노트에서도 되나요?', '파일은 열리지만 클릭하면 열리는 애니메이션이 옮겨지지 않아 답이 한꺼번에 보여요. 이때는 인쇄용 진행자 가이드의 정답을 읽어 주면서 진행하세요.'],
        ['설문 답은 실제 조사 결과인가요?', '아니요. 게임을 재미있게 하려고 파티에서 많이 나오는 답과 점수를 미리 넣어 둔 거예요. 파워포인트에서 마음대로 바꿀 수 있어요.'],
        ['실물이 배송되나요?', '아니요. 바로 받는 디지털 파일이에요. 파워포인트 파일(.pptx) 1개와 진행자 가이드 PDF 1개예요.']] } },
  { slug: 'winter-christmas-svg-bundle', img: '/p/winter-christmas-svg-bundle-1.jpg', card: '/p/winter-christmas-svg-bundle-1.jpg', gallery: ['/p/winter-christmas-svg-bundle-2.jpg', '/p/winter-christmas-svg-bundle-3.jpg', '/p/winter-christmas-svg-bundle-4.jpg'], price: 3.49, was: 6.99, saleEnd: '2026-12-31', checkout: 'POLAR_SVG_WINTER', cat: 'svg',
    en: { name: 'Winter & Christmas SVG Bundle — 36 Christmas Shirt SVG, PNG, DXF Cut Files for Cricut & Silhouette', short: '36 winter and Christmas sayings — Let It Snow, Merry & Bright, Hot Cocoa Weather and more — as SVG, DXF, PNG and PDF. Single-layer, weed-friendly, small-shop use included.',
      body: ['Thirty-six cozy winter and Christmas designs ready for your Cricut, Silhouette or laser: Let It Snow, Merry & Bright, Hello Winter, Hot Cocoa Weather, Joy, Snow Much Fun, Cold Hands Warm Heart, On the Nice List, Christmas Crew, Hello 2027 and many more, with snowflakes, stars, holly, mugs, trees and a snowman.',
        'Every design is a single-color layer with touching letters already joined, and letter holes too small to weed (like the inside of a bold A) are already closed, so nothing is smaller than about 2 mm when cut 5 inches wide or larger. Use them for shirts, mugs, tote bags, door signs, wood-round ornaments, cards and gift tags.',
        'Each design comes as SVG (Cricut Design Space, Silhouette Designer Edition, Glowforge), DXF (Silhouette Basic Edition, LightBurn), transparent 300 dpi PNG and vector PDF — 144 files with a step-by-step guide. You may sell handmade items made with them, up to 500 physical pieces per design.'],
      get: ['36 designs × 4 formats: SVG, DXF, PNG (transparent, 3000 px, 300 dpi) and PDF', 'Single-color, weed-friendly cut files, joined where letters touch', 'How-to guide for Cricut Design Space and Silhouette Studio', 'Small-shop license: sell up to 500 handmade pieces per design'],
      faq: [['Does this work with Cricut Design Space?', 'Yes. Unzip the download, then in Design Space choose Upload › Upload Image and pick a file from the SVG folder. It works on desktop and on iPhone, iPad and Android.'],
        ['I have Silhouette Studio Basic Edition. Can I use it?', 'Yes. Basic Edition cannot open SVG files, so open the matching file from the DXF folder instead. Designer Edition and higher can open the SVG directly.'],
        ['Can I sell shirts or mugs made with these designs?', 'Yes. You may sell handmade physical items made with them, up to 500 pieces per design. You may not resell or share the digital files themselves or upload them to print-on-demand stores.'],
        ['What size should I cut them?', 'They open at about 6.5 to 13 inches wide (most around 8 to 9 inches) and can be resized freely. For clean weeding with vinyl or iron-on, cut them 5 inches wide or larger; most shirt designs look best at 9 to 11 inches.'],
        ['Will I get a physical product?', 'No. This is an instant digital download: three ZIP files with the SVG, DXF and PDF files in one and the PNG files in two parts.'],
        ['Are these for a laser cutter too?', 'Yes. Use the SVG files with Glowforge or the DXF files with LightBurn for engraving or cutting wood, acrylic and leather.']] },
    ko: { name: '겨울·크리스마스 SVG 커팅 파일 36종 — 크리컷·실루엣용', short: 'Let It Snow, Merry & Bright, Hot Cocoa Weather 등 겨울·크리스마스 문구 36종. SVG·DXF·PNG·PDF, 한 가지 색 레이어라 커팅·뜯기 쉬워요.',
      body: ['크리컷, 실루엣 같은 커팅기나 레이저로 바로 쓸 수 있는 겨울·크리스마스 디자인 36종이에요. 눈송이, 별, 호랑가시나무, 머그컵, 트리, 눈사람 그림이 들어간 영어 문구예요.',
        '모든 디자인은 한 가지 색 레이어이고, 닿는 글자는 미리 하나로 합쳐 두었어요. 굵은 A 속 구멍처럼 너무 작아 뜯기 어려운 글자 구멍은 미리 메워 두어서, 가로 5인치(약 13cm) 이상으로 자르면 약 2mm보다 작은 조각이 없어요. 티셔츠, 머그컵, 에코백, 현관 팻말, 원목 오너먼트, 카드에 쓰기 좋아요.',
        '디자인마다 SVG, DXF, 투명 PNG(300dpi), PDF 네 가지 형식으로 모두 144개 파일과 사용 안내가 들어 있어요. 직접 만든 실물 상품은 디자인당 500개까지 판매할 수 있어요.'],
      get: ['36종 × 4가지 형식: SVG, DXF, PNG(투명, 3000px, 300dpi), PDF', '한 가지 색, 뜯기 쉬운 커팅 파일 (닿는 글자는 하나로 합침)', '크리컷·실루엣 사용 안내', '소규모 판매 허용: 디자인당 실물 500개까지'],
      faq: [['크리컷 디자인 스페이스에서 열리나요?', '네. 압축을 푼 뒤 디자인 스페이스에서 업로드 › 이미지 업로드로 SVG 폴더의 파일을 고르면 돼요. 컴퓨터, 아이폰, 아이패드, 안드로이드에서 모두 돼요.'],
        ['실루엣 스튜디오 무료(Basic) 버전도 되나요?', '네. Basic 버전은 SVG를 못 열어서 DXF 폴더의 파일을 열면 돼요.'],
        ['만든 티셔츠나 머그컵을 팔아도 되나요?', '네. 직접 만든 실물 상품은 디자인당 500개까지 팔 수 있어요. 파일 자체를 다시 팔거나 공유하거나, 주문형 인쇄(POD) 사이트에 올리는 것은 안 돼요.'],
        ['몇 cm로 잘라야 하나요?', '파일은 가로 약 16~34cm(대부분 20~23cm)로 열리고 크기는 자유롭게 바꿀 수 있어요. 비닐·열전사지는 가로 13cm 이상으로 자르면 깔끔하게 뜯겨요. 티셔츠는 23~28cm 정도가 보기 좋아요.'],
        ['실물이 배송되나요?', '아니요. 바로 받는 디지털 파일이에요. ZIP 파일 3개로, 하나에는 SVG·DXF·PDF, 나머지 둘에는 PNG가 나뉘어 들어 있어요.'],
        ['레이저 커팅기에도 쓸 수 있나요?', '네. 글로우포지는 SVG, 라이트번은 DXF 파일로 나무, 아크릴, 가죽에 각인하거나 자를 수 있어요.']] } },
  { slug: 'kawaii-valentine-clipart-bundle', img: '/p/kawaii-valentine-clipart-bundle-1.jpg', card: '/p/kawaii-valentine-clipart-bundle-1.jpg', gallery: ['/p/kawaii-valentine-clipart-bundle-2.jpg', '/p/kawaii-valentine-clipart-bundle-3.jpg', '/p/kawaii-valentine-clipart-bundle-4.jpg', '/p/kawaii-valentine-clipart-bundle-5.jpg'], price: 2.99, checkout: 'https://buy.polar.sh/polar_cl_UfedU0WG82hFD6YNFE2IbT8EAxBlPRuEdauoZ46XVNZ', cat: 'svg',
    en: { name: 'Kawaii Valentine Clipart Bundle — 52 Cute Valentine PNG & SVG, Transparent, Commercial Use', short: '52 cute kawaii Valentine clipart designs — animals hugging hearts, love letters, sweets, balloons, roses and more — as transparent 300 DPI PNG and SVG vector files, with a commercial use license.',
      body: ['Fifty-two sweet, hand-cleaned kawaii Valentine illustrations with soft pinks, reds and creams: a teddy bear, bunny, sloth, panda, fox, hedgehog, owl, frog, dinosaur, unicorn, puppy and kitten each holding a heart, plus lovebirds, penguin and heart-holding-hands couples, a love letter and mailbox, roses and a bouquet, cupcakes, macarons, a heart chocolate box, hot cocoa and lattes, a love potion, a heart wreath, balloons and more.',
        'Every design comes as a transparent PNG (3600 px on the long side, 300 DPI) and as an SVG vector file you can resize without blur. Drop them into Canva, Cricut Design Space (great for Print Then Cut stickers), Silhouette Studio, GoodNotes, Procreate, Word or Google Slides to make Valentine cards, classroom valentines, gift tags, stickers, invitations, planner decorations and social posts.',
        'A commercial use license is included: use the designs on physical or digital end products you sell (stickers, shirts, mugs, cards, printables), with no limit on the number of items. You may not resell or share the clipart files themselves. The artwork was made with the help of AI image tools, then cleaned up, cut out and vectorized by hand at Arttrip Studio.'],
      get: ['52 Valentine designs, each as PNG + SVG (104 files)', 'Transparent PNG, 3600 px long side, 300 DPI', 'Full-color SVG vector files for resizing', 'Commercial use license + how-to guide (PDF)', 'Works with Canva, Cricut, Silhouette, GoodNotes, Procreate'],
      faq: [['What file formats are included?', 'Each of the 52 designs comes as a transparent PNG (3600 px on the long side, 300 DPI) and an SVG vector file. The PNGs are split into 7 ZIP parts and the SVGs come in one ZIP, plus a PDF with the license and tips.'],
        ['Can I use them for Cricut Print Then Cut stickers?', 'Yes. Upload the PNG to Cricut Design Space as a Print Then Cut image; the background is already transparent, so the cut line follows the artwork. The SVGs are full-color art made of many color shapes, ideal for printing and resizing, not single-layer vinyl cut files.'],
        ['Can I sell products made with this clipart?', 'Yes. Commercial use is included for end products such as stickers, shirts, mugs, cards, invitations and printables, with no item limit. You may not resell, share or give away the clipart files themselves.'],
        ['Do the PNGs have a transparent background?', 'Yes. Every PNG has a transparent background, so you can place the designs on any color, photo or paper.'],
        ['Can I use them in Canva or GoodNotes?', 'Yes. Upload the PNG files to Canva, GoodNotes, Procreate, Word or Google Slides like any image.'],
        ['Is this a physical product?', 'No. It is an instant digital download of ZIP files. Nothing is shipped.']] },
    ko: { name: '귀여운 발렌타인 클립아트 52종 — 투명 PNG·SVG, 상업적 사용 가능', short: '하트를 안은 동물, 러브레터, 디저트, 풍선, 장미 등 카와이 발렌타인 클립아트 52종. 투명 배경 300DPI PNG와 SVG 벡터 파일, 상업적 사용 라이선스 포함.',
      body: ['부드러운 핑크·레드·크림 색감의 카와이 발렌타인 일러스트 52종이에요. 하트를 안은 곰, 토끼, 나무늘보, 판다, 여우, 고슴도치, 부엉이, 개구리, 공룡, 유니콘, 강아지, 고양이와 사랑새, 펭귄 커플, 러브레터, 장미 꽃다발, 컵케이크, 마카롱, 하트 초콜릿 상자, 코코아와 라테, 하트 풍선 등이 들어 있어요.',
        '모든 디자인을 투명 배경 PNG(긴 변 3600px, 300DPI)와 크기를 키워도 깨지지 않는 SVG 벡터 파일로 드려요. 캔바, 크리컷(프린트 후 커팅 스티커), 실루엣, 굿노트, 프로크리에이트에서 카드, 선물 태그, 스티커, 초대장, 다이어리 꾸미기에 쓰세요.',
        '상업적 사용 라이선스가 포함돼 있어 스티커, 티셔츠, 머그, 카드 같은 판매용 완성품에 수량 제한 없이 쓸 수 있어요. 클립아트 파일 자체를 되팔거나 공유하는 것은 안 돼요. AI 이미지 도구의 도움을 받아 만든 뒤 아트트립 스튜디오에서 직접 다듬고 배경을 지우고 벡터화했어요.'],
      get: ['발렌타인 디자인 52종, 각각 PNG + SVG (총 104개 파일)', '투명 배경 PNG, 긴 변 3600px, 300DPI', '크기 조절용 풀컬러 SVG 벡터', '상업적 사용 라이선스 + 사용 안내 PDF (영어)', '캔바·크리컷·실루엣·굿노트·프로크리에이트 호환'],
      faq: [['어떤 파일이 들어 있나요?', '52종 디자인마다 투명 PNG(긴 변 3600px, 300DPI)와 SVG 파일이 있어요. PNG는 ZIP 7개, SVG는 ZIP 1개로 나눠 드리고 라이선스·안내 PDF(영어)가 함께 들어 있어요.'],
        ['판매용 상품에 써도 되나요?', '네. 스티커, 티셔츠, 머그, 카드, 프린터블 같은 완성품에 수량 제한 없이 쓸 수 있어요. 클립아트 파일 자체를 되팔거나 나눠 주는 것은 안 돼요.'],
        ['크리컷 프린트 후 커팅 스티커로 쓸 수 있나요?', '네. PNG를 크리컷 디자인 스페이스에 프린트 후 커팅 이미지로 올리면 배경이 투명해서 그림 모양대로 잘려요.'],
        ['실물이 배송되나요?', '아니요. 바로 받는 디지털 파일(ZIP)이에요.']] } },
  { slug: 'easy-christmas-carols-piano-sheet-music', img: '/p/easy-christmas-carols-piano.jpg', card: '/p/easy-christmas-carols-piano.jpg', gallery: ['/p/easy-christmas-carols-piano-levels.jpg', '/p/easy-christmas-carols-piano-inside.jpg'], price: 5.99, checkout: 'POLAR_CAROLS_PIANO', cat: 'music',
    en: { name: 'Easy Christmas Piano Sheet Music — 12 Carols with Letter Notes', short: 'Color-coded letter-name notes for the right hand, then both hands with chords. Jingle Bells, Silent Night, Deck the Halls and 9 more. US Letter + A4.',
      body: ['Twelve favorite Christmas carols arranged for beginner piano, each in two levels. Level 1 is the right-hand melody with every note colored and its letter name printed underneath, so kids and adults can play from the first day. Level 2 is the same carol for both hands: the left hand plays one low note, shown by the chord name above the music.',
        'Most carols are in C major, with a few in F major and E minor, and a keyboard guide shows where every letter sits on the piano. Words for verse 1 are printed with each Level 1 page, and a practice chart at the back turns daily practice into a sticker game.',
        'Inside: Jingle Bells (chorus), Silent Night, We Wish You a Merry Christmas, Deck the Halls, Joy to the World, O Christmas Tree, Jolly Old Saint Nicholas, God Rest Ye Merry Gentlemen, Angels We Have Heard on High, Ding Dong Merrily on High, Carol of the Bells (instrumental) and The Holly and the Ivy.'],
      get: ['28-page PDF in US Letter and A4 (two PDF files)', '12 carols × 2 levels: right hand with colored letter notes, and both hands with chord names', 'Cover, keyboard note guide, note-length key, contents and practice chart', 'Instant download · print at home or play from a tablet · personal and teaching-studio use'],
      faq: [['Is this for complete beginners?', 'Yes. Level 1 needs no music reading: every note is colored and named, and the keyboard guide shows where each letter is. When the right hand feels easy, move on to Level 2 for both hands.'],
        ['What ages is it for?', 'Children who know their letters (about 5 and up) and adult beginners. The large staves and clear letters also work well for older players who want easy carols.'],
        ['Are the songs in easy keys?', 'Eight carols are in C major (no sharps or flats). O Christmas Tree, Angels We Have Heard on High and The Holly and the Ivy are in F major (B flat), and God Rest Ye Merry Gentlemen and Carol of the Bells are in E minor (F sharp).'],
        ['Does it include the lyrics?', 'Yes, verse 1 of every carol is printed on its Level 1 page. Carol of the Bells is instrumental, because its English words are still under copyright.'],
        ['Can piano teachers use it with students?', 'Yes. You may print copies for the students in your own studio. Please do not share or resell the PDF files.'],
        ['Do you sell a version with more verses or other carols?', 'This book covers the 12 most-requested carols with the first verse. Write to hello@arttripstudio.com if you would like another carol added.']] },
    ko: { name: '쉬운 크리스마스 캐럴 피아노 악보 12곡 — 컬러 계이름 (PDF)', short: '오른손은 색깔 음표와 계이름으로, 익숙해지면 양손과 코드로. 징글벨, 고요한 밤 등 12곡. US 레터 + A4.',
      body: ['사랑받는 캐럴 12곡을 피아노 초보용으로 편곡했어요. 곡마다 두 단계로 들어 있어요. 1단계는 오른손 멜로디만, 모든 음표에 색과 알파벳 계이름(C D E…)이 적혀 있어 악보를 몰라도 바로 칠 수 있어요. 2단계는 같은 곡을 양손으로, 왼손은 악보 위 코드 이름의 낮은 음 하나만 눌러요.',
        '대부분 다장조이고 몇 곡은 바장조·마단조예요. 건반 안내 페이지에서 글자 위치를 확인할 수 있고, 1단계 페이지에는 영어 가사 1절, 마지막에는 연습 스티커 표가 있어요. 악보와 가사는 영어예요.',
        '수록곡: 징글벨(후렴), 고요한 밤, 위 위시 유 어 메리 크리스마스, 덱 더 홀스, 기쁘다 구주 오셨네, 오 크리스마스 트리, 졸리 올드 세인트 니콜라스, 갓 레스트 예 메리 젠틀맨, 천사들의 노래가, 딩동 메릴리 온 하이, 캐럴 오브 더 벨스(연주곡), 홀리 앤드 아이비.'],
      get: ['28쪽 PDF, US 레터·A4 (PDF 파일 2개)', '12곡 × 2단계: 오른손 컬러 계이름, 양손 + 코드', '표지, 건반 안내, 음표 길이 안내, 목차, 연습표', '바로 다운로드 · 집에서 인쇄하거나 태블릿으로 · 개인·레슨실 사용'],
      faq: [['완전 초보도 칠 수 있나요?', '네. 1단계는 악보를 읽지 않아도 돼요. 모든 음표에 색과 계이름이 있고, 건반 안내에서 위치를 확인할 수 있어요.'],
        ['가사도 있나요?', '네, 1단계 페이지에 영어 가사 1절이 있어요. 캐럴 오브 더 벨스는 영어 가사의 저작권이 남아 있어 연주곡으로 넣었어요.'],
        ['피아노 학원에서 써도 되나요?', '네. 자기 학원 학생들에게 인쇄해 주는 것은 괜찮아요. PDF 파일 자체를 공유하거나 다시 파는 것은 안 돼요.']] } },
  { slug: 'dinosaur-birthday-party-kit-editable-invitation', kit: 'dino', img: '/p/dinosaur-birthday-party-kit-1.jpg', card: '/p/dinosaur-birthday-party-kit-1.jpg', gallery: ['/p/dinosaur-birthday-party-kit-2.jpg', '/p/dinosaur-birthday-party-kit-3.jpg', '/p/dinosaur-birthday-party-kit-4.jpg', '/p/dinosaur-birthday-party-kit-5.jpg'], price: 5.99, checkout: 'https://buy.polar.sh/polar_cl_FvsKtjDiLZBHdL5ofT2NvJmW5jD8k9w0xEs713OuhwI', cat: 'party',
    en: { name: 'Dinosaur Birthday Party Bundle — Editable Invitation Template, Evite, Cupcake Toppers & Banner (Three Rex, Dino Four, Any Age)', short: 'A watercolor dinosaur party set: edit the invitation online in your browser (no Canva, no app), get a phone evite for texting, and print 20+ matching decorations.',
      body: ['A soft watercolor dinosaur birthday set with a friendly T-rex in a party hat, a stegosaurus with a cake, a triceratops with balloons, a brontosaurus, a pterodactyl and a hatching dino egg. The colors are sage green, warm cream and orange, so it suits boys and girls and any age: Three Rex, Dino Four, Five-A-Saurus or a first ROAR-thday.',
        'Edit the invitation right in your web browser with the Arttrip Editor: click any text to change the name, age, date, time, place and RSVP, move or resize the dinosaurs, then download a print-ready 5×7 PDF and a 1080×1920 phone invitation you can text, email or post. The same editor opens the matching thank-you card and the welcome sign. There is no Canva account, no app and nothing to install.',
        'The printables PDF has 20 cupcake toppers, 20 age toppers (1–10), 9 favor tags, 8 water bottle labels, 4 food tent cards, a “guess how many dino eggs” game sign with 10 guess slips, and a 16-pennant HAPPY BIRTHDAY banner. Type your child’s name once in free Adobe Acrobat Reader and it fills every tag and label.',
        'How it compares: most dinosaur party bundles on Etsy cost about $10–16 and need a Canva account. This kit costs $5.99, edits in any browser, and includes the phone evite and a party game. All text is in English.'],
      get: ['Editable 5×7 dinosaur invitation (edit online, download PDF/PNG)', 'Phone evite 1080×1920 for texting and social media', 'Editable thank-you card (5×7) and welcome sign (US Letter)', 'Printables PDF: 20 cupcake toppers, 20 age toppers 1–10, 9 favor tags, 8 bottle labels, 4 food tents', '“Guess how many dino eggs” game sign + 10 guess slips', '16-pennant HAPPY BIRTHDAY banner', 'License key for watermark-free downloads; all text in English'],
      faq: [['Do I need Canva?', 'No. You edit the invitation, thank-you card and welcome sign in the Arttrip Editor, which runs in Chrome, Safari or Edge on a computer, tablet or phone. Nothing to install and no account to make.'],
        ['How do I get my files?', 'After checkout, your receipt shows the download for the printables PDF and a license key. Open the editor link, click Download and enter the key once to save watermark-free 5×7 PDFs and the 1080×1920 phone invitation.'],
        ['Can I try it before buying?', 'Yes. Open the editor from this page and edit the invitation for free. Free downloads have a “preview” watermark; the license key removes it.'],
        ['Can I change the wording?', 'Yes, every word on the invitation, thank-you card and sign is editable, and you can change fonts and colors or move the dinosaurs. In the printables PDF you type the name and the food labels.'],
        ['What size is the dinosaur invitation?', '5×7 inches for printing (300 dpi) plus a 1080×1920 phone version. Print at home on cardstock or send the PDF to Walgreens, Staples, CVS or a local print shop.'],
        ['Is it for a boy or a girl?', 'Both. The sage-green, cream and orange watercolor palette works for any dinosaur fan and any age from a first birthday up.'],
        ['Is this a physical product?', 'No. It is a digital download you print yourself. Nothing is shipped.']] },
    ko: { name: '공룡 생일파티 세트 — 초대장 편집, 휴대폰 초대장, 컵케이크 토퍼, 가랜드, 사인 (인쇄용)', short: '수채화 공룡 생일파티 세트. 초대장을 브라우저에서 바로 편집하고(캔바·앱 필요 없음) 문자로 보낼 휴대폰 초대장과 어울리는 인쇄물 20종 이상을 받아요. 문구는 영어예요.',
      body: ['고깔모자를 쓴 티라노, 케이크를 든 스테고사우루스, 풍선을 든 트리케라톱스, 브론토사우루스, 프테라노돈, 알에서 나오는 아기 공룡까지 부드러운 수채화 공룡 생일파티 세트예요. 세이지 그린·크림·오렌지 색이라 남자아이·여자아이 모두, 몇 살 생일에도 어울려요.',
        '아트트립 에디터에서 초대장을 바로 편집해요. 글자를 눌러 이름·나이·날짜·시간·장소·연락처를 바꾸고 공룡 위치와 크기도 바꾼 뒤, 인쇄용 5×7 PDF와 문자로 보낼 1080×1920 휴대폰 초대장을 받아요. 감사 카드와 웰컴 사인도 같은 방법으로 편집해요. 캔바 계정이나 앱 설치가 필요 없어요.',
        '인쇄물 PDF에는 컵케이크 토퍼 20개, 나이 토퍼(1–10) 20개, 답례 태그 9개, 물병 라벨 8개, 음식 카드 4개, "공룡 알 몇 개?" 맞히기 게임 사인과 응모지 10장, HAPPY BIRTHDAY 가랜드 16장이 들어 있어요. 무료 어도비 리더에서 아이 이름을 한 번만 쓰면 모든 태그와 라벨에 들어가요.',
        '엣시의 공룡 파티 세트는 보통 10–16달러이고 캔바 계정이 필요해요. 이 세트는 5.99달러에 브라우저에서 바로 편집되고, 휴대폰 초대장과 파티 게임까지 들어 있어요. 파일 속 문구는 영어예요.'],
      get: ['편집되는 5×7 공룡 초대장 (온라인 편집, PDF·PNG 다운로드)', '문자·SNS용 휴대폰 초대장 1080×1920', '편집되는 감사 카드(5×7)와 웰컴 사인(레터)', '인쇄물 PDF: 컵케이크 토퍼 20, 나이 토퍼 1–10 20, 답례 태그 9, 물병 라벨 8, 음식 카드 4', '공룡 알 맞히기 게임 사인 + 응모지 10장', 'HAPPY BIRTHDAY 가랜드 16장', '워터마크 없는 다운로드용 라이선스 키 · 문구는 영어'],
      faq: [['캔바가 필요한가요?', '아니요. 초대장·감사 카드·웰컴 사인은 크롬·사파리·엣지에서 열리는 아트트립 에디터로 편집해요. 설치나 회원가입이 필요 없어요.'],
        ['파일은 어떻게 받나요?', '결제 후 영수증에서 인쇄물 PDF를 받고 라이선스 키를 확인하세요. 편집기 링크를 열어 [다운로드] 창에 키를 한 번 넣으면 워터마크 없는 5×7 PDF와 휴대폰 초대장을 받을 수 있어요.'],
        ['사기 전에 써 볼 수 있나요?', '네. 이 페이지에서 편집기를 열어 무료로 편집해 볼 수 있어요. 무료 다운로드에는 미리보기 워터마크가 들어가요.'],
        ['문구를 바꿀 수 있나요?', '네. 초대장·감사 카드·사인의 모든 글자, 글꼴, 색을 바꿀 수 있어요. 인쇄물 PDF에서는 이름과 음식 이름을 입력해요.'],
        ['초대장 크기는요?', '인쇄용 5×7인치(300dpi)와 휴대폰용 1080×1920이에요. 집에서 두꺼운 종이에 인쇄하거나 인쇄소에 PDF를 맡기면 돼요.'],
        ['실물 상품인가요?', '아니요. 직접 인쇄하는 디지털 파일이에요. 배송되는 물건은 없어요.']] } },
  { slug: 'butterfly-birthday-party-kit-editable-invitation', kit: 'fly', img: '/p/butterfly-birthday-party-kit-1.jpg', card: '/p/butterfly-birthday-party-kit-1.jpg', gallery: ['/p/butterfly-birthday-party-kit-2.jpg', '/p/butterfly-birthday-party-kit-3.jpg', '/p/butterfly-birthday-party-kit-4.jpg', '/p/butterfly-birthday-party-kit-5.jpg'], price: 5.99, checkout: 'https://buy.polar.sh/polar_cl_jAB4Lx7j6atduNes5nGpPW1H3RMEKn1bvVnbx4ADCRs', cat: 'party',
    en: { name: 'Butterfly Birthday Party Bundle for Girls — Editable Watercolor Invitation Template, Evite, Toppers & Banner (Any Age)', short: 'A pink and lilac watercolor butterfly garden party set: edit the invitation online (no Canva), text the phone evite, and print 20+ matching decorations.',
      body: ['A dreamy watercolor butterfly garden birthday set with a blush rose wreath, pastel butterflies, a wildflower bouquet and a two-tier butterfly cake. The palette is blush pink, lilac and cream with an elegant script, perfect for a girl’s first birthday, a fairy garden party or any age.',
        'Edit the invitation right in your web browser with the Arttrip Editor: click any text to change the name, age, date, time, place and RSVP, then download a print-ready 5×7 PDF and a 1080×1920 phone invitation to text or post. The matching thank-you card and welcome sign open in the same editor. No Canva account, no app.',
        'The printables PDF has 20 cupcake toppers, 20 age toppers (1–10), 9 favor tags, 8 water bottle labels, 4 food tent cards, a “guess how many butterfly treats” game sign with 10 guess slips, and a 16-pennant HAPPY BIRTHDAY banner. Type the name once in free Adobe Acrobat Reader and it fills every tag and label.',
        'How it compares: watercolor butterfly invitations on Etsy cost about $1.50–6.60 for the invitation alone, and full party bundles usually $10–16. This kit costs $5.99 for the invitation, evite, cards, signs and decorations together. All text is in English.'],
      get: ['Editable 5×7 butterfly invitation (edit online, download PDF/PNG)', 'Phone evite 1080×1920 for texting and social media', 'Editable thank-you card (5×7) and welcome sign (US Letter)', 'Printables PDF: 20 cupcake toppers, 20 age toppers 1–10, 9 favor tags, 8 bottle labels, 4 food tents', '“Guess how many butterfly treats” game sign + 10 guess slips', '16-pennant HAPPY BIRTHDAY banner', 'License key for watermark-free downloads; all text in English'],
      faq: [['Do I need Canva?', 'No. You edit the invitation, thank-you card and welcome sign in the Arttrip Editor in Chrome, Safari or Edge. Nothing to install and no account to make.'],
        ['How do I get my files?', 'After checkout, your receipt shows the download for the printables PDF and a license key. Open the editor, click Download and enter the key once to save watermark-free 5×7 PDFs and the phone invitation.'],
        ['Can I try it first?', 'Yes. Open the editor from this page and edit the invitation for free; free downloads carry a small preview watermark.'],
        ['Can I use it for any age?', 'Yes. Change “is turning five” to any age, and the printables include age toppers from 1 to 10.'],
        ['What size is the invitation?', '5×7 inches for printing (300 dpi) plus a 1080×1920 phone version for text messages, WhatsApp or Facebook events.'],
        ['Is this a physical product?', 'No. It is a digital download you print yourself. Nothing is shipped.']] },
    ko: { name: '나비 정원 생일파티 세트 — 수채화 초대장 편집, 휴대폰 초대장, 토퍼, 가랜드, 사인 (나이 무관)', short: '핑크·라일락 수채화 나비 정원 파티 세트. 초대장을 브라우저에서 바로 편집하고(캔바 필요 없음) 휴대폰 초대장과 어울리는 인쇄물 20종 이상을 받아요. 문구는 영어예요.',
      body: ['연분홍 장미 리스, 파스텔 나비, 들꽃 부케, 나비 2단 케이크로 꾸민 꿈같은 수채화 나비 정원 생일파티 세트예요. 연분홍·라일락·크림 색과 우아한 필기체 글꼴이라 여자아이 첫 생일, 요정 정원 파티 등 몇 살 생일에도 어울려요.',
        '아트트립 에디터에서 초대장을 바로 편집해요. 글자를 눌러 이름·나이·날짜·시간·장소·연락처를 바꾸고 인쇄용 5×7 PDF와 1080×1920 휴대폰 초대장을 받아요. 감사 카드와 웰컴 사인도 같은 편집기에서 열려요. 캔바나 앱이 필요 없어요.',
        '인쇄물 PDF에는 컵케이크 토퍼 20개, 나이 토퍼(1–10) 20개, 답례 태그 9개, 물병 라벨 8개, 음식 카드 4개, "나비 몇 마리?" 맞히기 게임 사인과 응모지 10장, HAPPY BIRTHDAY 가랜드 16장이 들어 있어요. 무료 어도비 리더에서 이름을 한 번만 쓰면 모든 태그와 라벨에 들어가요.',
        '엣시의 수채화 나비 초대장은 초대장 하나에 1.5–6.6달러, 풀세트는 보통 10–16달러예요. 이 세트는 5.99달러에 초대장·휴대폰 초대장·카드·사인·장식이 모두 들어 있어요. 파일 속 문구는 영어예요.'],
      get: ['편집되는 5×7 나비 초대장 (온라인 편집, PDF·PNG 다운로드)', '문자·SNS용 휴대폰 초대장 1080×1920', '편집되는 감사 카드(5×7)와 웰컴 사인(레터)', '인쇄물 PDF: 컵케이크 토퍼 20, 나이 토퍼 1–10 20, 답례 태그 9, 물병 라벨 8, 음식 카드 4', '나비 맞히기 게임 사인 + 응모지 10장', 'HAPPY BIRTHDAY 가랜드 16장', '워터마크 없는 다운로드용 라이선스 키 · 문구는 영어'],
      faq: [['캔바가 필요한가요?', '아니요. 크롬·사파리·엣지에서 열리는 아트트립 에디터로 편집해요. 설치나 회원가입이 필요 없어요.'],
        ['파일은 어떻게 받나요?', '결제 후 영수증에서 인쇄물 PDF와 라이선스 키를 받아요. 편집기의 [다운로드] 창에 키를 한 번 넣으면 워터마크 없이 받을 수 있어요.'],
        ['사기 전에 써 볼 수 있나요?', '네. 이 페이지에서 편집기를 열어 무료로 편집해 볼 수 있어요. 무료 다운로드에는 미리보기 워터마크가 들어가요.'],
        ['초대장 크기는요?', '인쇄용 5×7인치(300dpi)와 문자·카톡용 1080×1920 휴대폰 초대장이에요.'],
        ['몇 살 생일에도 쓸 수 있나요?', '네. "is turning five"를 아무 나이로 바꾸면 되고, 인쇄물에 1–10 나이 토퍼도 있어요.'],
        ['실물 상품인가요?', '아니요. 직접 인쇄하는 디지털 파일이에요.']] } },
  { slug: 'classroom-valentine-cards-for-kids-printable', img: '/p/valentine-cards-1.jpg', card: '/p/valentine-cards-1.jpg', gallery: ['/p/valentine-cards-2.jpg', '/p/valentine-cards-3.jpg', '/p/valentine-cards-4.jpg', '/p/valentine-cards-5.jpg'], price: 3.49, checkout: 'https://buy.polar.sh/polar_cl_NjTzHS6DozOrVjclwhUMYXmxAxnijsaSi5Ybo0ou510', cat: 'cards',
    en: { name: 'Non-Candy Classroom Valentine Cards for Kids — 18 Printable Animal Pun Valentines, Editable To & From', short: '18 watercolor animal valentines with sweet puns (“Bee Mine”, “Owl Always Be Your Friend”, “Whale You Be My Valentine?”). Type your child’s name once and it fills every card.',
      body: ['Cute, non-candy classroom valentines for preschool, kindergarten and elementary school. Eighteen soft watercolor animals each come with a kid-friendly pun: a bee, bunny, kitten, dinosaur, owl, whale, bear, fox, frog, hedgehog, koala, lion, llama, octopus, otters, penguin, pig and elephant.',
        'The PDF is editable in free Adobe Acrobat Reader: type your child’s name on one “From:” line and it appears on all 18 cards. Type each classmate on the “To:” lines, or leave them blank so your child can write them by hand.',
        'Each US Letter page holds six 4 × 3.4 inch cards with dashed cut lines. Print as many copies as your class needs, then tape on a pencil, sticker or small treat. Bonus pages: six write-your-own-message cards and a 32-name class list checklist.',
        'How it compares: popular classroom valentine sets on Etsy cost about $3.50–5. This set has 18 designs, an editable name, write-your-own cards and a class list for $3.49. All text is in English.'],
      get: ['18 animal pun valentine cards (4 × 3.4 in), 6 per US Letter page', 'Editable To & From — type the name once, it fills every card', '6 write-your-own-message cards', 'Class list checklist (32 names)', 'Printing & cutting guide', 'All text in English'],
      faq: [['How do I add my child’s name?', 'Open the PDF in free Adobe Acrobat Reader (computer, iPad or phone), click a “From:” line and type. The name fills all 18 cards at once.'],
        ['How many cards can I print?', 'As many as you like for your own family and classroom. Each page has 6 cards, so print pages again for bigger classes.'],
        ['What paper should I use?', 'White cardstock (65–110 lb) gives sturdy cards. Print at “Actual size” (100%).'],
        ['Are these non-candy valentines?', 'Yes. They work on their own, or tape on a pencil, eraser, sticker or bubbles.'],
        ['Is this a physical product?', 'No. It is an instant digital download (PDF) you print yourself.']] },
    ko: { name: '어린이 교실용 발렌타인 카드 — 동물 말장난 카드 18종 (인쇄용, To·From 입력)', short: '"Bee Mine", "Owl Always Be Your Friend" 같은 귀여운 영어 말장난이 들어간 수채화 동물 발렌타인 카드 18종. 아이 이름을 한 번만 쓰면 모든 카드에 들어가요. 문구는 영어예요.',
      body: ['유치원·초등학교 반 친구들에게 나눠 주는 사탕 없는 발렌타인 카드예요. 벌, 토끼, 고양이, 공룡, 부엉이, 고래, 곰, 여우, 개구리, 고슴도치, 코알라, 사자, 라마, 문어, 수달, 펭귄, 돼지, 코끼리까지 수채화 동물 18마리에 각각 영어 말장난 문구가 들어 있어요.',
        '무료 어도비 리더에서 "From:" 칸에 아이 이름을 한 번만 쓰면 18장 모두에 들어가요. "To:" 칸에는 친구 이름을 입력하거나 비워 두고 아이가 손으로 써도 돼요.',
        'US 레터 한 장에 4 × 3.4인치 카드 6장과 자르는 선이 있어요. 반 인원만큼 인쇄해 연필이나 스티커를 붙여 주세요. 직접 메시지를 쓰는 카드 6장과 반 친구 명단 체크리스트(32명)도 들어 있어요.',
        '엣시의 인기 교실용 발렌타인 카드는 3.5–5달러 정도예요. 이 세트는 18종에 이름 입력, 직접 쓰는 카드, 명단표까지 3.49달러예요. 문구는 영어예요.'],
      get: ['동물 말장난 발렌타인 카드 18종 (4 × 3.4인치, 레터 한 장에 6장)', 'To·From 입력 — 이름을 한 번 쓰면 모든 카드에', '직접 쓰는 메시지 카드 6장', '반 친구 명단 체크리스트 (32명)', '인쇄·자르기 안내', '문구는 영어'],
      faq: [['아이 이름은 어떻게 넣나요?', '무료 어도비 리더(컴퓨터·아이패드·휴대폰)로 PDF를 열고 "From:" 칸을 눌러 입력하세요. 18장에 한꺼번에 들어가요.'],
        ['몇 장까지 인쇄할 수 있나요?', '우리 가족과 반에서 쓰는 만큼 얼마든지 인쇄할 수 있어요.'],
        ['실물 상품인가요?', '아니요. 직접 인쇄하는 PDF 파일이에요.']] } },
  { slug: 'valentine-bookmarks-for-kids-printable', img: '/p/valentine-bookmarks-1.jpg', card: '/p/valentine-bookmarks-1.jpg', gallery: ['/p/valentine-bookmarks-2.jpg', '/p/valentine-bookmarks-3.jpg', '/p/valentine-bookmarks-4.jpg'], price: 2.99, checkout: 'https://buy.polar.sh/polar_cl_OEZ8GMAwZWiTw6RETHKsjhmtpXgF7kkZyJGG71xcU7e', cat: 'cards',
    en: { name: 'Classroom Valentine Bookmarks for Kids — 10 Color + 10 Coloring Printable Bookmarks, Editable To & From', short: 'Non-candy classroom valentines: 20 bookmarks with sweet puns (“You Make My Heart Beep!”, “I Look Up to You!”) in watercolor and color-it-yourself versions. Type the name once.',
      body: ['A book-loving, candy-free valentine for the whole class. Ten watercolor bookmarks feature an astronaut cat, a baby dragon, a giraffe with a heart balloon, a narwhal, a reading raccoon, a robot, a rocket, a sloth, a sea turtle and a rainbow unicorn, each with a cheerful pun.',
        'The same ten designs also come as black-and-white coloring bookmarks with outlined letters, so kids can color them in at a class party or before school. Every bookmark has To and From lines.',
        'Editable in free Adobe Acrobat Reader: type your child’s name on one “From:” line and it fills all 20 bookmarks. Five 2 × 6.9 inch bookmarks fit on each landscape US Letter page; punch the dot and add a ribbon or yarn tassel.',
        'How it compares: a similar color + coloring valentine bookmark set on Etsy costs $4.40. This set gives you both versions of 10 designs plus an editable name for $2.99. All text is in English.'],
      get: ['10 watercolor valentine bookmarks (2 × 6.9 in)', '10 matching coloring bookmarks', 'Editable To & From — type the name once', '5 bookmarks per landscape US Letter page with cut lines', 'Printing guide; all text in English'],
      faq: [['How do I add the name?', 'Open the PDF in free Adobe Acrobat Reader and type on a “From:” line; every bookmark updates.'],
        ['What paper is best?', 'Cardstock (65–110 lb). Laminate for extra-sturdy bookmarks.'],
        ['Can I print for the whole class?', 'Yes, print as many as your own family or classroom needs.'],
        ['Is this a physical product?', 'No. It is an instant digital download (PDF).']] },
    ko: { name: '어린이 발렌타인 책갈피 — 수채화 10종 + 색칠 10종 (인쇄용, To·From 입력)', short: '사탕 없는 교실용 발렌타인 선물. "You Make My Heart Beep!" 같은 영어 말장난이 들어간 책갈피 20장(수채화·색칠용). 이름은 한 번만 쓰면 돼요. 문구는 영어예요.',
      body: ['책을 좋아하는 아이들을 위한 사탕 없는 발렌타인 선물이에요. 우주인 고양이, 아기 용, 하트 풍선 기린, 일각고래, 책 읽는 너구리, 로봇, 로켓, 나무늘보, 바다거북, 무지개 유니콘 수채화 책갈피 10종에 영어 말장난 문구가 들어 있어요.',
        '같은 10가지 디자인이 흑백 색칠 책갈피로도 들어 있어 아이들이 직접 색칠할 수 있어요. 모든 책갈피에 To·From 칸이 있어요.',
        '무료 어도비 리더에서 "From:" 칸에 이름을 한 번만 쓰면 20장 모두에 들어가요. 가로 레터 한 장에 2 × 6.9인치 책갈피 5장이 들어가고, 구멍을 뚫어 리본을 달면 완성이에요.',
        '엣시에서 컬러와 색칠 버전을 함께 주는 비슷한 책갈피 세트는 4.40달러예요. 이 세트는 10가지 디자인의 두 버전과 이름 입력까지 2.99달러예요. 문구는 영어예요.'],
      get: ['수채화 발렌타인 책갈피 10종 (2 × 6.9인치)', '같은 디자인의 색칠 책갈피 10종', 'To·From 입력 — 이름 한 번 쓰기', '가로 레터 한 장에 5장, 자르는 선 포함', '인쇄 안내 · 문구는 영어'],
      faq: [['이름은 어떻게 넣나요?', '무료 어도비 리더로 PDF를 열고 "From:" 칸에 입력하면 모든 책갈피에 들어가요.'],
        ['실물 상품인가요?', '아니요. 직접 인쇄하는 PDF 파일이에요.']] } },
  { slug: 'minimal-script-wedding-invitation-suite', kit: 'wed', img: '/p/minimal-script-wedding-invitation-suite-1.jpg', card: '/p/minimal-script-wedding-invitation-suite-1.jpg', gallery: ['/p/minimal-script-wedding-invitation-suite-2.jpg', '/p/minimal-script-wedding-invitation-suite-3.jpg', '/p/minimal-script-wedding-invitation-suite-4.jpg', '/p/minimal-script-wedding-invitation-suite-5.jpg'], price: 5.99, checkout: 'https://buy.polar.sh/polar_cl_Qqnv4ZfNzgMyIjZQ39Tkx1dMQFTPYlBERIdqb2wS2YV', cat: 'wedding',
    en: { name: 'Minimalist Wedding Invitation Suite Template — Editable Script Invitation, RSVP, Details Card, Welcome Sign, Table Numbers & Place Cards', short: 'A modern minimalist script wedding suite: edit the invitation, details card and RSVP in your browser (no Canva), add a QR code for online RSVP, and get 60+ matching pieces in all.',
      body: ['A modern minimalist wedding suite with elegant script names, airy small-caps lettering and delicate watercolor eucalyptus corners on a soft cotton-paper texture. It is the timeless typography look that suits a garden, city, vineyard, beach or courthouse wedding, and it prints beautifully at home or at a print shop.',
        'Edit it right in your web browser with the Arttrip Editor: click any text to change your names, date, time, venue and wording, change fonts and colors, then download print-ready PDF or PNG files. The suite has a 5×7 invitation, a 5×7 details card, a 4×6 RSVP card, a 1080×1920 phone invitation to text or email, a 5×7 thank-you card and an 18×24 welcome sign. Type your RSVP or wedding-website link and the editor adds a scannable QR code.',
        'The printables PDF adds table numbers 1–20 plus Head Table and Sweetheart Table (5×7), 24 place cards, a fillable dinner menu card (4×9) and eight 8×10 signs: Unplugged Ceremony, Cards & Gifts, Guestbook, Find Your Seat, The Bar, Favors, In Loving Memory and Reserved. Type your names once in free Adobe Acrobat Reader and they fill every table number, menu and sign; guest names, menu courses and bar drinks are fillable too.',
        'How it compares: a popular minimalist suite on Etsy costs about $6.76 for just the invitation, details card and RSVP. This suite costs $5.99, edits in any browser and also includes the signs, table numbers, place cards and menu. All text is in English.'],
      get: ['Editable 5×7 invitation, 5×7 details card and 4×6 RSVP card (edit online, download PDF/PNG)', 'Phone invitation 1080×1920 for texting and email', 'Editable thank-you card (5×7) and welcome sign (18×24 poster)', 'QR code maker for your RSVP or wedding website link', 'Printables PDF: 22 table numbers (5×7), 24 place cards, menu card (4×9)', '8 signs (8×10): Unplugged, Cards & Gifts, Guestbook, Find Your Seat, Bar, Favors, In Loving Memory, Reserved', 'License key for watermark-free downloads; all text in English'],
      faq: [['Do I need Canva or Templett?', 'No. You edit the invitation suite in the Arttrip Editor, which runs in Chrome, Safari or Edge on a computer, tablet or phone. Nothing to install and no account to make.'],
        ['Can I add a QR code for RSVP?', 'Yes. Paste your RSVP form, wedding website or registry link in the editor’s Add tab and it places a QR code you can move and resize on the details card or invitation.'],
        ['What sizes are included?', 'Invitation 5×7, details card 5×7, RSVP 4×6, thank-you card 5×7, welcome sign 18×24, phone invitation 1080×1920, table numbers 5×7, place cards 3.5×2.25, menus 4×9 and signs 8×10. Print the 18×24 sign at Staples, Walgreens, Costco or any print shop.'],
        ['Can I change the fonts and colors?', 'Yes. Every word in the editor is editable, and you can pick other fonts, change the ink color or move any line. In the printables PDF you type your names once and they fill every table number, menu and sign.'],
        ['How do I get my files?', 'After checkout your receipt has the printables PDF and a license key. Open the editor link, click Download and enter the key once to save watermark-free files.'],
        ['Is this a physical product?', 'No. It is a digital download you print yourself or at a print shop. Nothing is shipped.']] },
    ko: { name: '미니멀 스크립트 웨딩 청첩장 세트 — 초대장·RSVP·안내 카드·웰컴 사인·테이블 번호·좌석 카드 (편집 가능)', short: '세련된 미니멀 필기체 웨딩 세트. 초대장·안내 카드·RSVP를 브라우저에서 바로 편집하고(캔바 필요 없음) RSVP용 QR 코드를 넣고, 모두 60가지 이상으로 구성돼요. 문구는 영어예요.',
      body: ['코튼 종이 질감 위에 우아한 필기체 이름, 넓은 자간의 대문자, 수채화 유칼립투스 모서리 장식을 더한 미니멀 웨딩 세트예요. 가든·도심·와이너리·해변 어떤 결혼식에도 어울리는 클래식한 타이포그래피 스타일이에요.',
        '아트트립 에디터에서 바로 편집해요. 글자를 눌러 이름·날짜·시간·장소·문구를 바꾸고 글꼴과 색도 바꾼 뒤 인쇄용 PDF나 PNG로 받아요. 5×7 초대장, 5×7 안내 카드, 4×6 RSVP 카드, 문자로 보내는 1080×1920 휴대폰 초대장, 5×7 감사 카드, 18×24 웰컴 사인이 들어 있어요. RSVP나 웨딩 사이트 주소를 넣으면 QR 코드도 만들어 줘요.',
        '인쇄물 PDF에는 테이블 번호 1–20과 헤드 테이블·스위트하트 테이블(5×7), 좌석 카드 24장, 메뉴 카드(4×9), 8×10 사인 8종(언플러그드, 카드·선물, 방명록, 좌석 안내, 바, 답례품, 추모, 예약석)이 있어요. 무료 어도비 리더에서 두 분 이름을 한 번 쓰면 테이블 번호·메뉴·사인에 모두 들어가요.',
        '엣시의 인기 미니멀 세트는 초대장·안내·RSVP 세 가지만으로 6.76달러 정도예요. 이 세트는 5.99달러에 브라우저에서 바로 편집되고 사인·테이블 번호·좌석 카드·메뉴까지 들어 있어요.'],
      get: ['편집되는 5×7 초대장, 5×7 안내 카드, 4×6 RSVP 카드 (온라인 편집, PDF·PNG)', '문자·메일용 휴대폰 초대장 1080×1920', '편집되는 감사 카드(5×7)와 웰컴 사인(18×24 포스터)', 'RSVP·웨딩 사이트용 QR 코드 만들기', '인쇄물 PDF: 테이블 번호 22장(5×7), 좌석 카드 24장, 메뉴 카드(4×9)', '8×10 사인 8종', '워터마크 없는 다운로드용 라이선스 키, 문구는 영어'],
      faq: [['캔바가 필요한가요?', '아니요. 크롬·사파리·엣지에서 열리는 아트트립 에디터로 편집해요. 설치나 회원가입이 필요 없어요.'],
        ['RSVP용 QR 코드를 넣을 수 있나요?', '네. 편집기 [추가] 탭에 RSVP·웨딩 사이트 주소를 넣으면 QR 코드가 들어가고, 위치와 크기를 바꿀 수 있어요.'],
        ['크기는 어떻게 되나요?', '초대장 5×7, 안내 카드 5×7, RSVP 4×6, 감사 카드 5×7, 웰컴 사인 18×24, 휴대폰 초대장 1080×1920, 테이블 번호 5×7, 좌석 카드 3.5×2.25, 메뉴 4×9, 사인 8×10이에요.'],
        ['글꼴과 색을 바꿀 수 있나요?', '네. 편집기의 모든 글자를 고칠 수 있고 글꼴·색·위치도 바꿀 수 있어요.'],
        ['파일은 어떻게 받나요?', '결제 후 영수증에서 인쇄물 PDF를 받고 라이선스 키를 확인하세요. 편집기 [다운로드] 창에 키를 한 번 넣으면 워터마크 없이 받을 수 있어요.'],
        ['실물 상품인가요?', '아니요. 직접 인쇄하는 디지털 파일이에요. 배송되는 것은 없어요.']] } },
  { slug: 'eucalyptus-arch-wedding-invitation-suite', kit: 'arch', img: '/p/eucalyptus-arch-wedding-invitation-suite-1.jpg', card: '/p/eucalyptus-arch-wedding-invitation-suite-1.jpg', gallery: ['/p/eucalyptus-arch-wedding-invitation-suite-2.jpg', '/p/eucalyptus-arch-wedding-invitation-suite-3.jpg', '/p/eucalyptus-arch-wedding-invitation-suite-4.jpg', '/p/eucalyptus-arch-wedding-invitation-suite-5.jpg'], price: 5.99, checkout: 'https://buy.polar.sh/polar_cl_BFSsFqdTpIrBsGCyR8AujykigKXTHwmPKhAS83i5Er7', cat: 'wedding',
    en: { name: 'Greenery Wedding Invitation Suite Template — Editable Eucalyptus Arch Invitation, RSVP, Details, Welcome Sign, Table Numbers & Signs', short: 'A watercolor eucalyptus arch greenery wedding suite: edit the invitation, details card and RSVP in your browser (no Canva), add a QR code for online RSVP, and get 60+ matching pieces in all.',
      body: ['A hand-painted watercolor eucalyptus and olive garland shaped into an arch, with elegant italic serif names and clean spaced lettering on a soft cotton-paper texture. Greenery is one of the best-selling wedding looks, and this arch frame suits a garden, barn, vineyard, forest or courthouse wedding with a sage, white or neutral palette.',
        'Edit it right in your web browser with the Arttrip Editor: click any text to change your names, date, time, venue and wording, change fonts and colors, move or resize the greenery, then download print-ready PDF or PNG files. The suite has a 5×7 invitation, a 5×7 details card, a 4×6 RSVP card with a song-request line, a 1080×1920 phone invitation, a 5×7 thank-you card and an 18×24 welcome sign. Paste your RSVP or wedding-website link and the editor adds a scannable QR code.',
        'The printables PDF adds eucalyptus arch table numbers 1–20 plus Head Table and Sweetheart Table (5×7), 24 place cards, a fillable dinner menu card (4×9) and eight 8×10 signs: Unplugged Ceremony, Cards & Gifts, Guestbook, Find Your Seat, The Bar, Favors, In Loving Memory and Reserved. Type your names once in free Adobe Acrobat Reader and they fill every table number, menu and sign.',
        'How it compares: the best-selling greenery wedding template on Etsy costs about $7, and popular wildflower wedding suites cost about $13.78–15. This suite costs $5.99, edits in any browser and includes the signs, table numbers, place cards and menu. All text is in English.'],
      get: ['Editable 5×7 invitation, 5×7 details card and 4×6 RSVP card (edit online, download PDF/PNG)', 'Phone invitation 1080×1920 for texting and email', 'Editable thank-you card (5×7) and welcome sign (18×24 poster)', 'QR code maker for your RSVP or wedding website link', 'Printables PDF: 22 eucalyptus table numbers (5×7), 24 place cards, menu card (4×9)', '8 signs (8×10): Unplugged, Cards & Gifts, Guestbook, Find Your Seat, Bar, Favors, In Loving Memory, Reserved', 'License key for watermark-free downloads; all text in English'],
      faq: [['Do I need Canva or Templett?', 'No. You edit the suite in the Arttrip Editor, which runs in Chrome, Safari or Edge on a computer, tablet or phone. Nothing to install and no account to make.'],
        ['Can I move or remove the greenery?', 'Yes. In the editor the watercolor eucalyptus arch is its own picture: drag it, resize it or delete it, and change the text color to match your wedding palette.'],
        ['Can I add a QR code for RSVP?', 'Yes. Paste your RSVP form, wedding website or registry link in the editor’s Add tab and it places a QR code you can move and resize.'],
        ['What sizes are included?', 'Invitation 5×7, details card 5×7, RSVP 4×6, thank-you card 5×7, welcome sign 18×24, phone invitation 1080×1920, table numbers 5×7, place cards 3.5×2.25, menu 4×9 and signs 8×10. Print the 18×24 sign at Staples, Walgreens, Costco or any print shop.'],
        ['How do I get my files?', 'After checkout your receipt has the printables PDF and a license key. Open the editor link, click Download and enter the key once to save watermark-free files.'],
        ['Is this a physical product?', 'No. It is a digital download you print yourself or at a print shop. Nothing is shipped.']] },
    ko: { name: '그리너리 웨딩 청첩장 세트 — 유칼립투스 아치 초대장·RSVP·안내 카드·웰컴 사인·테이블 번호·사인 (편집 가능)', short: '수채화 유칼립투스 아치 그리너리 웨딩 세트. 초대장·안내 카드·RSVP를 브라우저에서 바로 편집하고(캔바 필요 없음) RSVP용 QR 코드를 넣을 수 있어요. 모두 60가지 이상으로 구성돼요. 문구는 영어예요.',
      body: ['손으로 그린 수채화 유칼립투스·올리브 가지를 아치 모양으로 엮고, 우아한 이탤릭 세리프 이름과 깔끔한 대문자 글씨를 코튼 종이 질감 위에 얹은 웨딩 세트예요. 가장 많이 팔리는 그리너리 스타일로 가든·농장·와이너리·숲 결혼식에 잘 어울려요.',
        '아트트립 에디터에서 바로 편집해요. 글자를 눌러 이름·날짜·시간·장소·문구를 바꾸고, 그림 위치와 크기도 바꾼 뒤 인쇄용 PDF나 PNG로 받아요. 5×7 초대장, 5×7 안내 카드, 신청곡 칸이 있는 4×6 RSVP, 1080×1920 휴대폰 초대장, 5×7 감사 카드, 18×24 웰컴 사인이 들어 있고, RSVP 주소를 넣으면 QR 코드도 만들어 줘요.',
        '인쇄물 PDF에는 유칼립투스 아치 테이블 번호 1–20과 헤드·스위트하트 테이블(5×7), 좌석 카드 24장, 메뉴 카드(4×9), 8×10 사인 8종이 있어요. 무료 어도비 리더에서 두 분 이름을 한 번 쓰면 테이블 번호·메뉴·사인에 모두 들어가요.',
        '엣시에서 가장 잘 팔리는 그리너리 웨딩 템플릿은 7달러 정도이고, 인기 들꽃 웨딩 세트는 13.78–15달러 정도예요. 이 세트는 5.99달러에 브라우저에서 바로 편집되고 사인·테이블 번호·좌석 카드·메뉴까지 들어 있어요.'],
      get: ['편집되는 5×7 초대장, 5×7 안내 카드, 4×6 RSVP 카드 (온라인 편집, PDF·PNG)', '문자·메일용 휴대폰 초대장 1080×1920', '편집되는 감사 카드(5×7)와 웰컴 사인(18×24 포스터)', 'RSVP·웨딩 사이트용 QR 코드 만들기', '인쇄물 PDF: 유칼립투스 테이블 번호 22장(5×7), 좌석 카드 24장, 메뉴 카드(4×9)', '8×10 사인 8종', '워터마크 없는 다운로드용 라이선스 키, 문구는 영어'],
      faq: [['캔바가 필요한가요?', '아니요. 크롬·사파리·엣지에서 열리는 아트트립 에디터로 편집해요. 설치나 회원가입이 필요 없어요.'],
        ['그림을 옮기거나 지울 수 있나요?', '네. 편집기에서 유칼립투스 아치는 따로 된 그림이라 옮기거나 크기를 바꾸거나 지울 수 있고, 글자 색도 바꿀 수 있어요.'],
        ['RSVP용 QR 코드를 넣을 수 있나요?', '네. 편집기 [추가] 탭에 주소를 넣으면 QR 코드가 들어가요.'],
        ['크기는 어떻게 되나요?', '초대장 5×7, 안내 카드 5×7, RSVP 4×6, 감사 카드 5×7, 웰컴 사인 18×24, 휴대폰 초대장 1080×1920, 테이블 번호 5×7, 좌석 카드 3.5×2.25, 메뉴 4×9, 사인 8×10이에요.'],
        ['파일은 어떻게 받나요?', '결제 후 영수증에서 인쇄물 PDF를 받고 라이선스 키를 확인하세요. 편집기 [다운로드] 창에 키를 한 번 넣으면 워터마크 없이 받을 수 있어요.'],
        ['실물 상품인가요?', '아니요. 직접 인쇄하는 디지털 파일이에요. 배송되는 것은 없어요.']] } },
  { slug: 'baby-in-bloom-baby-shower-invitation-kit', kit: 'bloom', img: '/p/baby-in-bloom-baby-shower-invitation-kit-1.jpg', card: '/p/baby-in-bloom-baby-shower-invitation-kit-1.jpg', gallery: ['/p/baby-in-bloom-baby-shower-invitation-kit-2.jpg', '/p/baby-in-bloom-baby-shower-invitation-kit-3.jpg', '/p/baby-in-bloom-baby-shower-invitation-kit-4.jpg', '/p/baby-in-bloom-baby-shower-invitation-kit-5.jpg'], price: 6.99, checkout: 'https://buy.polar.sh/polar_cl_qh9Ae2yEBeLHguMfjRBusGlr65J6w2ujPXH7q3KDGzo', cat: 'babyshower',
    en: { name: 'Baby in Bloom Baby Shower Invitation Template Bundle — Editable Wildflower Invitation, Games, Diaper Raffle, Books for Baby, Welcome Sign & Decor', short: 'A watercolor wildflower “Baby in Bloom” baby shower bundle: edit the invitation, inserts, thank-you card and welcome sign in your browser (no Canva), then print games and party decor.',
      body: ['Soft watercolor wildflowers — white daisies, blush cosmos, chamomile and buttercups — frame elegant script lettering for a spring or summer “Baby in Bloom” shower. The look is one of the best-selling baby shower themes for girls and gender-neutral showers.',
        'Edit it in your web browser with the Arttrip Editor: click any text to change the mom-to-be’s name, date, time, place and registry, move or resize the flowers, then download print-ready PDF or PNG files. You get a 5×7 invitation, 4×6 Books for Baby and Diaper Raffle insert cards, a 1080×1920 phone invitation to text, a 5×7 thank-you card and an 18×24 welcome sign.',
        'The printables PDF adds 20 cupcake toppers, 9 favor tags, 8 water bottle labels, 4 food tent cards, baby bingo, baby predictions, advice for parents, wishes for baby, 10 diaper raffle tickets, a guess-how-many sign with slips and a 16-pennant BABY IN BLOOM banner. Type the mom-to-be’s name once in free Adobe Acrobat Reader and it fills every tag and bottle label.',
        'How it compares: popular Baby in Bloom bundles on Etsy cost about $8.68–$24 and often need Canva or Corjl. This kit costs $6.99, edits in any browser, and includes the games and party decor. All text is in English.'],
      get: ['Editable 5×7 invitation and 4×6 Books for Baby + Diaper Raffle inserts (edit online, download PDF/PNG)', 'Phone invitation 1080×1920 for texting', 'Editable 5×7 thank-you card and 18×24 welcome sign', 'Games: baby bingo, predictions, advice for parents, wishes for baby, diaper raffle tickets, guess how many', 'Decor: 20 cupcake toppers, 9 favor tags, 8 water bottle labels, 4 food tents, BABY IN BLOOM banner', 'QR code maker for your registry link', 'License key for watermark-free downloads; all text in English'],
      faq: [['Do I need Canva or Corjl?', 'No. Everything is edited in the Arttrip Editor, which runs in Chrome, Safari or Edge on a computer, tablet or phone. Nothing to install and no account to make.'],
        ['Can I change the wording and colors?', 'Yes. Every word is editable, and you can pick other fonts, change the text colors, and move, resize or remove the flowers.'],
        ['Can I add a QR code for the registry?', 'Yes. Paste your registry link in the editor’s Add tab and it places a QR code you can move and resize.'],
        ['What sizes are included?', 'Invitation 5×7, inserts 4×6, thank-you card 5×7, welcome sign 18×24, phone invitation 1080×1920, cupcake toppers 1.8 in, water bottle labels 8.25×2 in, game sheets 5.5×8.5 (two per Letter page). Print the 18×24 sign at Staples, Walgreens, Costco or any print shop.'],
        ['How do I get my files?', 'After checkout your receipt has the printables PDF and a license key. Open the editor link, click Download and enter the key once to save watermark-free files.'],
        ['Is this a physical product?', 'No. It is a digital download you print yourself or at a print shop. Nothing is shipped.']] },
    ko: { name: '베이비 인 블룸 베이비샤워 초대장 템플릿 세트 — 들꽃 초대장·게임·기저귀 추첨·책 선물 카드·웰컴 사인·장식 (편집 가능)', short: '수채화 들꽃 "베이비 인 블룸" 베이비샤워 세트. 초대장·안내 카드·감사 카드·웰컴 사인을 브라우저에서 바로 편집하고(캔바 필요 없음), 게임과 파티 장식을 인쇄해요. 문구는 영어예요.',
      body: ['하얀 데이지, 연분홍 코스모스, 캐모마일, 미나리아재비를 수채화로 그려 우아한 필기체 글씨를 감쌌어요. 봄·여름 "베이비 인 블룸" 베이비샤워 테마로, 여아·성별 무관 샤워에서 가장 잘 팔리는 스타일이에요.',
        '아트트립 에디터에서 글자를 눌러 예비 엄마 이름·날짜·시간·장소·선물 목록을 바꾸고, 꽃 그림을 옮기거나 크기를 바꾼 뒤 인쇄용 PDF·PNG로 받아요. 5×7 초대장, 4×6 책 선물·기저귀 추첨 안내 카드, 문자용 1080×1920 휴대폰 초대장, 5×7 감사 카드, 18×24 웰컴 사인이 들어 있어요.',
        '인쇄물 PDF에는 컵케이크 토퍼 20개, 선물 태그 9개, 물병 라벨 8개, 음식 텐트 카드 4개, 베이비 빙고, 아기 예측, 부모에게 주는 조언, 아기에게 보내는 소원, 기저귀 추첨권 10장, 개수 맞히기 사인과 응모지, BABY IN BLOOM 배너 16장이 있어요. 무료 어도비 리더에서 예비 엄마 이름을 한 번 쓰면 모든 태그와 물병 라벨에 들어가요.',
        '엣시의 인기 베이비 인 블룸 세트는 8.68–24달러이고 캔바나 Corjl이 필요한 경우가 많아요. 이 세트는 6.99달러에 브라우저에서 바로 편집되고 게임과 파티 장식까지 들어 있어요.'],
      get: ['편집되는 5×7 초대장과 4×6 책 선물·기저귀 추첨 안내 카드 (온라인 편집, PDF·PNG)', '문자용 휴대폰 초대장 1080×1920', '편집되는 5×7 감사 카드와 18×24 웰컴 사인', '게임: 빙고, 아기 예측, 부모 조언, 아기 소원, 기저귀 추첨권, 개수 맞히기', '장식: 컵케이크 토퍼 20개, 선물 태그 9개, 물병 라벨 8개, 음식 텐트 4개, BABY IN BLOOM 배너', '선물 목록용 QR 코드 만들기', '워터마크 없는 다운로드용 라이선스 키, 문구는 영어'],
      faq: [['캔바가 필요한가요?', '아니요. 크롬·사파리·엣지에서 열리는 아트트립 에디터로 편집해요. 설치나 회원가입이 필요 없어요.'],
        ['문구와 색을 바꿀 수 있나요?', '네. 모든 글자를 고칠 수 있고 글꼴·색도 바꾸고, 꽃 그림을 옮기거나 지울 수 있어요.'],
        ['크기는 어떻게 되나요?', '초대장 5×7, 안내 카드 4×6, 감사 카드 5×7, 웰컴 사인 18×24, 휴대폰 초대장 1080×1920, 토퍼 1.8인치, 물병 라벨 8.25×2인치, 게임지 5.5×8.5(레터 한 장에 2개)예요.'],
        ['선물 목록용 QR 코드를 넣을 수 있나요?', '네. 편집기 [추가] 탭에 선물 목록 주소를 넣으면 QR 코드가 들어가요.'],
        ['파일은 어떻게 받나요?', '결제 후 영수증에서 인쇄물 PDF를 받고 라이선스 키를 확인하세요. 편집기 [다운로드] 창에 키를 한 번 넣으면 워터마크 없이 받을 수 있어요.'],
        ['실물 상품인가요?', '아니요. 직접 인쇄하는 디지털 파일이에요. 배송되는 것은 없어요.']] } },
  { slug: 'we-can-bearly-wait-baby-shower-invitation-kit', kit: 'bear', img: '/p/we-can-bearly-wait-baby-shower-invitation-kit-1.jpg', card: '/p/we-can-bearly-wait-baby-shower-invitation-kit-1.jpg', gallery: ['/p/we-can-bearly-wait-baby-shower-invitation-kit-2.jpg', '/p/we-can-bearly-wait-baby-shower-invitation-kit-3.jpg', '/p/we-can-bearly-wait-baby-shower-invitation-kit-4.jpg', '/p/we-can-bearly-wait-baby-shower-invitation-kit-5.jpg'], price: 6.99, checkout: 'https://buy.polar.sh/polar_cl_lZuvFhmIDf2DQWSxrGRENOp56NOW8uFlkCjrM3NAUlS', cat: 'babyshower',
    en: { name: 'We Can Bearly Wait Baby Shower Invitation Template Bundle — Editable Teddy Bear Invitation, Games, Diaper Raffle, Books for Baby, Welcome Sign & Decor', short: 'A watercolor teddy bear “We can bearly wait” baby shower bundle in tan, cream and sage: edit the invitation, inserts, thank-you card and welcome sign in your browser (no Canva), then print games and party decor.',
      body: ['A sweet watercolor teddy bear with cream, tan and sage balloons, a bear asleep on the moon and a bear in a gingham-lined basket — the gender-neutral “We can bearly wait” theme that is one of the top-selling baby shower looks.',
        'Edit it in your web browser with the Arttrip Editor: click any text to change the mom-to-be’s name, date, time, place and registry, move or resize the bears, then download print-ready PDF or PNG files. You get a 5×7 invitation, 4×6 Books for Baby and Diaper Raffle insert cards, a 1080×1920 phone invitation to text, a 5×7 thank-you card and an 18×24 welcome sign.',
        'The printables PDF adds 20 cupcake toppers, 9 favor tags, 8 water bottle labels, 4 food tent cards, baby bingo, baby predictions, advice for parents, wishes for baby, 10 diaper raffle tickets, a guess-how-many sign with slips and an OH BABY banner. Type the mom-to-be’s name once in free Adobe Acrobat Reader and it fills every tag and bottle label.',
        'How it compares: popular teddy bear shower bundles on Etsy cost up to about $24.80, and a single invitation alone is about $3.80. This kit costs $6.99, edits in any browser, and includes the games and party decor. All text is in English.'],
      get: ['Editable 5×7 invitation and 4×6 Books for Baby + Diaper Raffle inserts (edit online, download PDF/PNG)', 'Phone invitation 1080×1920 for texting', 'Editable 5×7 thank-you card and 18×24 welcome sign', 'Games: baby bingo, predictions, advice for parents, wishes for baby, diaper raffle tickets, guess how many', 'Decor: 20 cupcake toppers, 9 favor tags, 8 water bottle labels, 4 food tents, OH BABY banner', 'QR code maker for your registry link', 'License key for watermark-free downloads; all text in English'],
      faq: [['Do I need Canva or Corjl?', 'No. Everything is edited in the Arttrip Editor, which runs in Chrome, Safari or Edge on a computer, tablet or phone. Nothing to install and no account to make.'],
        ['Is it gender neutral?', 'Yes. The tan, cream and sage palette works for a boy, a girl or a surprise, and you can change the text colors in the editor.'],
        ['Can I add a QR code for the registry?', 'Yes. Paste your registry link in the editor’s Add tab and it places a QR code you can move and resize.'],
        ['What sizes are included?', 'Invitation 5×7, inserts 4×6, thank-you card 5×7, welcome sign 18×24, phone invitation 1080×1920, cupcake toppers 1.8 in, water bottle labels 8.25×2 in, game sheets 5.5×8.5 (two per Letter page). Print the 18×24 sign at Staples, Walgreens, Costco or any print shop.'],
        ['How do I get my files?', 'After checkout your receipt has the printables PDF and a license key. Open the editor link, click Download and enter the key once to save watermark-free files.'],
        ['Is this a physical product?', 'No. It is a digital download you print yourself or at a print shop. Nothing is shipped.']] },
    ko: { name: '곰돌이 베이비샤워 초대장 템플릿 세트 (We Can Bearly Wait) — 테디베어 초대장·게임·기저귀 추첨·책 선물 카드·웰컴 사인·장식 (편집 가능)', short: '탄·크림·세이지 색의 수채화 테디베어 베이비샤워 세트. 초대장·안내 카드·감사 카드·웰컴 사인을 브라우저에서 바로 편집하고(캔바 필요 없음), 게임과 파티 장식을 인쇄해요. 문구는 영어예요.',
      body: ['크림·탄·세이지 풍선을 든 곰돌이, 달 위에서 자는 곰돌이, 깅엄 바구니 속 곰돌이를 수채화로 그렸어요. 성별 무관 "We can bearly wait" 테마로 가장 잘 팔리는 베이비샤워 스타일이에요.',
        '아트트립 에디터에서 글자를 눌러 예비 엄마 이름·날짜·시간·장소·선물 목록을 바꾸고, 그림을 옮기거나 크기를 바꾼 뒤 인쇄용 PDF·PNG로 받아요. 5×7 초대장, 4×6 책 선물·기저귀 추첨 안내 카드, 문자용 1080×1920 휴대폰 초대장, 5×7 감사 카드, 18×24 웰컴 사인이 들어 있어요.',
        '인쇄물 PDF에는 컵케이크 토퍼 20개, 선물 태그 9개, 물병 라벨 8개, 음식 텐트 카드 4개, 베이비 빙고, 아기 예측, 부모 조언, 아기 소원, 기저귀 추첨권 10장, 개수 맞히기 사인과 응모지, OH BABY 배너가 있어요. 무료 어도비 리더에서 예비 엄마 이름을 한 번 쓰면 모든 태그와 물병 라벨에 들어가요.',
        '엣시의 인기 곰돌이 베이비샤워 세트는 최대 24.80달러, 초대장 한 장만도 3.80달러 정도예요. 이 세트는 6.99달러에 브라우저에서 바로 편집되고 게임과 파티 장식까지 들어 있어요.'],
      get: ['편집되는 5×7 초대장과 4×6 책 선물·기저귀 추첨 안내 카드 (온라인 편집, PDF·PNG)', '문자용 휴대폰 초대장 1080×1920', '편집되는 5×7 감사 카드와 18×24 웰컴 사인', '게임: 빙고, 아기 예측, 부모 조언, 아기 소원, 기저귀 추첨권, 개수 맞히기', '장식: 컵케이크 토퍼 20개, 선물 태그 9개, 물병 라벨 8개, 음식 텐트 4개, OH BABY 배너', '선물 목록용 QR 코드 만들기', '워터마크 없는 다운로드용 라이선스 키, 문구는 영어'],
      faq: [['캔바가 필요한가요?', '아니요. 크롬·사파리·엣지에서 열리는 아트트립 에디터로 편집해요. 설치나 회원가입이 필요 없어요.'],
        ['성별 무관으로 쓸 수 있나요?', '네. 탄·크림·세이지 색이라 아들·딸·서프라이즈 모두 어울리고, 편집기에서 글자 색도 바꿀 수 있어요.'],
        ['크기는 어떻게 되나요?', '초대장 5×7, 안내 카드 4×6, 감사 카드 5×7, 웰컴 사인 18×24, 휴대폰 초대장 1080×1920, 토퍼 1.8인치, 물병 라벨 8.25×2인치, 게임지 5.5×8.5(레터 한 장에 2개)예요.'],
        ['선물 목록용 QR 코드를 넣을 수 있나요?', '네. 편집기 [추가] 탭에 선물 목록 주소를 넣으면 QR 코드가 들어가요.'],
        ['파일은 어떻게 받나요?', '결제 후 영수증에서 인쇄물 PDF를 받고 라이선스 키를 확인하세요. 편집기 [다운로드] 창에 키를 한 번 넣으면 워터마크 없이 받을 수 있어요.'],
        ['실물 상품인가요?', '아니요. 직접 인쇄하는 디지털 파일이에요. 배송되는 것은 없어요.']] } },
  { slug: 'christmas-party-games-bundle-printable', img: '/p/christmas-party-games-bundle-printable-1.jpg', card: '/p/christmas-party-games-bundle-printable-1.jpg', gallery: ['/p/christmas-party-games-bundle-printable-2.jpg', '/p/christmas-party-games-bundle-printable-3.jpg', '/p/christmas-party-games-bundle-printable-4.jpg', '/p/christmas-party-games-bundle-printable-5.jpg'], price: 3.99, checkout: 'https://buy.polar.sh/polar_cl_mncNsLrKkKuTQiRYCZrdSrZAOMQlPBm3WQVUr2J6pFp', cat: 'holiday',
    en: { name: 'Christmas Party Games Bundle — 60 Printable Christmas Game Pages for Adults, Kids & Family with Answer Keys', short: '60 printable Christmas game pages: trivia, bingo (30 cards), word searches, scrambles, Survey Says, charades, Draw It!, Left-Right gift game, white elephant and more. Watercolor design, answer keys, US Letter.',
      body: ['A full evening of Christmas fun in one instant download: 60 printable game pages (more than 50 different games) for family gatherings, office holiday parties, classrooms, church groups and Christmas Eve at home. Inside you will find 10 rounds of Christmas trivia (general, Santa & reindeer, Christmas around the world, food, winter and two easy rounds for kids), 3 word scrambles, 5 word searches, Finish the Carol, Name That Carol and Guess the Christmas Movie.',
        'For a big group there are 30 different Christmas bingo cards (6 full-page plus 24 bonus half-page cards) with caller cards, two Christmas Survey Says host pages, a Christmas quiz board, 24 charades cards, 24 Draw It! cards, 1-minute challenges, the Left-Right gift passing story, white elephant rules with number cards, a Christmas dice gift game and Truth or Dare cards. Quieter games include Would You Rather (grown-ups, kids and family editions), Who\'s Most Likely To, This or That, Never Have I Ever, a categories game, a letter-to-Santa fill-in story, scavenger hunts and Draw Santa Blindfolded.',
        'Every page is framed with watercolor pine, holly and ornaments, with clear, easy-to-read text. Answer keys for all trivia, scrambles, carols, movies and word searches are at the back for the host. All games are family-friendly with no drinking games. Print at home on US Letter (A4 prints fine with "fit to page") as many times as you need.'],
      get: ['60 game pages (50+ different games) + 24 bonus bingo cards, 81-page PDF', '10 trivia rounds + 30 bingo cards with caller sheet', 'Answer keys for every quiz, scramble and word search', 'Watercolor Christmas design · US Letter (A4 friendly)'],
      faq: [['Which games are included?', 'Christmas trivia (10 rounds), Christmas word scramble (3), word search (5), Finish the Carol (2), Name That Carol, Would You Rather (3), Who\'s Most Likely To (2), This or That (2), Never Have I Ever, Christmas Categories (2), Christmas bingo (30 cards + caller cards), fill-in stories (2), Draw Santa Blindfolded, charades, Draw It!, 1-minute challenges, scavenger hunts (2), How Many Words, Christmas ABC, Memory Tray, Left-Right gift game, Survey Says (2), Guess the Movie, Name the Reindeer, tic-tac-toe, white elephant, dice game, Truth or Dare, a quiz board and Hangman.'],
        ['Are these games good for adults and for kids?', 'Yes. There are games for grown-ups (Survey Says, Most Likely To, white elephant), games for mixed family groups (bingo, charades, Left-Right) and easier ones for kids (kids\' trivia, Christmas ABC, tic-tac-toe, word searches). There are no drinking games.'],
        ['Can I use them for an office Christmas party?', 'Yes. Who\'s Most Likely To (party edition), Survey Says, the quiz board, the white elephant exchange and the 1-minute challenges are made for work parties. You can also share a page on screen for a Zoom or Teams party.'],
        ['How many people can play?', 'As many as you like. Print one sheet per player or per team. Bingo has 30 different cards, enough for a big party.'],
        ['Is there an answer key?', 'Yes. Answer keys for every trivia round, scramble, carol, movie, reindeer, quiz board question and word search are on the last pages of the PDF.'],
        ['What size is it? Can I print on A4?', 'Pages are US Letter (8.5 × 11 in). On A4 paper choose "Fit" or "Shrink to fit" in the print dialog and everything prints correctly.'],
        ['Is this a physical product?', 'No. It is an instant digital download: one 81-page PDF that you print at home or at a print shop.'],
        ['Can I use it in my classroom or church group?', 'Yes. You may print as many copies as you need for your own family, party, classroom or group. Please don\'t share or resell the file.']] },
    ko: { name: '크리스마스 파티 게임 모음 — 인쇄용 크리스마스 게임 60쪽 (정답지 포함, 영어)', short: '크리스마스 퀴즈, 빙고 카드 30장, 단어 찾기, 단어 섞기, 설문 맞히기, 몸으로 말해요, 그림 퀴즈, 선물 돌리기 게임 등 게임 60쪽(50종 이상). 수채화 디자인, 정답지, 레터 크기. 내용은 영어예요.',
      body: ['가족 모임, 회사 송년회, 교실, 교회 모임, 크리스마스이브에 바로 쓰는 인쇄용 파티 게임 60쪽(50종 이상)이에요. 크리스마스 퀴즈 10라운드(일반, 산타와 루돌프, 세계의 크리스마스, 음식, 겨울, 아이용 2라운드), 단어 섞기 3종, 단어 찾기 5종, 캐럴 가사 잇기, 캐럴 맞히기, 크리스마스 영화 맞히기가 들어 있어요.',
        '여럿이 함께하는 게임으로는 서로 다른 빙고 카드 30장(전면 6장 + 보너스 24장)과 부르는 카드, 설문 맞히기 진행자용 2장, 크리스마스 퀴즈 보드, 몸으로 말해요 카드 24장, 그림 퀴즈 카드 24장, 1분 도전 게임, 왼쪽·오른쪽 선물 돌리기 이야기, 화이트 엘리펀트 선물 교환 규칙과 번호 카드, 주사위 선물 게임, 진실 혹은 도전 카드가 있어요. 조용히 하는 게임으로 Would You Rather(어른·아이·가족판), 가장 ~할 것 같은 사람, This or That, Never Have I Ever, 카테고리 게임, 산타에게 보내는 편지 빈칸 채우기, 보물찾기, 눈 감고 산타 그리기도 있어요.',
        '모든 페이지에 수채화 소나무·호랑가시나무·오너먼트 테두리가 있고 글씨가 크고 읽기 쉬워요. 퀴즈, 단어 섞기, 캐럴, 영화, 단어 찾기 정답지는 파일 뒤쪽에 있어요. 술 마시기 게임은 없어요. 게임 내용은 영어예요.'],
      get: ['게임 60쪽(50종 이상) + 보너스 빙고 카드 24장, 81쪽 PDF', '퀴즈 10라운드 + 빙고 카드 30장과 부르는 카드', '퀴즈·단어 섞기·단어 찾기 정답지', '수채화 크리스마스 디자인 · 레터 크기 (A4도 인쇄 가능)', '내용 언어: 영어'],
      faq: [['내용이 한국어인가요?', '아니요. 게임 내용은 모두 영어예요. 영어 수업, 국제학교, 외국인 친구들과의 파티에 좋아요.'],
        ['어떤 게임이 들어 있나요?', '크리스마스 퀴즈 10라운드, 단어 섞기 3종, 단어 찾기 5종, 캐럴 가사 잇기 2종, 캐럴 맞히기, Would You Rather 3종, 가장 ~할 것 같은 사람 2종, This or That 2종, Never Have I Ever, 카테고리 2종, 빙고 카드 30장, 빈칸 채우기 이야기 2종, 눈 감고 산타 그리기, 몸으로 말해요, 그림 퀴즈, 1분 도전, 보물찾기 2종, 단어 만들기, 크리스마스 ABC, 기억력 쟁반 게임, 선물 돌리기, 설문 맞히기 2종, 영화 맞히기, 루돌프 이름 맞히기, 틱택토, 화이트 엘리펀트, 주사위 게임, 진실 혹은 도전, 퀴즈 보드, 행맨이에요.'],
        ['A4 용지에 인쇄해도 되나요?', '네. 페이지는 미국 레터 크기예요. A4에 인쇄할 때는 인쇄 창에서 "용지에 맞춤"을 고르면 돼요.'],
        ['정답지가 있나요?', '네. 퀴즈, 단어 섞기, 캐럴, 영화, 퀴즈 보드, 단어 찾기 정답이 파일 마지막 쪽에 있어요.'],
        ['실물이 배송되나요?', '아니요. 바로 받는 디지털 파일이에요. 81쪽 PDF 1개를 집이나 인쇄소에서 인쇄하면 돼요.'],
        ['교실에서 써도 되나요?', '네. 내 가족, 파티, 교실에 필요한 만큼 인쇄할 수 있어요. 파일 공유나 재판매는 안 돼요.']] } },
  { slug: 'sage-greenery-baby-shower-games-bundle-printable', img: '/p/sage-greenery-baby-shower-games-bundle-printable-1.jpg', card: '/p/sage-greenery-baby-shower-games-bundle-printable-1.jpg', gallery: ['/p/sage-greenery-baby-shower-games-bundle-printable-2.jpg', '/p/sage-greenery-baby-shower-games-bundle-printable-3.jpg', '/p/sage-greenery-baby-shower-games-bundle-printable-4.jpg', '/p/sage-greenery-baby-shower-games-bundle-printable-5.jpg'], price: 3.99, checkout: 'https://buy.polar.sh/polar_cl_EPiAQwaP3LlGn1dAp2QPVuBGYRx2lVgMw8nxq3kjI5g', cat: 'babyshower',
    en: { name: 'Baby Shower Games Bundle — 44 Printable Sage Greenery Baby Shower Games & Cards, 5x7, with Answer Keys', short: '44 printable baby shower games & cards in sage green watercolor: baby bingo, predictions, advice for parents, How Well Do You Know Mom, Mommy or Daddy, word search, Guess the Price and more. Type mom\'s name once, 5x7.',
      body: ['Everything for a relaxed, fun baby shower in one download: 44 printable baby shower games and cards in a soft sage green eucalyptus and blush watercolor design. Type the mom-to-be\'s name once on the first page and it fills in at the bottom of every card and in How Well Do You Know (her name) and the Mom\'s Name Race. Works in free Adobe Acrobat Reader or Chrome / Edge on a computer. No Canva account needed.',
        'Inside: baby bingo (one blank card plus three pre-filled gift cards), baby predictions, advice for the parents, wishes for baby, baby\'s firsts, late-night diaper notes, baby name ideas, books for baby, How Well Do You Know Mom, Mommy or Daddy, Would She Rather, This or That, two baby word scrambles, two word searches, baby trivia, baby animal trivia, baby animal match, finish the nursery rhyme, old wives\' tales, baby riddles, Over or Under, Guess the Price, guess the baby food, What\'s in Your Phone, What\'s in Your Purse, Find the Guest Who, Baby ABC, Draw the Baby, Mom\'s Name Race, Don\'t Say Baby and belly-measure signs, guess-how-many slips, a fill-in story, milestone match, guess the baby photo, baby Draw It!, baby charades, a categories game and diaper raffle tickets.',
        'Each game is a 5x7 card, printed two per US Letter sheet with cut lines. You get two PDFs: one with two different games per sheet (to see everything), and one with the same game twice per sheet, so one sheet covers two guests when you print for a crowd. Answer keys for the scrambles, word searches, trivia, matches, nursery rhymes and riddles are at the back. The neutral sage design works for a boy, girl or surprise baby shower, a sip and see or a sprinkle.'],
      get: ['44 baby shower games & cards, 5×7 (2 per Letter sheet)', '2 PDFs: mixed sheets + same card twice for printing many', 'Type mom-to-be\'s name once — fills the bottom of every card', 'Answer keys for scrambles, word searches, trivia & matches', 'Gender-neutral sage greenery watercolor design'],
      faq: [['Which baby shower games are included?', 'Baby bingo (blank + 3 pre-filled), predictions, advice for parents, wishes for baby, baby\'s firsts, late-night diapers, name ideas, books for baby, How Well Do You Know Mom, Mommy or Daddy, Would She Rather, This or That, word scrambles (2), word searches (2), baby trivia, baby animal trivia, baby animal match, nursery rhymes, old wives\' tales, riddles, Over or Under, Guess the Price, guess the baby food, What\'s in Your Phone, What\'s in Your Purse, Find the Guest Who, Baby ABC, Draw the Baby, Mom\'s Name Race, Don\'t Say Baby, belly measure, guess how many, fill-in story, milestone match, baby photo match, Draw It!, charades, categories and diaper raffle tickets.'],
        ['How do I add the mom-to-be\'s name?', 'Open the PDF in free Adobe Acrobat Reader or your web browser and type her name in the box on the first page. It appears at the bottom of every card and in the two name games. On iPhone, Mac Preview or Safari the name may not copy to every card, so use Adobe Reader or Chrome / Edge on a computer.'],
        ['Is it for a boy or a girl baby shower?', 'Both. The sage green and soft blush watercolor is gender-neutral, so it suits a boy, girl, twins or a gender surprise shower.'],
        ['What size are the cards?', 'Each game is 5 × 7 inches, printed two per US Letter sheet (landscape). Cut on the dashed lines. On A4 choose "Fit" when printing.'],
        ['How many guests can play?', 'As many as you like. Use the "same card twice" PDF: each sheet holds two copies of one game, so print one sheet for every two guests for each game you play.'],
        ['Is there an answer key?', 'Yes. Answers for the scrambles, word searches, trivia, matching games, nursery rhymes and riddles are on the last two pages.'],
        ['Is this a physical product?', 'No. It is an instant digital download: two PDFs (25 and 47 pages) that you print at home or at a print shop.']] },
    ko: { name: '베이비샤워 게임 모음 — 인쇄용 세이지 그린 베이비샤워 게임·카드 44종, 5×7 (정답지 포함, 영어)', short: '세이지 그린 수채화 베이비샤워 게임 44종: 베이비 빙고, 아기 예측, 부모 조언, 예비 엄마를 얼마나 알까요, 엄마 아빠 중 누구, 단어 찾기 등. 엄마 이름 한 번만 입력, 5×7. 내용은 영어예요.',
      body: ['베이비샤워에 필요한 게임을 한 번에 받아요. 세이지 그린 유칼립투스와 은은한 분홍 꽃 수채화 디자인의 인쇄용 게임·카드 44종이에요. 첫 페이지에 예비 엄마 이름을 한 번만 입력하면 모든 카드 아래쪽과 이름 게임 2종에 자동으로 들어가요. 무료 Adobe Acrobat Reader나 컴퓨터의 크롬·엣지에서 쓰면 돼요. 캔바 계정이 필요 없어요.',
        '베이비 빙고(빈 카드 1장 + 선물이 적힌 카드 3장), 아기 예측, 부모에게 주는 조언, 아기에게 바라는 것, 아기의 첫 순간, 새벽 기저귀 응원 메모, 아기 이름 추천, 아기에게 주는 책, 예비 엄마를 얼마나 알까요, 엄마 아빠 중 누구, 엄마라면 뭘 고를까, This or That, 단어 섞기 2종, 단어 찾기 2종, 아기 상식 퀴즈, 아기 동물 퀴즈, 아기 동물 짝 맞추기, 동요 잇기, 옛날 속설, 아기 수수께끼, 많다/적다 맞히기, 가격 맞히기, 이유식 맞히기, 휴대폰 속 찾기, 가방 속 찾기, 이런 손님 찾기, 아기 ABC, 아기 얼굴 그리기, 엄마 이름 레이스, "아기" 말하지 않기·배 둘레 맞히기 안내판, 개수 맞히기 쪽지, 빈칸 채우기 이야기, 성장 단계 짝 맞추기, 아기 사진 맞히기, 그림 퀴즈, 몸으로 말해요, 카테고리 게임, 기저귀 추첨권이 들어 있어요.',
        '게임마다 5×7인치 카드이고 미국 레터 용지 한 장에 두 장씩 자르는 선과 함께 인쇄돼요. 서로 다른 게임 2장이 들어간 PDF와, 같은 게임 2장이 들어간 PDF(손님이 많을 때 한 장으로 2명분)를 함께 드려요. 단어 섞기, 단어 찾기, 퀴즈, 짝 맞추기, 동요, 수수께끼 정답지는 뒤쪽에 있어요. 성별 상관없이 쓰기 좋은 디자인이에요. 게임 내용은 영어예요.'],
      get: ['베이비샤워 게임·카드 44종, 5×7 (레터 1장에 2장)', 'PDF 2개: 서로 다른 게임판 + 같은 게임 2장판', '예비 엄마 이름 한 번 입력 → 모든 카드 아래쪽에 자동 입력', '단어 섞기·단어 찾기·퀴즈·짝 맞추기 정답지', '성별 무관 세이지 그린 수채화 디자인', '내용 언어: 영어'],
      faq: [['내용이 한국어인가요?', '아니요. 게임 내용은 모두 영어예요.'],
        ['엄마 이름은 어떻게 넣나요?', '무료 Adobe Acrobat Reader나 웹 브라우저로 PDF를 열고 첫 페이지 칸에 이름을 입력하면 모든 카드 아래쪽과 이름 게임 2종에 한 번에 들어가요. 아이폰, 맥 미리보기, 사파리에서는 일부 카드에 안 들어갈 수 있으니 Adobe Reader나 컴퓨터의 크롬·엣지를 쓰세요.'],
        ['아들·딸 베이비샤워 모두 쓸 수 있나요?', '네. 세이지 그린과 연분홍 수채화라 아들, 딸, 쌍둥이, 성별 공개 파티 모두 어울려요.'],
        ['카드 크기는요?', '게임마다 5×7인치이고 레터 용지(가로) 한 장에 두 장씩 인쇄돼요. A4에서는 인쇄할 때 "용지에 맞춤"을 고르세요.'],
        ['정답지가 있나요?', '네. 단어 섞기, 단어 찾기, 퀴즈, 짝 맞추기, 동요, 수수께끼 정답이 마지막 두 쪽에 있어요.'],
        ['실물이 배송되나요?', '아니요. 바로 받는 디지털 파일이에요. PDF 2개(25쪽, 47쪽)를 집이나 인쇄소에서 인쇄하면 돼요.']] } },
  { slug: 'woodland-birthday-party-set', img: '/p/woodland-birthday-party-set.jpg', imgKo: '/p/woodland-birthday-party-set-ko.jpg', card: '/p/woodland-birthday-party-set-card.jpg', cardKo: '/p/woodland-birthday-party-set-ko-card.jpg', gallery: ['/p/woodland-birthday-party-set-inside.jpg', '/p/woodland-birthday-party-set-personalize.jpg'], price: 7.79, checkout: 'POLAR_PARTY_WOODLAND', cat: 'party',
    en: { name: 'Woodland Animals Birthday Party Bundle — Editable Invitation, Banner, Cupcake Toppers & Signs (Printable)', short: 'A fox, bear, bunny and penguin party kit: invitation, evite, banner, toppers, tags, labels and signs. Type the details once and every piece updates. No Canva, no account.',
      body: ['A complete woodland friends birthday party set in soft cream, orange, sage green and violet: two invitation designs, a phone evite, a thank-you card, a welcome sign, a HAPPY BIRTHDAY pennant banner, a name banner, cupcake toppers, favor tags, water bottle labels and food tent cards.',
        'Open the personalizer file in any web browser, type the child\'s name, age, date, time, place and RSVP once, and every piece fills in at the same time. Download one print-ready PDF (US Letter or A4) plus JPG invitations for texting. It works offline, so you never need Canva, an app or an account.',
        'Prefer handwriting? Fill-in PDFs with blank lines are included for US Letter and A4. All text in the files is English.'],
      get: ['Personalizer (HTML, opens in any browser): type once, all 11 designs (20+ printable pieces) update', '5×7 invitation in 2 designs + 1080×1920 evite (JPG) + 4×6 thank-you card', 'Welcome sign 8×10 and 16×20, pennant banner, name banner, cupcake toppers (numbers 0–9 plus age and name toppers), favor tags, bottle labels, food tent cards', 'Fill-in PDFs (US Letter and A4, 17 pages each in 3 files) · English text · personal use'],
      faq: [['Do I need Canva or an Etsy-style editor account?', 'No. After checkout, download Woodland_Birthday_Personalizer.html from your receipt email and open it in Chrome, Safari or Edge. Everything runs on your own computer, even without internet, and you can edit it again as often as you like.'],
        ['Can I change the wording on the invitation?', 'You can change the name, age, date, time, place and RSVP line. The headline, colours and characters stay as designed, which keeps every piece matching.'],
        ['What sizes are the invitations?', 'The printed invitation is 5×7 inches (two per Letter or A4 page with cut lines). The evite is a 1080×1920 JPG sized for phones and text messages.'],
        ['Can I print at a print shop?', 'Yes. Files are 300 dpi. Send the PDF to Staples, Walgreens, Office Depot or any local printer; the welcome sign is also included at 16×20.'],
        ['Is this for a boy or a girl?', 'Both. The fox, bear, bunny and penguin palette of cream, orange, sage green and soft violet suits a first, second or any later birthday for boys and girls alike.'],
        ['Can I personalize it on my phone?', 'It opens on a phone, but the screen is small and some phone browsers block the PDF download, so we recommend filling it in on a computer or tablet.']] },
    ko: { name: '숲속 동물 생일파티 세트 — 초대장·가랜드·컵케이크 토퍼·사인 (인쇄용, 이름 넣기)', short: '여우·곰·토끼·펭귄 생일파티 세트. 초대장, 모바일 초대장, 가랜드, 토퍼, 태그, 라벨, 사인까지. 정보를 한 번만 입력하면 모든 디자인에 들어가요. 캔바·회원가입 필요 없음.',
      body: ['크림, 오렌지, 세이지 그린, 바이올렛 색으로 만든 숲속 친구들 생일파티 풀세트예요. 초대장 2종, 휴대폰용 초대장, 감사 카드, 웰컴 사인, HAPPY BIRTHDAY 가랜드, 이름 가랜드, 컵케이크 토퍼, 답례품 태그, 생수병 라벨, 음식 이름표가 들어 있어요.',
        '편집 파일을 아무 웹브라우저에서 열고 아이 이름, 나이, 날짜, 시간, 장소, 연락처를 한 번만 입력하면 모든 디자인에 한꺼번에 들어가요. 인쇄용 PDF(US 레터·A4)와 문자로 보낼 JPG 초대장을 바로 받아요. 인터넷 없이도 되고 캔바나 앱, 회원가입이 필요 없어요.',
        '손글씨로 쓰고 싶다면 빈칸이 있는 PDF(US 레터·A4)도 들어 있어요. 파일 속 글자는 모두 영어예요.'],
      get: ['편집 파일(HTML, 브라우저에서 열기): 한 번 입력하면 11가지 디자인(인쇄물 20개 이상)에 모두 반영', '5×7인치 초대장 2종 + 1080×1920 모바일 초대장(JPG) + 4×6 감사 카드', '웰컴 사인 8×10·16×20, 가랜드, 이름 가랜드, 컵케이크 토퍼(숫자 0~9 + 나이·이름 토퍼), 답례품 태그, 생수병 라벨, 음식 이름표', '빈칸 PDF(US 레터·A4 각 17쪽, 3개 파일) · 내용 영어 · 개인 용도'],
      faq: [['캔바나 다른 편집 사이트 계정이 필요한가요?', '아니요. 결제 후 영수증 메일에서 Woodland_Birthday_Personalizer.html 파일을 받아 크롬·사파리·엣지에서 열면 돼요. 내 컴퓨터에서 바로 돌아가서 인터넷이 없어도 되고, 몇 번이든 다시 고칠 수 있어요.'],
        ['초대장 문구를 바꿀 수 있나요?', '이름, 나이, 날짜, 시간, 장소, 연락처를 바꿀 수 있어요. 제목·색·캐릭터는 그대로라 모든 디자인이 잘 어울려요.'],
        ['한국어로 쓸 수 있나요?', '디자인 글자는 영어예요. 입력칸에 한글을 넣으면 들어가지만 글꼴이 영어용이라 영어로 쓰는 것을 추천해요.'],
        ['인쇄소에 맡겨도 되나요?', '네. 300dpi 파일이라 문구점·인쇄소에 PDF를 그대로 맡기면 돼요. 웰컴 사인은 16×20인치 크기도 들어 있어요.'],
        ['남자아이·여자아이 모두 쓸 수 있나요?', '네. 여우·곰·토끼·펭귄과 크림·오렌지·세이지·바이올렛 색이라 성별 상관없이 돌, 두 돌, 그 뒤의 생일까지 잘 어울려요.']] } },
];

const COLOR_NAMES = [
  ['#000000', 'black', '검정'], ['#ffffff', 'white', '흰색'], ['#808080', 'grey', '회색'], ['#c0c0c0', 'silver', '은회색'], ['#f5f0e6', 'ivory', '아이보리'],
  ['#e8d8b8', 'sand', '모래색'], ['#c8a165', 'ochre', '황토색'], ['#8b5a2b', 'brown', '갈색'], ['#5c4033', 'umber', '암갈색'], ['#d2b48c', 'tan', '연갈색'],
  ['#b22222', 'red', '빨강'], ['#8b1a1a', 'crimson', '진홍'], ['#e9967a', 'salmon', '연어색'], ['#ff8c00', 'orange', '주황'], ['#ffd700', 'gold', '금색'],
  ['#f0e68c', 'pale yellow', '연노랑'], ['#556b2f', 'olive', '올리브'], ['#2e8b57', 'green', '초록'], ['#8fbc8f', 'sage', '세이지'], ['#20b2aa', 'teal', '청록'],
  ['#87ceeb', 'sky blue', '하늘색'], ['#4682b4', 'steel blue', '강철 파랑'], ['#1e3a8a', 'navy', '남색'], ['#191970', 'midnight blue', '짙은 남색'], ['#6a5acd', 'violet', '보라'],
  ['#d8bfd8', 'lilac', '라일락'], ['#ffc0cb', 'pink', '분홍'], ['#2f4f4f', 'slate', '짙은 회청색'],
];
export function colorName(hex, lang) {
  const p = (h) => [1, 3, 5].map((i) => parseInt(h.slice(i, i + 2), 16));
  const c = p(hex); let best = null, bd = 1e9;
  for (const [h, en, ko] of COLOR_NAMES) { const q = p(h); const d = (c[0] - q[0]) ** 2 * 0.3 + (c[1] - q[1]) ** 2 * 0.59 + (c[2] - q[2]) ** 2 * 0.11; if (d < bd) { bd = d; best = lang === 'ko' ? ko : en; } }
  return best;
}

// Artist wall calendars (generated from /home/claude/artcal). Spread into PRODUCTS below.
export const ARTIST_CALS = [
 {
  "slug": "2027-claude-monet-wall-calendar",
  "img": "/p/cal-claude-monet.jpg",
  "price": 6.5,
  "checkout": "POLAR_CAL_CLAUDE_MONET",
  "payapp": "PAYAPP_CAL_CLAUDE_MONET",
  "cat": "artist-calendars",
  "artist_slug": "claude-monet",
  "en": {
   "name": "Claude Monet 2027 Wall Calendar",
   "short": "Twelve masterpieces by Claude Monet, one for every month. A4 + US Letter PDF.",
   "body": [
    "A full year with Claude Monet: twelve public-domain works from the Art Institute of Chicago, each with its title and date.",
    "Print at home or at a copy shop. Weeks start on Sunday."
   ],
   "get": [
    "14-page PDF (cover, 12 months, artwork list) in A4 and US Letter, 300 dpi",
    "Instant download",
    "Personal use and gifts"
   ]
  },
  "ko": {
   "name": "클로드 모네 2027 벽걸이 달력",
   "short": "클로드 모네의 명화 12점, 달마다 한 작품. A4·레터 PDF.",
   "body": [
    "클로드 모네의 작품 12점으로 채운 1년 달력이에요. 시카고 미술관이 공개한 퍼블릭 도메인 작품이고, 작품명과 연도가 함께 실려 있어요.",
    "집이나 인쇄소에서 바로 인쇄하세요. 일요일 시작이에요."
   ],
   "get": [
    "14페이지 PDF (표지, 12개월, 작품 목록), A4·미국 레터 두 가지, 300dpi",
    "즉시 다운로드",
    "개인 사용·선물용"
   ]
  }
 },
 {
  "slug": "2027-edouard-manet-wall-calendar",
  "img": "/p/cal-edouard-manet.jpg",
  "price": 6.5,
  "checkout": "POLAR_CAL_EDOUARD_MANET",
  "payapp": "PAYAPP_CAL_EDOUARD_MANET",
  "cat": "artist-calendars",
  "artist_slug": "edouard-manet",
  "en": {
   "name": "Édouard Manet 2027 Wall Calendar",
   "short": "Twelve masterpieces by Édouard Manet, one for every month. A4 + US Letter PDF.",
   "body": [
    "A full year with Édouard Manet: twelve public-domain works from the Art Institute of Chicago, each with its title and date.",
    "Print at home or at a copy shop. Weeks start on Sunday."
   ],
   "get": [
    "14-page PDF (cover, 12 months, artwork list) in A4 and US Letter, 300 dpi",
    "Instant download",
    "Personal use and gifts"
   ]
  },
  "ko": {
   "name": "에두아르 마네 2027 벽걸이 달력",
   "short": "에두아르 마네의 명화 12점, 달마다 한 작품. A4·레터 PDF.",
   "body": [
    "에두아르 마네의 작품 12점으로 채운 1년 달력이에요. 시카고 미술관이 공개한 퍼블릭 도메인 작품이고, 작품명과 연도가 함께 실려 있어요.",
    "집이나 인쇄소에서 바로 인쇄하세요. 일요일 시작이에요."
   ],
   "get": [
    "14페이지 PDF (표지, 12개월, 작품 목록), A4·미국 레터 두 가지, 300dpi",
    "즉시 다운로드",
    "개인 사용·선물용"
   ]
  }
 },
 {
  "slug": "2027-pierre-auguste-renoir-wall-calendar",
  "img": "/p/cal-pierre-auguste-renoir.jpg",
  "price": 6.5,
  "checkout": "POLAR_CAL_PIERRE_AUGUSTE_RENOIR",
  "payapp": "PAYAPP_CAL_PIERRE_AUGUSTE_RENOIR",
  "cat": "artist-calendars",
  "artist_slug": "pierre-auguste-renoir",
  "en": {
   "name": "Pierre-Auguste Renoir 2027 Wall Calendar",
   "short": "Twelve masterpieces by Pierre-Auguste Renoir, one for every month. A4 + US Letter PDF.",
   "body": [
    "A full year with Pierre-Auguste Renoir: twelve public-domain works from the Art Institute of Chicago, each with its title and date.",
    "Print at home or at a copy shop. Weeks start on Sunday."
   ],
   "get": [
    "14-page PDF (cover, 12 months, artwork list) in A4 and US Letter, 300 dpi",
    "Instant download",
    "Personal use and gifts"
   ]
  },
  "ko": {
   "name": "피에르 오귀스트 르누아르 2027 벽걸이 달력",
   "short": "피에르 오귀스트 르누아르의 명화 12점, 달마다 한 작품. A4·레터 PDF.",
   "body": [
    "피에르 오귀스트 르누아르의 작품 12점으로 채운 1년 달력이에요. 시카고 미술관이 공개한 퍼블릭 도메인 작품이고, 작품명과 연도가 함께 실려 있어요.",
    "집이나 인쇄소에서 바로 인쇄하세요. 일요일 시작이에요."
   ],
   "get": [
    "14페이지 PDF (표지, 12개월, 작품 목록), A4·미국 레터 두 가지, 300dpi",
    "즉시 다운로드",
    "개인 사용·선물용"
   ]
  }
 },
 {
  "slug": "2027-paul-cezanne-wall-calendar",
  "img": "/p/cal-paul-cezanne.jpg",
  "price": 6.5,
  "checkout": "POLAR_CAL_PAUL_CEZANNE",
  "payapp": "PAYAPP_CAL_PAUL_CEZANNE",
  "cat": "artist-calendars",
  "artist_slug": "paul-cezanne",
  "en": {
   "name": "Paul Cézanne 2027 Wall Calendar",
   "short": "Twelve masterpieces by Paul Cézanne, one for every month. A4 + US Letter PDF.",
   "body": [
    "A full year with Paul Cézanne: twelve public-domain works from the Art Institute of Chicago, each with its title and date.",
    "Print at home or at a copy shop. Weeks start on Sunday."
   ],
   "get": [
    "14-page PDF (cover, 12 months, artwork list) in A4 and US Letter, 300 dpi",
    "Instant download",
    "Personal use and gifts"
   ]
  },
  "ko": {
   "name": "폴 세잔 2027 벽걸이 달력",
   "short": "폴 세잔의 명화 12점, 달마다 한 작품. A4·레터 PDF.",
   "body": [
    "폴 세잔의 작품 12점으로 채운 1년 달력이에요. 시카고 미술관이 공개한 퍼블릭 도메인 작품이고, 작품명과 연도가 함께 실려 있어요.",
    "집이나 인쇄소에서 바로 인쇄하세요. 일요일 시작이에요."
   ],
   "get": [
    "14페이지 PDF (표지, 12개월, 작품 목록), A4·미국 레터 두 가지, 300dpi",
    "즉시 다운로드",
    "개인 사용·선물용"
   ]
  }
 },
 {
  "slug": "2027-vincent-van-gogh-wall-calendar",
  "img": "/p/cal-vincent-van-gogh.jpg",
  "price": 6.5,
  "checkout": "POLAR_CAL_VINCENT_VAN_GOGH",
  "payapp": "PAYAPP_CAL_VINCENT_VAN_GOGH",
  "cat": "artist-calendars",
  "artist_slug": "vincent-van-gogh",
  "en": {
   "name": "Vincent van Gogh 2027 Wall Calendar",
   "short": "Twelve masterpieces by Vincent van Gogh, one for every month. A4 + US Letter PDF.",
   "body": [
    "A full year with Vincent van Gogh: twelve public-domain works from the Art Institute of Chicago, each with its title and date.",
    "Print at home or at a copy shop. Weeks start on Sunday."
   ],
   "get": [
    "14-page PDF (cover, 12 months, artwork list) in A4 and US Letter, 300 dpi",
    "Instant download",
    "Personal use and gifts"
   ]
  },
  "ko": {
   "name": "빈센트 반 고흐 2027 벽걸이 달력",
   "short": "빈센트 반 고흐의 명화 12점, 달마다 한 작품. A4·레터 PDF.",
   "body": [
    "빈센트 반 고흐의 작품 12점으로 채운 1년 달력이에요. 시카고 미술관이 공개한 퍼블릭 도메인 작품이고, 작품명과 연도가 함께 실려 있어요.",
    "집이나 인쇄소에서 바로 인쇄하세요. 일요일 시작이에요."
   ],
   "get": [
    "14페이지 PDF (표지, 12개월, 작품 목록), A4·미국 레터 두 가지, 300dpi",
    "즉시 다운로드",
    "개인 사용·선물용"
   ]
  }
 },
 {
  "slug": "2027-camille-pissarro-wall-calendar",
  "img": "/p/cal-camille-pissarro.jpg",
  "price": 6.5,
  "checkout": "POLAR_CAL_CAMILLE_PISSARRO",
  "payapp": "PAYAPP_CAL_CAMILLE_PISSARRO",
  "cat": "artist-calendars",
  "artist_slug": "camille-pissarro",
  "en": {
   "name": "Camille Pissarro 2027 Wall Calendar",
   "short": "Twelve masterpieces by Camille Pissarro, one for every month. A4 + US Letter PDF.",
   "body": [
    "A full year with Camille Pissarro: twelve public-domain works from the Art Institute of Chicago, each with its title and date.",
    "Print at home or at a copy shop. Weeks start on Sunday."
   ],
   "get": [
    "14-page PDF (cover, 12 months, artwork list) in A4 and US Letter, 300 dpi",
    "Instant download",
    "Personal use and gifts"
   ]
  },
  "ko": {
   "name": "카미유 피사로 2027 벽걸이 달력",
   "short": "카미유 피사로의 명화 12점, 달마다 한 작품. A4·레터 PDF.",
   "body": [
    "카미유 피사로의 작품 12점으로 채운 1년 달력이에요. 시카고 미술관이 공개한 퍼블릭 도메인 작품이고, 작품명과 연도가 함께 실려 있어요.",
    "집이나 인쇄소에서 바로 인쇄하세요. 일요일 시작이에요."
   ],
   "get": [
    "14페이지 PDF (표지, 12개월, 작품 목록), A4·미국 레터 두 가지, 300dpi",
    "즉시 다운로드",
    "개인 사용·선물용"
   ]
  }
 },
 {
  "slug": "2027-mary-cassatt-wall-calendar",
  "img": "/p/cal-mary-cassatt.jpg",
  "price": 6.5,
  "checkout": "POLAR_CAL_MARY_CASSATT",
  "payapp": "PAYAPP_CAL_MARY_CASSATT",
  "cat": "artist-calendars",
  "artist_slug": "mary-cassatt",
  "en": {
   "name": "Mary Cassatt 2027 Wall Calendar",
   "short": "Twelve masterpieces by Mary Cassatt, one for every month. A4 + US Letter PDF.",
   "body": [
    "A full year with Mary Cassatt: twelve public-domain works from the Art Institute of Chicago, each with its title and date.",
    "Print at home or at a copy shop. Weeks start on Sunday."
   ],
   "get": [
    "14-page PDF (cover, 12 months, artwork list) in A4 and US Letter, 300 dpi",
    "Instant download",
    "Personal use and gifts"
   ]
  },
  "ko": {
   "name": "메리 카사트 2027 벽걸이 달력",
   "short": "메리 카사트의 명화 12점, 달마다 한 작품. A4·레터 PDF.",
   "body": [
    "메리 카사트의 작품 12점으로 채운 1년 달력이에요. 시카고 미술관이 공개한 퍼블릭 도메인 작품이고, 작품명과 연도가 함께 실려 있어요.",
    "집이나 인쇄소에서 바로 인쇄하세요. 일요일 시작이에요."
   ],
   "get": [
    "14페이지 PDF (표지, 12개월, 작품 목록), A4·미국 레터 두 가지, 300dpi",
    "즉시 다운로드",
    "개인 사용·선물용"
   ]
  }
 },
 {
  "slug": "2027-paul-gauguin-wall-calendar",
  "img": "/p/cal-paul-gauguin.jpg",
  "price": 6.5,
  "checkout": "POLAR_CAL_PAUL_GAUGUIN",
  "payapp": "PAYAPP_CAL_PAUL_GAUGUIN",
  "cat": "artist-calendars",
  "artist_slug": "paul-gauguin",
  "en": {
   "name": "Paul Gauguin 2027 Wall Calendar",
   "short": "Twelve masterpieces by Paul Gauguin, one for every month. A4 + US Letter PDF.",
   "body": [
    "A full year with Paul Gauguin: twelve public-domain works from the Art Institute of Chicago, each with its title and date.",
    "Print at home or at a copy shop. Weeks start on Sunday."
   ],
   "get": [
    "14-page PDF (cover, 12 months, artwork list) in A4 and US Letter, 300 dpi",
    "Instant download",
    "Personal use and gifts"
   ]
  },
  "ko": {
   "name": "폴 고갱 2027 벽걸이 달력",
   "short": "폴 고갱의 명화 12점, 달마다 한 작품. A4·레터 PDF.",
   "body": [
    "폴 고갱의 작품 12점으로 채운 1년 달력이에요. 시카고 미술관이 공개한 퍼블릭 도메인 작품이고, 작품명과 연도가 함께 실려 있어요.",
    "집이나 인쇄소에서 바로 인쇄하세요. 일요일 시작이에요."
   ],
   "get": [
    "14페이지 PDF (표지, 12개월, 작품 목록), A4·미국 레터 두 가지, 300dpi",
    "즉시 다운로드",
    "개인 사용·선물용"
   ]
  }
 },
 {
  "slug": "2027-henri-de-toulouse-lautrec-wall-calendar",
  "img": "/p/cal-henri-de-toulouse-lautrec.jpg",
  "price": 6.5,
  "checkout": "POLAR_CAL_HENRI_DE_TOULOUSE_LAUTREC",
  "payapp": "PAYAPP_CAL_HENRI_DE_TOULOUSE_LAUTREC",
  "cat": "artist-calendars",
  "artist_slug": "henri-de-toulouse-lautrec",
  "en": {
   "name": "Toulouse-Lautrec 2027 Wall Calendar",
   "short": "Twelve masterpieces by Toulouse-Lautrec, one for every month. A4 + US Letter PDF.",
   "body": [
    "A full year with Toulouse-Lautrec: twelve public-domain works from the Art Institute of Chicago, each with its title and date.",
    "Print at home or at a copy shop. Weeks start on Sunday."
   ],
   "get": [
    "14-page PDF (cover, 12 months, artwork list) in A4 and US Letter, 300 dpi",
    "Instant download",
    "Personal use and gifts"
   ]
  },
  "ko": {
   "name": "툴루즈 로트레크 2027 벽걸이 달력",
   "short": "툴루즈 로트레크의 명화 12점, 달마다 한 작품. A4·레터 PDF.",
   "body": [
    "툴루즈 로트레크의 작품 12점으로 채운 1년 달력이에요. 시카고 미술관이 공개한 퍼블릭 도메인 작품이고, 작품명과 연도가 함께 실려 있어요.",
    "집이나 인쇄소에서 바로 인쇄하세요. 일요일 시작이에요."
   ],
   "get": [
    "14페이지 PDF (표지, 12개월, 작품 목록), A4·미국 레터 두 가지, 300dpi",
    "즉시 다운로드",
    "개인 사용·선물용"
   ]
  }
 },
 {
  "slug": "2027-odilon-redon-wall-calendar",
  "img": "/p/cal-odilon-redon.jpg",
  "price": 6.5,
  "checkout": "POLAR_CAL_ODILON_REDON",
  "payapp": "PAYAPP_CAL_ODILON_REDON",
  "cat": "artist-calendars",
  "artist_slug": "odilon-redon",
  "en": {
   "name": "Odilon Redon 2027 Wall Calendar",
   "short": "Twelve masterpieces by Odilon Redon, one for every month. A4 + US Letter PDF.",
   "body": [
    "A full year with Odilon Redon: twelve public-domain works from the Art Institute of Chicago, each with its title and date.",
    "Print at home or at a copy shop. Weeks start on Sunday."
   ],
   "get": [
    "14-page PDF (cover, 12 months, artwork list) in A4 and US Letter, 300 dpi",
    "Instant download",
    "Personal use and gifts"
   ]
  },
  "ko": {
   "name": "오딜롱 르동 2027 벽걸이 달력",
   "short": "오딜롱 르동의 명화 12점, 달마다 한 작품. A4·레터 PDF.",
   "body": [
    "오딜롱 르동의 작품 12점으로 채운 1년 달력이에요. 시카고 미술관이 공개한 퍼블릭 도메인 작품이고, 작품명과 연도가 함께 실려 있어요.",
    "집이나 인쇄소에서 바로 인쇄하세요. 일요일 시작이에요."
   ],
   "get": [
    "14페이지 PDF (표지, 12개월, 작품 목록), A4·미국 레터 두 가지, 300dpi",
    "즉시 다운로드",
    "개인 사용·선물용"
   ]
  }
 },
 {
  "slug": "2027-katsushika-hokusai-wall-calendar",
  "img": "/p/cal-katsushika-hokusai.jpg",
  "price": 6.5,
  "checkout": "POLAR_CAL_KATSUSHIKA_HOKUSAI",
  "payapp": "PAYAPP_CAL_KATSUSHIKA_HOKUSAI",
  "cat": "artist-calendars",
  "artist_slug": "katsushika-hokusai",
  "en": {
   "name": "Katsushika Hokusai 2027 Wall Calendar",
   "short": "Twelve masterpieces by Katsushika Hokusai, one for every month. A4 + US Letter PDF.",
   "body": [
    "A full year with Katsushika Hokusai: twelve public-domain works from the Art Institute of Chicago, each with its title and date.",
    "Print at home or at a copy shop. Weeks start on Sunday."
   ],
   "get": [
    "14-page PDF (cover, 12 months, artwork list) in A4 and US Letter, 300 dpi",
    "Instant download",
    "Personal use and gifts"
   ]
  },
  "ko": {
   "name": "가쓰시카 호쿠사이 2027 벽걸이 달력",
   "short": "가쓰시카 호쿠사이의 명화 12점, 달마다 한 작품. A4·레터 PDF.",
   "body": [
    "가쓰시카 호쿠사이의 작품 12점으로 채운 1년 달력이에요. 시카고 미술관이 공개한 퍼블릭 도메인 작품이고, 작품명과 연도가 함께 실려 있어요.",
    "집이나 인쇄소에서 바로 인쇄하세요. 일요일 시작이에요."
   ],
   "get": [
    "14페이지 PDF (표지, 12개월, 작품 목록), A4·미국 레터 두 가지, 300dpi",
    "즉시 다운로드",
    "개인 사용·선물용"
   ]
  }
 },
 {
  "slug": "2027-utagawa-hiroshige-wall-calendar",
  "img": "/p/cal-utagawa-hiroshige.jpg",
  "price": 6.5,
  "checkout": "POLAR_CAL_UTAGAWA_HIROSHIGE",
  "payapp": "PAYAPP_CAL_UTAGAWA_HIROSHIGE",
  "cat": "artist-calendars",
  "artist_slug": "utagawa-hiroshige",
  "en": {
   "name": "Utagawa Hiroshige 2027 Wall Calendar",
   "short": "Twelve masterpieces by Utagawa Hiroshige, one for every month. A4 + US Letter PDF.",
   "body": [
    "A full year with Utagawa Hiroshige: twelve public-domain works from the Art Institute of Chicago, each with its title and date.",
    "Print at home or at a copy shop. Weeks start on Sunday."
   ],
   "get": [
    "14-page PDF (cover, 12 months, artwork list) in A4 and US Letter, 300 dpi",
    "Instant download",
    "Personal use and gifts"
   ]
  },
  "ko": {
   "name": "우타가와 히로시게 2027 벽걸이 달력",
   "short": "우타가와 히로시게의 명화 12점, 달마다 한 작품. A4·레터 PDF.",
   "body": [
    "우타가와 히로시게의 작품 12점으로 채운 1년 달력이에요. 시카고 미술관이 공개한 퍼블릭 도메인 작품이고, 작품명과 연도가 함께 실려 있어요.",
    "집이나 인쇄소에서 바로 인쇄하세요. 일요일 시작이에요."
   ],
   "get": [
    "14페이지 PDF (표지, 12개월, 작품 목록), A4·미국 레터 두 가지, 300dpi",
    "즉시 다운로드",
    "개인 사용·선물용"
   ]
  }
 },
 {
  "slug": "2027-kitagawa-utamaro-wall-calendar",
  "img": "/p/cal-kitagawa-utamaro.jpg",
  "price": 6.5,
  "checkout": "POLAR_CAL_KITAGAWA_UTAMARO",
  "payapp": "PAYAPP_CAL_KITAGAWA_UTAMARO",
  "cat": "artist-calendars",
  "artist_slug": "kitagawa-utamaro",
  "en": {
   "name": "Kitagawa Utamaro 2027 Wall Calendar",
   "short": "Twelve masterpieces by Kitagawa Utamaro, one for every month. A4 + US Letter PDF.",
   "body": [
    "A full year with Kitagawa Utamaro: twelve public-domain works from the Art Institute of Chicago, each with its title and date.",
    "Print at home or at a copy shop. Weeks start on Sunday."
   ],
   "get": [
    "14-page PDF (cover, 12 months, artwork list) in A4 and US Letter, 300 dpi",
    "Instant download",
    "Personal use and gifts"
   ]
  },
  "ko": {
   "name": "기타가와 우타마로 2027 벽걸이 달력",
   "short": "기타가와 우타마로의 명화 12점, 달마다 한 작품. A4·레터 PDF.",
   "body": [
    "기타가와 우타마로의 작품 12점으로 채운 1년 달력이에요. 시카고 미술관이 공개한 퍼블릭 도메인 작품이고, 작품명과 연도가 함께 실려 있어요.",
    "집이나 인쇄소에서 바로 인쇄하세요. 일요일 시작이에요."
   ],
   "get": [
    "14페이지 PDF (표지, 12개월, 작품 목록), A4·미국 레터 두 가지, 300dpi",
    "즉시 다운로드",
    "개인 사용·선물용"
   ]
  }
 },
 {
  "slug": "2027-winslow-homer-wall-calendar",
  "img": "/p/cal-winslow-homer.jpg",
  "price": 6.5,
  "checkout": "POLAR_CAL_WINSLOW_HOMER",
  "payapp": "PAYAPP_CAL_WINSLOW_HOMER",
  "cat": "artist-calendars",
  "artist_slug": "winslow-homer",
  "en": {
   "name": "Winslow Homer 2027 Wall Calendar",
   "short": "Twelve masterpieces by Winslow Homer, one for every month. A4 + US Letter PDF.",
   "body": [
    "A full year with Winslow Homer: twelve public-domain works from the Art Institute of Chicago, each with its title and date.",
    "Print at home or at a copy shop. Weeks start on Sunday."
   ],
   "get": [
    "14-page PDF (cover, 12 months, artwork list) in A4 and US Letter, 300 dpi",
    "Instant download",
    "Personal use and gifts"
   ]
  },
  "ko": {
   "name": "윈슬로 호머 2027 벽걸이 달력",
   "short": "윈슬로 호머의 명화 12점, 달마다 한 작품. A4·레터 PDF.",
   "body": [
    "윈슬로 호머의 작품 12점으로 채운 1년 달력이에요. 시카고 미술관이 공개한 퍼블릭 도메인 작품이고, 작품명과 연도가 함께 실려 있어요.",
    "집이나 인쇄소에서 바로 인쇄하세요. 일요일 시작이에요."
   ],
   "get": [
    "14페이지 PDF (표지, 12개월, 작품 목록), A4·미국 레터 두 가지, 300dpi",
    "즉시 다운로드",
    "개인 사용·선물용"
   ]
  }
 },
 {
  "slug": "2027-john-singer-sargent-wall-calendar",
  "img": "/p/cal-john-singer-sargent.jpg",
  "price": 6.5,
  "checkout": "POLAR_CAL_JOHN_SINGER_SARGENT",
  "payapp": "PAYAPP_CAL_JOHN_SINGER_SARGENT",
  "cat": "artist-calendars",
  "artist_slug": "john-singer-sargent",
  "en": {
   "name": "John Singer Sargent 2027 Wall Calendar",
   "short": "Twelve masterpieces by John Singer Sargent, one for every month. A4 + US Letter PDF.",
   "body": [
    "A full year with John Singer Sargent: twelve public-domain works from the Art Institute of Chicago, each with its title and date.",
    "Print at home or at a copy shop. Weeks start on Sunday."
   ],
   "get": [
    "14-page PDF (cover, 12 months, artwork list) in A4 and US Letter, 300 dpi",
    "Instant download",
    "Personal use and gifts"
   ]
  },
  "ko": {
   "name": "존 싱어 사전트 2027 벽걸이 달력",
   "short": "존 싱어 사전트의 명화 12점, 달마다 한 작품. A4·레터 PDF.",
   "body": [
    "존 싱어 사전트의 작품 12점으로 채운 1년 달력이에요. 시카고 미술관이 공개한 퍼블릭 도메인 작품이고, 작품명과 연도가 함께 실려 있어요.",
    "집이나 인쇄소에서 바로 인쇄하세요. 일요일 시작이에요."
   ],
   "get": [
    "14페이지 PDF (표지, 12개월, 작품 목록), A4·미국 레터 두 가지, 300dpi",
    "즉시 다운로드",
    "개인 사용·선물용"
   ]
  }
 }
];
// old pre-made artist calendars now replaced by the new-design calendars in the shop catalogue (301 redirects)
export const CAL_MOVED = { 'paul-cezanne': 'paul-cezanne-2027-wall-calendar-nga', 'vincent-van-gogh': 'vincent-van-gogh-2027-wall-calendar', 'katsushika-hokusai': 'katsushika-hokusai-2027-wall-calendar', 'claude-monet': 'claude-monet-2027-wall-calendar-nga', 'edouard-manet': 'edouard-manet-2027-wall-calendar-vol-3', 'pierre-auguste-renoir': 'pierre-auguste-renoir-2027-wall-calendar-vol-1', 'camille-pissarro': 'camille-pissarro-2027-wall-calendar-nga', 'mary-cassatt': 'mary-cassatt-2027-wall-calendar-nga', 'paul-gauguin': 'paul-gauguin-2027-wall-calendar-nga', 'henri-de-toulouse-lautrec': 'henri-de-toulouse-lautrec-2027-wall-calendar-vol-1', 'odilon-redon': 'odilon-redon-2027-wall-calendar-vol-3', 'utagawa-hiroshige': 'utagawa-hiroshige-2027-wall-calendar-vol-4', 'kitagawa-utamaro': 'kitagawa-utamaro-2027-wall-calendar-vol-4', 'winslow-homer': 'winslow-homer-2027-wall-calendar-vol-2', 'john-singer-sargent': 'john-singer-sargent-2027-wall-calendar' };
PRODUCTS.push(...ARTIST_CALS.filter((p) => !CAL_MOVED[p.artist_slug]));
