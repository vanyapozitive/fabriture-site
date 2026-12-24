import { chromium } from '/opt/npm-tools/node_modules/playwright/index.mjs';
export async function open(url,opt={}){
const b=await chromium.launch({executablePath:'/usr/bin/google-chrome',args:['--lang=uk-UA','--force-color-profile=srgb'],env:{...process.env,LANGUAGE:'uk_UA',LANG:'uk_UA.UTF-8'}});
const ctx=await b.newContext({viewport:{width:390,height:780},deviceScaleFactor:2,locale:'uk-UA',timezoneId:'Europe/Kyiv',isMobile:true,hasTouch:true,acceptDownloads:true,...opt});
await ctx.addInitScript(()=>localStorage.setItem('bkTheme','light'));
await ctx.route(/bank\.gov\.ua/,r=>r.fulfill({contentType:'application/json',headers:{'access-control-allow-origin':'*'},body:'[{"cc":"USD","rate":45.13},{"cc":"EUR","rate":48.3}]'}));
await ctx.route(/^https?:\/\/(?!localhost)(?!bank)/,r=>r.abort());
const pg=await ctx.newPage();pg.on('dialog',d=>{console.log('DIALOG',d.type(),d.message().slice(0,200));d.accept()});pg.on('pageerror',e=>console.log('PE',e.message.slice(0,200)));
await pg.goto(url);await pg.waitForTimeout(1500);return {b,ctx,pg}}
