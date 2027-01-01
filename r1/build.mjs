import {readFileSync,writeFileSync} from "node:fs";
import {createHash} from "node:crypto";
const read=file=>readFileSync(new URL(file,import.meta.url),"utf8");
const harness=["IDENTITY","SOUL","MEMORY","AGENTS"].map(f=>read("../"+f+".md")).join("\n\n");
const hash=createHash("sha256").update(harness).digest("hex").slice(0,12);
const worker=read("worker/worker.js").replace('"__HARNESS_MD__"',()=>JSON.stringify(harness))
  .replace('"__HARNESS_HASH__"',JSON.stringify(hash));


import {dualProtocol} from "./verification/bridge.mjs";
const baseline=read("../worker/worker.js");
const digest=s=>createHash("sha256").update(s).digest("hex");
if(digest(baseline)!=="64d8588c419e8f045af6b66e1abccab9a3e70671f2ce8d3e693ece582cd8291e")
  throw Error("Baseline changed. Recheck compatibility before packaging");
const build=digest(dualProtocol(baseline,worker)).slice(0,20);
const source=worker.replace('"__BUILD_ID__"',JSON.stringify(build));
writeFileSync(new URL("candidate.mjs",import.meta.url),source,{mode:0o600});
const manifest={build,harness:hash,baseline:digest(baseline),artifacts:{}};
for(const profile of ["limited","full"]){
  const file="r1-"+profile+".mjs";
  const code=dualProtocol(baseline,source.replace('const PROFILE = "full";','const PROFILE = "'+profile+'";'));
  if(!code.includes('const PROFILE = "'+profile+'";') || /GEMINI_API_KEY|generativelanguage|leonardo|sendPhoto|__HARNESS_/.test(code))
    throw Error("Unexpected package contents");
  writeFileSync(new URL(file,import.meta.url),code,{mode:0o600});
  manifest.artifacts[file]=digest(code);
}
writeFileSync(new URL("manifest.json",import.meta.url),JSON.stringify(manifest,null,2)+"\n",{mode:0o600});
console.log("Local packages",manifest);
