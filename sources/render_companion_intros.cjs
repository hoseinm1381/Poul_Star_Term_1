const fs=require('fs'),path=require('path'),{pathToFileURL}=require('url');
const {chromium}=require(path.join(process.env.USERPROFILE,'.cache/codex-runtimes/codex-primary-runtime/dependencies/node/node_modules/playwright'));
(async()=>{const browser=await chromium.launch({headless:true,executablePath:'C:/Program Files/Google/Chrome/Application/chrome.exe'});try{
 const page=await browser.newPage();await page.emulateMedia({media:'print'});
 for(const j of JSON.parse(fs.readFileSync(process.argv[2],'utf8'))){await page.goto(pathToFileURL(j.html).href);await page.evaluate(()=>document.fonts.ready);
 const good=await page.evaluate(()=>{const m=document.querySelector('main'),f=document.querySelector('footer');return document.fonts.check('14px Vazirmatn')&&m.getBoundingClientRect().bottom<=f.getBoundingClientRect().top});if(!good)throw Error('Overflow '+j.html);
 await page.pdf({path:j.pdf,format:'A4',printBackground:true,preferCSSPageSize:true});
 }console.log('Rendered 36 one-page companion introductions');
}finally{await browser.close()}})().catch(e=>{console.error(e);process.exitCode=1});
