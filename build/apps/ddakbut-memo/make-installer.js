// electron-builder로 만든 dist/win-unpacked 를 NSIS(makensis)로 묶어 설치 파일을 만들어요. wine 없이 리눅스에서도 동작.
const { execFileSync } = require('child_process'), path = require('path'), fs = require('fs'), os = require('os');
const base = path.join(os.homedir(), '.cache/electron-builder/nsis');
const dir = fs.readdirSync(base).filter(d => /^nsis-\d/.test(d)).sort().pop();
const root = path.join(base, dir), bin = path.join(root, process.platform === 'win32' ? 'makensis.exe' : 'linux/makensis');
const ver = require('./package.json').version;
execFileSync(bin, ['-V2', '-DVER=' + ver, 'installer.nsi'], { stdio: 'inherit', env: { ...process.env, NSISDIR: root }, cwd: __dirname });
console.log('installer: dist/ddakbut-memo-setup-' + ver + '.exe');
