import {existsSync} from 'node:fs';
import {spawnSync} from 'node:child_process';
const os=process.argv[2];if(!['ios','android'].includes(os))throw Error('Indica ios o android');
function run(cmd,args){const r=spawnSync(cmd,args,{stdio:'inherit',shell:process.platform==='win32'});if(r.status!==0)throw Error('Fallo '+cmd+' '+args.join(' '));}
const npx=process.platform==='win32'?'npx.cmd':'npx';if(!existsSync(os))run(npx,['cap','add',os]);run(process.execPath,['permissions.mjs',os]);run(npx,['cap','sync',os]);
