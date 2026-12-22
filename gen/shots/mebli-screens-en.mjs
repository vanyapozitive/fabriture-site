// The same screens in English, a dollar book, one tenth of the hryvnia sums (app opened with ?lang=en) → docs/img/mebli/en/. Serve the app on :8765 first.
import { chromium } from '/opt/npm-tools/node_modules/playwright/index.mjs';
import fs from 'node:fs';
const F='/home/claude/cap/node_modules/@fontsource-variable/manrope/files/';
export const css=['cyrillic','cyrillic-ext','latin','latin-ext'].map(s=>{const r={cyrillic:'U+0301,U+0400-045F,U+0490-0491,U+04B0-04B1,U+2116','cyrillic-ext':'U+0460-052F,U+20B4',latin:'U+0000-00FF,U+2000-206F,U+20AC,U+2190-2193,U+2212','latin-ext':'U+0100-02BA'}[s];return `@font-face{font-family:Manrope;font-weight:200 800;src:url(data:font/woff2;base64,${fs.readFileSync(F+`manrope-${s}-wght-normal.woff2`).toString('base64')}) format('woff2');unicode-range:${r}}`}).join('');
const OUT='/home/claude/fabriture-site/docs/img/mebli/', pos={};
const b=await chromium.launch({executablePath:'/usr/bin/google-chrome',args:['--lang=en-GB'],env:{...process.env,LANGUAGE:'en_GB',LANG:'en_GB.UTF-8'}});
const ctx=await b.newContext({viewport:{width:390,height:760},deviceScaleFactor:2,locale:'en-GB',timezoneId:'Europe/London'});
await ctx.addInitScript(()=>localStorage.setItem('bkTheme','light'));
await ctx.route(/bank\.gov\.ua/,r=>r.fulfill({contentType:'application/json',headers:{'access-control-allow-origin':'*'},body:'[{"cc":"USD","rate":45.13},{"cc":"EUR","rate":48.3}]'}));
await ctx.route(/fonts\.googleapis/,r=>r.fulfill({contentType:'text/css',body:css}));await ctx.route(/gsi\/client|accounts\.google/,r=>r.abort());
const pg=await ctx.newPage(),w=ms=>pg.waitForTimeout(ms);pg.on('pageerror',e=>console.log('PE',e.message));
await pg.goto('http://localhost:8765/?lang=en');await w(1000);await pg.click('#gLocal');await w(300);

const close=()=>pg.evaluate(()=>document.querySelector('#sheet.open [data-close]')?.click());
const hide=v=>pg.evaluate(v=>{let e=document.getElementById('capst');if(!e){e=document.createElement('style');e.id='capst';document.head.append(e)}e.textContent='#toast,#ihint{display:none!important}'+(v?'nav{display:none!important}':'')},v);

// a whole phone screen, as a person sees it; ring = where the big number stands
async function shot(name,scrollTo,ring){await w(300);await hide(false);await pg.evaluate(()=>{let e=document.getElementById('capst');e.textContent='#toast,#ihint{display:none!important}#panel::-webkit-scrollbar{display:none}'});
 const r=await pg.evaluate(async([st,ring])=>{const q=s=>{if(!s)return null;if(s.startsWith('t:')){const [,sc,t]=s.split('|');return [...document.querySelectorAll(sc)].filter(e=>e.textContent.replace(/\u00a0|\u202f/g,' ').includes(t)&&e.offsetParent).pop()}return document.querySelector(s)};
  const box=e=>{if(e.matches('input,select'))return e.getBoundingClientRect();const R=document.createRange();R.selectNodeContents(e.tagName==='H2'?e.firstChild:e);return R.getBoundingClientRect()};
  if(st){const e=q(st);let p=e.parentElement;while(p&&!(p.scrollHeight>p.clientHeight+4&&/auto|scroll/.test(getComputedStyle(p).overflowY)))p=p.parentElement;const top=(p||document.documentElement);const d=e.getBoundingClientRect().top-(p?p.getBoundingClientRect().top+84:150);(p||window).scrollBy(0,d);await new Promise(r=>setTimeout(r,250))}
  const e=q(ring),b=e&&box(e);return b&&[b.left,b.top,b.width,b.height]},[scrollTo,ring]);
 await pg.screenshot({path:`/home/claude/cap/en-${name}.png`});if(r){const[a,t,ww,hh]=r;pos[name]=[(a-9)/3.9,(t-7)/7.6,(ww+18)/3.9,(hh+14)/7.6].map(x=>+x.toFixed(1))}else console.log('no ring',name)}
