// 윈도우 exe 아이콘·버전 정보를 순수 자바스크립트(resedit)로 넣어요 (리눅스에서 빌드하기 위해 wine 대신 사용)
const path = require('path'), fs = require('fs');
exports.default = async function (ctx) {
  if (ctx.electronPlatformName !== 'win32') return;
  const ResEdit = await import('resedit');
  const R = ResEdit.default || ResEdit;
  const exe = path.join(ctx.appOutDir, (process.env.AP_EXE || ctx.packager.appInfo.productFilename) + '.exe');
  const file = fs.existsSync(exe) ? exe : path.join(ctx.appOutDir, (process.env.AP_EXE||'app') + '.exe');
  const data = fs.readFileSync(file);
  const ne = R.NtExecutable.from(data, { ignoreCert: true });
  const res = R.NtExecutableResource.from(ne);
  const ico = R.Data.IconFile.from(fs.readFileSync(path.join(ctx.packager.info.projectDir, 'build', 'icon.ico')));
  const groups = R.Resource.IconGroupEntry.fromEntries(res.entries);
  const gid = groups.length ? groups[0].id : 1, lang = groups.length ? groups[0].lang : 1033;
  R.Resource.IconGroupEntry.replaceIconsForResource(res.entries, gid, lang, ico.icons.map(i => i.data));
  const vi = R.Resource.VersionInfo.fromEntries(res.entries)[0] || R.Resource.VersionInfo.createEmpty();
  const v = ctx.packager.appInfo.version.split('.').map(Number);
  vi.setFileVersion(v[0], v[1], v[2], 0, 1033); vi.setProductVersion(v[0], v[1], v[2], 0, 1033);
  vi.setStringValues({ lang: 1033, codepage: 1200 }, { FileDescription: ctx.packager.appInfo.productName, ProductName: ctx.packager.appInfo.productName, CompanyName: '홍라이프 도구', LegalCopyright: '© 홍라이프 도구', OriginalFilename: (process.env.AP_EXE||'app') + '.exe', InternalName: process.env.AP_EXE||'app' });
  vi.outputToResourceEntries(res.entries);
  res.outputResource(ne);
  fs.writeFileSync(file, Buffer.from(ne.generate()));
  console.log('  • resedit: icon + version set on', path.basename(file));
};
