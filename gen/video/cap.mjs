import {open} from './base.mjs';import fs from 'fs';
const only=process.argv[2]||'all';fs.mkdirSync('f',{recursive:true});
let pg,b,n=0,meta=[],scene='',tap=null;const VP={viewport:{width:390,height:760}};
const HIDE='#toast,#ihint,#demoBar{display:none!important}*::-webkit-scrollbar{display:none!important}*{caret-color:#d96f1a!important}';
const prep=async()=>{await pg.addStyleTag({content:HIDE});await pg.evaluate(()=>{window.__adv=()=>{for(const a of document.getAnimations()){try{const e=a.effect.getComputedTiming().endTime;if(!isFinite(e))continue;if(a.__t==null){a.pause();a.__t=0}a.__t+=33.34;if(a.__t>=e)a.finish();else a.currentTime=a.__t}catch(x){}}
 // calculator hint under sums is not needed on video
 [...document.querySelectorAll('#panel *')].filter(e=>/калькулятор/.test(e.textContent)&&!e.querySelector('input,select')).forEach(e=>e.style.display='none');}})};
async function fr(k=1){for(let i=0;i<k;i++){await pg.evaluate(()=>window.__adv());const f=`f/${String(n).padStart(5,'0')}.jpg`;await pg.screenshot({path:f,type:'jpeg',quality:92,animations:'allow',caret:'initial'});let t=null;if(tap){t=[tap.x,tap.y,tap.k];tap.k++;if(tap.k>17)tap=null}meta.push({s:scene,t});n++}}
const hold=async k=>{// still frames: one picture repeated
 await fr(1);const m=meta[meta.length-1];for(let i=1;i<k;i++){fs.copyFileSync(`f/${String(n-1).padStart(5,'0')}.jpg`,`f/${String(n).padStart(5,'0')}.jpg`);let t=null;if(tap){t=[tap.x,tap.y,tap.k];tap.k++;if(tap.k>17)tap=null}meta.push({s:scene,t});n++}};
const L=(s,t)=>t?pg.locator(s,{hasText:t}).last():pg.locator(s).last();
async function click(l,after=8,act){const bb=await l.boundingBox();if(!bb)throw Error('no box '+l);tap={x:bb.x+bb.width/2,y:bb.y+bb.height/2,k:0};await hold(11);act?await act():await l.click({force:true});await pg.waitForTimeout(60);await fr(after)}
async function type(sel,txt,step=4){const l=L(sel);await click(l,2,()=>l.focus());for(const ch of txt){await pg.keyboard.type(ch);await hold(step)}}
async function scroll(sel,top,k=34){// ease to put element at y=top
 const h=await pg.evaluate(([sel,top])=>{let e;if(sel.startsWith('t:')){const[,q,t]=sel.split('|');e=[...document.querySelectorAll(q)].filter(e=>e.offsetParent&&e.textContent.replace(/[\u00a0\u202f]/g,' ').includes(t)).pop()}else e=document.querySelector(sel);let p=e.parentElement;while(p&&!(p.scrollHeight>p.clientHeight+4&&/auto|scroll/.test(getComputedStyle(p).overflowY)))p=p.parentElement;p=p||document.scrollingElement;window.__p=p;window.__s0=p.scrollTop;const max=p.scrollHeight-p.clientHeight;window.__s1=Math.max(0,Math.min(max,p.scrollTop+e.getBoundingClientRect().top-top));return window.__s1-window.__s0},[sel,top]);
 if(Math.abs(h)<3)return;for(let i=1;i<=k;i++){await pg.evaluate(u=>{const e=u<.5?4*u*u*u:1-Math.pow(-2*u+2,3)/2;window.__p.scrollTop=window.__s0+(window.__s1-window.__s0)*e},i/k);await fr(1)}}
