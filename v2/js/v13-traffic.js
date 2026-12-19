'use strict';
(()=>{
const url='https://infocar.dgt.es/datex2/v3/dgt/SituationPublication/incidencias.xml';
const tags=(node,name)=>Array.from(node.getElementsByTagNameNS('*',name));
const text=(node,name)=>tags(node,name)[0]?.textContent?.trim()||'';
function parse(xml,now=Date.now()){
 const doc=new DOMParser().parseFromString(xml,'application/xml');if(doc.querySelector('parsererror'))throw Error('XML DATEX II no válido');
 const publication=tags(doc,'payloadPublication').find(n=>tags(n,'situation').length||/SituationPublication/.test(n.getAttribute('xsi:type')||''))||tags(doc,'situationPublication')[0];if(!publication)throw Error('Publicación de incidencias no reconocida');
 const timestamp=Date.parse(text(publication,'publicationTime'));if(!Number.isFinite(timestamp)||timestamp>now+120000||now-timestamp>600000)throw Error('Publicación DGT sin fecha válida o desactualizada');
 const seen=new Set(),incidents=[];
 for(const row of tags(publication,'situationRecord').slice(0,20000)){
  const id=row.getAttribute('id')||'';if(!id||seen.has(id))continue;
  const validity=text(row,'validityStatus'),begin=text(row,'overallStartTime'),end=text(row,'overallEndTime'),start=Date.parse(begin),finish=Date.parse(end);
  if(validity!=='active'||!Number.isFinite(start)||start>now||(Number.isFinite(finish)&&finish<now))continue;
  const coords=tags(row,'pointCoordinates');if(coords.length!==1)continue;
  const la=text(coords[0],'latitude'),lo=text(coords[0],'longitude');if(!la||!lo)continue;const p=[Number(la),Number(lo)];if(!p.every(Number.isFinite)||Math.abs(p[0])>85||Math.abs(p[1])>180)continue;
  const road=text(row,'roadNumber'),kind=text(row,'roadOrCarriagewayOrLaneManagementType'),direction=text(row,'trafficDirection')||text(row,'directionBound');
  const type=row.getAttribute('xsi:type')||row.localName;
  const description=[road,kind||type,direction].filter(Boolean).join(' · ').slice(0,240);
  seen.add(id);incidents.push({id,p,name:'DGT · '+(road||'Incidencia'),description,begin,end,stamp:new Date(timestamp).toISOString(),source:'DGT',road,kind,direction,closure:kind==='roadClosed'});
 }
 return {at:timestamp,receivedAt:now,incidents};
}
let cache=null,pending=null;
async function refresh(request,force=false){if(pending)return pending;if(cache&&!force&&Date.now()-cache.receivedAt<60000)return cache;pending=(async()=>{try{const data=parse(await request(url,'text'));cache=data;return data;}catch{cache=null;return null;}})();try{return await pending;}finally{pending=null;}}
window.SamurV13Traffic={parse,refresh,url};})();
