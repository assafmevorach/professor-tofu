import {readFileSync,writeFileSync} from "node:fs";
import {createHash} from "node:crypto";
const read=file=>readFileSync(new URL(file,import.meta.url),"utf8");
const harness=["IDENTITY","SOUL","MEMORY","AGENTS"].map(f=>read("../"+f+".md")).join("\n\n");
const hash=createHash("sha256").update(harness).digest("hex").slice(0,12);
const worker=read("worker/worker.js").replace('"__HARNESS_MD__"',()=>JSON.stringify(harness))
  .replace('"__HARNESS_HASH__"',JSON.stringify(hash));
writeFileSync(new URL("candidate.mjs",import.meta.url),worker,{mode:0o600});
console.log("Local build only. Harness",hash,"Worker SHA256",createHash("sha256").update(worker).digest("hex"));
