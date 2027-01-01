// Wrap R1 with a small, temporary translation layer for the previous internal
// protocol. None of these routes are exposed by the public HTTP handler.
export function dualProtocol(baseline,candidate) {
  if(!baseline.includes('"/dedupe"') || !candidate.includes("export class BotState {"))
    throw Error("Review interface changes before packaging");
  return candidate.replace("export class BotState {","class CurrentState {") + "\n" + `
export class BotState extends CurrentState {
  async fetch(req) {
    const path=new URL(req.url).pathname;
    if(["/turn","/activity","/ping"].includes(path)) return super.fetch(req);
    if(req.method!=="POST") return fail(405);
    const b=await req.json();
    const now=Date.now();
    if(path==="/dedupe") {
      if(!Number.isSafeInteger(b.update_id)) return fail(400);
      if(this.pending.has(b.update_id)) return Response.json({fresh:false});
      const r=this.sql("INSERT OR IGNORE INTO seen(update_id,ts) VALUES (?,?)",b.update_id,now);
      return Response.json({fresh:r.rowsWritten>0});
    }
    if(path==="/rate") {
      if(!Array.isArray(b.checks)||b.checks.length!==3) return Response.json({ok:false});
      const keys=b.checks.map(([k],i)=>[String(k),[5,20,30][i],60000]);
      return Response.json({ok:this.permitted(keys,now,true)});
    }
    if(path==="/gemma-claim") {
      const n=Math.ceil(Number(b.estimate));
      return Response.json({ok:n>0 && !!this.reserve(now,n+12,true)});
    }
    // Legacy writes carry no epoch. A late write must never restore forgotten text.
    if(path==="/add" || path==="/note") return ack();
    if(path==="/history") return Response.json({history:[]});
    if(path==="/notes") return Response.json({notes:[]});
    if(path==="/memory") {
      const cid=String(b.chat_id);
      if(b.action==="clear") {
        if(![...ids(this.env.ALLOW_PRIVATE),...ids(this.env.ALLOW_GROUP)].includes(cid)) return fail(403);
        this.db.transactionSync(()=>{
          this.sql("INSERT INTO r1_epoch VALUES(?,1) ON CONFLICT(cid) DO UPDATE SET n=n+1",cid);
          this.sql("DELETE FROM msgs WHERE chat_id=?",cid);
          this.sql("DELETE FROM notes WHERE key=? OR key=?","memory:"+cid,"r1-memory:"+cid);
        });
      }
      return Response.json({ok:true,memory:""});
    }
    if(path==="/proactive-claim"||path==="/grounding-claim") return Response.json({ok:false});
    return fail(404);
  }
  async alarm(){return super.alarm();}
}
`;
}
