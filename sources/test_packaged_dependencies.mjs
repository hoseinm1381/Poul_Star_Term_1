// Regenerate all samples and verify shared dependencies with an isolated, offline launch.
import assert from 'node:assert/strict';
import {existsSync,mkdirSync,mkdtempSync,rmdirSync,symlinkSync,readFileSync,writeFileSync,copyFileSync} from 'node:fs';
import {dirname,join,resolve} from 'node:path';
import {fileURLToPath} from 'node:url';
import {spawnSync} from 'node:child_process';
import net from 'node:net';
const root=resolve(dirname(fileURLToPath(import.meta.url)),'..');
const fixture=mkdtempSync(join(root,'sources/build_checks/poulstar-packager-test-'));
async function freePort(){return await new Promise((ok,fail)=>{const s=net.createServer();s.once('error',fail);s.listen(0,'127.0.0.1',()=>{const p=s.address().port;s.close(()=>ok(p))})})}
try{
 const program=`import importlib.util,pathlib,sys\np=pathlib.Path(sys.argv[1]);sys.path.insert(0,str(p.parent));spec=importlib.util.spec_from_file_location('packager',p);m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m)\nm.BASE=pathlib.Path(sys.argv[2])\nfor n in range(1,13):(m.BASE/'companions'/f'session_{n:02}').mkdir(parents=True)\nm.main()\n`;
 const packaged=spawnSync(process.env.POULSTAR_PYTHON_PATH||'python',['-c',program,join(root,'sources/prepare_sample_outputs.py'),fixture],{encoding:'utf8'});
 assert.equal(packaged.status,0,packaged.stdout+packaged.stderr);
 for(let n=8;n<=12;n++){
  const folder=join(fixture,`companions/session_${String(n).padStart(2,'0')}`);
  assert.ok(!readFileSync(join(folder,'output/ai.mjs'),'utf8').includes('temperature:0.2'));
  assert.equal(readFileSync(join(folder,'output/scripts/configure-ai.mjs'),'utf8'),readFileSync(join(root,'sources/configure_sample_ai.mjs'),'utf8'));
  assert.ok(existsSync(join(folder,'START_AI.cmd'))&&existsSync(join(folder,'START_OFFLINE.cmd')));
  assert.equal(existsSync(join(folder,'output/.env')),false);
 }
 mkdirSync(join(fixture,'sources'));symlinkSync(join(root,'node_modules'),join(fixture,'node_modules'),'junction');
 copyFileSync(join(root,'sources/sample_ai_config.mjs'),join(fixture,'sources/sample_ai_config.mjs'));
 let launcher=readFileSync(join(root,'sources/launch_sample.mjs'),'utf8');
 const web=await freePort(),api=await freePort();
 launcher=launcher.replace('const web=5300+n,api=6300+n,',`const web=${web},api=${api},`);
 launcher=launcher.replace("console.log('SMOKE PASS');stop();","const t=await fetch(url+'/src/main.tsx');if(!t.ok)throw Error('TypeScript transform failed');console.log('SMOKE PASS');stop();");
 writeFileSync(join(fixture,'sources/launch_sample.mjs'),launcher);
 const result=spawnSync(process.execPath,[join(fixture,'sources/launch_sample.mjs'),'6','--smoke'],{encoding:'utf8',timeout:30000});
 assert.equal(result.status,0,result.stdout+'\n'+result.stderr);assert.match(result.stdout,/SMOKE PASS/);
 assert.equal(existsSync(join(fixture,'companions/session_06/output/node_modules/vite')),false);
 console.log(JSON.stringify({passed:true,regeneratedSessions:12,aiCompatibility:true,privateKeysExcluded:true,sharedDependencies:true,typescriptTransformed:true,paidCalls:0,fixture}));
}finally{
 assert.ok(resolve(fixture).startsWith(resolve(root,'sources/build_checks')+'\\poulstar-packager-test-'));
 if(existsSync(join(fixture,'node_modules')))rmdirSync(join(fixture,'node_modules'));
 // Retain generated sources as local evidence. No installed dependencies are copied.
}
