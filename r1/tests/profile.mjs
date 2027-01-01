import {mkdtempSync,writeFileSync,readFileSync,rmSync,existsSync} from 'node:fs';
import {execFileSync} from 'node:child_process';
import {tmpdir} from 'node:os';
import {join} from 'node:path';
import {fileURLToPath,pathToFileURL} from 'node:url';
import assert from 'node:assert/strict';
import {DatabaseSync} from 'node:sqlite';
const base=fileURLToPath(new URL('../',import.meta.url));
const build=dir=>execFileSync(process.execPath,[join(base,'build.mjs'),'--profile',dir],{stdio:'pipe'});
const dir=mkdtempSync(join(tmpdir(),'tofu-'));
const before=readFileSync(join(base,'r1-full.mjs'));
try{
 assert.throws(()=>build(base));
 for(const key of ['IDENTITY','SOUL','MEMORY','AGENTS','ADMIN'])writeFileSync(join(dir,key+'.md'),'PRIVATE_FIXTURE_'+key);
 build(dir);
 const file=join(dir,'.build','candidate.mjs');
 const source=readFileSync(file,'utf8');
 assert.ok(source.includes('PRIVATE_FIXTURE_SOUL')&&!source.includes('PRIVATE_FIXTURE_ADMIN'));
 assert.deepEqual(readFileSync(join(base,'r1-full.mjs')),before);
 assert.ok(!before.includes('PRIVATE_FIXTURE'));
 const {default:worker,BotState}=await import(pathToFileURL(file));
 const sql=new DatabaseSync(':memory:');
 const db={sql:{exec(q,...args){
   if(q.includes(';'))return sql.exec(q);
   const rows=sql.prepare(q).all(...args);rows.one=()=>rows[0];return rows;
 }},transactionSync:fn=>fn(),getAlarm:async()=>1};
 const env={WEBHOOK_SECRET:'x'.repeat(40),BOT_USERNAME:'sample_bot',ACCESS_MODE:'closed-group',ALLOW_GROUP:'-22',
 FREE_ONLY:'confirmed',OTHER_NEURONS:'0',R2:'on',AI:{run(){throw Error('inference forbidden')}},BOT:{idFromName:x=>x,get:()=>({fetch:(url,o)=>state.fetch(new Request(url,o))})}};
 const state=new BotState({storage:db},env);
 let n=0;
 for(const key of ['SOUL','IDENTITY','AGENTS','MEMORY','ADMIN']){
  const r=await worker.fetch(new Request('https://example.invalid/webhook',{method:'POST',headers:{'X-Telegram-Bot-Api-Secret-Token':env.WEBHOOK_SECRET},body:JSON.stringify({update_id:++n,message:{message_id:n,chat:{type:'group',id:-22},from:{id:12},text:'/repo '+key}})}),env);
  const {text}=await r.json();
  assert.ok(text&&!text.includes('PRIVATE_FIXTURE'));
  if(key!=='ADMIN')assert.equal(text,readFileSync(join(base,'../templates/'+key+'.example.md'),'utf8'));
  else assert.match(text,/Use .*repo/);
 }
 console.log('Private output isolation and public-only /repo passed');
}finally{rmSync(dir,{recursive:true,force:true})}
