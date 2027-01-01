import {mkdirSync,realpathSync,lstatSync,readFileSync,writeFileSync} from "node:fs";
import {createHash} from "node:crypto";
const read=file=>readFileSync(new URL(file,import.meta.url),"utf8");
import {resolve,join,sep} from "node:path";
import {fileURLToPath} from "node:url";
const root=realpathSync(fileURLToPath(new URL("../",import.meta.url)));
const args=process.argv.slice(2);
if(args.length && (args.length!==2 || args[0]!=="--profile")) throw Error("Expected --profile <external directory>");
const profileDir=args.length?realpathSync(resolve(args[1])):null;
const outside=p=>p!==root && !p.startsWith(root+sep);
if(profileDir && !outside(profileDir)) throw Error("Profile must stay outside public checkout");
const names=["IDENTITY","SOUL","MEMORY","AGENTS"];
function markdown(base,name) {
  const path=join(base,name);
  if(!lstatSync(path).isFile() || realpathSync(path)!==path) throw Error("Use ordinary Markdown files only");
  return readFileSync(path,"utf8");
}
const examples=Object.fromEntries(names.map(n=>[n,markdown(join(root,"templates"),n+".example.md")]));
const harness=names.map(n=>profileDir?markdown(profileDir,n+".md"):examples[n]).join("\n\n");
const dest=profileDir?join(profileDir,".build"):join(root,"r1");
if(profileDir)mkdirSync(dest,{recursive:true,mode:0o700});
function output(file,content){
  if(realpathSync(dest)!==dest)throw Error("Unsafe output directory");
  const path=join(dest,file);
  try{const st=lstatSync(path);if(!st.isFile()||st.nlink!==1)throw Error("Unsafe artifact")}
  catch(e){if(e.code!=="ENOENT")throw e}
  writeFileSync(path,content,{mode:0o600});
}
const hash=createHash("sha256").update(harness).digest("hex").slice(0,12);
const worker=read("worker/worker.js").replace('"__PUBLIC_EXAMPLES__"',()=>JSON.stringify(examples)).replace('"__HARNESS_MD__"',()=>JSON.stringify(harness))
  .replace('"__HARNESS_HASH__"',JSON.stringify(hash));


import {dualProtocol} from "./verification/bridge.mjs";
const baseline=read("../worker/worker.js");
const digest=s=>createHash("sha256").update(s).digest("hex");
if(digest(baseline)!=="bdb45660ef8723363764a51c072e18688242ba45ce4d702dd2c5181f4ef7c8f3")
  throw Error("Baseline changed. Recheck compatibility before packaging");
const build=digest(dualProtocol(baseline,worker)).slice(0,20);
const source=worker.replace('"__BUILD_ID__"',JSON.stringify(build));
output("candidate.mjs",source);
const manifest={build,harness:hash,baseline:digest(baseline),artifacts:{}};
for(const profile of ["limited","full"]){
  const file="r1-"+profile+".mjs";
  const code=dualProtocol(baseline,source.replace('const PROFILE = "full";','const PROFILE = "'+profile+'";'));
  if(!code.includes('const PROFILE = "'+profile+'";') || /GEMINI_API_KEY|generativelanguage|leonardo|sendPhoto|__HARNESS_/.test(code))
    throw Error("Unexpected package contents");
  output(file,code);
  manifest.artifacts[file]=digest(code);
}
output("manifest.json",JSON.stringify(manifest,null,2)+"\n");
console.log("Local packages",manifest);
