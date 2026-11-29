// Read only the selected sample's private settings; never log a key.
import {existsSync,readFileSync} from 'node:fs';
import {resolve} from 'node:path';
import {parseEnv} from 'node:util';
const names=['AI_MODE','AI_FIXTURE_SCENARIO','GAPGPT_API_KEY','AI_MODEL','AI_INPUT_USD_PER_MILLION','AI_OUTPUT_USD_PER_MILLION','AI_DAILY_BUDGET_USD','AI_USER_DAILY_LIMIT','AI_TOTAL_DAILY_LIMIT'];
export function sampleAiEnvironment(root,{offline=false}={}){
 const file=resolve(root,'.env');
 const stored=!offline&&existsSync(file)?parseEnv(readFileSync(file,'utf8')):{};
 const env=Object.fromEntries(names.map(name=>[name,stored[name]||'']));
 env.AI_MODE=stored.AI_MODE||'off';env.AI_FIXTURE_SCENARIO=stored.AI_FIXTURE_SCENARIO||'valid';
 if(!['off','fixture','live'].includes(env.AI_MODE))throw Error('Invalid AI mode. Run START.cmd --configure-ai and save off, fixture or live.');
 if(env.AI_MODE==='live'){
  const prices=[env.AI_INPUT_USD_PER_MILLION,env.AI_OUTPUT_USD_PER_MILLION];
  if(!env.GAPGPT_API_KEY||/REPLACE_WITH|YOUR_API_KEY|PLACEHOLDER/i.test(env.GAPGPT_API_KEY)||!env.AI_MODEL||prices.some(x=>!x.trim()||!Number.isFinite(Number(x))||Number(x)<0)||!prices.some(x=>Number(x)>0))throw Error('Live AI settings are incomplete. Run START.cmd --configure-ai and save the private key, model and verified rates.');
 }
 if(env.AI_MODE==='off')env.GAPGPT_API_KEY='';
 return env;
}