const top0=()=>pg.evaluate(()=>{document.querySelectorAll('#panel,#sheet,#panel *').forEach(e=>{if(e.scrollTop)e.scrollTop=0})});
const save=async(after=12)=>{await scroll('#saveBtn',590,22);await click(L('#saveBtn'),after)};
const run=f=>pg.evaluate(`(async()=>{const iso=n=>new Date(Date.now()-n*864e5).toISOString().slice(0,10),c=window.SERVER.call,K='Кухня, вул. Садова';${f};window.BOOK_REFRESH(await c('getData'))})()`);
if(only!=='quote'){
({b,pg}=await open('http://localhost:8765/',VP));
await pg.click('#gLocal');await pg.waitForTimeout(400);await pg.fill('#s_name','Ваша майстерня');await pg.fill('#s_me','Андрій');await pg.click('#mkShop');await pg.waitForTimeout(900);
await run(`for(const [n,cl,p,a,s] of [['Шафа-купе','Юрій',54000,30000,'Виробництво'],['Тумба у ванну','Ігор',18000,9000,'Монтаж']]){await c('saveObj',{name:n,client:cl,status:s,price:p,cur:'₴',d:iso(6)});await c('add','pay',{obj:n,what:'Завдаток',sum:a,cur:'₴',d:iso(5),wal:'Карта'})}`);
await pg.click('nav [data-tab=objs]');await pg.waitForTimeout(400);await prep();
scene='obj';await hold(50);await click(L('nav .plus'),12);await hold(22);await click(L('#panel [data-f="obj"]'),12);await hold(20);
await type('#o_name','Кухня, вул. Садова',3);await hold(14);await click(L('#panel [data-seg="status"] button','Погоджено'),4);await hold(14);await type('#o_price','120 000',5);await hold(24);await pg.evaluate(()=>document.activeElement.blur());await save(14);await hold(6);
scene='pay';await scroll('t:|#panel h2|Оплати',300,34);await hold(26);await click(L('#panel [data-add="pay"]'),12);await top0();await hold(24);await type('#f_sum','60 000',5);await hold(18);await pg.evaluate(()=>document.activeElement.blur());await save(16);
await pg.waitForTimeout(300);await scroll('t:|#panel *|Клієнт ще винен',300,34);await hold(75);
scene='exp';await scroll('t:|#panel h2|Витрати ·',300,40);await hold(20);await click(L('#panel [data-add="exp"]'),12);await top0();await hold(24);await type('#f_what','Плита, фурнітура',3);await hold(12);await type('#f_sum','62 000',5);await pg.evaluate(()=>document.activeElement.blur());await hold(26);await save(16);await pg.waitForTimeout(300);
scene='left';await hold(12);await scroll('t:|#panel *|Куди пішли гроші',150,44);await hold(140);
console.log(await pg.evaluate(()=>document.querySelector('#panel').innerText.split('Куди пішли')[1].slice(0,420)));await b.close();}
if(only!=='book'){
({b,pg}=await open('http://localhost:8765/?example',VP));
await pg.evaluate(()=>{const e=[...document.querySelectorAll('#demoOff')][0];let p=e;while(p&&!/Це приклад/.test(p.textContent))p=p.parentElement;p.style.display='none';navigator.canShare=()=>true;navigator.share=async()=>{}});
await pg.click('nav [data-tab=calc]');await pg.waitForTimeout(400);await prep();const hid=()=>pg.evaluate(()=>{const e=document.querySelector('#demoOff');if(e){let p=e;while(p&&!/Це приклад/.test(p.textContent))p=p.parentElement;p.style.display='none'}});await hid();
scene='quote';await hold(50);await click(pg.locator('#view .item,#view .card',{hasText:'Олена'}).last(),1);await hid();await hold(45);
await scroll('[data-b=qRm]',160,40);await hold(60);await scroll('[data-b=qPdf]',420,60);await hold(24);await click(L('[data-b=qPdf]'),2);await pg.waitForSelector('#sheet.open #pdfShare',{state:'attached'});await fr(16);await hold(40);await b.close();}
fs.writeFileSync('meta.json',JSON.stringify(meta));const c={};meta.forEach(m=>c[m.s]=(c[m.s]||0)+1);console.log(n,JSON.stringify(c));
