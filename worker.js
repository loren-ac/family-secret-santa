// Family Secret Santa: a small website in one file, for Cloudflare Workers with a D1 database.
//
// SETUP (dash.cloudflare.com, free plan)
//   1. Workers & Pages > Create application > Start with Hello World > name it secret-santa > Deploy.
//   2. D1 SQL database > Create database > name it secret-santa.
//   3. Open the secret-santa Worker > Bindings > Add binding > D1 database.
//      Variable name: DB (capitals). Database: secret-santa.
//   4. On the Worker, choose Edit code, replace everything in worker.js with this file, then Deploy.
//   5. Open the site's address and sign up FIRST. The first account becomes the organizer
//      and gets the link to send to the family.
//
// IF THE ORGANIZER FORGETS THEIR PASSWORD
//   In the D1 database's Console, run:  UPDATE users SET hash = '' WHERE owner = 1;
//   Then sign in straight away with your email and the new password you want.

const PAGE = String.raw`<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<meta name="robots" content="noindex">
<meta name="theme-color" content="#b4182b">
<title>Family Secret Santa</title>
<link rel="icon" href="data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' viewBox='-24 -24 48 48'%3E%3Ccircle r='23' fill='%23b4182b'/%3E%3Cpath d='M0-15 9-3H5L12 8H2.5V14H-2.5V8H-12L-5-3H-9Z' fill='%23fff'/%3E%3C/svg%3E">
<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Figtree:wght@400;600;700&family=Kalam:wght@700&family=Shrikhand&display=swap">
<style nonce="NONCE">
:root{color-scheme:light dark;--red:light-dark(#b4182b,#7a1120);--wine:light-dark(#560c18,#1b060a);--card:light-dark(#fff,#3c141c);--ink:light-dark(#3a0a12,#ffe8e3);--line:light-dark(#e0a79d,#7d3a46);--blush:light-dark(#ffe2dc,#2b0d13);--sun:#ffc53d;--dark:#3a0a12}
*{box-sizing:border-box;min-width:0}[hidden]{display:none!important}
body{margin:0;min-height:100vh;display:flex;flex-direction:column;background:var(--red);color:#fff;font:16px/1.5 Figtree,system-ui,sans-serif;overflow-x:clip}
h1,h2{font-family:Shrikhand,Georgia,serif;font-weight:400;line-height:1.08;margin:0;text-wrap:balance;overflow-wrap:anywhere}
h1{font-size:clamp(38px,8vw,56px)}h2{font-size:28px}p{margin:0;max-width:60ch}
.in{width:100%;max-width:1000px;margin-inline:auto;padding-inline:max(5vw,16px)}
#garland{display:block;width:100%;height:112px;flex:none}
main{flex:1;padding-block:10px 48px;display:grid;gap:26px;align-content:start}
.lead{font-size:18px;margin-top:10px}
.card{background:var(--card);color:var(--ink);border-radius:14px;padding:22px 20px;display:grid;gap:16px;max-width:460px;width:100%}
label{display:grid;gap:5px;font-weight:600}label small{font-weight:400;font-size:14px}
input,textarea{font:inherit;font-weight:400;font-size:16px;width:100%;min-height:48px;padding:10px 12px;border:2px solid var(--line);border-radius:10px;background:var(--card);color:var(--ink)}
textarea{min-height:92px;resize:vertical}
button{font:inherit;color:inherit;font-weight:700;min-height:46px;padding:9px 18px;border:0;border-radius:10px;background:none;cursor:pointer}
button:disabled{opacity:.6;cursor:progress}
.go{background:var(--sun);color:var(--dark)}.alt{box-shadow:inset 0 0 0 2px currentColor}.txt{padding-inline:4px;font-weight:600;text-decoration:underline;text-underline-offset:3px}
:focus-visible{outline:3px solid var(--sun);outline-offset:3px}
.row{display:flex;flex-wrap:wrap;gap:10px;align-items:center}
.err{color:light-dark(#a50f24,#ff9d92);font-weight:600}.err:empty{display:none}
.note{background:#fff;color:var(--dark);border-radius:10px;padding:12px 16px;font-weight:600;max-width:460px}
#env{position:relative;display:block;width:100%;max-width:460px;padding:0;border-radius:14px;color:var(--dark);transition:transform .18s}
#env:hover{transform:translateY(-3px) rotate(-.6deg)}#env svg{display:block;width:100%}
#env span{position:absolute;inset:auto 12px 7%;font:700 clamp(20px,6vw,26px)/1.2 Kalam,cursive;text-align:center;overflow:hidden;text-overflow:ellipsis;white-space:nowrap}
#open{animation:up .5s cubic-bezier(.2,.9,.3,1.1)}
#open h2{font-size:clamp(38px,11vw,56px)}#openNotes{white-space:pre-wrap;overflow-wrap:anywhere;border-top:1px solid var(--line);padding-top:14px}
@keyframes up{from{transform:translateY(50px) scale(.95);opacity:0}}
.band{background:var(--wine);color:#ffe8e3;padding-block:36px}#foot{padding-block:18px}#family:not([hidden])+#foot{border-top:1px solid #ffffff3d}
.band .in{display:grid;gap:18px}
ul{list-style:none;margin:0;padding:0}
#people li{display:grid;grid-template-columns:minmax(0,1fr) auto;gap:2px 16px;align-items:center;padding:12px 0;border-top:1px solid #ffffff3d}
#people b,#people small{display:block;overflow-wrap:anywhere}#people small{font-size:14px;opacity:.85}
#link{max-width:460px}.grow{flex:1 1 220px}
dialog{border:0;border-radius:16px;padding:22px 20px;width:min(460px,calc(100vw - 24px));background:var(--card);color:var(--ink)}dialog::backdrop{background:#2a060ccc}
dialog>*+*{margin-top:14px}
@media(max-width:560px){#people li{grid-template-columns:minmax(0,1fr)}#people .row{gap:18px;margin-left:-4px}}
@media(min-width:820px){.two{display:grid;grid-template-columns:1fr 1fr;gap:48px;align-items:start}}
@media(prefers-reduced-motion:reduce){*{animation:none!important;transition:none!important}}
</style>
</head>
<body>
<svg id="garland" aria-hidden="true"></svg>
<main class="in">
  <header>
    <h1>Secret Santa <span id="yr"></span></h1>
    <p class="lead" id="lead">Loading…</p>
  </header>
  <p class="note" id="note" role="status" hidden></p>

  <form class="card" id="vSignup" hidden>
    <h2>Sign up</h2>
    <label>Your name<input id="suName" name="name" autocomplete="name" maxlength="60" required></label>
    <label>Email<input id="suEmail" name="email" type="email" autocomplete="username" maxlength="200" required></label>
    <label>Password<small>At least 8 characters.</small><input id="suPass" name="password" type="password" autocomplete="new-password" minlength="8" required></label>
    <p class="err" role="alert"></p>
    <div class="row"><button class="go">Sign up</button><button type="button" class="txt" data-go="login" id="toLogin">I already signed up</button></div>
  </form>

  <form class="card" id="vLogin" hidden>
    <h2>Sign in</h2>
    <label>Email<input id="liEmail" name="email" type="email" autocomplete="username" maxlength="200" required></label>
    <label>Password<input id="liPass" name="password" type="password" autocomplete="current-password" required></label>
    <p class="err" role="alert"></p>
    <div class="row"><button class="go">Sign in</button><button type="button" class="txt" data-go="signup" id="toSignup">I’m new here</button></div>
    <p id="loginHelp"></p>
  </form>

  <form class="card" id="vReset" hidden>
    <h2>Pick a new password</h2>
    <label>Email<input id="rsEmail" name="email" type="email" autocomplete="username" readonly></label>
    <label>New password<small>At least 8 characters.</small><input id="rsPass" name="password" type="password" autocomplete="new-password" minlength="8" required></label>
    <p class="err" role="alert"></p>
    <div class="row"><button class="go">Save password</button></div>
  </form>

  <div id="vHome" class="two" hidden>
    <div>
      <button id="env" type="button" hidden aria-label="Open your envelope">
        <svg viewBox="0 0 200 140" aria-hidden="true"><rect width="200" height="140" rx="6" fill="#fff"/><path d="M0 0H200V6L108 86Q100 93 92 86L0 6Z" fill="#3a0a12" opacity=".13"/><path d="M2 138 84 72M198 138 116 72" stroke="#3a0a12" stroke-opacity=".16" stroke-width="2"/><path d="M6 0H194Q200 0 197 4L107 80Q100 86 93 80L3 4Q0 0 6 0Z" fill="#fff"/><path d="M3 4 93 80Q100 86 107 80L197 4" fill="none" stroke="#3a0a12" stroke-opacity=".22" stroke-width="1.5"/><g transform="translate(100 72)"><path d="M-21 2C-23-12-12-22 1-21S23-11 21 3 10 22-2 21-20 14-21 2Z" fill="#8f1022"/><path d="M-15-9C-9-18 6-19 13-11" fill="none" stroke="#e0596a" stroke-width="2.5" stroke-linecap="round"/><circle r="13.5" fill="#75091a"/><path d="M0-10 6-2H3L8 5H1.6V9H-1.6V5H-8L-3-2H-6Z" fill="#f3b5b0"/></g></svg>
        <span id="envName"></span>
      </button>
      <section class="card" id="open" hidden>
        <div><p>You’re giving to</p><h2 id="openWho"></h2></div>
        <p id="openNotes"></p>
        <div class="row"><button type="button" class="go" id="bHide">Close envelope</button><button type="button" class="txt" id="bEdit">Change</button></div>
      </section>
      <form class="card" id="fPick" hidden>
        <h2 id="hPick">Who do you have?</h2>
        <label>Their name<input id="pWho" maxlength="80" autocomplete="off" required></label>
        <label>Gift ideas<small>Only you see these. Add to them all year.</small><textarea id="pNotes" maxlength="2000"></textarea></label>
        <p class="err" role="alert"></p>
        <div class="row"><button class="go">Save</button><button type="button" id="bCancel">Cancel</button></div>
      </form>
    </div>
    <div id="pastBox" hidden><h2>Past years</h2><ul id="past" class="lead"></ul></div>
  </div>
</main>

<section class="band" id="family" hidden><div class="in">
  <div><h2>Your family</h2><p class="lead">Send this link to everyone who’s playing. They need it to sign up.</p></div>
  <div class="row"><input id="link" class="grow" readonly aria-label="Family sign-up link"><button type="button" class="go" id="bCopy">Copy link</button></div>
  <p>You can see who has saved an answer, but not what it is.</p>
  <ul id="people"></ul>
  <div><button type="button" class="txt" id="bNewCode">Replace the family link</button></div>
</div></section>
<section class="band" id="foot" hidden><div class="in"><div class="row"><span id="meMail"></span><button type="button" class="txt" id="bOut">Sign out</button></div></div></section>

<dialog id="dReset" aria-labelledby="hReset">
  <h2 id="hReset"></h2>
  <p>Send this link privately, by text for example. It works once and lasts 3 days.</p>
  <input id="resetLink" readonly aria-label="Password reset link">
  <div class="row"><button type="button" class="go" id="bCopyReset">Copy link</button><button type="button" id="bCloseReset">Done</button></div>
</dialog>

<script nonce="NONCE">
{
const $=function(i){return document.getElementById(i)};
const VIEWS=['vSignup','vLogin','vReset','vHome'];
let me=null, fresh=false, code='', token='';

const api=async function(path,body){
  let r;
  try{r=await fetch('/api/'+path,body?{method:'POST',headers:{'content-type':'application/json'},body:JSON.stringify(body)}:{})}
  catch(e){throw new Error('No connection. Check your internet and try again.')}
  const d=await r.json().catch(function(){return {}});
  if(!r.ok)throw new Error(d.error||'Something went wrong. Try again.');
  return d;
};
const clean=function(s){return s.trim().toLowerCase()};
// The password never leaves this browser: it is stretched here and only the result is sent.
const stretch=async function(email,pass){
  const e=new TextEncoder(),k=await crypto.subtle.importKey('raw',e.encode(pass.normalize('NFKC')),'PBKDF2',false,['deriveBits']);
  const b=await crypto.subtle.deriveBits({name:'PBKDF2',hash:'SHA-256',salt:e.encode('secret-santa:'+email),iterations:600000},k,256);
  return Array.from(new Uint8Array(b),function(x){return x.toString(16).padStart(2,'0')}).join('');
};
const show=function(v){for(const x of VIEWS)$(x).hidden=x!==v;$('family').hidden=!(v==='vHome'&&me.owner);$('foot').hidden=v!=='vHome'};
const note=function(t){$('note').textContent=t||'';$('note').hidden=!t};
const day=function(t){return new Date(t).toLocaleDateString(undefined,{month:'long',day:'numeric'})};
const el=function(tag,text,cls){const n=document.createElement(tag);if(text!=null)n.textContent=text;if(cls)n.className=cls;return n};
const copy=async function(input,button){
  input.focus();input.select();
  try{await navigator.clipboard.writeText(input.value)}catch(e){document.execCommand('copy')}
  const was=button.textContent;button.textContent='Copied';setTimeout(function(){button.textContent=was},1600);
};

/* what each screen says */
const pickMode=function(mode){
  $('env').hidden=mode!=='sealed';$('open').hidden=mode!=='open';$('fPick').hidden=mode!=='edit';
  if(mode==='edit'){const p=me.pick;$('pWho').value=p?p.person:'';$('pNotes').value=p?p.notes:'';$('hPick').textContent=p?'Change your answer':'Who do you have?';$('bCancel').hidden=!p;$('fPick').querySelector('.err').textContent=''}
  if(mode==='open'){$('openWho').textContent=me.pick.person;$('openNotes').textContent=me.pick.notes||'No gift ideas yet.'}
};
const leadHome=function(){$('lead').textContent=me.pick?'Hi '+me.name+'. Tap your envelope to see who you have.':'Hi '+me.name+'. Save who you have, then come back and look any time.'};
const home=function(d){
  me=d.me;fresh=false;$('yr').textContent=d.year;
  leadHome();$('envName').textContent=me.name;$('meMail').textContent='Signed in as '+me.email;
  note(me.resetAt&&Date.now()-me.resetAt<6e9?'Your password was reset on '+day(me.resetAt)+'. If that wasn’t you, tell your organizer.':'');
  $('pastBox').hidden=!me.past.length;
  $('past').replaceChildren.apply($('past'),me.past.map(function(p){return el('li',p.year+': '+p.person)}));
  if(me.owner)family(d);
  show('vHome');pickMode(me.pick?'sealed':'edit');
};
const family=function(d){
  $('link').value=location.origin+'/#join='+d.code;
  $('people').replaceChildren.apply($('people'),d.family.map(function(p){
    const li=el('li'),who=el('div'),acts=el('div',null,'row');
    who.append(el('b',p.name),el('small',p.email),el('small',p.saved?'Answer saved':'No answer yet'));
    const r=el('button','Reset password','txt');r.type='button';r.onclick=function(){resetFor(p)};acts.append(r);
    if(p.id!==me.id){const x=el('button','Remove','txt');x.type='button';x.setAttribute('aria-label','Remove '+p.name);x.onclick=function(){removeOne(p)};acts.append(x)}
    li.append(who,acts);return li}));
};
const signedOut=function(d){
  me=null;fresh=d.fresh;$('yr').textContent=d.year;note('');
  const h=location.hash.slice(1);
  code=h.startsWith('join=')?h.slice(5):code;token=h.startsWith('reset=')?h.slice(6):'';
  if(token)return startReset();
  if(fresh){$('lead').textContent='You’re the first one here. Sign up, and you’ll get a link to send your family.';$('toLogin').hidden=true;return show('vSignup')}
  $('lead').textContent='Save who you have, then look it up whenever you forget.';
  $('toLogin').hidden=false;$('toSignup').hidden=!code;
  $('loginHelp').textContent=code?'Forgot your password? Ask your organizer for a reset link.':'New here, or forgot your password? Ask your organizer for a link.';
  show(code?'vSignup':'vLogin');
};
const startReset=async function(){
  try{const d=await api('reset-info',{token:token});$('lead').textContent='Hi '+d.name+'. Pick a new password to get back in.';$('rsEmail').value=d.email;show('vReset');$('rsPass').focus()}
  catch(e){history.replaceState(null,'','/');await load();note(e.message)}
};
const load=async function(){
  try{const d=await api('me');if(d.me&&!location.hash.startsWith('#reset='))home(d);else signedOut(d)}
  catch(e){$('lead').textContent=e.message}
};

/* forms */
const form=function(id,fn){
  $(id).addEventListener('submit',async function(ev){
    ev.preventDefault();
    const err=$(id).querySelector('.err'),b=$(id).querySelector('.go'),was=b.textContent;
    err.textContent='';b.disabled=true;b.textContent='One moment…';
    try{await fn()}catch(e){err.textContent=e.message}
    b.disabled=false;b.textContent=was;
  });
};
const entered=function(d){for(const i of ['suPass','liPass','rsPass'])$(i).value='';history.replaceState(null,'','/');home(d);scrollTo(0,0)};
form('vSignup',async function(){const m=clean($('suEmail').value);entered(await api('signup',{name:$('suName').value.trim(),email:m,key:await stretch(m,$('suPass').value),code:code}))});
form('vLogin',async function(){const m=clean($('liEmail').value);entered(await api('login',{email:m,key:await stretch(m,$('liPass').value)}))});
form('vReset',async function(){entered(await api('reset',{token:token,key:await stretch($('rsEmail').value,$('rsPass').value)}))});
form('fPick',async function(){
  const d=await api('pick',{person:$('pWho').value.trim(),notes:$('pNotes').value.trim()});
  me.pick=d.pick;leadHome();pickMode('open');
  if(me.owner)api('me').then(function(x){if(x.me)family(x)}).catch(function(){});
});

/* buttons */
document.addEventListener('click',function(e){const b=e.target.closest('[data-go]');if(b)show(b.dataset.go==='login'?'vLogin':'vSignup')});
$('env').onclick=function(){pickMode('open');$('bHide').focus()};
$('bHide').onclick=function(){pickMode('sealed');$('env').focus()};
$('bEdit').onclick=function(){pickMode('edit');$('pWho').focus()};
$('bCancel').onclick=function(){pickMode('sealed')};
$('bCopy').onclick=function(){copy($('link'),$('bCopy'))};
$('bCopyReset').onclick=function(){copy($('resetLink'),$('bCopyReset'))};
$('bCloseReset').onclick=function(){$('dReset').close()};
$('bOut').onclick=async function(){try{await api('logout',{});me=null;code='';await load()}catch(e){note(e.message)}};
$('bNewCode').onclick=async function(){
  if(!confirm('Replace the family link? The old one stops working. People who already signed up aren’t affected.'))return;
  try{const d=await api('new-code',{});$('link').value=location.origin+'/#join='+d.code}catch(e){note(e.message)}
};
const resetFor=async function(p){
  try{const d=await api('reset-link',{id:p.id});$('hReset').textContent='New password for '+p.name;$('resetLink').value=location.origin+'/#reset='+d.token;$('dReset').showModal()}catch(e){note(e.message);scrollTo(0,0)}
};
const removeOne=async function(p){
  if(!confirm('Remove '+p.name+' and their saved answers? This can’t be undone.'))return;
  try{family(await api('remove',{id:p.id}))}catch(e){note(e.message);scrollTo(0,0)}
};
addEventListener('hashchange',load);

/* garland */
const garland=function(){
  const g=$('garland'),w=g.clientWidth;if(!w)return;
  let seed=7;const rnd=function(){return (seed=(seed*16807)%2147483647)/2147483647};
  const n=Math.max(1,Math.round(w/380)),sw=w/n,d=['','',''];let bulbs='';
  const y=function(x){return 14+Math.sin(Math.PI*((x%sw)/sw))*46};
  for(let x=-10;x<w+10;x+=2.4){const c=y((x+w*n)%w),k=Math.floor(rnd()*3);for(let j=0;j<2;j++){const a=rnd()*Math.PI*2,l=11+rnd()*15;d[k]+='M'+x.toFixed(1)+' '+c.toFixed(1)+'l'+(Math.cos(a)*l).toFixed(1)+' '+(Math.sin(a)*l*.9).toFixed(1)}}
  for(let i=0;i<n*7;i++){const x=(i+.5)*sw/7,b=y(x)+(i%2?11:-3),at=' cx="'+x+'" cy="';
    bulbs+=i%7===3?'<circle'+at+(b+10)+'" r="14" fill="#f07f78"/><path d="M'+(x-8)+' '+(b+5)+'q3-6 9-6" stroke="#ffd6ce" stroke-width="3" fill="none" stroke-linecap="round"/>':'<circle'+at+b+'" r="10" fill="#ffc53d" opacity=".28"/><circle'+at+b+'" r="4.5" fill="#fff0bf"/>'}
  g.innerHTML=['#0f3d2a','#1b5a3d','#2f7a52'].map(function(c,i){return '<path d="'+d[i]+'" stroke="'+c+'" stroke-width="3" stroke-linecap="round" fill="none"/>'}).join('')+bulbs;
};
const ro=new ResizeObserver(garland);ro.observe($('garland'));
load();
}
</script>
</body>
</html>`;

