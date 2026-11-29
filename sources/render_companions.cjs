const fs=require('fs'),path=require('path'),{pathToFileURL}=require('url');
const modulePath=process.env.POULSTAR_PLAYWRIGHT_MODULE||(()=>{try{return require.resolve('playwright')}catch{return path.join(process.env.USERPROFILE||process.env.HOME,'.cache/codex-runtimes/codex-primary-runtime/dependencies/node/node_modules/playwright')}})();
const {chromium}=require(modulePath);
(async()=>{const browser=await chromium.launch({headless:true,...(fs.existsSync(process.env.POULSTAR_CHROME_PATH||'C:/Program Files/Google/Chrome/Application/chrome.exe')?{executablePath:process.env.POULSTAR_CHROME_PATH||'C:/Program Files/Google/Chrome/Application/chrome.exe'}:{})});const report=[];try{
const page=await browser.newPage();await page.emulateMedia({media:'print'});
for(const j of JSON.parse(fs.readFileSync(process.argv[2],'utf8'))){await page.goto(pathToFileURL(j.html).href);await page.evaluate(()=>document.fonts.ready);
const check=await page.evaluate(()=>({font:document.fonts.check('14px Vazirmatn'),pages:[...document.querySelectorAll('section')].map((s,i)=>{const m=s.querySelector('main'),f=s.querySelector('footer'),last=m.lastElementChild;return {page:i+1,overflow:Math.max(0,last.getBoundingClientRect().bottom-f.getBoundingClientRect().top),widthOverflow:Math.max(0,m.scrollWidth-m.clientWidth)}})}));
const bad=check.pages.filter(p=>p.overflow>1||p.widthOverflow>1);if(!check.font||bad.length)throw Error('Layout '+j.html+' '+JSON.stringify(bad));
await page.pdf({path:j.pdf,format:'A4',printBackground:true,preferCSSPageSize:true});report.push({...j,...check});console.log(j.session,j.key,j.expectedPages);
}fs.writeFileSync(path.join(path.dirname(process.argv[2]),'layout.json'),JSON.stringify(report,null,2));
}finally{await browser.close()}})().catch(e=>{console.error(e);process.exitCode=1});
