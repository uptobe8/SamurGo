import {readFile,mkdir,writeFile} from 'node:fs/promises';
import {fileURLToPath} from 'node:url';
import {build} from 'esbuild';
const here=new URL('./',import.meta.url), root=new URL('../',here), www=new URL('www/',here);
await mkdir(www,{recursive:true});
await build({entryPoints:[fileURLToPath(new URL('bridge.js',here))],outfile:fileURLToPath(new URL('native-bridge.js',www)),bundle:true,format:'iife',platform:'browser',minify:true});
const html=await readFile(new URL('index.html',root),'utf8');
await writeFile(new URL('index.html',www),html.replace('</head>','<script src="native-bridge.js"></script></head>'));
