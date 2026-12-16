#pragma once
// The setup page: one page, English, for a phone. Talks to the /api routes in src/hw/web.cpp.

static const char PAGE_HTML[] = R"HTML(<!DOCTYPE html>
<html lang="en"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>Swabian Word Clock</title>
<style>
:root{color-scheme:light dark;--bg:#f4f1ea;--card:#fffdf8;--ink:#1d1b18;--soft:#6b645a;--line:#d9d2c4;--accent:#9a3d55}
@media(prefers-color-scheme:dark){:root{--bg:#1c1a17;--card:#26231f;--ink:#efe9df;--soft:#a69e92;--line:#3a362f;--accent:#e0809a}}
*{box-sizing:border-box}body{margin:0;background:var(--bg);color:var(--ink);font:16px/1.45 system-ui,sans-serif}
main{max-width:560px;margin:0 auto;padding:16px}
h1{font-size:1.3rem;margin:.2rem 0 1rem;display:flex;justify-content:space-between;align-items:baseline}
h1 small{font-size:.8rem;color:var(--soft);font-weight:400}
section{background:var(--card);border:1px solid var(--line);border-radius:12px;padding:14px 16px;margin:0 0 14px}
h2{font-size:1rem;margin:0 0 .6rem}
.row{display:flex;gap:10px;align-items:center;margin:.45rem 0;flex-wrap:wrap}
.row>label:first-child{min-width:7.5rem;color:var(--soft)}
.big{font-size:2rem;font-weight:600;letter-spacing:.02em}
.soft{color:var(--soft);font-size:.9rem}
input[type=range]{flex:1;min-width:140px}
input[type=text],input[type=password],select{font:inherit;padding:8px;border:1px solid var(--line);border-radius:8px;background:transparent;color:inherit}
button{font:inherit;padding:9px 14px;border-radius:9px;border:1px solid var(--line);background:transparent;color:inherit;cursor:pointer}
button.primary{background:var(--accent);border-color:var(--accent);color:#fff}
.msg{min-height:1.2em;font-size:.9rem;color:var(--accent)}
pre{white-space:pre-wrap;font-size:.8rem;max-height:320px;overflow:auto}
</style></head><body><main>
<h1>Swabian Word Clock <small id="ver"></small></h1>

<section>
  <div class="big" id="time">--:--</div>
  <div class="soft" id="source">&nbsp;</div>
  <div class="row soft"><span id="home"></span><span id="light"></span></div>
  <div class="row"><button class="primary" id="settime">Set time from this phone</button></div>
  <div class="msg" id="timemsg"></div>
</section>

<section>
  <h2>Display</h2>
  <div class="row"><label>Phrasing</label>
    <label><input type="radio" name="style" value="traditional"> Traditional</label>
    <label><input type="radio" name="style" value="mixed"> Mixed</label></div>
  <div class="row"><label for="sisch">’S ISCH</label><label><input type="checkbox" id="sisch"> lit</label></div>
  <div class="row"><label for="warmth">Warmth</label><span class="soft">warmer</span>
    <input type="range" id="warmth" min="0" max="100"><span class="soft">cooler</span></div>
  <div class="row"><label for="brightest">Brightest</label><input type="range" id="brightest" min="10" max="100"><span id="brightestv"></span></div>
  <div class="row"><label for="darkest">Darkest</label><input type="range" id="darkest" min="10" max="100"><span id="darkestv"></span></div>
  <div class="soft">The clock shows the brightness while you drag.</div>
  <div class="row"><label for="bday">Birthday</label>
    <select id="bday"></select><select id="bmon"></select><span class="soft">empty = off</span></div>
  <div class="row"><button class="primary" id="save">Save</button></div>
  <div class="msg" id="savemsg"></div>
</section>

<section>
  <h2>Home WiFi</h2>
  <div class="row"><button id="scan">Find networks</button><select id="nets"><option value="">(choose)</option></select></div>
  <div class="row"><input type="text" id="ssid" placeholder="network name" autocapitalize="off">
    <input type="password" id="wpass" placeholder="password"></div>
  <div class="row"><button class="primary" id="join">Join</button><button id="forget">Forget</button></div>
  <div class="msg" id="wifimsg"></div>
</section>

<section>
  <h2>Updates</h2>
  <div class="row"><label><input type="checkbox" id="auto"> install automatically</label></div>
  <div class="soft" id="lastcheck"></div>
  <div class="row"><button id="check">Check now</button></div>
  <div class="row"><input type="file" id="file" accept=".bin"><button id="upload">Upload firmware file</button></div>
  <div class="msg" id="updmsg"></div>
</section>

<section>
  <h2>Test</h2>
  <div class="row"><button data-test="words">Words one by one</button><button data-test="greeting">Greeting</button>
    <button data-test="current">Current test</button><button data-test="stop">Stop</button></div>
  <div class="row"><button data-test="dcf">Listen for DCF77 now</button>
    <span class="soft">the WiFi goes off for up to 10 minutes</span></div>
  <div class="msg" id="testmsg"></div>
</section>

<section>
  <details id="logbox"><summary>Log</summary><pre id="log"></pre></details>
  <div class="row soft">Setup WiFi password: <span id="pw">••••••••••</span><button id="showpw">show</button></div>
  <div class="soft" id="boots"></div>
</section>
</main>
<script>
const $=id=>document.getElementById(id);
let st=null,formLoaded=false;
async function post(url,data){const r=await fetch(url,{method:'POST',body:new URLSearchParams(data)});
  const t=await r.text();if(!r.ok)throw new Error(t||r.statusText);return t;}
function say(id,t){$(id).textContent=t;}
function ago(s){if(s<0)return 'never';if(s<90)return s+' s ago';if(s<5400)return Math.round(s/60)+' min ago';
  if(s<172800)return Math.round(s/3600)+' h ago';return Math.round(s/86400)+' days ago';}
const SRC={internet:'internet time',dcf77:'DCF77',phone:'a phone',rtc:'the clock module',none:'nothing yet'};
for(let d=0;d<=31;d++)$('bday').add(new Option(d?d:'',d));
['','Jan','Feb','Mar','Apr','May','Jun','Jul','Aug','Sep','Oct','Nov','Dec'].forEach((m,i)=>$('bmon').add(new Option(m,i)));
function fill(s){
  document.querySelectorAll('input[name=style]').forEach(r=>r.checked=r.value===s.style);
  $('sisch').checked=s.sisch;$('warmth').value=s.warmth;$('brightest').value=s.brightest;$('darkest').value=s.darkest;
  $('bday').value=s.bday_day;$('bmon').value=s.bday_month;$('auto').checked=s.auto_update;
  $('brightestv').textContent=s.brightest+' %';$('darkestv').textContent=s.darkest+' %';
  if(s.home_ssid&&!$('ssid').value)$('ssid').value=s.home_ssid;formLoaded=true;}
async function refresh(){
  try{st=await (await fetch('/api/status')).json();}catch(e){say('source','not reachable');return;}
  $('ver').textContent='v'+st.version;
  $('time').textContent=st.valid?st.time+' '+st.zone:'no valid time';
  $('source').textContent=st.valid?'set by '+(SRC[st.source]||st.source)+', '+ago(st.synced_ago_s):'set the time below';
  $('home').textContent=st.home_ssid?(st.home_up?'Home WiFi: '+st.home_ssid+', '+st.home_ip:'Home WiFi: '+st.home_ssid+' (not connected)'):'Home WiFi: none';
  $('light').textContent=st.light_ok?'Room light '+st.lux+' lux → '+st.brightness_pct+' %':'Light sensor not answering';
  $('lastcheck').textContent=st.last_check?('Last check '+st.last_check+': '+st.last_check_result):'Not checked yet';
  $('boots').textContent='Restarts: '+st.boots+', last: '+st.reset_reason+(st.test?' · test: '+st.test:'')+(st.listening?' · listening for DCF77':'');
  if(!formLoaded)fill(st);}
setInterval(refresh,5000);refresh();
$('settime').onclick=async()=>{try{await post('/api/time',{utc_ms:Date.now()});say('timemsg','Time set.');refresh();}catch(e){say('timemsg',e.message);}};
let previewAt=0;
for(const id of ['brightest','darkest'])$(id).oninput=()=>{$(id+'v').textContent=$(id).value+' %';
  const now=Date.now();if(now-previewAt>250){previewAt=now;post('/api/preview',{pct:$(id).value}).catch(()=>{});}};
$('save').onclick=async()=>{const style=(document.querySelector('input[name=style]:checked')||{}).value||'traditional';
  try{await post('/api/settings',{style,sisch:$('sisch').checked?1:0,warmth:$('warmth').value,brightest:$('brightest').value,
    darkest:$('darkest').value,bday_day:$('bday').value,bday_month:$('bmon').value,auto_update:$('auto').checked?1:0});
    formLoaded=false;say('savemsg','Saved.');refresh();}catch(e){say('savemsg',e.message);}};
$('auto').onchange=()=>$('save').onclick();
$('scan').onclick=async()=>{say('wifimsg','Searching…');try{await post('/api/scan',{});
  for(let i=0;i<20;i++){await new Promise(r=>setTimeout(r,1500));const r=await fetch('/api/scan');if(r.status===202)continue;
    const list=await r.json();const sel=$('nets');sel.length=1;
    list.sort((a,b)=>b.rssi-a.rssi).forEach(n=>sel.add(new Option(n.ssid+(n.secure?'':' (open)'),n.ssid)));
    say('wifimsg',list.length+' networks found.');return;}
  say('wifimsg','No answer, try again.');}catch(e){say('wifimsg',e.message);}};
$('nets').onchange=()=>{if($('nets').value)$('ssid').value=$('nets').value;};
$('join').onclick=async()=>{try{await post('/api/wifi',{ssid:$('ssid').value,pass:$('wpass').value});
  say('wifimsg','Joining… check the status above in a minute.');}catch(e){say('wifimsg',e.message);}};
$('forget').onclick=async()=>{try{await post('/api/wifi/forget',{});say('wifimsg','Forgotten.');refresh();}catch(e){say('wifimsg',e.message);}};
$('check').onclick=async()=>{say('updmsg','Checking…');try{say('updmsg',await post('/api/update/check',{}));refresh();}catch(e){say('updmsg',e.message);}};
$('upload').onclick=async()=>{const f=$('file').files[0];if(!f){say('updmsg','Choose a .bin file first.');return;}
  const fd=new FormData();fd.append('firmware',f,f.name);say('updmsg','Uploading…');
  try{const r=await fetch('/update',{method:'POST',body:fd});say('updmsg',await r.text());}catch(e){say('updmsg',e.message);}};
document.querySelectorAll('[data-test]').forEach(b=>b.onclick=async()=>{try{say('testmsg',await post('/api/test',{mode:b.dataset.test}));}
  catch(e){say('testmsg',e.message);}});
$('logbox').ontoggle=async()=>{if($('logbox').open)$('log').textContent=await (await fetch('/api/log')).text();};
$('showpw').onclick=()=>{if(st)$('pw').textContent=st.ap_password;};
</script></body></html>)HTML";
