import {Capacitor,registerPlugin} from '@capacitor/core';
import {Geolocation} from '@capacitor/geolocation';
const Tracking=registerPlugin('SamurTracking');
if(Capacitor.isNativePlatform()){
  let watcher=null,serial=0;
  async function permission(){const p=await Geolocation.checkPermissions();if(p.location==='granted')return;const requested=await Geolocation.requestPermissions({permissions:['location']});if(requested.location!=='granted')throw Object.assign(new Error('Permiso denegado'),{code:'DENIED'});}
  async function clearWatch({id}){if(!watcher||watcher.id!==id)return;const w=watcher;watcher=null;clearInterval(w.timer);document.removeEventListener('visibilitychange',w.poll);await Tracking.stop();}
  window.SamurNativeGeo={
    checkPermissions:()=>Geolocation.checkPermissions(),
    trackingDiagnostics:()=>Tracking.latest().then(r=>({running:r.running,backgroundFixes:r.backgroundFixes})),
    getCurrentPosition:async options=>{await permission();return Geolocation.getCurrentPosition(options);},
    watchPosition:async(options,callback)=>{await permission();if(watcher)await clearWatch({id:watcher.id});const id=String(++serial),w={id,last:0,busy:false,timer:null,poll:null,started:Date.now()};watcher=w;
      try{await Tracking.start();}catch(e){if(watcher===w)watcher=null;throw e;}
      if(watcher!==w){await Tracking.stop();throw Error('Seguimiento cancelado');}
      w.poll=async()=>{if(watcher!==w||w.busy||document.hidden)return;w.busy=true;try{const result=await Tracking.latest();if(watcher!==w)return;if(result.error)callback(null,{message:result.error,code:'UNAVAILABLE'});else if(result.position&&result.position.timestamp>w.last){w.last=result.position.timestamp;callback(result.position,null);}else if(!result.running&&Date.now()-w.started>5000)callback(null,{message:'Servicio GPS detenido',code:'UNAVAILABLE'});}catch(e){if(watcher===w)callback(null,e);}finally{w.busy=false;}};
      w.timer=setInterval(w.poll,1000);document.addEventListener('visibilitychange',w.poll);await w.poll();return id;},clearWatch
  };
}
