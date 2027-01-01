// Run from verification against the pinned baseline in the repository.
// No external services, billing account or actual bot credentials.
import {Miniflare} from "miniflare";
import {readFileSync} from "node:fs";
import assert from "node:assert/strict";
import {createHash} from "node:crypto";
const old=readFileSync(new URL("../../worker/worker.js",import.meta.url),"utf8");
assert.equal(createHash("sha256").update(old).digest("hex"),"bdb45660ef8723363764a51c072e18688242ba45ce4d702dd2c5181f4ef7c8f3","review any baseline change before testing");
const next=readFileSync(new URL("../candidate.mjs",import.meta.url),"utf8");
const limited=readFileSync(new URL("../r1-limited.mjs",import.meta.url),"utf8");
const full=readFileSync(new URL("../r1-full.mjs",import.meta.url),"utf8");
const manifest=JSON.parse(readFileSync(new URL("../manifest.json",import.meta.url),"utf8"));
for(const [name,source] of [["limited",limited],["full",full]]){
 assert.equal(createHash("sha256").update(source).digest("hex"),manifest.artifacts["r1-"+name+".mjs"]);
}
const token="z".repeat(40);
let blocked=0, attempts=0, forbidden=0;
const started=Promise.withResolvers(), resume=Promise.withResolvers();
function version(front,back){
 const entry=`
 import router from './front.mjs';
 import {BotState as State} from './state.mjs';
 const ai=e=>({run:async(model,input)=>{
   await e.COUNT.fetch("https://counter.invalid/"+(model==="@cf/google/gemma-4-26b-a4b-it"?"allowed":"forbidden"));
   if(model!=="@cf/google/gemma-4-26b-a4b-it")throw Error("unexpected model");
   if(JSON.stringify(input).includes("error-fixture")) throw Error("quota");
   if(JSON.stringify(input).includes("slow-fixture"))await e.BARRIER.fetch("https://fixture.invalid/hold");
   return {response:"synthetic"};
 }});
 export default {async fetch(req,e){try{return await router.fetch(req,{...e,AI:ai(e)})}catch{return new Response(null,{status:502})}}};
 export class BotState extends State {
   constructor(ctx,env){super(ctx,{...env,AI:ai(env)})}
   async fetch(req){return super.fetch(req)}
   async alarm(){return super.alarm()}
 }`;
 return {name:"simulation",compatibilityDate:"2026-07-30",modulesRoot:process.cwd(),
   modules:[["handler",entry],["front",front],["state",back]].map(([name,contents])=>
     ({type:"ESModule",path:process.cwd()+"/"+name+".mjs",contents})),
   durableObjects:{BOT:{className:"BotState",useSQLite:true}},
   bindings:{OTHER_NEURONS:"0",GEMINI_API_KEY:"dummy",ACCESS_MODE:"closed-group",ALLOW_GROUP:"-22",ALLOW_PRIVATE:"11",BOT_USERNAME:"sample_bot",
     WEBHOOK_SECRET:token,ADMIN_SECRET:"b".repeat(40),FREE_ONLY:"confirmed"},
   serviceBindings:{COUNT:async req=>{attempts++;if(req.url.endsWith("forbidden"))forbidden++;return new Response(null,{status:204})},BARRIER:async()=>{started.resolve();await resume.promise;return new Response(null,{status:204})}},
   outboundService:()=>{blocked++;return new Response(null,{status:403})}};
}
const mf=new Miniflare(version(old,old));
async function send(id,text="tofu hello"){
 const r=await mf.dispatchFetch("https://local.invalid/webhook",{method:"POST",headers:{"X-Telegram-Bot-Api-Secret-Token":token},
 body:JSON.stringify({update_id:id,message:{message_id:id,date:Math.floor(Date.now()/1000)+id,chat:{id:-22,type:"group"},from:{id:id>=96?15:id>=93?14:id===21||id>=90?11:id>=25?13:12},text}})});
 const j=await r.json().catch(()=>({}));
 return [r.status,j.method||"none",j.text||""];
}
async function checkAuth(){
 for(const [path,key] of [["webhook",null],["admin/state",token],["admin/clear",token]]){
   const headers=key?{"X-Tofu-Admin":key}:{};
   const res=await mf.dispatchFetch("https://local.invalid/"+path,{method:"POST",headers,body:"{}"});
   assert.equal(res.status,path==="admin/clear"?404:403);
 }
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

 // Use the unmodified built artifacts as separate modules. Only the test entry
 // injects a fake AI binding. Old/new combinations model independently routed requests.
 await mf.setOptions(version(limited,old));
 assert.deepEqual(await send(20),reply);
 assert.equal((await send(19,"/forget"))[0],503);
 await mf.setOptions(version(old,limited));
 assert.deepEqual(await send(20),skip);
 const initial=attempts;
 for(const [id,text] of [[21,"tofu hello"],[91,"/image test"],[92,"tofu error-fixture"]])
   assert.equal((await send(id,text))[0],502);
 assert.equal(attempts,initial);assert.equal(forbidden,0);assert.equal(blocked,0);
 await mf.setOptions(version(limited,limited));
 assert.deepEqual(await send(21),reply);
 await checkAuth();
 assert.match((await send(19,"/forget"))[2],/Cleared/);
 assert.equal((await (await mf.dispatchFetch("https://local.invalid/health")).json()).profile,"limited");
 const activity=async()=> (await mf.dispatchFetch("https://local.invalid/admin/state",{method:"POST",body:JSON.stringify({chat_id:-22}),headers:{"X-Tofu-Admin":"b".repeat(40)}})).json();
 assert.deepEqual(await activity(),{last_ts:null});
 assert.deepEqual(await send(22,"casual conversation"),skip);
 await mf.setOptions(version(full,limited));
 assert.equal((await mf.dispatchFetch("https://local.invalid/health")).status,503);
 assert.deepEqual(await send(23),reply);
 await mf.setOptions(version(limited,full));
 assert.equal((await mf.dispatchFetch("https://local.invalid/health")).status,503);
 assert.deepEqual(await send(23),skip);
 assert.deepEqual(await send(24),skip); // sixth direct turn in a minute
 assert.deepEqual(await send(25),reply);
 await mf.setOptions(version(full,full));
 assert.deepEqual(await send(25),skip);
 await checkAuth();
 const health=await (await mf.dispatchFetch("https://local.invalid/health")).json();
 assert.equal(health.profile,"full"); assert.equal(health.harness_hash,manifest.harness);
 assert.equal(health.ok,true);assert.equal(health.build,manifest.build);
 assert.ok((await activity()).last_ts>0);
 console.log("both packaged profiles and all adjacent mixed-version pairs passed");
 const internal=async(path,body)=>{
   const ns=await mf.getDurableObjectNamespace("BOT");
   return ns.get(ns.idFromName("tofu")).fetch("https://do/"+path,{method:"POST",body:JSON.stringify(body)});
 };
 const pending=send(30,"tofu slow-fixture");
 await Promise.race([started.promise,new Promise((_,reject)=>setTimeout(()=>reject(Error("barrier timeout")),3000).unref())]);
 assert.equal((await internal("dedupe",{update_id:30})).status,503);
 await internal("memory",{action:"clear",chat_id:"-22"});
 await internal("add",{role:"model",text:"late",chat_id:"-22"});
 resume.resolve();
 assert.deepEqual(await pending,skip);
 assert.equal((await internal("img-put",{})).status,404);
 console.log("legacy deletion invalidated a pending full response and old image writes were refused");
 await mf.setOptions(version(limited,limited));
 assert.deepEqual(await send(30),skip);
 assert.deepEqual(await send(31),reply);
 assert.deepEqual(await send(32,"ordinary message"),skip);
 assert.deepEqual(await activity(),{last_ts:null});
 console.log("rollback to limited package passed");
 await mf.setOptions(version(full,full));
 assert.equal((await send(91,"/image test"))[1],"sendMessage");
 assert.match((await send(92,"tofu error-fixture"))[2],/unavailable/);
 const dup=await Promise.all([send(36),send(36)]);
 assert.equal(dup.filter(x=>x[1]==="sendMessage").length,1);
 const ask=async n=>(await internal("gemma-claim",{estimate:n})).json();
 assert.equal((await ask(8000)).ok,false);
 assert.equal((await ask(1)).ok,true);
 await mf.setOptions(version(limited,limited));
 assert.deepEqual(await send(36),skip);
 assert.equal(blocked,0);assert.equal(forbidden,0);
 console.log("concurrent duplicate, shared budget and zero remote calls passed");
 const before=attempts;
 let requests=0;
 for(const [profile,code,id] of [["limited",limited,93],["full",full,94],["limited",limited,95]]){
   const options=version(code,code);
   Object.assign(options.bindings,{R2:"on",OWNER_DM:"on",INFERENCE_MODE:"account",HOST_FREE:"confirmed",TRIAL_BUDGET:"one-time",
     TOFU_INFERENCE_ACCOUNT:"b".repeat(32),TOFU_INFERENCE_TOKEN:"x".repeat(40)});
   delete options.bindings.FREE_ONLY;
   options.outboundService=async req=>{
     assert.equal(req.url,"https://api.cloudflare.com/client/v4/accounts/"+"b".repeat(32)+"/ai/run/@cf/google/gemma-4-26b-a4b-it");
     assert.equal(req.headers.get("authorization"),"Bearer "+"x".repeat(40));
     requests++;
     return Response.json({success:true,result:{response:"remote fixture",usage:{prompt_tokens:451,completion_tokens:2}}});
   };
   await mf.setOptions(options);
   const h=await (await mf.dispatchFetch("https://local.invalid/health")).json();
   assert.equal(h.ok,true);assert.equal(h.inference,"account");assert.equal(h.profile,profile);
   assert.equal((await send(id))[2],"remote fixture");
   assert.deepEqual(await send(id),skip);
 }
 assert.equal(attempts,before);assert.equal(requests,3);
 if(process.env.R1_BASELINE){
   const prior=readFileSync(process.env.R1_BASELINE,"utf8");
   assert.equal(createHash("sha256").update(prior).digest("hex"),"bac65cecfe0ee8171c79f65b634b9084c214ae9389df838f79562f0a9f47778e");
   const current=version(full,full);current.bindings.R2="on";
   await mf.setOptions(current);
   await send(96,"tofu I like espresso");
   assert.match((await send(97,"/people"))[2],/espresso/);
   await mf.setOptions(version(prior,prior));
   assert.doesNotMatch((await send(98,"/memory"))[2],/espresso|~2 /);
   assert.equal((await send(99,"/forget"))[1],"sendMessage");
   await mf.setOptions(current);
   assert.doesNotMatch((await send(100,"/people"))[2],/espresso/);
   console.log("Pinned R1 downgrade, forget and R2 recovery passed");
 }
 console.log("account-mode staged rollout and rollback passed using local intercepted requests");
}finally{resume.resolve();await mf.dispose()}
