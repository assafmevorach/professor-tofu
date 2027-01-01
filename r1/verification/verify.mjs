// Run from verification against the pinned baseline in the repository.
// No external services, billing account or actual bot credentials.
import {Miniflare} from "miniflare";
import {readFileSync} from "node:fs";
import assert from "node:assert/strict";
import {createHash} from "node:crypto";
const old=readFileSync(new URL("../../worker/worker.js",import.meta.url),"utf8");
assert.equal(createHash("sha256").update(old).digest("hex"),"64d8588c419e8f045af6b66e1abccab9a3e70671f2ce8d3e693ece582cd8291e","review any baseline change before testing");
const next=readFileSync(new URL("../candidate.mjs",import.meta.url),"utf8");
import {dualProtocol} from "./bridge.mjs";
const dual=dualProtocol(old,next);
const token="z".repeat(40);
let blocked=0;
const options=(front,back)=>({
  name:"simulation",compatibilityDate:"2026-07-30",modules:true,
  script:front.replace("export default {","const router = {").replace("export class BotState","class Unused")+
  "\nexport default {async fetch(req,e){e.AI={run:async()=>({response:'synthetic'})};try{return await router.fetch(req,e)}catch{return new Response(null,{status:502})}}};"+
  "\nexport {BotState} from './state.mjs';",
  modulesRoot:process.cwd(),scriptPath:process.cwd()+"/handler.mjs",
  durableObjects:{BOT:{className:"BotState",useSQLite:true}},
  bindings:{GROUP_MEMBERS:"11,12,13",ALLOW_GROUP:"-22",ALLOW_PRIVATE:"11",BOT_USERNAME:"sample_bot",
    WEBHOOK_SECRET:token,FREE_ONLY:"confirmed"},
  outboundService:()=>{blocked++;return new Response(null,{status:403})},
});
function version(front,back){
 const o=options(front,back);
 o.modules=[{type:"ESModule",path:o.scriptPath,contents:o.script},
 {type:"ESModule",path:process.cwd()+"/state.mjs",contents:back.replace("this.ctx = ctx; this.env = env;", "env.AI={run:async()=>({response:'synthetic'})}; this.ctx = ctx; this.env = env;")}];
 delete o.script; delete o.scriptPath;
 return o;
}
const mf=new Miniflare(version(old,old));
async function send(id,text="tofu hello"){
 const r=await mf.dispatchFetch("https://local.invalid/webhook",{method:"POST",headers:{"X-Telegram-Bot-Api-Secret-Token":token},
 body:JSON.stringify({update_id:id,message:{message_id:id,chat:{id:-22,type:"group"},from:{id:12},text}})});
 const j=await r.json().catch(()=>({}));
 return [r.status,j.method||"none",j.text||""];
}
try{
 const reply=[200,"sendMessage","synthetic"];
 const skip=[200,"none",""];
 assert.deepEqual(await send(1),reply);
 await mf.setOptions(version(next,next));
 assert.deepEqual(await send(1),skip);
 assert.deepEqual(await send(2),reply);
 assert.deepEqual(await send(2),skip);
 console.log("forward switch and dedupe passed");
 await mf.setOptions(version(old,old));
 assert.deepEqual(await send(2),skip);
 assert.deepEqual(await send(3),reply);
 console.log("reverse switch, dedupe and fresh reply passed");
 await mf.setOptions(version(next,old));
 assert.equal((await send(4))[0],404);
 await mf.setOptions(version(old,next));
 assert.equal((await send(5))[0],502);
 await mf.setOptions(version(next,next));
 assert.deepEqual(await send(4),reply);
 assert.deepEqual(await send(5),reply);
 console.log("unbridged incompatibility reproduced and retries passed");
 // Bridge A uses the original front. Bridge B uses the candidate front.
 await mf.setOptions(version(old,dual));
 assert.deepEqual(await send(20),reply);
 await mf.setOptions(version(next,dual));
 assert.deepEqual(await send(20),skip);
 assert.deepEqual(await send(21),reply);
 await mf.setOptions(version(old,dual));
 assert.deepEqual(await send(21),skip);
 assert.deepEqual(await send(22),reply);
 console.log("bridge A -> B -> A: replies and duplicate suppression passed");
 await mf.setOptions(version(next,dual));
 const dup=await Promise.all([send(6),send(6)]);
 assert.equal(dup.filter(x=>x[1]==="sendMessage").length,1);
 const ns=await mf.getDurableObjectNamespace("BOT");
 const state=ns.get(ns.idFromName("tofu"));
 const ask=async n=>(await state.fetch("https://do/gemma-claim",{method:"POST",body:JSON.stringify({estimate:n})})).json();
 assert.equal((await ask(8000)).ok,false);
 assert.equal((await ask(1)).ok,true);
 await mf.setOptions(version(old,dual));
 assert.deepEqual(await send(6),skip);
 assert.equal(blocked,0);
 console.log("concurrent duplicate passed and zero remote calls");
}finally{await mf.dispose()}
