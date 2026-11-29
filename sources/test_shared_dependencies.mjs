// Regression: a dashboard launch must use parent dependencies without npm reinstalling locally.
import assert from 'node:assert/strict';
import {cpSync,existsSync,mkdirSync,mkdtempSync,rmSync,rmdirSync,symlinkSync,writeFileSync} from 'node:fs';
import {tmpdir} from 'node:os';
import {dirname,join,resolve} from 'node:path';
import {fileURLToPath} from 'node:url';
import {spawnSync} from 'node:child_process';
const root=resolve(dirname(fileURLToPath(import.meta.url)),'..');
const fixture=mkdtempSync(join(tmpdir(),'poulstar-shared-test-'));
const donor=existsSync(join(root,'node_modules/vite/package.json'))?join(root,'node_modules'):join(root,'companions/session_05/output/node_modules');
try{
 mkdirSync(join(fixture,'sources'));
 cpSync(join(root,'sources/launch_sample.mjs'),join(fixture,'sources/launch_sample.mjs'));
 cpSync(join(root,'sources/sample_ai_config.mjs'),join(fixture,'sources/sample_ai_config.mjs'));
 cpSync(join(root,'package.json'),join(fixture,'package.json'));
 const sample=join(fixture,'companions/session_05/output');
 cpSync(join(root,'companions/session_05/output'),sample,{recursive:true,filter:p=>!['node_modules','node_modules.before_shared','dist','data','.env'].includes(p.split(/[\\/]/).at(-1))});
 symlinkSync(donor,join(fixture,'node_modules'),'junction');
 const bin=join(fixture,'test-bin');mkdirSync(bin);
 writeFileSync(join(bin,'npm.cmd'),'@echo off\r\necho Unexpected dependency reinstall\r\nexit /b 91\r\n');
 const result=spawnSync(process.execPath,[join(fixture,'sources/launch_sample.mjs'),'5','--smoke'],{encoding:'utf8',timeout:30000,env:{...process.env,PATH:bin+';'+process.env.PATH}});
 assert.equal(result.status,0,result.stdout+'\n'+result.stderr);
 assert.match(result.stdout,/SMOKE PASS/);
 assert.equal(existsSync(join(sample,'node_modules/vite')),false,'Must not duplicate installed packages');
 console.log('PASS: shared-parent dashboard launch, no local dependency reinstall');
}finally{
 // Only this newly created temp directory is removed; unlink the junction first.
 assert.ok(resolve(fixture).startsWith(resolve(tmpdir())+'\\poulstar-shared-test-'));
 const link=join(fixture,'node_modules');
 if(existsSync(link))rmdirSync(link);
 rmSync(fixture,{recursive:true,force:true});
}
