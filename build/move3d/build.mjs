// 이사 짐 3D 묶음 만들기: node build/move3d/build.mjs  (three·esbuild 는 THREE_NM 또는 ../honglifecalc/build/quake3d/node_modules 에서)
// 결과: overlay/assets/move3d/move3d.js (three.js 포함, 누를 때만 받음) + move3d-btn.js (작은 단추)
import { createHash } from 'node:crypto';
import { readFileSync, mkdirSync } from 'node:fs';
import { dirname, join } from 'node:path';
import { fileURLToPath } from 'node:url';
import { createRequire } from 'node:module';
const here = dirname(fileURLToPath(import.meta.url));
const nm = process.env.THREE_NM || '/home/claude/honglifecalc/build/quake3d/node_modules';
const { build } = createRequire(join(nm, 'x.js'))('esbuild');
const out = join(here, '..', '..', 'overlay', 'assets', 'move3d');
mkdirSync(out, { recursive: true });
const common = { bundle: true, minify: true, format: 'iife', target: 'es2019', nodePaths: [nm], legalComments: 'none', logLevel: 'warning' };
await build({ ...common, entryPoints: [join(here, 'src', 'move3d.js')], outfile: join(out, 'move3d.js'), banner: { js: '/*! honglife.co.kr 이사 짐 3D 쌓기. Bundles three.js (MIT, Copyright 2010-2024 three.js authors). */' } });
const v = createHash('sha256').update(readFileSync(join(out, 'move3d.js'))).digest('hex').slice(0, 10);
await build({ ...common, entryPoints: [join(here, 'src', 'move3d-btn.js')], outfile: join(out, 'move3d-btn.js'), define: { __MV3_VER__: JSON.stringify(v) } });
for (const f of ['move3d.js', 'move3d-btn.js']) console.log(f, readFileSync(join(out, f)).length, 'bytes');
