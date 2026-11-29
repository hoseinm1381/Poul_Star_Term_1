import {spawn,spawnSync} from 'node:child_process';
import {existsSync} from 'node:fs';
import {dirname,resolve} from 'node:path';
import {fileURLToPath,pathToFileURL} from 'node:url';
import net from 'node:net';
import {createRequire} from 'node:module';
import {sampleAiEnvironment} from './sample_ai_config.mjs';
const here=dirname(fileURLToPath(import.meta.url));
const n=Number(process.argv[2]);
if(!Number.isInteger(n)||n<1||n>12)throw Error('Session must be 1..12');
const root=resolve(here,`../companions/session_${String(n).padStart(2,'0')}/output`);
const smoke=process.argv.includes('--smoke');
const sampleRequire=createRequire(pathToFileURL(resolve(root,'package.json')));
function findVite(){
 try{return resolve(dirname(sampleRequire.resolve('vite/package.json')),'bin/vite.js');}
 catch(e){if(e.code!=='MODULE_NOT_FOUND')throw e;return null;}
}
const web=8833,api=8834,url=`http://127.0.0.1:${web}`;
const children=[];let stopping=false;
function stop(code=0){if(stopping)return;stopping=true;for(const p of children)p.kill();setTimeout(()=>process.exit(code),400);}
process.on('SIGINT',()=>stop());process.on('SIGTERM',()=>stop());
process.stdin.on('data',data=>{if(String(data).trim()==='stop')stop();});
function open(target){if(!smoke&&!process.argv.includes('--no-open'))spawn('rundll32.exe',['url.dll,FileProtocolHandler',target],{stdio:'ignore'}).unref();}
async function free(port){await new Promise((ok,fail)=>{const s=net.createServer();s.once('error',()=>fail(Error(`Port ${port} is busy. Close the earlier sample window, then retry. No process was stopped.`)));s.listen(port,'127.0.0.1',()=>s.close(ok));});}
async function ready(target){for(let i=0;i<100;i++){if(stopping)throw Error('Server exited');try{const r=await fetch(target,{signal:AbortSignal.timeout(500)});if(r.ok)return;}catch{}await new Promise(r=>setTimeout(r,150));}throw Error(`Not ready: ${target}`);}
function child(args,env){const p=spawn(process.execPath,args,{cwd:root,env,stdio:['ignore','inherit','inherit']});children.push(p);p.on('error',e=>{console.error(e.message);stop(1)});p.on('exit',code=>{if(!stopping){console.error('A sample server stopped.');stop(code||1)}});return p;}
try{
 if(!existsSync(resolve(root,'index.html')))throw Error('Sample output is missing. Extract the complete teaching folder first.');
 if(n<=4){open(pathToFileURL(resolve(root,'index.html')).href);console.log(`Session ${n}: HTML opened.`);process.exit(0);}
 if(Number(process.versions.node.split('.')[0])<24)throw Error('Install Node.js 24 or newer, then reopen START_SESSION.cmd.');
 await free(web);if(n>=6)await free(api);
 if(process.argv.includes('--configure-ai')){
  if(n<8)throw Error('AI starts in session 8.');
  const setup=spawnSync(process.execPath,['scripts/configure-ai.mjs','--open'],{cwd:root,stdio:'inherit',windowsHide:true});
  if(setup.status!==0)throw Error('AI setup did not finish.');
 }
 if(!findVite()){
  console.log('First run: installing dependencies. Internet may be required.');
  const sharedRoot=resolve(here,'..');
  const installRoot=existsSync(resolve(sharedRoot,'package-lock.json'))?sharedRoot:root;
  const r=spawnSync('cmd.exe',['/d','/c','npm.cmd ci --prefer-offline --no-audit --no-fund'],{cwd:installRoot,stdio:'inherit'});
  if(r.status!==0)throw Error('Dependency installation failed. Check Node.js / npm / Internet and retry.');
 }
 const ai=sampleAiEnvironment(root,{offline:n<8||smoke||process.argv.includes('--offline')});
 const env={...process.env,...ai,NODE_ENV:'development',WEB_PORT:String(web),API_PORT:String(api),LAN_TEST_IP:'127.0.0.1',DB_FILE:resolve(root,'data/requests.sqlite'),LOG_FILE:resolve(root,'data/teacher-events.jsonl'),COOKIE_SECURE:'0',PUBLIC_ORIGIN:url};
 if(n>=6){child(['server.mjs'],env);await ready(`http://127.0.0.1:${api}/api/health`);}
 child([findVite(),'--host','127.0.0.1','--port',String(web),'--strictPort'],env);
 await ready(url);console.log(`\nREADY - Session ${n}: ${url}\nKeep this window open. Ctrl+C stops this sample. AI mode: ${ai.AI_MODE}.\n`);
 if(n>=8&&ai.AI_MODE==='off')console.log('AI is OFF. Run START_AI.cmd to configure it, then use START_SESSION.cmd.');
 open(url);
 if(smoke){const r=await fetch(url);if(!(await r.text()).includes('root'))throw Error('Unexpected frontend');const t=await fetch(url+'/src/main.tsx');if(!t.ok)throw Error('TypeScript transform failed');console.log('SMOKE PASS');stop();}
}catch(e){console.error(e.message);stop(1);}
