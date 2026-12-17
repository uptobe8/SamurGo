const {test}=require('node:test'),assert=require('node:assert/strict'),fs=require('node:fs');
const html=fs.readFileSync(__dirname+'/../index-fuentes.html','utf8');
test('Home exposes independent route, map, GPS, traffic, vehicle, settings and history actions',()=>{for(const key of ['route','map','gps','traffic','vehicle','settings','history'])assert.match(html,new RegExp('data-home-action="'+key+'"'));});
test('Vehicle profile is outside the route flow and has a reset action',()=>{assert.match(html,/id="vehicle-settings"/);assert.match(html,/id="profile-clear"/);assert.doesNotMatch(html.match(/<div id="route-options"[\s\S]*?<section[^>]*id="comparison"/)[0],/id="profile-height"/);});