const TABLES = [
  "CREATE TABLE IF NOT EXISTS users (id TEXT PRIMARY KEY, email TEXT UNIQUE NOT NULL, name TEXT NOT NULL, salt TEXT NOT NULL, hash TEXT NOT NULL, owner INTEGER NOT NULL DEFAULT 0, created INTEGER NOT NULL, reset_at INTEGER)",
  "CREATE TABLE IF NOT EXISTS sessions (id TEXT PRIMARY KEY, user TEXT NOT NULL, expires INTEGER NOT NULL)",
  "CREATE TABLE IF NOT EXISTS picks (user TEXT NOT NULL, year INTEGER NOT NULL, person TEXT NOT NULL, notes TEXT NOT NULL DEFAULT '', updated INTEGER NOT NULL, PRIMARY KEY (user, year))",
  "CREATE TABLE IF NOT EXISTS resets (id TEXT PRIMARY KEY, user TEXT NOT NULL, expires INTEGER NOT NULL)",
  "CREATE TABLE IF NOT EXISTS tries (key TEXT PRIMARY KEY, n INTEGER NOT NULL, until INTEGER NOT NULL)",
  "CREATE TABLE IF NOT EXISTS config (key TEXT PRIMARY KEY, value TEXT NOT NULL)",
];
const DAY = 864e5, SESSION = 400 * DAY, COOKIE = "__Host-santa";
let ready = false;

