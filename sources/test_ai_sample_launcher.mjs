// Isolated local checks only. Synthetic credentials, no external model calls.
import assert from 'node:assert/strict';
import {spawn} from 'node:child_process';
import {mkdtempSync,mkdirSync,copyFileSync,writeFileSync,readFileSync} from 'node:fs';
import {resolve,join,dirname} from 'node:path';
import {fileURLToPath} from 'node:url';
import {sampleAiEnvironment} from './sample_ai_config.mjs';
import net from 'node:net';
const base=resolve(dirname(fileURLToPath(import.meta.url)),'..'),checks=join(base,'sources/build_checks');
mkdirSync(checks,{recursive:true});const fixture=mkdtempSync(join(checks,'ai-launcher-')),source=join(fixture,'sources'),app=join(fixture,'companions/session_08/output');
mkdirSync(source);mkdirSync(app,{recursive:true});mkdirSync(join(app,'scripts'));
for(const n of ['launch_sample.mjs','sample_ai_config.mjs'])copyFileSync(join(base,'sources',n),join(source,n));
// Bind isolated ephemeral ports; leave any running classroom sample untouched.
async function freePort(){return await new Promise((ok,fail)=>{const s=net.createServer();s.once('error',fail);s.listen(0,'127.0.0.1',()=>{const port=s.address().port;s.close(()=>ok(port))})})}
const webPort=await freePort(),apiPort=await freePort(),origin=`http://127.0.0.1:${webPort}`;
const launcher=join(source,'launch_sample.mjs');
writeFileSync(launcher,readFileSync(launcher,'utf8').replace('const web=5300+n,api=6300+n,',`const web=${webPort},api=${apiPort},`));
for(const n of ['server.mjs','ai.mjs','vite.config.ts','package.json'])copyFileSync(join(base,'companions/session_08/output',n),join(app,n));
copyFileSync(join(base,'companions/session_08/output/scripts/configure-ai.mjs'),join(app,'scripts/configure-ai.mjs'));
writeFileSync(join(app,'index.html'),'<!doctype html><html><div id="root">Synthetic fixture</div></html>');
const settings={AI_MODE:'fixture',AI_MODEL:'gpt-6-luna',GAPGPT_API_KEY:'local-synthetic-test-key',AI_INPUT_USD_PER_MILLION:'0.10',AI_OUTPUT_USD_PER_MILLION:'0.50',AI_DAILY_BUDGET_USD:'0.01',CUSTOM_SETTING:'preserve-this'};
const save=()=>writeFileSync(join(app,'.env'),Object.entries(settings).map(([k,v])=>`${k}=${JSON.stringify(v)}`).join('\n')+'\n');
save();assert.equal(sampleAiEnvironment(app).AI_MODE,'fixture');assert.equal(sampleAiEnvironment(app,{offline:true}).GAPGPT_API_KEY,'');
const wait=ms=>new Promise(r=>setTimeout(r,ms));let current;let logs='';
async function stop(){if(!current)return;const p=current;current=null;p.stdin.write('stop\n');await Promise.race([new Promise(r=>p.on('exit',r)),wait(3000)]);if(p.exitCode===null)p.kill();}
async function run(mode,extra=[]){
 settings.AI_MODE=mode;save();logs='';const p=spawn(process.execPath,[join(source,'launch_sample.mjs'),'8','--no-open',...extra],{cwd:fixture,windowsHide:true,stdio:['pipe','pipe','pipe']});current=p;
 p.stdout.on('data',x=>logs+=x);p.stderr.on('data',x=>logs+=x);
 for(let i=0;i<100&&!logs.includes('READY');i++){assert.equal(p.exitCode,null,logs);await wait(100)}assert.match(logs,/READY/);assert.ok(!logs.includes(settings.GAPGPT_API_KEY));
 const api=async(route,method='GET',body)=>{const r=await fetch(origin+'/api/'+route,{method,headers:{...(method==='GET'?{}:{Origin:origin,'X-Poulstar-Action':'1','Content-Type':'application/json'}),...(api.cookie?{Cookie:api.cookie}:{})},body:body?JSON.stringify(body):undefined});const c=r.headers.get('set-cookie');if(c)api.cookie=c.split(';')[0];return {status:r.status,body:await r.json()}};
 if(mode==='fixture')assert.equal((await api('auth/register','POST',{username:'test_user',password:'synthetic_pass_2026'})).status,201);
 assert.equal((await api('auth/login','POST',{username:'test_user',password:'synthetic_pass_2026'})).status,200);
 const state=await api('ai/status');assert.equal(state.body.mode,extra.includes('--offline')?'off':mode);
 if(mode==='fixture'){const reply=await api('ai/suggest','POST',{text:'سه ماژیک آبی'});assert.equal(reply.status,200);assert.equal(reply.body.mode,'fixture');assert.equal(reply.body.suggestion.suggestedName,'سه ماژیک آبی')}
 if(extra.includes('--offline'))assert.equal((await api('ai/suggest','POST',{text:'سه ماژیک آبی'})).status,503);
 await stop();await wait(300);
}
try{
 await run('fixture');await run('live',['--offline']);await run('live'); // Status only in live; no provider request.
 const p=spawn(process.execPath,['scripts/configure-ai.mjs'],{cwd:app,windowsHide:true,stdio:['pipe','pipe','pipe'],env:{PATH:process.env.PATH,SystemRoot:process.env.SystemRoot}});let output='';p.stdout.on('data',x=>output+=x);p.stderr.on('data',x=>output+=x);
 for(let i=0;i<60&&!output.includes('Local configuration:');i++)await wait(50);const url=output.match(/http:\/\/127\.0\.0\.1:\d+\/[a-f0-9]+/)?.[0];assert.ok(url,output);
 try{const html=await(await fetch(url)).text();assert.match(html,/<option value="live" selected>/);const token=new URL(url).pathname.slice(1);const response=await fetch(url,{method:'POST',headers:{Origin:new URL(url).origin,'Content-Type':'application/x-www-form-urlencoded'},body:new URLSearchParams({nonce:token,mode:'live',scenario:'valid',key:'',model:'',inPrice:'',outPrice:''})});assert.equal(response.status,200);const saved=readFileSync(join(app,'.env'),'utf8');assert.match(saved,/CUSTOM_SETTING="preserve-this"/);assert.match(saved,/AI_DAILY_BUDGET_USD="0.01"/)}finally{p.kill()}
 console.log(JSON.stringify({pass:true,fixtureResponse:true,configuredLiveHonored:true,offlineCannotCallApi:true,sameAccountAfterRestart:true,configModePreserved:true,unrelatedSettingsAndLowerBudgetPreserved:true,paidCalls:0,fixture}));
}finally{await stop()}
