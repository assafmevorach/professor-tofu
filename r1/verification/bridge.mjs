// Wrap R1 with a small, temporary translation layer for the previous internal
// protocol. None of these routes are exposed by the public HTTP handler.
export function dualProtocol(baseline,candidate) {
  if(!baseline.includes('"/dedupe"') || !candidate.includes("export class BotState {"))
    throw Error("Review interface changes before packaging");
  return candidate.replace("export class BotState {","class CurrentState {") + "\n" + `
export class BotState extends CurrentState {
  async fetch(req) {
    const path=new URL(req.url).pathname;
    if(["/account-turn","/turn","/activity","/ping"].includes(path)) return super.fetch(req);
    if(req.method!=="POST") return fail(405);
    const b=await req.json();
    const now=Date.now();
    if(path==="/dedupe") {
      if(!Number.isSafeInteger(b.update_id)) return fail(400);
      if([...this.sql("SELECT 1 FROM seen WHERE update_id=?",b.update_id)].length)
        return Response.json({fresh:false});
      // The legacy router ignores HTTP status and parses JSON unconditionally.
      // Empty error body forces a retry before it can call a second provider.
      return fail(503);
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
        if(![...(closed(this.env)?[]:ids(this.env.ALLOW_PRIVATE)),...ids(this.env.ALLOW_GROUP)].includes(cid)) return fail(403);
        this.db.transactionSync(()=>this.clearChat(cid,0,Math.floor(now/1000)));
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
