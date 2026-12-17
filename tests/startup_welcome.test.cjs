const {test}=require('node:test');
const assert=require('node:assert/strict');
const fs=require('node:fs'),vm=require('node:vm');
const source=fs.readFileSync(__dirname+'/../js/home.js','utf8');
const clipSource=JSON.parse(fs.readFileSync(__dirname+'/../assets/voice/manifest.json','utf8'));
const section=source.slice(source.indexOf('// V09.2:'),source.indexOf('function setVoice('));
const prefInit=source.match(/\(async\(\)=>\{try\{const p=await db.get\('ui-v09'\);[^\n]+/)[0];
const eventLoop=()=>new Promise(r=>setImmediate(r));
function harness({blocked=false,muted=false,hidden=false}={}){
 const listeners=new Map(),plays=[],instances=[],routeSpeech=[];
 const home={hidden:false};let paused=0;
 const prefs={voice:!muted,mode:'ambulance',history:false};
 const context={window:{SamurVoiceClips:{'Bienvenido.':'local-mp3'}},
  document:{hidden,addEventListener:(kind,cb)=>listeners.set(kind,cb),removeEventListener:(kind,cb)=>{if(listeners.get(kind)===cb)listeners.delete(kind);}},
  $:()=>home,Audio:class{constructor(src){this.src=src;instances.push(this);}play(){plays.push(this.src);if(blocked)return Promise.reject(new Error('NotAllowedError'));this.onplaying?.();return Promise.resolve();}pause(){paused++;}},
  recordedVoice:{cancel(){},play(seq){routeSpeech.push([...seq]);return true;}},navVoice:!muted,
  uiPrefs:{voice:true,mode:'ambulance',history:false},prefsRevision:0,routing:{modes:{ambulance:{}}},
  db:{get:async()=>prefs},setVoice(v){context.navVoice=v;if(!v)vm.runInContext('endWelcome()',context);}
 };
 vm.createContext(context);vm.runInContext(section,context);
 vm.runInContext(prefInit,context);
 return {context,home,plays,instances,routeSpeech,listeners,release:()=>{blocked=false;},paused:()=>paused,
  state:()=>vm.runInContext('welcomeState',context),
  click:(route=false)=>listeners.get('click')?.({isTrusted:true,target:{closest:()=>route}}),
  soundRoute:()=>vm.runInContext("speak(['Bienvenido.','Introduce tu destino para comenzar.'])",context)};
}
test('El clip local original existe y la versión conserva la locución de la ruta',()=>{
 assert.ok(fs.statSync(__dirname+'/../'+clipSource['Bienvenido.']).size>0);
 assert.match(source,/enterApp\(\);if\(a==='route'\)\{destination\('route'\);speak\(\['Bienvenido\.','Introduce tu destino para comenzar\.'\]\)/);
});
test('Reproduce la bienvenida una sola vez cuando se abre y el sonido está habilitado',async()=>{
 const h=harness();await eventLoop();assert.deepEqual(h.plays,['local-mp3']);assert.equal(h.state(),'played');
 h.instances[0].onended();h.click();vm.runInContext('playWelcome()',h.context);
 assert.equal(h.plays.length,1);assert.equal(h.state(),'done');
});
test('Si se bloquea el autoplay, espera a una interacción y reproduce una sola vez',async()=>{
 const h=harness({blocked:true});await eventLoop();assert.equal(h.state(),'pending');h.release();h.click();
 await eventLoop();assert.equal(h.state(),'played');h.click();assert.equal(h.plays.length,2);
});
test('Primer toque en Calcular ruta: conserva la bienvenida de ruta sin duplicarla',async()=>{
 const h=harness({blocked:true});await eventLoop();h.release();h.click(true);h.soundRoute();
 assert.equal(h.plays.length,1);assert.deepEqual(h.routeSpeech,[['Bienvenido.','Introduce tu destino para comenzar.']]);assert.equal(h.state(),'done');
});
test('El silencio persistido impide reproducir tanto la bienvenida como la frase de ruta',async()=>{
 const h=harness({muted:true});await eventLoop();h.click();h.soundRoute();assert.equal(h.plays.length,0);assert.equal(h.routeSpeech.length,0);
});
test('La navegación interrumpe la bienvenida sin solapar locuciones',async()=>{
 const h=harness();await eventLoop();h.soundRoute();assert.equal(h.state(),'done');assert.ok(h.paused()>0);assert.equal(h.routeSpeech.length,1);
});
test('No reproduce al cargar en segundo plano; puede empezar al volver visible',async()=>{
 const h=harness({hidden:true});await eventLoop();assert.equal(h.plays.length,0);
 h.context.document.hidden=false;vm.runInContext('playWelcome()',h.context);assert.equal(h.plays.length,1);
});
