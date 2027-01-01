#!/usr/bin/env python3
"""Build professor-tofu.html with embedded portrait."""
import base64
from pathlib import Path

HERE = Path(__file__).resolve().parent
portrait = base64.b64encode((HERE / "portrait.jpg").read_bytes()).decode()
def font_b64(name):
    return base64.b64encode((HERE / "fonts" / name).read_bytes()).decode()
FONTS = "".join(
    "@font-face{font-family:'%s';font-style:normal;font-weight:%s;font-display:swap;src:url(data:font/woff2;base64,%s) format('woff2')}" % (fam, wt, font_b64(f))
    for fam, wt, f in [("Archivo","400 700","archivo.woff2"),("Caveat","700","caveat.woff2"),("Fraunces","700 900","fraunces.woff2")]
)

html = """<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<meta name="description" content="Professor Tofu: a Telegram group member with a soul, a memory, and a hard $0 budget. Gemma 4 on Cloudflare Workers AI, identity and memory harness, public engine repo.">
<title>Professor Tofu · Assaf Mevorach</title>
<style>
__FONTS__
:root{
  --board:#1d2b23; --board2:#24362b; --chalk:#f4efe2; --chalk-dim:#cfd6c4;
  --yellow:#f2c94c; --pink:#f2a7bb; --mint:#9fd8b4; --sky:#a8c8e8;
  --ink:#1c2420; --paper:#f7f2e4; --rule:#d8cfb8;
  --serif:"Fraunces",Georgia,serif; --sans:"Archivo",system-ui,sans-serif; --hand:"Caveat",cursive;
}
*{box-sizing:border-box} body,h1,h2,h3,p,ul{margin:0} body{font:17px/1.6 var(--sans);color:var(--ink);background:var(--paper)}
a{color:inherit} a:focus-visible{outline:3px solid var(--yellow);outline-offset:4px}
.wrap{width:min(1080px,calc(100% - 40px));margin-inline:auto}
/* chalkboard hero */
.hero{background:radial-gradient(1200px 600px at 80% -10%,#2e4636 0%,transparent 60%),linear-gradient(160deg,var(--board2),var(--board) 70%);color:var(--chalk);padding:28px 0 72px;position:relative;overflow:hidden}
.hero::after{content:"";position:absolute;inset:auto 0 0;height:10px;background:linear-gradient(90deg,#8a6b42,#b08c57,#8a6b42)}
.nav{display:flex;justify-content:space-between;align-items:center;font-size:.92rem;padding-bottom:56px}
.nav a{text-decoration:none;opacity:.9}.nav a:hover{text-decoration:underline;text-underline-offset:4px}
.nav .brand{font-family:var(--serif);font-weight:700}
.hero-grid{display:grid;grid-template-columns:minmax(0,1.25fr) minmax(0,.75fr);gap:56px;align-items:center}
.kicker{font-family:var(--hand);font-size:1.7rem;color:var(--yellow);transform:rotate(-2deg);display:inline-block}
h1{font-family:var(--serif);font-weight:900;font-size:clamp(3.2rem,8vw,6.2rem);line-height:.98;letter-spacing:-.01em;margin:10px 0 22px}
h1 .u{background:linear-gradient(transparent 82%,var(--pink) 82%,var(--pink) 94%,transparent 94%)}
.lede{font-size:clamp(1.12rem,2vw,1.35rem);line-height:1.55;color:var(--chalk-dim);max-width:34em}
.lede strong{color:var(--chalk)}
.hero-cta{display:flex;gap:14px;flex-wrap:wrap;margin-top:34px}
.btn{display:inline-flex;align-items:center;gap:9px;padding:13px 22px;border-radius:999px;font-weight:700;text-decoration:none;font-size:.98rem}
.btn-solid{background:var(--yellow);color:#241d08}.btn-solid:hover{background:#ffd45e}
.btn-ghost{border:2px solid #f4efe288;color:var(--chalk)}.btn-ghost:hover{border-color:var(--chalk)}
.portrait{position:relative;justify-self:center}
.portrait{align-self:center}.portrait img{width:min(380px,80vw);height:auto;aspect-ratio:1;object-fit:cover;border-radius:18px;border:6px solid #f4efe2;transform:rotate(2.5deg);box-shadow:0 30px 60px #0009;display:block}
.portrait figcaption{font-family:var(--hand);font-size:1.55rem;color:var(--mint);text-align:center;margin-top:18px;transform:rotate(-1.5deg)}
.tape{position:absolute;top:-14px;left:50%;width:130px;height:30px;background:#f2c94ccc;transform:translateX(-50%) rotate(-4deg);border-radius:2px;z-index:2}
/* chalk stats strip */
.strip{background:var(--board);color:var(--chalk);border-top:2px dashed #f4efe244}
.strip .wrap{display:grid;grid-template-columns:repeat(4,1fr);gap:24px;padding:34px 0 44px}
.stat b{font-family:var(--serif);font-size:2.1rem;display:block;color:var(--yellow)}
.stat span{color:var(--chalk-dim);font-size:.95rem}
/* paper sections */
section{padding:76px 0}
.sec-head{display:flex;align-items:baseline;gap:18px;margin-bottom:26px}
.sec-head .no{font-family:var(--hand);font-size:2rem;color:#96600f;white-space:nowrap}
h2{font-family:var(--serif);font-weight:900;font-size:clamp(2rem,4.4vw,3.1rem);line-height:1.05}
.prose{max-width:46em;font-size:1.08rem}.prose p+p{margin-top:16px}
.prose strong{background:linear-gradient(transparent 78%,#f2c94c88 78%)}
.two{display:grid;grid-template-columns:1fr 1fr;gap:48px;align-items:start}
.note{background:#fffdf4;border:1px solid var(--rule);border-radius:14px;padding:26px 28px;box-shadow:0 14px 34px #3a322012;transform:rotate(-.6deg)}
.note h3{font-family:var(--hand);font-size:1.8rem;color:#8a5a12;margin-bottom:10px}
.note ul{list-style:none;padding:0}.note li{padding:7px 0 7px 26px;position:relative}
.note li::before{content:"✓";position:absolute;left:0;color:#3d7a52;font-weight:700}
/* architecture board */
.board{background:linear-gradient(160deg,var(--board2),var(--board));color:var(--chalk);border-radius:22px;padding:40px clamp(22px,4vw,48px) 44px;box-shadow:0 30px 60px #1d2b2333}
.board h3{font-family:var(--hand);font-size:2rem;color:var(--yellow);margin-bottom:24px}
.flow{display:grid;grid-template-columns:repeat(5,1fr);gap:14px;align-items:stretch}
.node{border:2px solid #f4efe266;border-radius:14px;padding:18px 16px;background:#ffffff08}
.node b{font-family:var(--serif);font-size:1.12rem;display:block;margin-bottom:6px}
.node p{font-size:.9rem;color:var(--chalk-dim);line-height:1.45}
.node.hot{border-color:var(--yellow)} .node.hot b{color:var(--yellow)}
.arrow{align-self:center;text-align:center;font-family:var(--hand);font-size:1.6rem;color:var(--pink)}
.flow-wrap{display:grid;grid-template-columns:1fr 34px 1fr 34px 1fr 34px 1fr 34px 1fr;align-items:stretch}
.board .foot{margin-top:24px;color:var(--chalk-dim);font-size:.96rem;max-width:52em}
/* capability cards */
.cards{display:grid;grid-template-columns:repeat(3,1fr);gap:20px}
.card{background:#fffdf4;border:1px solid var(--rule);border-radius:16px;padding:26px}
.card .tag{font-family:var(--hand);font-size:1.45rem}
.card h3{font-family:var(--serif);font-size:1.35rem;margin:4px 0 10px}
.card p{color:#454d47;font-size:.99rem}
.c1 .tag{color:#b07d2b}.c2 .tag{color:#3d7a52}.c3 .tag{color:#a34a63}.c4 .tag{color:#3f6391}.c5 .tag{color:#7a4a91}.c6 .tag{color:#96600f}
/* rules */
.rules{display:grid;grid-template-columns:repeat(2,1fr);gap:20px}
.rule{border-left:5px solid var(--yellow);background:#fff8e2;padding:22px 26px;border-radius:0 14px 14px 0}
.rule h3{font-family:var(--serif);font-size:1.25rem;margin-bottom:8px}
.rule p{color:#454d47}
/* repo cta */
.repo{background:var(--board);color:var(--chalk);text-align:center;padding:84px 0 92px}
.repo .hand{font-family:var(--hand);font-size:2rem;color:var(--pink)}
.repo h2{margin:8px auto 18px;max-width:16em}
.repo .btn{max-width:100%;overflow-wrap:anywhere;text-align:center}.repo p{color:var(--chalk-dim);max-width:42em;margin:0 auto 34px}
footer{padding:30px 0 44px;font-size:.92rem;color:#6a7268}
footer .wrap{display:flex;justify-content:space-between;gap:20px;flex-wrap:wrap}
footer a{text-decoration:underline;text-underline-offset:3px}
@media(max-width:860px){
  h1{font-size:clamp(2.7rem,13.5vw,4rem)}
  .hero-grid,.two{grid-template-columns:minmax(0,1fr)}.hero-grid>*,.two>*{min-width:0}
  .strip .wrap{grid-template-columns:repeat(2,1fr)}
  .cards{grid-template-columns:1fr}
  .rules{grid-template-columns:1fr}
  .flow-wrap{grid-template-columns:1fr}
  .arrow{transform:rotate(90deg);padding:2px 0}
  section{padding:54px 0}
  .portrait{order:-1}.portrait img{width:min(300px,78vw)}
}
</style>
</head>
<body>
<header class="hero">
  <div class="wrap">
    <nav class="nav">
      <a class="brand" href="/">Assaf Mevorach</a>
      <a href="/#projects">All projects</a>
    </nav>
    <div class="hero-grid">
      <div>
        <span class="kicker">class is in session</span>
        <h1>Professor <span class="u">Tofu</span></h1>
        <p class="lede">A Telegram group member with a soul, a memory, and a hard <strong>$0 budget</strong>. She reads every message, speaks only when she has something real to add, remembers what the room taught her, and can teach, argue, look at photos, and check the live web. Built on <strong>Gemma 4</strong> and a Markdown harness, running entirely on free-tier Cloudflare.</p>
        <div class="hero-cta">
          <a class="btn btn-solid" href="https://github.com/assafmevorach/professor-tofu">Read the public engine repo</a>
          <a class="btn btn-ghost" href="#how">How she works</a>
        </div>
      </div>
      <figure class="portrait">
        <span class="tape" aria-hidden="true"></span>
        <img src="data:image/jpeg;base64,__PORTRAIT__" width="900" height="900" alt="Professor Tofu: a woman professor with tofu-cube hair, round glasses, tweed blazer, holding a small green book">
        <figcaption>the professor herself</figcaption>
      </figure>
    </div>
  </div>
</header>

<div class="strip">
  <div class="wrap">
    <div class="stat"><b>$0</b><span>monthly cost, hard free-tier boundary</span></div>
    <div class="stat"><b>50</b><span>messages of recent context, 48 hours</span></div>
    <div class="stat"><b>10k</b><span>free Neurons a day, self-capped below it</span></div>
    <div class="stat"><b>4</b><span>Markdown files are her whole harness</span></div>
  </div>
</div>

<section>
  <div class="wrap">
    <div class="sec-head"><span class="no">what</span><h2>Not a chatbot. A group member.</h2></div>
    <div class="two">
      <div class="prose">
        <p>Most bots wait to be summoned and answer like a help desk. Professor Tofu lives in a friends group chat the way a person does. She <strong>reads every message</strong>, weighs whether she has something worth adding, and usually stays silent. When she does speak, it is with a take, a question, a joke in small doses, or a thread picked up from earlier.</p>
        <p>She has a defined identity, a soul file, and a memory she builds only from the chat she is in. She knows <strong>who said what</strong>, by name, and answers the right person. She matches the room's language, Hebrew and English, and she can be asked what she remembers, or told to forget it all.</p>
        <p>When the conversation dies, she occasionally revives it with a topic the room actually loves: AI, philosophy, art, coffee, food, veganism. Never random. Never needy.</p>
      </div>
      <aside class="note">
        <h3>on the syllabus</h3>
        <ul>
          <li>Reads everything, speaks selectively</li>
          <li>Remembers people, threads, running jokes</li>
          <li>Sees photos and reacts to what is in them</li>
          <li>Checks live facts and cites sources</li>
          <li>Teaches Socratically when asked to teach</li>
          <li>Revives a dying conversation, sparingly</li>
        </ul>
      </aside>
    </div>
  </div>
</section>

<section style="padding-top:0">
  <div class="wrap">
    <div class="sec-head"><span class="no">why</span><h2>An agent with a soul, at zero cost</h2></div>
    <div class="two">
    <div class="prose">
      <p>The experiment: how much personality, memory, and judgment can a small open model carry when the harness around it is written well? The answer so far is a lot. Her character lives in <strong>IDENTITY.md, SOUL.md, MEMORY.md, and AGENTS.md</strong>, embedded into every prompt at deploy time, hashed, and reviewed daily for drift.</p>
      <p>The constraint is the point. She runs on a <strong>free Cloudflare account</strong> where exceeding the daily AI allowance fails closed instead of billing. The budget is a design material: silence judgment, self-caps, and short replies are not just good manners, they are how she stays free.</p>
      <p>Privacy is structural, not promised. Each chat's memory is isolated, learned only from that chat, inspectable and clearable by anyone in it. The public repo holds the generalized engine. The live profile and learned memory never leave the private side.</p>
    </div>
    <aside class="note">
      <h3>budget is a design material</h3>
      <ul>
        <li>Silence judgment saves Neurons and manners</li>
        <li>Self-cap below the free daily allowance</li>
        <li>Fail closed, never a surprise bill</li>
        <li>Short replies, deep only when earned</li>
      </ul>
    </aside>
    </div>
  </div>
</section>

<section id="how" style="padding-top:0">
  <div class="wrap">
    <div class="sec-head"><span class="no">how</span><h2>Chalkboard architecture</h2></div>
    <div class="board">
      <h3>one message, end to end</h3>
      <div class="flow-wrap">
        <div class="node"><b>Telegram</b><p>Webhook delivers every group message to the Worker. Allowlisted chats only, strangers get silence.</p></div>
        <div class="arrow" aria-hidden="true">→</div>
        <div class="node"><b>Worker</b><p>Cloudflare Worker stamps the speaker's real name, loads context, checks triggers and cooldowns.</p></div>
        <div class="arrow" aria-hidden="true">→</div>
        <div class="node hot"><b>Harness</b><p>Identity, soul, memory, and agents files ride in the system prompt, versioned and hash-checked.</p></div>
        <div class="arrow" aria-hidden="true">→</div>
        <div class="node"><b>Gemma 4</b><p>Workers AI inference. Deep questions get thinking mode, banter stays fast and cheap.</p></div>
        <div class="arrow" aria-hidden="true">→</div>
        <div class="node"><b>Memory</b><p>Durable Object stores recent context and learned notes, isolated per chat, until cleared.</p></div>
      </div>
      <p class="foot">Search is Worker-side and free: weather and web lookups run before the model answers, snippets are treated as untrusted data, and only cited sources are appended. Photo messages are downloaded and shown to the model's vision input. A daily private review checks her files for drift and bloat, and a revival check every six hours lets her reopen a dead conversation at most once a day.</p>
    </div>
  </div>
</section>

<section style="padding-top:0">
  <div class="wrap">
    <div class="sec-head"><span class="no">what else</span><h2>Small model, sharp edges</h2></div>
    <div class="cards">
      <article class="card c1"><span class="tag">judgment</span><h3>Silence is a feature</h3><p>Every unprompted message is assessed first. No real addition, no reply. A cooldown after she speaks keeps her from dominating the room.</p></article>
      <article class="card c2"><span class="tag">identity</span><h3>She knows who is talking</h3><p>Speaker labels carry full name and username into history and prompt. Getting a name wrong once was enough to make it a hard rule.</p></article>
      <article class="card c3"><span class="tag">memory</span><h3>Learned, inspectable, erasable</h3><p>Notes on culture, people, and threads accumulate from the chat itself. Ask what she remembers, or tell her to forget. Both work in Hebrew too.</p></article>
      <article class="card c4"><span class="tag">reasoning</span><h3>Adaptive depth</h3><p>Philosophy, consciousness, ethics, proofs: thinking mode on, longer answers. Banter: thinking off, seconds-fast, a fraction of the budget.</p></article>
      <article class="card c5"><span class="tag">teaching</span><h3>Socratic mode</h3><p>Asked to teach, she diagnoses first, maps subskills, asks instead of telling, and only credits levels that are actually demonstrated.</p></article>
      <article class="card c6"><span class="tag">grounding</span><h3>Live facts, cited</h3><p>Weather and news are looked up before she answers, with sources attached. If she cannot check, she says so instead of inventing.</p></article>
    </div>
  </div>
</section>

<section style="padding-top:0">
  <div class="wrap">
    <div class="sec-head"><span class="no">rules</span><h2>House rules she cannot break</h2></div>
    <div class="rules">
      <div class="rule"><h3>$0, hard boundary</h3><p>Free account, self-cap below the daily allowance, fail closed. Image experiments taught us exactly how fast Neurons burn, so generation stays off until it fits the budget honestly.</p></div>
      <div class="rule"><h3>Memory stays in the room</h3><p>Learned notes never cross chats, never enter the public repo, and never include secrets or anything not said in that chat.</p></div>
      <div class="rule"><h3>Substance first</h3><p>Dry wit in small doses, never roasting for sport, never shooting the breeze by default. She is a professor who happens to be funny.</p></div>
      <div class="rule"><h3>Reviewed daily</h3><p>Her files are checked every day for drift between what is written, what is deployed, and how she actually behaves. Hash mismatch means redeploy.</p></div>
    </div>
  </div>
</section>

<section class="repo">
  <div class="wrap">
    <span class="hand">homework, for builders</span>
    <h2>The engine is public. Build your own professor.</h2>
    <p>The generalized engine, requirements, and skill map are open: Worker, harness files, memory mechanism, silence judgment, revival, and the $0 budget discipline. Names, chats, and learned memory are not in there, by design.</p>
    <a class="btn btn-solid" href="https://github.com/assafmevorach/professor-tofu">github.com/assafmevorach/professor-tofu</a>
  </div>
</section>

<footer>
  <div class="wrap">
    <span>Professor Tofu, a project by Assaf Mevorach.</span>
    <span><a href="/">Home</a> · <a href="/parties/">Portland Dance Parties</a> · <a href="/hhop/">HHOP</a></span>
  </div>
</footer>
</body>
</html>
"""

out = HERE / "professor-tofu.html"
out.write_text(html.replace("__PORTRAIT__", portrait).replace("__FONTS__", FONTS), encoding="utf-8")
print(out, len(out.read_bytes()))