const iso=`const iso=n=>new Date(Date.now()-n*864e5).toISOString().slice(0,10),c=window.SERVER.call,K='Kitchen, Garden St'`;
const run=async f=>{await close();await w(200);await pg.evaluate(`(async()=>{${iso};${f};window.BOOK_REFRESH(await c('getData'))})()`);await w(300)};
const tab=async t=>{await close();await w(150);await pg.evaluate(t=>{const n=document.createElement('button');n.dataset.tab=t;document.querySelector('nav').appendChild(n);n.click();n.remove();scrollTo(0,0)},t);await w(300)};
const form=async k=>{await close();await w(150);await pg.evaluate(()=>document.querySelector('nav .plus').click());await w(200);await pg.click(`#panel [data-f="${k}"]`);await w(250)};
await pg.fill('#s_name','Your workshop');await pg.fill('#s_me','Andrew');await pg.fill('#s_ppl','Jack');await pg.click('#mkShop');await w(700);
await run(`await c('saveStartDate',iso(40))`);
// 1 the deal
const nocalc=()=>pg.evaluate(()=>[...document.querySelectorAll('#panel *')].filter(e=>/calculator/.test(e.textContent)&&!e.querySelector('input,select')).forEach(e=>e.style.display='none'));
const card=async()=>{await tab('objs');const od=await pg.$('#oDone');if(od){await od.click();await w(300)}await pg.locator('#view .ocard,#view .item',{hasText:'Garden St'}).first().click();await w(500)};
await form('obj');await pg.fill('#o_name','Kitchen, Garden St');await pg.fill('#o_client','Emma');await pg.locator('#panel [data-seg="status"] button',{hasText:'Agreed'}).click();await pg.fill('#o_price','12,000');await pg.evaluate(()=>document.activeElement.blur());await nocalc();
await shot('k1',null,'#o_price');
await run(`await c('saveObj',{name:K,client:'Emma',status:'Погоджено',price:12000,cur:'₴',d:iso(0)});await c('add','pay',{obj:K,what:'Завдаток',sum:6000,cur:'₴',d:iso(0),wal:'Карта'})`);
await card();await shot('k2','t:|#panel .card|left','t:|#panel b|$6,000');
await run(`await c('add','exp',{what:'MFC, cutting, edging',sum:4800,d:iso(0),wal:'Карта',type:'Плита + обробка',for_:K});await c('add','exp',{what:'Hinges, runners, handles',sum:1400,d:iso(0),wal:'Готівка $',type:'Фурнітура',for_:K})`);
await card();await shot('k3','t:|#panel h2|Payments','t:|#panel h2|Expenses · $6,200');
await run(`await c('saveTeam',{obj:K,who:'Jack',role:'помічник',mode:'фікс',rate:1800});await c('add','sal',{who:'Jack',sum:1800,d:iso(0),wal:'Готівка $',for_:"Об'єкт",obj:K})`);
await card();await shot('k4','t:|#panel h2|Expenses · $6','t:|#panel h2|Workers ·');
await run(`await c('add','pay',{obj:K,what:'Доплата',sum:6000,cur:'₴',d:iso(0),wal:'Готівка $'});const o=window.SERVER.getData().objs.find(x=>x.name===K);await c('saveObj',{...o,status:'Здано',done:iso(0)})`);
await card();await shot('k5','t:|#panel *|Where the','t:|#panel .kv|Earnings');
await run(`for(const [n,cl,p,a,s] of [['Sliding wardrobe','George',5400,3000,'Виробництво'],['Walk-in wardrobe','Kate',9700,5000,'Погоджено'],['Vanity unit','Peter',1800,900,'Монтаж']]){await c('saveObj',{name:n,client:cl,status:s,price:p,cur:'₴',d:iso(0)});await c('add','pay',{obj:n,what:'Завдаток',sum:a,cur:'₴',d:iso(0),wal:'Карта'})}await c('saveTodo',{kind:'купити',what:'Hinges 110°',qty:'12 pcs',obj:'Sliding wardrobe'})`);
await tab('home');await shot('k6',null,'t:|#view b|$8,000');await tab('objs');await shot('k0',null,null);
fs.writeFileSync('/home/claude/cap/pos-en.json',JSON.stringify(pos));console.log(JSON.stringify(pos));await b.close();
