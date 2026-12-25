// 로고 목업 3D 묶음: node build/mockup3d/build.mjs → overlay/assets/mockup3d/mockup3d.js (three.js 포함)
import { mkdirSync, readFileSync } from 'node:fs';
import { dirname, join } from 'node:path';
import { fileURLToPath } from 'node:url';
import { createRequire } from 'node:module';
const here = dirname(fileURLToPath(import.meta.url));
const nm = process.env.THREE_NM || '/home/claude/honglifecalc/build/quake3d/node_modules';
const { build } = createRequire(join(nm, 'x.js'))('esbuild');
const out = join(here, '..', '..', 'overlay', 'assets', 'mockup3d'); mkdirSync(out, { recursive: true });
await build({ bundle: true, minify: true, format: 'iife', target: 'es2019', nodePaths: [nm], legalComments: 'none', logLevel: 'warning',
  entryPoints: [join(here, 'src', 'mockup3d.js')], outfile: join(out, 'mockup3d.js'),
  banner: { js: '/*! honglife.co.kr 로고 3D 목업. Bundles three.js (MIT, Copyright 2010-2024 three.js authors). */' } });
console.log('mockup3d.js', readFileSync(join(out, 'mockup3d.js')).length, 'bytes');