class Stop extends Error {
  constructor(status, message) { super(message); this.status = status; }
}

// The season rolls over on December 26, so 2027 answers become a past year by themselves.
const season = (now = new Date()) => {
  const y = now.getUTCFullYear();
  return Math.max(2027, now.getUTCMonth() === 11 && now.getUTCDate() >= 26 ? y + 1 : y);
};
const random = (bytes = 24) => btoa(String.fromCharCode(...crypto.getRandomValues(new Uint8Array(bytes)))).replace(/\+/g, "-").replace(/\//g, "_").replace(/=/g, "");
const sha = async (text) => [...new Uint8Array(await crypto.subtle.digest("SHA-256", new TextEncoder().encode(text)))].map((b) => b.toString(16).padStart(2, "0")).join("");
const same = (a, b) => {
  if (a.length !== b.length) return false;
  let diff = 0;
  for (let i = 0; i < a.length; i++) diff |= a.charCodeAt(i) ^ b.charCodeAt(i);
  return diff === 0;
};
const text = (value, max) => (typeof value === "string" ? value.trim().slice(0, max) : "");
const email = (value) => {
  const e = text(value, 200).toLowerCase();
  if (!/^[^\s@]+@[^\s@]+\.[^\s@]+$/.test(e)) throw new Stop(400, "That email address doesn’t look right.");
  return e;
};
const passkey = (value) => {
  if (typeof value !== "string" || !/^[0-9a-f]{64}$/.test(value)) throw new Stop(400, "Enter a password.");
  return value;
};

const HEADERS = {
  "cache-control": "no-store",
  "referrer-policy": "no-referrer",
  "strict-transport-security": "max-age=31536000",
  "x-content-type-options": "nosniff",
  "x-robots-tag": "noindex, nofollow",
};
const json = (data, status = 200, cookie) =>
  new Response(JSON.stringify(data), { status, headers: { ...HEADERS, "content-type": "application/json", ...(cookie ? { "set-cookie": cookie } : {}) } });

// Too many wrong guesses pause sign-in for 15 minutes.
async function guard(db, limits) {
  for (const [key, max] of limits) {
    const row = await db.prepare("SELECT n, until FROM tries WHERE key = ?").bind(key).first();
    if (row && row.until > Date.now() && row.n >= max) throw new Stop(429, "Too many tries. Wait 15 minutes, then try again.");
  }
}
const miss = (db, limits) =>
  db.batch(limits.map(([key]) => db.prepare("INSERT INTO tries (key, n, until) VALUES (?1, 1, ?2) ON CONFLICT (key) DO UPDATE SET n = CASE WHEN until > ?3 THEN n + 1 ELSE 1 END, until = ?2").bind(key, Date.now() + 9e5, Date.now())));

async function startSession(db, user) {
  const token = random(32);
  await db.batch([
    db.prepare("DELETE FROM sessions WHERE expires < ?").bind(Date.now()),
    db.prepare("INSERT INTO sessions (id, user, expires) VALUES (?, ?, ?)").bind(await sha(token), user, Date.now() + SESSION),
  ]);
  return `${COOKIE}=${token}; Path=/; Max-Age=${SESSION / 1000}; HttpOnly; Secure; SameSite=Lax`;
}
const cookieToken = (request) => (request.headers.get("cookie") || "").split(/;\s*/).find((c) => c.startsWith(COOKIE + "="))?.slice(COOKIE.length + 1);
async function whoIs(db, request) {
  const token = cookieToken(request);
  if (!token) return null;
  return db.prepare("SELECT u.* FROM sessions s JOIN users u ON u.id = s.user WHERE s.id = ? AND s.expires > ?").bind(await sha(token), Date.now()).first();
}
async function joinCode(db, replace = false) {
  const sql = "INSERT INTO config (key, value) VALUES ('code', ?) ON CONFLICT (key) DO " + (replace ? "UPDATE SET value = excluded.value" : "NOTHING");
  await db.prepare(sql).bind(random(9)).run();
  return db.prepare("SELECT value FROM config WHERE key = 'code'").first("value");
}

// Everything one signed-in person may see. Only the organizer gets the family list, and it never includes answers.
async function view(db, user) {
  const year = season();
  const { results } = await db.prepare("SELECT year, person, notes FROM picks WHERE user = ? ORDER BY year DESC").bind(user.id).all();
  const now = results.find((p) => p.year === year);
  const me = {
    id: user.id, name: user.name, email: user.email, owner: !!user.owner, resetAt: user.reset_at,
    pick: now ? { person: now.person, notes: now.notes } : null,
    past: results.filter((p) => p.year < year).map((p) => ({ year: p.year, person: p.person })),
  };
  if (!user.owner) return { year, me };
  const family = await db.prepare("SELECT u.id, u.name, u.email, EXISTS (SELECT 1 FROM picks p WHERE p.user = u.id AND p.year = ?) AS saved FROM users u ORDER BY u.name COLLATE NOCASE").bind(year).all();
  return { year, me, code: await joinCode(db), family: family.results.map((p) => ({ ...p, saved: !!p.saved })) };
}
const byId = (db, id) => db.prepare("SELECT * FROM users WHERE id = ?").bind(id).first();
const openReset = async (db, token) => {
  const row = await db.prepare("SELECT u.* FROM resets r JOIN users u ON u.id = r.user WHERE r.id = ? AND r.expires > ?").bind(await sha(text(token, 100)), Date.now()).first();
  if (!row) throw new Stop(400, "That reset link has expired or was already used. Ask your organizer for a new one.");
  return row;
};

const PUBLIC = {
  async signup({ db, body, ip }) {
    const name = text(body.name, 60), mail = email(body.email), key = passkey(body.key), given = text(body.code, 60);
    if (!name) throw new Stop(400, "Enter your name.");
    const limits = [["join:" + ip, 20]];
    await guard(db, limits);
    const first = !(await db.prepare("SELECT 1 AS x FROM users LIMIT 1").first());
    if (!first && !(given && same(given, await joinCode(db)))) {
      await miss(db, limits);
      throw new Stop(403, "This sign-up link isn’t valid any more. Ask your organizer for the latest one.");
    }
    if (await db.prepare("SELECT 1 AS x FROM users WHERE email = ?").bind(mail).first()) throw new Stop(409, "That email already has an account. Sign in instead.");
    const id = random(12), salt = random(16);
    const row = [id, mail, name, salt, await sha(salt + key), Date.now()];
    // The organizer's row is only written while the table is empty, so two people can't both claim it.
    const made = first
      ? await db.prepare("INSERT INTO users (id, email, name, salt, hash, created, owner) SELECT ?, ?, ?, ?, ?, ?, 1 WHERE NOT EXISTS (SELECT 1 FROM users)").bind(...row).run()
      : await db.prepare("INSERT INTO users (id, email, name, salt, hash, created, owner) VALUES (?, ?, ?, ?, ?, ?, 0) ON CONFLICT (email) DO NOTHING").bind(...row).run();
    if (!made.meta.changes) throw new Stop(409, "Someone else just signed up. Try again.");
    return json(await view(db, await byId(db, id)), 200, await startSession(db, id));
  },
  async login({ db, body, ip }) {
    const mail = email(body.email), key = passkey(body.key);
    const limits = [["in:" + mail + "|" + ip, 10], ["in:" + mail, 40]];
    await guard(db, limits);
    const user = await db.prepare("SELECT * FROM users WHERE email = ?").bind(mail).first();
    if (user && user.hash === "") {
      // Blanked by the organizer in the database (see the top of this file): the next sign-in sets the password.
      user.hash = await sha(user.salt + key);
      await db.prepare("UPDATE users SET hash = ?, reset_at = ? WHERE id = ?").bind(user.hash, Date.now(), user.id).run();
    }
    if (!same(await sha((user?.salt || "none") + key), user?.hash || "0".repeat(64))) {
      await miss(db, limits);
      throw new Stop(401, "That email and password don’t match.");
    }
    await db.prepare("DELETE FROM tries WHERE key = ?").bind(limits[0][0]).run();
    return json(await view(db, await byId(db, user.id)), 200, await startSession(db, user.id));
  },
  async "reset-info"({ db, body }) {
    const user = await openReset(db, body.token);
    return json({ name: user.name, email: user.email });
  },
  async reset({ db, body }) {
    const user = await openReset(db, body.token), key = passkey(body.key), salt = random(16);
    await db.batch([
      db.prepare("UPDATE users SET salt = ?, hash = ?, reset_at = ? WHERE id = ?").bind(salt, await sha(salt + key), Date.now(), user.id),
      db.prepare("DELETE FROM resets WHERE user = ?").bind(user.id),
      db.prepare("DELETE FROM sessions WHERE user = ?").bind(user.id),
    ]);
    return json(await view(db, await byId(db, user.id)), 200, await startSession(db, user.id));
  },
};
const MEMBER = {
  async pick({ db, body, user }) {
    const person = text(body.person, 80), notes = text(body.notes, 2000);
    if (!person) throw new Stop(400, "Enter the name of the person you have.");
    await db.prepare("INSERT INTO picks (user, year, person, notes, updated) VALUES (?, ?, ?, ?, ?) ON CONFLICT (user, year) DO UPDATE SET person = excluded.person, notes = excluded.notes, updated = excluded.updated").bind(user.id, season(), person, notes, Date.now()).run();
    return json({ pick: { person, notes } });
  },
  async logout({ db, request }) {
    await db.prepare("DELETE FROM sessions WHERE id = ?").bind(await sha(cookieToken(request))).run();
    return json({}, 200, `${COOKIE}=; Path=/; Max-Age=0; HttpOnly; Secure; SameSite=Lax`);
  },
};
const ORGANIZER = {
  async "reset-link"({ db, body }) {
    const user = await byId(db, text(body.id, 40));
    if (!user) throw new Stop(404, "That person isn’t on the list any more.");
    const token = random(24);
    await db.batch([
      db.prepare("DELETE FROM resets WHERE user = ?").bind(user.id),
      db.prepare("INSERT INTO resets (id, user, expires) VALUES (?, ?, ?)").bind(await sha(token), user.id, Date.now() + 3 * DAY),
    ]);
    return json({ token });
  },
  async remove({ db, body, user }) {
    const id = text(body.id, 40);
    if (id === user.id) throw new Stop(400, "You can’t remove yourself.");
    await db.batch(["picks", "sessions", "resets"].map((t) => db.prepare(`DELETE FROM ${t} WHERE user = ?`).bind(id)).concat(db.prepare("DELETE FROM users WHERE id = ?").bind(id)));
    return json(await view(db, user));
  },
  async "new-code"({ db }) {
    return json({ code: await joinCode(db, true) });
  },
};

async function handleApi(request, env, url) {
  const db = env.DB, action = url.pathname.slice(5), has = (set) => Object.hasOwn(set, action);
  if (request.method === "GET" && action === "me") {
    const user = await whoIs(db, request);
    if (user) return json(await view(db, user));
    return json({ year: season(), me: null, fresh: !(await db.prepare("SELECT 1 AS x FROM users LIMIT 1").first()) });
  }
  if (request.method !== "POST") throw new Stop(404, "Not found.");
  if (request.headers.get("origin") !== url.origin) throw new Stop(403, "That request came from another site.");
  const raw = await request.text();
  if (raw.length > 20000) throw new Stop(413, "That’s too long to save.");
  let body;
  try { body = JSON.parse(raw); } catch { body = null; }
  if (!body || typeof body !== "object") throw new Stop(400, "That didn’t come through. Try again.");
  const ctx = { db, body, request, ip: request.headers.get("cf-connecting-ip") || "local" };
  if (has(PUBLIC)) return PUBLIC[action](ctx);
  if (!has(MEMBER) && !has(ORGANIZER)) throw new Stop(404, "Not found.");
  const user = await whoIs(db, request);
  if (!user) throw new Stop(401, "You’ve been signed out. Reload the page and sign in again.");
  if (has(MEMBER)) return MEMBER[action]({ ...ctx, user });
  if (!user.owner) throw new Stop(403, "Only the organizer can do that.");
  return ORGANIZER[action]({ ...ctx, user });
}

export default {
  async fetch(request, env) {
    const url = new URL(request.url);
    try {
      if (!env.DB) return new Response("Almost there. In Cloudflare, open this Worker, go to Bindings, and add a D1 database with the variable name DB.", { status: 503, headers: HEADERS });
      if (url.pathname.startsWith("/api/")) {
        if (!ready) { await env.DB.batch(TABLES.map((sql) => env.DB.prepare(sql))); ready = true; }
        return await handleApi(request, env, url);
      }
      if (url.pathname !== "/") return Response.redirect(url.origin + "/", 302);
      const nonce = random(16);
      return new Response(PAGE.replaceAll("NONCE", nonce), {
        headers: {
          ...HEADERS,
          "content-type": "text/html; charset=utf-8",
          "content-security-policy": `default-src 'none'; script-src 'nonce-${nonce}'; style-src 'nonce-${nonce}' https://fonts.googleapis.com; font-src https://fonts.gstatic.com; img-src data:; connect-src 'self'; form-action 'self'; base-uri 'none'; frame-ancestors 'none'`,
        },
      });
    } catch (e) {
      if (e instanceof Stop) return json({ error: e.message }, e.status);
      console.error(e);
      return json({ error: "Something went wrong. Try again in a minute." }, 500);
    }
  },
};
