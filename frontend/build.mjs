import {build} from 'esbuild';
import {mkdirSync,writeFileSync,copyFileSync} from 'node:fs';
mkdirSync('../server/static',{recursive:true});
await build({entryPoints:['src/main.tsx'],bundle:true,minify:true,sourcemap:true,outfile:'../server/static/app.js',loader:{'.tsx':'tsx'},define:{'process.env.NODE_ENV':'"production"'}});
copyFileSync('src/style.css','../server/static/style.css');
writeFileSync('../server/static/index.html','<!doctype html><html><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><meta name="theme-color" content="#4669ee"><title>Campusflow · School workspace</title><link rel="stylesheet" href="/static/style.css"></head><body><div id="root"></div><script src="/static/app.js"></script></body></html>');
