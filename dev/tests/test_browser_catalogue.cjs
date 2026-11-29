const assert=require('node:assert/strict'),fs=require('node:fs'),vm=require('node:vm');
const {webcrypto}=require('node:crypto');
const header=fs.readFileSync('firmware/my_components/onx_config_web/ha_browser.h','utf8');
const js=header.split('R"ONXJS(')[1].split(')ONXJS"')[0];
const states=Array.from({length:12000},(_,i)=>({entity_id:'sensor.test_'+i,attributes:{friendly_name:'Sensor '+i}}));
states.push({entity_id:'climate.calentador',attributes:{friendly_name:'Calentador'}},{entity_id:'media_player.room',attributes:{friendly_name:'Room player'}},{entity_id:'light.rgb',attributes:{supported_color_modes:['rgb']}},{entity_id:'weather.home',attributes:{}},{entity_id:'person.unsupported',attributes:{}});
const deviceDomains=['fan','number','input_number','select','input_select','scene','button','input_button','camera','vacuum','lock','alarm_control_panel'];
for(const domain of deviceDomains)states.push({entity_id:domain+'.test',attributes:{friendly_name:domain+' test'}});
const storage=new Map(),sessionStorage={getItem:k=>storage.get(k)||null,setItem:(k,v)=>storage.set(k,v),removeItem:k=>storage.delete(k)};
const commands=[],http=[],urls=[];
class Socket {
 constructor(url){urls.push(String(url));queueMicrotask(()=>this.onmessage({data:JSON.stringify({type:'auth_required'})}))}
 send(text){const request=JSON.parse(text);commands.push(request.type);
  if(request.type==='auth'){assert.equal(request.access_token,'browser-secret');queueMicrotask(()=>this.onmessage({data:JSON.stringify({type:'auth_ok'})}));return}
  const result=request.type==='frontend/get_icons'?{resources:request.category==='entity'?{weather_provider:{sensor:{temperature:{default:'mdi:weather-fog'}}}}:{sensor:{temperature:{default:'mdi:thermometer'}}}}:request.type==='get_states'?states:request.type==='config/entity_registry/list_for_display'?{entities:[{ei:'climate.calentador',di:'heater',ic:'mdi:radiator'},{ei:'sensor.test_0',pl:'weather_provider',tk:'temperature'}]}:request.type==='config/device_registry/list'?[{id:'heater',area_id:'kitchen'}]:[{area_id:'kitchen',name:'Kitchen'}];
  queueMicrotask(()=>this.onmessage({data:JSON.stringify({id:request.id,type:'result',success:true,result})}));
 }
 close(){this.onclose?.()}
}
const context={ONX_PANEL:true,URL,URLSearchParams,crypto:webcrypto,TextEncoder,btoa:s=>Buffer.from(s,'binary').toString('base64'),setTimeout,clearTimeout,WebSocket:Socket,window:{sessionStorage},location:{origin:'http://192.168.10.52',search:'',assign:url=>urls.push(url)},history:{replaceState(){}},fetch:async(url,options)=>{http.push({url,options});return {ok:true,json:async()=>({access_token:'browser-secret',refresh_token:'refresh-secret',expires_in:1800})}}};
vm.runInNewContext(js,context);const {catalogue,search,Client,baseUrl}=context.OnxHA;
(async()=>{
 const client=new Client(sessionStorage);sessionStorage.setItem('onx.ha.auth',JSON.stringify({base:'http://ha.local:8123',access:'browser-secret',refresh:'refresh-secret',expires:Date.now()+60000}));
 const items=await client.load();assert.equal(items.length,12018);assert(client.ready);assert.equal(http.length,0);assert(urls.every(u=>u.startsWith('ws://ha.local:8123/')));
 for(const domain of deviceDomains)assert.equal(search(items,'',domain).total,1);
 const match=search(items,'calentador','climate');assert.equal(match.total,1);assert.equal(match.items[0].area,'Kitchen');assert.equal(match.items[0].icon,'mdi:radiator');assert.equal(match.items[0].iconOverride,'1');
 // HA can render an integration icon without either an icon state attribute or registry override.
 assert.equal(items.find(i=>i.entity==='sensor.test_0').icon,'mdi:weather-fog');
 assert(commands.includes('frontend/get_icons'));
 const madrid=catalogue([{entity_id:'sensor.madrid_piso_temperature',state:'16.63',attributes:{device_class:'temperature'}}],
  {entities:[{ei:'sensor.madrid_piso_temperature',ic:'mdi:weather-fog'}]},[],[],
  {entity_component:{sensor:{temperature:{default:'mdi:thermometer'}}}});
 assert.equal(madrid[0].icon,'mdi:weather-fog');assert.equal(madrid[0].iconOverride,'1');
 const inferred=catalogue([{entity_id:'sensor.temperature',state:'16',attributes:{device_class:'temperature'}},
  {entity_id:'binary_sensor.door',state:'on',attributes:{device_class:'door'}}],[],[],[],
  {entity_component:{sensor:{temperature:{default:'mdi:thermometer'}},binary_sensor:{door:{default:'mdi:door-closed',state:{on:'mdi:door-open'}}}}});
 assert.equal(inferred.find(i=>i.entity==='sensor.temperature').icon,'mdi:thermometer');
 assert.equal(inferred.find(i=>i.entity==='binary_sensor.door').icon,'mdi:door-open');
 const icons=catalogue([{entity_id:'fan.test',attributes:{icon:'mdi:fan'}},{entity_id:'light.test',attributes:{icon:'javascript:bad'}}]);assert.equal(icons.find(i=>i.entity==='fan.test').icon,'mdi:fan');assert.equal(icons.find(i=>i.entity==='fan.test').iconOverride,'0');assert.equal(icons.find(i=>i.entity==='light.test').icon,'');
 assert.equal(search(items,'','sensor').total,12000);assert.equal(search(items,'','sensor',30).items.length,30);
 assert.equal(search(items,'','light').items[0].type,'RGB Light');
 assert.equal(search(items,'','switch').total,2);assert.equal(search(items,'','actions').total,0);
 sessionStorage.setItem('onx.ha.auth',JSON.stringify({base:'http://ha.local:8123',access:'expired',refresh:'refresh-secret',expires:0}));
 await client.load();assert.equal(http.length,1);assert.equal(http[0].url,'http://ha.local:8123/auth/token');assert(!http.some(r=>r.url.includes('192.168.10.52')));
 client.disconnect();assert.equal(sessionStorage.getItem('onx.ha.auth'),null);assert.deepEqual(Array.from(client.items,item=>item.entity),['[Local] Dashboard','[Local] Assist']);await assert.rejects(()=>client.token(),/Connect/);
 context.location.search='?code=bogus&state=invalid';await assert.rejects(()=>client.finishLogin(),/expired/);assert.equal(http.length,1);
 context.location.search='';await client.login('http://ha.local:8123');const flow=JSON.parse(sessionStorage.getItem('onx.ha.flow'));assert(flow.state.length>=32);assert(flow.verifier);assert(urls.at(-1).includes('code_challenge='));
 context.location.search='?code=valid&state='+flow.state;await client.finishLogin();assert.equal(http.length,2);assert(http[1].options.body.has('code_verifier'));assert.equal(sessionStorage.getItem('onx.ha.flow'),null);
 assert.throws(()=>baseUrl('javascript:alert(1)'));assert.throws(()=>baseUrl('https://user:pass@ha.local'));
 // Session-only logins migrate; closing the tab must not discard refresh credentials.
 const durable=new Map();context.window.localStorage={getItem:k=>durable.get(k)||null,setItem:(k,v)=>durable.set(k,v),removeItem:k=>durable.delete(k)};
 const remembered=new Client();assert(remembered.read('onx.ha.auth'));assert.equal(sessionStorage.getItem('onx.ha.auth'),null);
 storage.clear();const reopened=new Client();const redirects=urls.filter(u=>u.includes('/auth/authorize')).length;
 await reopened.load();assert(reopened.ready);assert.equal(urls.filter(u=>u.includes('/auth/authorize')).length,redirects);
 const stored=reopened.read('onx.ha.auth');stored.expires=0;context.window.localStorage.setItem('onx.ha.auth',JSON.stringify(stored));
 await reopened.token();assert(reopened.read('onx.ha.auth').expires>Date.now());
 reopened.disconnect();assert.equal(context.window.localStorage.getItem('onx.ha.auth'),null);assert.equal(new Client().read('onx.ha.auth'),null);
 const page=fs.readFileSync('firmware/my_components/onx_config_web/config_page.h','utf8');for(const script of page.matchAll(/<script>([\s\S]*?)<\/script>/g))new vm.Script(script[1]);
 assert(!page.includes("op:'search'"));assert(!page.includes("op:'refresh'"));
 const interval=fs.readFileSync('firmware/packages/features/normal_mode/normal_mode_interval.yaml','utf8');assert(!interval.includes('maintain_ha_websocket('));
 const source=fs.readFileSync('firmware/src/custom_logic.h','utf8');assert(source.includes('MAX_HA_ENTITY_COUNT = 501;'));assert(source.includes('ha-selected-entities-v5-chunk'));
 const selects=fs.readFileSync('firmware/packages/features/normal_mode/normal_mode_entities.yaml','utf8').split('\nselect:\n')[1].split('\nswitch:')[0];assert.equal((selects.match(/internal: true/g)||[]).length,21);
 console.log('Browser catalogue: 12,000 entities, metadata, paging, OAuth/PKCE, token refresh, device isolation passed');
})().catch(error=>{console.error(error);process.exitCode=1});
