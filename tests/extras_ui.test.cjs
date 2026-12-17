const {test}=require('node:test'),assert=require('node:assert/strict'),fs=require('node:fs'),vm=require('node:vm');
const html=fs.readFileSync(__dirname+'/../index-fuentes.html','utf8');
class Element{
 constructor(){this.listeners={};this.children=[];this.dataset={};this.style={};this.hidden=false;this.checked=false;this.value='';this.textContent='';this.disabled=false;const s=new Set();this.classList={toggle:(k,v)=>{if(v===undefined)v=!s.has(k);v?s.add(k):s.delete(k);return v;},remove:k=>s.delete(k),add:k=>s.add(k),contains:k=>s.has(k)};}
 addEventListener(k,f){(this.listeners[k]??=[]).push(f);}
 removeEventListener(k,f){this.listeners[k]=(this.listeners[k]||[]).filter(x=>x!==f);}
 async emit(k,e={}){for(const f of this.listeners[k]||[])await f({preventDefault(){},target:this,...e});}
 append(...c){this.children.push(...c)} replaceChildren(...c){this.children=c} setAttribute(k,v){this[k]=v;} close(){this.open=false;} showModal(){this.open=true;} focus(){} select(){}
}
function setup(seed={}){
 const byId=new Map();for(const m of html.matchAll(/<[^>]+\bid="([^"]+)"[^>]*>/g)){const el=new Element();el.hidden=/\bhidden\b/.test(m[0]);byId.set(m[1],el);}
 byId.get('sheet').open=false;
 const actions={};const home=[...html.matchAll(/data-home-action="([^"]+)"/g)].map(m=>{const e=new Element();e.dataset.homeAction=m[1];actions[m[1]]=e;return e;});
 const menu=[...html.matchAll(/data-action="([^"]+)"/g)].map(m=>{const e=new Element();e.dataset.action=m[1];return e;});
 const doc=new Element();doc.body=new Element();doc.querySelector=s=>{const e=byId.get(s.slice(1));assert.ok(e,'Missing '+s);return e;};doc.querySelectorAll=s=>s==='[data-home-action]'?home:menu;doc.createElement=()=>new Element();doc.hidden=false;
 const store=new Map(Object.entries(seed).map(([k,v])=>['samur-v10-'+k,JSON.stringify(v)]));
 class MapFake{constructor(){this.routes=[];this.tiles=new Map();this.z=16;this.active=0;this.layer='base';}render(){} locate(){} fit(){} zoom(){}}
 const context={window:{location:{protocol:'file:'},addEventListener(){}},document:doc,navigator:{onLine:true,permissions:{query:async()=>({state:'granted'})}},MapMath:{valid:p=>Array.isArray(p)&&p.length===2&&p.every(Number.isFinite)},RealMap:MapFake,console,URL,AbortController,Event,Date,JSON,localStorage:{getItem:k=>store.get(k)??null,setItem:(k,v)=>store.set(k,v),removeItem:k=>store.delete(k)},confirm:()=>true,prompt:()=> 'Hospital de prueba',matchMedia:()=>({matches:false,addEventListener(){}}),requestAnimationFrame:f=>f(),setTimeout,clearTimeout,setInterval:()=>0,clearInterval,Audio:class{play(){this.onplaying?.();return Promise.resolve();}pause(){}}};
 context.window.scrollTo=()=>{};context.window.SamurDB={get:async()=>null,set:async()=>{},open:async()=>{},prune:async()=>{},count:async()=>0,info:()=> 'test'};context.window.SamurVoiceClips={'Bienvenido.':'test','Bienvenido. Introduce tu destino para comenzar.':'test2'};context.window.SamurVoice={createPlayer:()=>({cancel(){},play(){return true;}})};
 context.window.SamurLocation={LIMITS:{maxAge:30000},environment:()=>({}),permission:async()=> 'granted'};context.window.SamurRouting={modes:{ambulance:'Ambulancia',fast:'Rápida'},limits:{},profile:x=>x};context.window.SamurTraffic={};context.SamurNavigation={};
 vm.createContext(context);vm.runInContext(fs.readFileSync(__dirname+'/../js/extras.js','utf8'),context);vm.runInContext(fs.readFileSync(__dirname+'/../js/home.js','utf8'),context);
 return {byId,actions,store,context};
}
test('Arranque íntegro de Home, selección de coordenadas, favorito, ajustes y recuperación del destino (DOM emulado)',async()=>{
 const x=setup({prefs:{theme:'night',drive:true,awake:true,resume:true},resume:{name:'Destino anterior',p:[40.42,-3.71],mode:'fast',at:Date.now()}});
 await new Promise(r=>setImmediate(r));
 assert.equal(x.byId.get('welcome-screen').hidden,false);assert.equal(x.byId.get('resume-route').hidden,false);
 await x.byId.get('resume-route').emit('click');assert.equal(x.byId.get('route-options').hidden,false);assert.equal(x.byId.get('routing-mode').value,'fast');
 await x.byId.get('favorite-save').emit('click');assert.match(x.byId.get('favorite-status').textContent,/guardado/);assert.equal(JSON.parse(x.store.get('samur-v10-favorites'))[0].name,'Hospital de prueba');
 await x.actions.settings.emit('click');assert.equal(x.byId.get('app-settings').hidden,false);assert.equal(x.byId.get('setting-resume').checked,true);
 x.byId.get('setting-theme').value='day';x.byId.get('setting-resume').checked=false;await x.byId.get('save-settings').emit('click');
 assert.equal(JSON.parse(x.store.get('samur-v10-prefs')).theme,'day');assert.equal(x.byId.get('resume-route').hidden,true);assert.equal(x.store.has('samur-v10-resume'),false);
});
