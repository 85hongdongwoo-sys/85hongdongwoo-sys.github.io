// 사용: node ../shared/build.js  (앱 폴더에서). app.json 을 읽어 package.json 을 만들고, 공통 파일을 복사한 뒤
// electron-builder(dir) → resedit(아이콘·버전) → makensis(설치 파일) 순서로 dist/<slug>-setup-<ver>.exe 를 만들어요. wine 필요 없음.
const fs = require('fs'), path = require('path'), os = require('os'), { execFileSync, execSync } = require('child_process');
const dir = process.cwd(), S = __dirname, A = JSON.parse(fs.readFileSync(path.join(dir, 'app.json'), 'utf8'));
for (const f of ['core.js', 'preload.js', 'base.css', 'common.js']) fs.copyFileSync(path.join(S, f), path.join(dir, f));
const pkg = { name: A.slug, productName: A.name, version: A.version, description: A.desc, main: 'main.js', author: '홍라이프 도구 (honglife.co.kr)', license: 'UNLICENSED', homepage: 'https://honglife.co.kr' + A.page,
  build: { appId: A.appId, productName: A.name, executableName: A.exe, copyright: '© 홍라이프 도구', electronLanguages: ['ko', 'en-US'], asar: true,
    files: ['*.js', '*.html', '*.css', 'icon.png', 'tray.png', '!build.js'], directories: { output: 'dist', buildResources: 'build' },
    win: { target: [{ target: 'dir', arch: ['x64'] }], icon: 'build/icon.png', signAndEditExecutable: false }, afterPack: path.join(S, 'afterpack.js') } };
fs.writeFileSync(path.join(dir, 'package.json'), JSON.stringify(pkg, null, 2));
if (process.argv.includes('--pkg-only')) process.exit(0);
if (!fs.existsSync(path.join(dir, 'node_modules'))) fs.symlinkSync('/home/claude/memoapp/node_modules', path.join(dir, 'node_modules'));
fs.rmSync(path.join(dir, 'dist'), { recursive: true, force: true });
execSync('npx electron-builder --win dir --x64', { cwd: dir, stdio: ['ignore', 'ignore', 'inherit'], env: { ...process.env, AP_EXE: A.exe, AP_NAME: A.name } });
const base = path.join(os.homedir(), '.cache/electron-builder/nsis'), nd = fs.readdirSync(base).filter(d => /^nsis-\d/.test(d)).sort().pop(), root = path.join(base, nd);
const out = 'dist/' + A.slug + '-setup-' + A.version + '.exe';
const defs = { VER: A.version, APP: A.name, EXE: A.exe + '.exe', KEY: A.key, PAGE: A.page, OUT: out, DESC: A.desc, APPID: A.appId };
fs.writeFileSync(path.join(dir, 'dist/installer.nsi'), Object.entries(defs).map(([k, v]) => '!define ' + k + ' "' + String(v).replace(/"/g, "'") + '"').join('\n') + '\n' + fs.readFileSync(path.join(S, 'installer.nsi'), 'utf8'));
execFileSync(path.join(root, 'linux/makensis'), ['-V2', '-NOCD', '-INPUTCHARSET', 'UTF8', 'dist/installer.nsi'], { cwd: dir, stdio: 'inherit', env: { ...process.env, NSISDIR: root, LANG: 'C.UTF-8' } });
console.log('installer:', out, (fs.statSync(path.join(dir, out)).size / 1048576).toFixed(1) + 'MB');
