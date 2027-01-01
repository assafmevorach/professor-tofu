// Internal compatibility for requests from the prior Worker during a version change.
// The legacy HTTP router is never exposed through this class.
export function dualProtocol(baseline, candidate) {
  const start=baseline.indexOf("const MAX_MESSAGES =");
  const stop=baseline.indexOf("const SEARCH_RE =",start);
  if (start<0 || stop<start || !candidate.includes("export class BotState {")) throw Error("Unexpected Worker layout");
  const legacy=baseline.slice(start,stop).replace("function timingSafeEqual","function priorEqual").replace("export class BotState","class PreviousState");
  const current=candidate.replace("export class BotState {","class CurrentState {");
  return current+"\n"+legacy+"\n"+`
export class BotState extends CurrentState {
  constructor(ctx,env) {
    super(ctx,env);
    this.previous=new PreviousState(ctx,env);
  }
  async fetch(req) {
    const path=new URL(req.url).pathname;
    if (["/turn","/activity","/ping"].includes(path)) return super.fetch(req);
    if(req.method!=="POST") return fail(405);
    if(path==="/gemma-claim") {
      const {estimate}=await req.json();
      const ok=!!this.reserve(Date.now(),Math.max(1,Math.ceil(Number(estimate)))+12,true);
      return Response.json({ok});
    }
    if(path==="/grounding-claim") return Response.json({ok:false});
    if(path==="/memory") {
      const body=await req.clone().json();
      const cid=String(body.chat_id);
      if(body.action==="learn") return Response.json({ok:true,memory:""});
      if(body.action==="clear") {
        this.db.transactionSync(()=>{
          this.sql("INSERT INTO r1_epoch VALUES(?,1) ON CONFLICT(cid) DO UPDATE SET n=n+1",cid);
          this.sql("DELETE FROM msgs WHERE chat_id=?",cid);
          this.sql("DELETE FROM notes WHERE key=? OR key=?","memory:"+cid,"r1-memory:"+cid);
        });
        return Response.json({ok:true,memory:""});
      }
    }
    if(path==="/notes") return Response.json({notes:[]});
    if(!["/dedupe","/history","/add","/memory","/rate","/proactive-claim","/note"].includes(path)) return fail(404);
    return this.previous.fetch(req);
  }
  async alarm(){return super.alarm();}
}
`;
}
