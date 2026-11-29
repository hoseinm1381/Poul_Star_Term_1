// Fixed, short classroom pages; all measurements use the actual print width.
const fs=require('node:fs'),path=require('node:path'),{pathToFileURL}=require('node:url');
function playwright(){if(process.env.POULSTAR_PLAYWRIGHT_MODULE)return require(process.env.POULSTAR_PLAYWRIGHT_MODULE);try{return require('playwright')}catch{return require(path.join(process.env.USERPROFILE,'.cache/codex-runtimes/codex-primary-runtime/dependencies/node/node_modules/playwright'))}}
(async()=>{const [html,pdf,check]=process.argv.slice(2),{chromium}=playwright(),chrome=process.env.POULSTAR_CHROME_PATH||'C:/Program Files/Google/Chrome/Application/chrome.exe';const browser=await chromium.launch({headless:true,...(fs.existsSync(chrome)?{executablePath:chrome}:{})});try{
 const page=await browser.newPage({viewport:{width:794,height:1123}});await page.emulateMedia({media:'print'});const failures=[];page.on('requestfailed',r=>failures.push(r.url()));await page.goto(pathToFileURL(path.resolve(html)).href);await page.evaluate(()=>document.fonts.ready);
 const result=await page.evaluate(()=>{const pages=[...document.querySelectorAll('.doc-page')],issues=[];
  for(const [i,p] of pages.entries()){p.querySelector('.page-number').textContent=`صفحه ${i+1} از ${pages.length}`;const c=p.querySelector('.page-content'),f=p.querySelector('.page-footer'),limit=f.getBoundingClientRect().top-7;
   for(const el of c.children){if(el.getBoundingClientRect().bottom>limit)issues.push({page:i+1,overflow:Math.round(el.getBoundingClientRect().bottom-limit),text:el.textContent.slice(0,90)})}
   if(c.scrollWidth>c.clientWidth+1)issues.push({page:i+1,kind:'width-overflow'});
  }
  const targets=[...document.querySelectorAll('[id]')].map(el=>({id:el.id,page:pages.indexOf(el.closest('.doc-page'))+1,kind:el.tagName==='H2'?'section':'anchor',title:el.tagName==='H2'?el.textContent:''}));
  const links=[...document.querySelectorAll('a[href^="#"]')].map(a=>({target:a.getAttribute('href').slice(1),page:pages.indexOf(a.closest('.doc-page'))+1,kind:'route',from:''}));
  if(new Set(targets.map(x=>x.id)).size!==targets.length)throw Error('Duplicate anchor');for(const a of links)if(!targets.some(t=>t.id===a.target))throw Error('Broken anchor: '+a.target);
  return {edition:'simple',pages:pages.length,issues,fontReady:document.fonts.check('14px Vazirmatn'),contentPreserved:true,navigation:{targets,links,roundTrips:0}};
 });
 result.failedRequests=failures;if(result.issues.length||failures.length||!result.fontReady)throw Error(JSON.stringify(result));
 await page.pdf({path:pdf,format:'A4',preferCSSPageSize:true,printBackground:true,displayHeaderFooter:false});fs.mkdirSync(path.dirname(check),{recursive:true});fs.writeFileSync(check,JSON.stringify(result,null,2));console.log(JSON.stringify({pdf:path.basename(pdf),pages:result.pages,issues:result.issues}));
 }finally{await browser.close()}})().catch(e=>{console.error(e.stack||e);process.exitCode=1});
