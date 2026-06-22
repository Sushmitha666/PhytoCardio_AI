<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width,initial-scale=1.0">
<title>PhytoCardio AI — Phytochemical Intelligence Platform</title>
<link href="https://fonts.googleapis.com/css2?family=Fraunces:ital,opsz,wght@0,9..144,300;0,9..144,700;0,9..144,900;1,9..144,300;1,9..144,700;1,9..144,900&family=DM+Mono:wght@300;400;500&family=Instrument+Sans:wght@400;500;600;700&display=swap" rel="stylesheet">
<script src="https://cdnjs.cloudflare.com/ajax/libs/Chart.js/4.4.0/chart.umd.min.js"></script>
<style>
:root{
  --ink:#f5f2eb;--ink2:#ede9e0;--ink3:#b8b4aa;
  --paper:#0f0e0b;--paper2:#1a1915;--paper3:#242320;--paper4:#2e2c28;
  --leaf:#2a6b3a;--sage:#3d8f52;--mint:#55b36e;--foam:#8cd4a0;
  --gold:#c4922a;--amber:#e0aa38;
  --rose:#c43a3a;--rose2:rgba(196,58,58,.12);
  --border:rgba(245,242,235,.07);--border2:rgba(245,242,235,.13);
  --glow:rgba(61,143,82,.10);
  --mono:'DM Mono',monospace;--serif:'Fraunces',serif;--sans:'Instrument Sans',sans-serif;
  --r:5px;
}
*,*::before,*::after{box-sizing:border-box;margin:0;padding:0}
html{font-size:14px;scroll-behavior:smooth}
body{background:var(--paper);color:var(--ink);font-family:var(--sans);min-height:100vh;overflow-x:hidden}
body::after{content:'';position:fixed;inset:0;pointer-events:none;z-index:9999;
  background-image:url("data:image/svg+xml,%3Csvg viewBox='0 0 200 200' xmlns='http://www.w3.org/2000/svg'%3E%3Cfilter id='n'%3E%3CfeTurbulence type='fractalNoise' baseFrequency='0.9' numOctaves='4' stitchTiles='stitch'/%3E%3C/filter%3E%3Crect width='100%25' height='100%25' filter='url(%23n)' opacity='0.04'/%3E%3C/svg%3E");
  opacity:.35;mix-blend-mode:overlay}
::-webkit-scrollbar{width:3px}
::-webkit-scrollbar-thumb{background:var(--sage);border-radius:2px}

/* TOP BAR */
#topBar{position:fixed;top:0;left:0;right:0;z-index:500;height:58px;
  display:flex;align-items:center;justify-content:space-between;padding:0 2rem;
  background:rgba(15,14,11,.88);backdrop-filter:blur(28px);border-bottom:1px solid var(--border)}
.tb-brand{display:flex;align-items:center;gap:.7rem;cursor:pointer;opacity:0;transition:opacity .4s}
.tb-brand.show{opacity:1}
.tb-leaf svg{width:18px;height:22px}
.tb-title{font-family:var(--serif);font-size:1rem;font-weight:400}
.tb-title em{font-style:italic;color:var(--mint);font-weight:300}
.tb-title strong{font-weight:900}
.tb-right{display:flex;align-items:center;gap:.9rem}
.nav-dots{display:flex;gap:.4rem;align-items:center}
.nd{width:5px;height:5px;border-radius:50%;border:1px solid rgba(245,242,235,.22);cursor:pointer;transition:all .25s}
.nd.on{background:var(--mint);border-color:var(--mint);transform:scale(1.6)}
.api-pill{display:flex;align-items:center;gap:.45rem;padding:.28rem .85rem;
  background:rgba(245,242,235,.03);border:1px solid var(--border2);border-radius:20px;
  font-family:var(--mono);font-size:.6rem;color:var(--ink3)}
.api-dot{width:5px;height:5px;border-radius:50%;animation:blink 2s infinite}
@keyframes blink{0%,100%{opacity:1}50%{opacity:.25}}
.back-btn{display:none;align-items:center;gap:.45rem;padding:.35rem .9rem;
  background:var(--paper3);border:1px solid var(--border2);border-radius:var(--r);
  color:var(--ink3);font-family:var(--mono);font-size:.62rem;cursor:pointer;transition:all .2s}
.back-btn:hover{background:var(--leaf);color:var(--ink);border-color:var(--leaf)}
.back-btn.show{display:flex}

/* PAGES */
.page{position:fixed;inset:0;top:58px;opacity:0;pointer-events:none;transition:opacity .4s;overflow:hidden}
.page.active{opacity:1;pointer-events:all;overflow-y:auto}
.page.active::-webkit-scrollbar{width:3px}

/* PAGE 1 — HERO */
#p1{display:flex;flex-direction:column;align-items:center;justify-content:center;
  text-align:center;padding:2rem;overflow:hidden;
  background:radial-gradient(ellipse 80% 60% at 50% 40%,rgba(42,107,58,.08) 0%,transparent 70%)}
.hero-grid{position:absolute;inset:0;z-index:0;
  background-image:linear-gradient(rgba(245,242,235,.025) 1px,transparent 1px),
    linear-gradient(90deg,rgba(245,242,235,.025) 1px,transparent 1px);
  background-size:70px 70px;mask-image:radial-gradient(ellipse 80% 80% at 50% 50%,black,transparent)}
.hero-content{position:relative;z-index:1;max-width:900px}
.hero-pre{font-family:var(--mono);font-size:.68rem;color:var(--sage);letter-spacing:.22em;
  text-transform:uppercase;margin-bottom:2rem;opacity:0;animation:riseIn .9s .1s forwards;
  display:flex;align-items:center;justify-content:center;gap:1rem}
.hero-pre::before,.hero-pre::after{content:'';display:block;width:36px;height:1px;background:var(--sage);opacity:.4}
.hero-title{font-family:var(--serif);font-size:clamp(4rem,10vw,10rem);font-weight:900;
  line-height:.9;letter-spacing:-.03em;opacity:0;animation:riseIn 1s .25s forwards}
.hero-title .phy{font-style:italic;color:var(--mint);font-weight:300}
.hero-title .ai-badge{font-family:var(--mono);font-size:.2em;font-weight:400;letter-spacing:.12em;
  color:rgba(245,242,235,.25);vertical-align:super;margin-left:.3em}
.hero-divider{width:0;height:1px;background:linear-gradient(90deg,transparent,var(--mint),transparent);
  margin:.8rem auto 0;transition:width 1.2s .8s ease;opacity:0;animation:fadeIn .1s .8s forwards}
.hero-divider.x{width:55%}
.model-pills{display:flex;flex-wrap:wrap;justify-content:center;gap:.5rem;
  margin-top:2.2rem;margin-bottom:2.8rem;opacity:0;animation:riseIn .8s .55s forwards}
.mpill{display:flex;align-items:center;gap:.4rem;padding:.38rem .9rem;
  background:rgba(245,242,235,.03);border:1px solid var(--border2);border-radius:2px;
  font-family:var(--mono);font-size:.6rem;color:var(--ink3);transition:all .2s}
.mpill:hover{border-color:var(--mint);color:var(--mint)}
.mpill-dot{width:6px;height:6px;border-radius:50%}
.hero-cta{display:inline-flex;align-items:center;gap:.8rem;
  font-family:var(--mono);font-size:.75rem;letter-spacing:.12em;text-transform:uppercase;
  color:var(--paper);background:var(--ink);border:none;border-radius:3px;
  padding:1rem 2.8rem;cursor:pointer;transition:all .3s;
  opacity:0;animation:riseIn .8s .65s forwards;position:relative;overflow:hidden}
.hero-cta::before{content:'';position:absolute;inset:0;
  background:linear-gradient(135deg,var(--leaf),var(--mint));
  transform:scaleX(0);transform-origin:left;transition:transform .35s}
.hero-cta:hover::before{transform:scaleX(1)}
.hero-cta:hover{transform:translateY(-2px);box-shadow:0 10px 40px rgba(61,143,82,.3)}
.hero-cta span,.hero-cta svg{position:relative;z-index:1}
@keyframes riseIn{from{opacity:0;transform:translateY(20px)}to{opacity:1;transform:none}}
@keyframes fadeIn{to{opacity:1}}

/* SERVER CONFIG BANNER */
.srv-banner{
  display:flex;align-items:center;gap:1rem;padding:.7rem 1.2rem;
  background:var(--paper2);border:1px solid var(--border2);border-radius:var(--r);
  margin-bottom:1.2rem;
}
.srv-inp{background:var(--paper3);border:1px solid var(--border);border-radius:3px;
  color:var(--ink);font-family:var(--mono);font-size:.7rem;padding:.32rem .6rem;
  outline:none;transition:border-color .2s;width:220px}
.srv-inp:focus{border-color:var(--sage)}
.srv-lbl{font-family:var(--mono);font-size:.58rem;color:var(--ink3);white-space:nowrap}
.srv-check{padding:.3rem .8rem;background:var(--paper3);border:1px solid var(--border2);
  border-radius:3px;color:var(--ink3);font-family:var(--mono);font-size:.58rem;
  cursor:pointer;transition:all .15s;white-space:nowrap}
.srv-check:hover{border-color:var(--mint);color:var(--mint)}
.srv-status{font-family:var(--mono);font-size:.58rem;flex:1;text-align:right}

/* PAGE 2 — INPUT */
#p2{background:var(--paper)}
.p2-inner{max-width:1100px;margin:0 auto;padding:3rem 2.5rem 7rem}
.p2-head{text-align:center;margin-bottom:2.6rem}
.p2-eye{font-family:var(--mono);font-size:.65rem;color:var(--sage);letter-spacing:.2em;text-transform:uppercase;margin-bottom:.7rem}
.p2-title{font-family:var(--serif);font-size:clamp(2.2rem,5vw,3.2rem);font-weight:700;line-height:1;color:var(--ink)}
.p2-title em{font-style:italic;color:var(--mint);font-weight:300}
.p2-sub{font-family:var(--mono);font-size:.68rem;color:var(--ink3);margin-top:.6rem;line-height:1.7;letter-spacing:.04em}
.form-grid{display:grid;grid-template-columns:1fr 1fr;gap:1.2rem;align-items:start}
.full-col{grid-column:span 2}
.icard{background:var(--paper2);border:1px solid var(--border);border-radius:var(--r);overflow:hidden}
.icard-hdr{padding:.8rem 1.2rem;border-bottom:1px solid var(--border);display:flex;align-items:center;gap:.6rem}
.icard-dot{width:6px;height:6px;border-radius:50%;flex-shrink:0}
.icard-title{font-family:var(--mono);font-size:.6rem;color:var(--ink3);letter-spacing:.12em;text-transform:uppercase;flex:1}
.icard-meta{font-family:var(--mono);font-size:.56rem;color:var(--ink3)}
.icard-body{padding:1.1rem}
.f-label{font-family:var(--mono);font-size:.6rem;color:var(--ink3);letter-spacing:.1em;text-transform:uppercase;margin-bottom:.5rem;display:block}
.plant-wrap{position:relative}
.pi-ico{position:absolute;left:1rem;top:50%;transform:translateY(-50%);color:var(--sage);font-size:.9rem}
input.pi{width:100%;background:var(--paper3);border:1px solid var(--border2);border-radius:var(--r);
  color:var(--ink);font-family:var(--sans);font-size:1rem;font-weight:600;
  padding:.85rem 1rem .85rem 2.6rem;outline:none;transition:all .2s}
input.pi:focus{border-color:var(--sage);box-shadow:0 0 0 3px var(--glow)}
input.pi::placeholder{color:var(--ink3);font-weight:400}
.mode-row{display:flex;background:var(--paper3);border-radius:var(--r);padding:3px;gap:3px;margin-bottom:1.2rem}
.mt-btn{flex:1;padding:.58rem .4rem;background:transparent;border:none;border-radius:3px;
  color:var(--ink3);font-family:var(--mono);font-size:.62rem;cursor:pointer;transition:all .2s;
  display:flex;align-items:center;justify-content:center;gap:.38rem}
.mt-btn.on{background:var(--paper4);color:var(--mint);box-shadow:0 1px 4px rgba(0,0,0,.35)}
.cpd-hdr{display:grid;grid-template-columns:1fr 85px 28px;gap:.4rem;
  padding:.35rem .5rem;font-family:var(--mono);font-size:.56rem;color:var(--ink3);
  letter-spacing:.1em;border-bottom:1px solid var(--border);margin-bottom:.3rem}
#cpdRows{max-height:260px;overflow-y:auto;padding-right:2px}
#cpdRows::-webkit-scrollbar{width:2px}
.cpd-row{display:grid;grid-template-columns:1fr 85px 28px;gap:.4rem;padding:.22rem .3rem;align-items:center;animation:rowIn .18s ease both}
@keyframes rowIn{from{opacity:0;transform:translateY(-4px)}to{opacity:1;transform:none}}
.cpd-row input{background:var(--paper3);border:1px solid var(--border);border-radius:3px;
  color:var(--ink);font-size:.76rem;padding:.38rem .6rem;outline:none;transition:border-color .2s;width:100%;font-family:var(--sans)}
.cpd-row input:focus{border-color:var(--sage)}
.cpd-row input[type=number]{font-family:var(--mono);text-align:right}
.rm-btn{width:24px;height:24px;border-radius:3px;border:1px solid var(--border);
  background:transparent;color:var(--ink3);cursor:pointer;font-size:.85rem;
  display:flex;align-items:center;justify-content:center;transition:all .15s}
.rm-btn:hover{border-color:var(--rose);color:var(--rose)}
.add-btn{width:100%;margin-top:.5rem;padding:.52rem;background:transparent;
  border:1px dashed rgba(61,143,82,.3);border-radius:3px;color:var(--sage);
  font-family:var(--mono);font-size:.62rem;cursor:pointer;transition:all .2s}
.add-btn:hover{border-color:var(--mint);color:var(--mint);background:rgba(61,143,82,.04)}
.upload-card{background:var(--paper2);border:1.5px dashed var(--border2);border-radius:var(--r);transition:all .25s;overflow:hidden}
.upload-card:hover{border-color:rgba(61,143,82,.45);background:rgba(61,143,82,.03)}
.upload-card.over{border-color:var(--mint);background:rgba(61,143,82,.06);border-style:solid}
.upload-card.has-file{border-color:rgba(61,143,82,.55);border-style:solid;background:rgba(61,143,82,.05)}
.uc-drop{position:relative;padding:3rem 2rem 2.2rem;text-align:center;cursor:pointer;
  min-height:220px;display:flex;flex-direction:column;align-items:center;justify-content:center}
.uc-drop input[type=file]{position:absolute;inset:0;opacity:0;cursor:pointer;width:100%;height:100%;z-index:2}
.uc-icon{width:64px;height:64px;border-radius:50%;background:rgba(61,143,82,.1);border:1px solid rgba(61,143,82,.2);
  display:flex;align-items:center;justify-content:center;margin:0 auto 1rem;transition:all .25s}
.upload-card:hover .uc-icon{background:rgba(61,143,82,.18);transform:scale(1.05)}
.uc-icon svg{width:26px;height:26px;color:var(--mint)}
.uc-title{font-family:var(--sans);font-size:1rem;font-weight:600;color:var(--ink);margin-bottom:.4rem}
.uc-sub{font-family:var(--mono);font-size:.63rem;color:var(--ink3);line-height:1.6}
.uc-filename{margin-top:.8rem;font-family:var(--mono);font-size:.65rem;color:var(--mint);
  padding:.3rem .9rem;background:rgba(85,179,110,.1);border-radius:3px;
  border:1px solid rgba(85,179,110,.22);display:none}
.uc-filename.show{display:inline-block}
.uc-info{padding:.85rem 1.4rem;background:var(--paper3);border-top:1px solid var(--border)}
.uc-info-lbl{font-family:var(--mono);font-size:.54rem;color:var(--ink3);letter-spacing:.1em;text-transform:uppercase;margin-bottom:.45rem}
.uc-info-item{display:flex;align-items:center;gap:.5rem;font-family:var(--mono);font-size:.6rem;color:var(--ink3);padding:.18rem 0}
.uc-info-item::before{content:'';width:4px;height:4px;border-radius:50%;background:var(--sage);flex-shrink:0}
.model-grid{display:grid;grid-template-columns:1fr 1fr;gap:.45rem}
.model-toggle{display:flex;align-items:center;gap:.6rem;padding:.65rem .8rem;
  background:var(--paper3);border:1px solid var(--border);border-radius:3px;
  cursor:pointer;transition:all .2s;position:relative;overflow:hidden}
.model-toggle::after{content:'';position:absolute;left:0;top:0;bottom:0;width:2px;background:transparent;transition:background .2s}
.model-toggle.on{border-color:rgba(61,143,82,.28);background:rgba(61,143,82,.05)}
.model-toggle.on::after{background:var(--mint)}
.mt-chk{width:14px;height:14px;border-radius:3px;border:1px solid var(--ink3);
  display:flex;align-items:center;justify-content:center;font-size:.5rem;flex-shrink:0;transition:all .15s}
.model-toggle.on .mt-chk{background:var(--mint);border-color:var(--mint);color:var(--paper)}
.mt-info{flex:1;min-width:0}
.mt-name{font-family:var(--mono);font-size:.63rem;font-weight:500;color:var(--ink)}
.mt-desc{font-size:.55rem;color:var(--ink3);margin-top:.04rem}
.xai-row{display:flex;gap:.35rem;flex-wrap:wrap}
.xai-opt{padding:.42rem .95rem;background:var(--paper3);border:1px solid var(--border);border-radius:3px;
  font-family:var(--mono);font-size:.6rem;color:var(--ink3);cursor:pointer;transition:all .15s}
.xai-opt.on{background:rgba(61,143,82,.08);border-color:rgba(61,143,82,.35);color:var(--mint)}
.sdiv{display:flex;align-items:center;gap:.7rem;margin:.8rem 0 .7rem}
.sdiv-line{flex:1;height:1px;background:var(--border)}
.sdiv-lbl{font-family:var(--mono);font-size:.54rem;color:var(--ink3);letter-spacing:.1em;text-transform:uppercase;white-space:nowrap}
.err-box{display:none;padding:.55rem .9rem;background:rgba(196,58,58,.09);
  border:1px solid rgba(196,58,58,.22);border-radius:4px;font-family:var(--mono);
  font-size:.65rem;color:#e08080;margin-bottom:.9rem}
.err-box.show{display:block}
.bottom-row{display:flex;gap:.75rem;align-items:stretch;margin-top:1.4rem}
.run-btn{flex:1;padding:1.05rem;background:var(--ink);border:none;border-radius:var(--r);
  color:var(--paper);font-family:var(--mono);font-size:.78rem;letter-spacing:.13em;text-transform:uppercase;
  cursor:pointer;transition:all .28s;display:flex;align-items:center;justify-content:center;gap:.6rem;
  position:relative;overflow:hidden}
.run-btn::before{content:'';position:absolute;inset:0;
  background:linear-gradient(135deg,var(--leaf),var(--mint));
  transform:scaleX(0);transform-origin:left;transition:transform .4s}
.run-btn:hover::before{transform:scaleX(1)}
.run-btn:hover{transform:translateY(-2px);box-shadow:0 12px 40px rgba(61,143,82,.25)}
.run-btn span,.run-btn svg{position:relative;z-index:1}
.run-btn:disabled{opacity:.3;cursor:not-allowed}
.run-btn:disabled::before,.run-btn:disabled:hover{transform:none;box-shadow:none}
.sample-btn{padding:1.05rem 1.3rem;background:transparent;border:1px solid var(--border2);
  border-radius:var(--r);color:var(--ink3);font-family:var(--mono);font-size:.64rem;
  cursor:pointer;transition:all .2s;display:flex;align-items:center;gap:.4rem;white-space:nowrap}
.sample-btn:hover{border-color:var(--border2);color:var(--ink);background:var(--paper3)}

/* PAGE 3 — LOADING */
#p3{display:flex;align-items:center;justify-content:center;overflow:hidden}
.load-c{text-align:center;max-width:560px;padding:2rem}
.load-eye{font-family:var(--mono);font-size:.65rem;letter-spacing:.2em;color:var(--sage);text-transform:uppercase;margin-bottom:1.2rem}
.load-name{font-family:var(--serif);font-style:italic;font-weight:300;font-size:clamp(2.5rem,6vw,4.5rem);color:var(--ink);margin-bottom:3rem;line-height:1}
.load-name strong{font-weight:900;font-style:normal;color:var(--mint)}
.prog-cards{display:grid;grid-template-columns:repeat(2,1fr);gap:.7rem;margin-bottom:2.5rem;text-align:left}
.pc{background:var(--paper2);border:1px solid var(--border);border-radius:var(--r);padding:1rem;transition:border-color .4s}
.pc.running{border-color:rgba(61,143,82,.3)}
.pc.done{border-color:rgba(61,143,82,.5);background:rgba(61,143,82,.04)}
.pc.error{border-color:rgba(196,58,58,.3)}
.pc-model{font-family:var(--mono);font-size:.58rem;letter-spacing:.1em;margin-bottom:.35rem}
.pc-status{font-size:.67rem;color:var(--ink3);margin-bottom:.7rem;min-height:.9rem}
.pc-bar-bg{height:1px;background:var(--border);overflow:hidden}
.pc-bar-fill{height:100%;width:0%;transition:width .6s ease}
.spin-outer{width:64px;height:64px;border-radius:50%;border:1px solid rgba(245,242,235,.07);
  border-top-color:var(--sage);animation:spin 1.4s linear infinite;margin:0 auto 2rem;
  display:flex;align-items:center;justify-content:center}
.spin-inner{width:40px;height:40px;border-radius:50%;border:1px solid rgba(245,242,235,.05);
  border-bottom-color:var(--mint);animation:spin 1s linear infinite reverse;display:flex;align-items:center;justify-content:center}
.spin-dot{width:6px;height:6px;border-radius:50%;background:var(--mint);animation:pulse .9s ease-in-out infinite}
@keyframes spin{to{transform:rotate(360deg)}}
@keyframes pulse{0%,100%{transform:scale(.8);opacity:.5}50%{transform:scale(1.2);opacity:1}}
.load-status{font-family:var(--mono);font-size:.8rem;color:var(--ink3);letter-spacing:.06em;transition:all .4s}
.load-status.on{color:var(--mint)}

/* PAGE 4 — RESULTS */
#p4{background:var(--paper)}
.res-wrap{max-width:1100px;margin:0 auto;padding:2rem 2rem 6rem}
.consensus-block{border-radius:var(--r);padding:2rem 2.2rem;margin-bottom:1.2rem;
  display:grid;grid-template-columns:1fr auto;gap:2rem;align-items:center;
  border:1px solid;position:relative;overflow:hidden}
.consensus-block::before{content:'';position:absolute;top:0;left:0;right:0;height:1px;
  background:linear-gradient(90deg,transparent,currentColor,transparent);opacity:.3}
.cb-eye{font-family:var(--mono);font-size:.6rem;letter-spacing:.18em;text-transform:uppercase;opacity:.5;margin-bottom:.4rem}
.cb-label{font-family:var(--serif);font-size:clamp(2.5rem,5vw,4rem);font-weight:900;line-height:1;letter-spacing:-.02em}
.cb-meta{font-family:var(--mono);font-size:.65rem;opacity:.55;margin-top:.5rem}
.cb-votes{display:flex;gap:.4rem;margin-top:.7rem}
.vote-chip{font-family:var(--mono);font-size:.6rem;border:1px solid;border-radius:2px;padding:.18rem .55rem}
.v-ring{position:relative;width:90px;height:90px;flex-shrink:0}
.v-ring svg{transform:rotate(-90deg)}
.v-ring-lbl{position:absolute;inset:0;display:flex;flex-direction:column;align-items:center;justify-content:center}
.v-pct{font-family:var(--serif);font-size:1.5rem;font-weight:900;line-height:1}
.v-sub{font-family:var(--mono);font-size:.5rem;opacity:.4;letter-spacing:.07em}
.score-row{display:grid;grid-template-columns:repeat(4,1fr);gap:1px;
  background:var(--border);border-radius:var(--r);overflow:hidden;margin-bottom:1.2rem}
.score-cell{background:var(--paper2);padding:1rem 1.1rem}
.sc-label{font-family:var(--mono);font-size:.57rem;color:var(--ink3);letter-spacing:.1em;margin-bottom:.28rem}
.sc-val{font-family:var(--serif);font-size:1.6rem;font-weight:900;line-height:1}
.sc-bar{height:1px;background:var(--border);margin-top:.5rem}
.sc-fill{height:100%;transition:width 1.4s cubic-bezier(.34,1.2,.64,1)}
.tag-strip{display:flex;flex-wrap:wrap;gap:.35rem;margin-bottom:1.1rem}
.tag{font-family:var(--mono);font-size:.6rem;color:var(--ink3);border:1px solid var(--border);border-radius:2px;padding:.18rem .6rem}
.tabs{display:flex;border-bottom:1px solid var(--border);margin-bottom:1.5rem;gap:.1rem}
.tab{padding:.7rem 1.3rem;background:transparent;border:none;font-family:var(--mono);
  font-size:.62rem;color:var(--ink3);letter-spacing:.09em;cursor:pointer;
  border-bottom:2px solid transparent;transition:all .2s;margin-bottom:-1px}
.tab.on{color:var(--mint);border-bottom-color:var(--mint)}
.tab:hover:not(.on){color:var(--ink)}
.tc{display:none}.tc.on{display:block}
.ov-grid{display:grid;grid-template-columns:1fr 1fr;gap:1rem;margin-bottom:1rem}
.ov-full{grid-column:span 2}
.ov-card{background:var(--paper2);border:1px solid var(--border);border-radius:var(--r);padding:1.4rem}
.ov-t{font-family:var(--mono);font-size:.6rem;color:var(--ink3);letter-spacing:.12em;
  text-transform:uppercase;margin-bottom:1rem;padding-bottom:.5rem;border-bottom:1px solid var(--border)}
.gauge-grid{display:grid;grid-template-columns:1fr 1fr;gap:.8rem}
.gauge-item{display:flex;flex-direction:column;align-items:center;gap:.35rem}
.ring-wrap{position:relative;width:80px;height:80px}
.ring-wrap svg{transform:rotate(-90deg)}
.ring-lbl{position:absolute;inset:0;display:flex;flex-direction:column;align-items:center;justify-content:center}
.ring-val{font-family:var(--serif);font-size:1.1rem;font-weight:900;line-height:1}
.ring-sub{font-family:var(--mono);font-size:.52rem;color:var(--ink3);text-align:center;margin-top:.1rem}
.bk-row{display:flex;justify-content:space-between;align-items:center;padding:.45rem 0;border-bottom:1px solid var(--border)}
.bk-row:last-child{border-bottom:none}
.bk-label{font-size:.73rem;color:var(--ink3)}
.bk-val{font-family:var(--mono);font-size:.73rem;font-weight:700}
.bk-bar-wrap{display:flex;align-items:center;gap:.5rem;margin-top:.5rem}
.bk-bar-bg{flex:1;height:2px;background:var(--border2);border-radius:1px;overflow:hidden}
.bk-bar-fill{height:100%;border-radius:1px;transition:width 1s ease}
.ba-row{display:flex;align-items:center;gap:.7rem;padding:.55rem 0;border-bottom:1px solid var(--border)}
.ba-row:last-child{border-bottom:none}
.ba-rank{font-family:var(--mono);font-size:.58rem;color:var(--ink3);width:18px;text-align:right;flex-shrink:0}
.ba-name{flex:1;font-size:.78rem;font-weight:600;overflow:hidden;text-overflow:ellipsis;white-space:nowrap}
.ba-sel{font-family:var(--mono);font-size:.63rem}
.ba-area{font-family:var(--mono);font-size:.63rem;color:var(--ink3);width:46px;text-align:right}
.ev-chip{font-family:var(--mono);font-size:.5rem;border:1px solid;border-radius:2px;padding:.08rem .32rem;white-space:nowrap}
.novel-badge{font-family:var(--mono);font-size:.48rem;background:rgba(196,146,42,.1);border:1px solid rgba(196,146,42,.3);color:var(--amber);border-radius:2px;padding:.04rem .25rem;margin-left:.25rem}
.stype-badge{font-family:var(--mono);font-size:.52rem;border:1px solid;border-radius:2px;padding:.08rem .3rem;white-space:nowrap}
.rag-card{display:flex;gap:.8rem;padding:.9rem 1rem;background:var(--paper2);border:1px solid var(--border);border-radius:var(--r);margin-bottom:.4rem}
.rag-bar{width:2px;border-radius:1px;flex-shrink:0}
.rag-name{font-family:var(--serif);font-style:italic;font-size:.88rem;font-weight:700;margin-bottom:.15rem}
.rag-text{font-size:.7rem;color:var(--ink3);line-height:1.5}
.flagged-card{background:rgba(196,58,58,.04);border:1px solid rgba(196,58,58,.15);border-radius:var(--r);padding:1.2rem}
.flagged-t{font-family:var(--mono);font-size:.6rem;color:#e08080;letter-spacing:.12em;margin-bottom:.6rem}
.flag-row{padding:.5rem 0;border-bottom:1px solid rgba(196,58,58,.07)}
.flag-row:last-child{border-bottom:none}
.flag-name{font-size:.78rem;font-weight:700;color:#e08080;margin-bottom:.15rem}
.flag-detail{font-family:var(--mono);font-size:.6rem;color:var(--ink3)}
.rel-banner{border-radius:var(--r);padding:.9rem 1.1rem;margin-bottom:.7rem;border:1px solid;display:flex;gap:.7rem;align-items:flex-start}
.rel-ico{font-size:.9rem;flex-shrink:0;margin-top:.1rem}
.rel-title{font-family:var(--mono);font-size:.65rem;font-weight:500;margin-bottom:.25rem;letter-spacing:.06em}
.rel-desc{font-size:.73rem;line-height:1.6;opacity:.7}
.tbl-wrap{overflow-x:auto;background:var(--paper2);border:1px solid var(--border);border-radius:var(--r)}
.tbl-toolbar{padding:.7rem 1rem;border-bottom:1px solid var(--border);display:flex;align-items:center;gap:.8rem;background:var(--paper3)}
.tbl-count{font-family:var(--mono);font-size:.6rem;color:var(--ink3)}
.tbl-filter{display:flex;gap:.3rem;margin-left:auto}
.tf-btn{padding:.22rem .65rem;background:transparent;border:1px solid var(--border);border-radius:2px;color:var(--ink3);font-family:var(--mono);font-size:.56rem;cursor:pointer;transition:all .15s}
.tf-btn.on,.tf-btn:hover{border-color:var(--sage);color:var(--mint);background:rgba(61,143,82,.06)}
.cpd-tbl{width:100%;border-collapse:collapse;min-width:860px}
.cpd-tbl th{padding:.55rem .85rem;text-align:left;font-family:var(--mono);font-size:.56rem;color:var(--ink3);letter-spacing:.09em;border-bottom:1px solid var(--border2);white-space:nowrap;font-weight:400;background:var(--paper3)}
.cpd-tbl td{padding:.58rem .85rem;border-bottom:1px solid var(--border);font-size:.75rem;vertical-align:middle}
.cpd-tbl tr:last-child td{border-bottom:none}
.cpd-tbl tr:hover td{background:rgba(245,242,235,.015)}
.cpd-dot{display:inline-block;width:6px;height:6px;border-radius:50%;margin-right:.4rem;vertical-align:middle}
.mono{font-family:var(--mono);font-size:.68rem}
.sel-pos{color:var(--mint);font-weight:600}
.sel-z{color:var(--ink3)}
.sel-neg{color:#e08080}
.ch-grid{display:grid;grid-template-columns:1fr 1fr;gap:1rem}
.ch-card{background:var(--paper2);border:1px solid var(--border);border-radius:var(--r);padding:1.4rem}
.ch-t{font-family:var(--mono);font-size:.6rem;color:var(--ink3);letter-spacing:.12em;margin-bottom:1rem;text-transform:uppercase}
.ch-wrap{position:relative;height:220px}
.xai-grid{display:grid;grid-template-columns:1fr 1fr;gap:1rem}
.xai-full{grid-column:span 2}
.xai-card{background:var(--paper2);border:1px solid var(--border);border-radius:var(--r);padding:1.4rem}
.xai-title{font-family:var(--mono);font-size:.6rem;color:var(--ink3);letter-spacing:.12em;text-transform:uppercase;margin-bottom:1.2rem;display:flex;align-items:center;gap:.5rem}
.lime-row{display:flex;align-items:center;gap:.7rem;margin-bottom:.8rem}
.lime-feat{font-family:var(--mono);font-size:.62rem;color:var(--ink);width:170px;flex-shrink:0;text-align:right}
.lime-bar-wrap{flex:1;height:20px;position:relative;display:flex;align-items:center}
.lime-center{position:absolute;left:50%;top:3px;bottom:3px;width:1px;background:var(--border2)}
.lime-fill{position:absolute;height:12px;border-radius:2px;top:4px;transition:width 1s cubic-bezier(.34,1.2,.64,1)}
.lime-val{font-family:var(--mono);font-size:.6rem;width:55px;flex-shrink:0}
.lime-actual{font-family:var(--mono);font-size:.56rem;color:var(--ink3);width:55px;text-align:right;flex-shrink:0}
.xai-note{margin-top:1.2rem;padding:.9rem;background:var(--paper3);border-radius:var(--r);font-size:.73rem;color:var(--ink3);line-height:1.7}
.xai-note strong{color:var(--ink)}
.xai-note em{color:var(--mint);font-style:normal}
.cmp-wrap{background:var(--paper2);border:1px solid var(--border);border-radius:var(--r);overflow:hidden;margin-bottom:1.2rem}
.cmp-tbl{width:100%;border-collapse:collapse}
.cmp-tbl th{padding:.65rem 1rem;text-align:left;font-family:var(--mono);font-size:.57rem;color:var(--ink3);background:var(--paper3);border-bottom:1px solid var(--border);letter-spacing:.08em}
.cmp-tbl td{padding:.6rem 1rem;border-bottom:1px solid var(--border);font-size:.75rem;vertical-align:middle}
.cmp-tbl tr:last-child td{border-bottom:none}
.cmp-tbl td.row-lbl{font-family:var(--mono);font-size:.6rem;color:var(--ink3)}
.verdict-chip{font-family:var(--mono);font-size:.58rem;border:1px solid;border-radius:2px;padding:.13rem .45rem}
.sci-block{background:var(--paper2);border:1px solid var(--border);padding:1.4rem;margin-bottom:1px}
.sci-block:first-child{border-radius:var(--r) var(--r) 0 0}
.sci-block:last-child{border-radius:0 0 var(--r) var(--r);margin-bottom:0}
.sci-title{font-family:var(--mono);font-size:.62rem;color:var(--ink3);letter-spacing:.15em;text-transform:uppercase;margin-bottom:1rem;padding-bottom:.5rem;border-bottom:1px solid var(--border);display:flex;align-items:center;gap:.5rem}
.sci-dot{width:5px;height:5px;border-radius:50%;flex-shrink:0}
.pt-list{list-style:none}
.pt-list li{display:flex;gap:1rem;padding:.5rem 0;border-bottom:1px solid var(--border);align-items:flex-start}
.pt-list li:last-child{border-bottom:none}
.pt-k{font-family:var(--mono);font-size:.6rem;color:var(--ink3);white-space:nowrap;flex-shrink:0;width:160px;padding-top:.05rem}
.pt-v{color:var(--ink2);font-size:.76rem;flex:1;line-height:1.7}
.pt-v strong{color:var(--ink);font-weight:700}
.pt-v em{font-style:italic;color:var(--mint)}
.export-bar{display:flex;gap:.6rem;flex-wrap:wrap;margin-top:1.5rem;padding-top:1.2rem;border-top:1px solid var(--border)}
.exp-btn{display:flex;align-items:center;gap:.45rem;padding:.6rem 1.1rem;
  background:var(--paper3);border:1px solid var(--border2);border-radius:var(--r);
  color:var(--ink3);font-family:var(--mono);font-size:.62rem;cursor:pointer;transition:all .2s}
.exp-btn:hover{border-color:var(--ink3);color:var(--ink)}
.exp-btn.primary{border-color:rgba(42,107,58,.4);color:var(--mint)}
.exp-btn.primary:hover{background:rgba(42,107,58,.1)}

/* model status chips in config area */
.model-status-row{display:flex;gap:.35rem;flex-wrap:wrap;margin-top:.6rem}
.ms-chip{font-family:var(--mono);font-size:.55rem;padding:.14rem .45rem;border-radius:2px;
  border:1px solid;display:flex;align-items:center;gap:.28rem;transition:all .3s}
.ms-chip.ok{border-color:rgba(61,143,82,.3);color:var(--mint);background:rgba(61,143,82,.07)}
.ms-chip.fail{border-color:rgba(196,58,58,.3);color:#e08080;background:rgba(196,58,58,.06)}
.ms-chip.loading{border-color:rgba(245,242,235,.1);color:var(--ink3)}

@media(max-width:900px){
  .form-grid{grid-template-columns:1fr}
  .full-col{grid-column:span 1}
  .ov-grid,.ch-grid,.xai-grid{grid-template-columns:1fr}
  .ov-full,.xai-full{grid-column:span 1}
  .consensus-block{grid-template-columns:1fr}
  .prog-cards{grid-template-columns:1fr}
  .model-grid{grid-template-columns:1fr}
}
</style>
</head>
<body>

<nav id="topBar">
  <div class="tb-brand" id="tbBrand" onclick="gp(1)">
    <div class="tb-leaf">
      <svg viewBox="0 0 18 22" fill="none">
        <path d="M9 1C12.5 5 16 10.5 9 21C2 10.5 5.5 5 9 1Z" stroke="#55b36e" stroke-width="1.2" fill="rgba(85,179,110,.07)"/>
        <line x1="9" y1="2" x2="9" y2="20" stroke="#3d8f52" stroke-width=".7"/>
        <line x1="9" y1="8" x2="13" y2="6" stroke="#3d8f52" stroke-width=".6" opacity=".5"/>
        <line x1="9" y1="8" x2="5" y2="6" stroke="#3d8f52" stroke-width=".6" opacity=".5"/>
      </svg>
    </div>
    <div class="tb-title"><em>Phyto</em><strong>Cardio</strong> AI</div>
  </div>
  <div class="nav-dots" id="navDots">
    <div class="nd on" onclick="gp(1)" title="Home"></div>
    <div class="nd" onclick="gp(2)" title="Analysis"></div>
    <div class="nd" onclick="gp(4)" title="Results"></div>
  </div>
  <div class="tb-right">
    <button class="back-btn" id="backBtn" onclick="gp(2)">
      <svg width="8" height="8" viewBox="0 0 10 10"><path d="M7 2L4 5 7 8" stroke="currentColor" stroke-width="1.2" fill="none" stroke-linecap="round"/></svg>
      New Analysis
    </button>
    <div class="api-pill" id="apiPill">
      <div class="api-dot" style="background:#555" id="apiDot"></div>
      <span id="apiStatus">Checking…</span>
    </div>
  </div>
</nav>

<!-- PAGE 1: HERO -->
<div class="page active" id="p1">
  <div class="hero-grid"></div>
  <div class="hero-content">
    <div class="hero-pre">Phytochemical Intelligence Platform</div>
    <h1 class="hero-title">
      <span class="phy">Phyto</span><span style="font-weight:900;color:var(--ink)">Cardio</span><span class="ai-badge">AI</span>
    </h1>
    <div class="hero-divider" id="heroDivider"></div>
    <div class="model-pills">
      <div class="mpill"><div class="mpill-dot" style="background:#55b36e"></div>KNN k=3</div>
      <div class="mpill"><div class="mpill-dot" style="background:#c4922a"></div>1D CNN</div>
      <div class="mpill"><div class="mpill-dot" style="background:#8b5cf6"></div>CNN+LSTM</div>
      <div class="mpill"><div class="mpill-dot" style="background:#38bdf8"></div>Naïve Bayes</div>
      <div class="mpill"><div class="mpill-dot" style="background:#e08080"></div>LIME XAI</div>
      <div class="mpill"><div class="mpill-dot" style="background:#f5c842"></div>SHAP XAI</div>
    </div>
    <button class="hero-cta" onclick="gp(2)">
      <span>Begin Analysis</span>
      <svg width="13" height="13" viewBox="0 0 14 14" fill="none"><path d="M3 7h8M8 4l3 3-3 3" stroke="currentColor" stroke-width="1.4" stroke-linecap="round" stroke-linejoin="round"/></svg>
    </button>
  </div>
</div>

<!-- PAGE 2: INPUT -->
<div class="page" id="p2">
  <div class="p2-inner">
    <div class="p2-head">
      <div class="p2-eye">GC-MS Analysis</div>
      <h2 class="p2-title">Identify Your <em>Plant Extract</em></h2>
      <p class="p2-sub">4-model ensemble · unified API · Tanimoto · LIME + SHAP XAI · RAG</p>
    </div>

    <!-- ── UNIFIED SERVER CONFIG ── -->
    <div class="srv-banner">
      <span class="srv-lbl">Unified API Server</span>
      <input class="srv-inp" id="srvUrl" value="http://localhost:8000" placeholder="http://localhost:8000">
      <button class="srv-check" onclick="checkHealth()">Check Status</button>
      <span class="srv-status" id="srvStatus" style="color:var(--ink3)">Not checked</span>
    </div>
    <!-- Model status chips (auto-populated from /health) -->
    <div class="model-status-row" id="modelStatusRow">
      <div class="ms-chip loading" id="msc-knn">● KNN</div>
      <div class="ms-chip loading" id="msc-cnn">● CNN</div>
      <div class="ms-chip loading" id="msc-cnnlstm">● C+L</div>
      <div class="ms-chip loading" id="msc-nb">● NB</div>
    </div>

    <!-- Plant name -->
    <div style="margin-bottom:1.2rem;margin-top:1.4rem">
      <label class="f-label">Plant Extract Name</label>
      <div class="plant-wrap">
        <span class="pi-ico">⬡</span>
        <input class="pi" id="plantName" placeholder="e.g. Nigella sativa" autocomplete="off">
      </div>
    </div>

    <!-- Input method tabs -->
    <div style="margin-bottom:1.2rem">
      <label class="f-label">Input Method</label>
      <div class="mode-row">
        <button class="mt-btn on" id="mManual" onclick="setMode('manual')">
          <svg width="11" height="11" viewBox="0 0 13 13" fill="none"><rect x="1.5" y="1.5" width="10" height="1.8" rx=".8" fill="currentColor"/><rect x="1.5" y="5.5" width="7" height="1.8" rx=".8" fill="currentColor"/><rect x="1.5" y="9.5" width="8.5" height="1.8" rx=".8" fill="currentColor"/></svg>
          Manual Entry
        </button>
        <button class="mt-btn" id="mCsv" onclick="setMode('csv')">
          <svg width="11" height="11" viewBox="0 0 13 13" fill="none"><rect x="2" y="1" width="7" height="11" rx="1" stroke="currentColor" stroke-width="1.1"/><line x1="4" y1="4.5" x2="7.5" y2="4.5" stroke="currentColor" stroke-width=".9"/><line x1="4" y1="6.5" x2="7.5" y2="6.5" stroke="currentColor" stroke-width=".9"/><line x1="4" y1="8.5" x2="6.5" y2="8.5" stroke="currentColor" stroke-width=".9"/></svg>
          Upload CSV
        </button>
        <button class="mt-btn" id="mPdf" onclick="setMode('pdf')">
          <svg width="11" height="11" viewBox="0 0 13 13" fill="none"><path d="M2.5 1h5.5l3 3v8H2.5V1z" stroke="currentColor" stroke-width="1.1" fill="none"/><path d="M8 1v3h3" stroke="currentColor" stroke-width="1.1" fill="none"/></svg>
          PDF Report
        </button>
      </div>
    </div>

    <!-- Input swap -->
    <div id="inputSwap">
      <div id="manPane">
        <div class="icard">
          <div class="icard-hdr">
            <div class="icard-dot" style="background:var(--mint)"></div>
            <span class="icard-title">Compound List</span>
            <span class="icard-meta" id="rowCountLabel"></span>
          </div>
          <div class="icard-body" style="padding-bottom:.8rem">
            <div class="cpd-hdr"><span>Compound Name</span><span style="text-align:right">Area %</span><span></span></div>
            <div id="cpdRows"></div>
            <button class="add-btn" onclick="addRow()">＋ Add Compound</button>
          </div>
        </div>
      </div>
      <div id="csvPane" style="display:none">
        <div class="upload-card" id="csvCard">
          <div class="uc-drop" id="dropZ">
            <input type="file" accept=".csv,.txt" onchange="onFile(event,'csv')">
            <div class="uc-icon"><svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.5"><path d="M14 2H6a2 2 0 00-2 2v16a2 2 0 002 2h12a2 2 0 002-2V8z"/><polyline points="14 2 14 8 20 8"/><line x1="12" y1="18" x2="12" y2="12" stroke="#55b36e" stroke-width="1.6"/><polyline points="9 15 12 12 15 15" stroke="#55b36e" stroke-width="1.6"/></svg></div>
            <div class="uc-title">Drop CSV file here</div>
            <div class="uc-sub">or click anywhere to browse</div>
            <div class="uc-filename" id="csvFileName"></div>
          </div>
          <div class="uc-info">
            <div class="uc-info-lbl">Expected Format</div>
            <div class="uc-info-item"><strong style="color:var(--mint);font-family:var(--mono);font-size:.62rem">compound_name;area_percent</strong></div>
            <div class="uc-info-item">thymoquinone;30.85</div>
          </div>
        </div>
      </div>
      <div id="pdfPane" style="display:none">
        <div class="upload-card" id="pdfCard">
          <div class="uc-drop" id="dropPdf">
            <input type="file" accept=".pdf" onchange="onFile(event,'pdf')">
            <div class="uc-icon"><svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.5"><path d="M14 2H6a2 2 0 00-2 2v16a2 2 0 002 2h12a2 2 0 002-2V8z"/><polyline points="14 2 14 8 20 8"/><path d="M9 13h6M9 17h4" stroke="#55b36e" stroke-width="1.6" stroke-linecap="round"/></svg></div>
            <div class="uc-title">Drop GC-MS PDF Lab Report here</div>
            <div class="uc-sub">or click anywhere to browse<br><span style="opacity:.6">SASTRA format · Peak Report TIC · Shimadzu / Agilent</span></div>
            <div class="uc-filename" id="pdfFileName"></div>
          </div>
          <div class="uc-info">
            <div class="uc-info-lbl">Extraction Details</div>
            <div class="uc-info-item">Auto-extracts Compound Name and Area %</div>
            <div class="uc-info-item">Standard SASTRA GC-MS Peak Report TIC format</div>
          </div>
        </div>
      </div>
    </div>

    <!-- Models + XAI -->
    <div class="form-grid" style="margin-top:1.2rem;margin-bottom:0">
      <div class="icard">
        <div class="icard-hdr">
          <div class="icard-dot" style="background:var(--amber)"></div>
          <span class="icard-title">Ensemble Models</span>
          <span class="icard-meta" id="modelCountLabel">4 selected</span>
        </div>
        <div class="icard-body">
          <div class="model-grid" id="modelGrid">
            <div class="model-toggle on" id="mt-knn" onclick="toggleModel('knn')">
              <div class="mt-chk">✓</div>
              <div class="mt-info"><div class="mt-name" style="color:#55b36e">KNN k=3</div><div class="mt-desc">K-Nearest Neighbours · sklearn</div></div>
            </div>
            <div class="model-toggle on" id="mt-cnn" onclick="toggleModel('cnn')">
              <div class="mt-chk">✓</div>
              <div class="mt-info"><div class="mt-name" style="color:#c4922a">1D CNN</div><div class="mt-desc">Conv1D · PyTorch</div></div>
            </div>
            <div class="model-toggle on" id="mt-cnnlstm" onclick="toggleModel('cnnlstm')">
              <div class="mt-chk">✓</div>
              <div class="mt-info"><div class="mt-name" style="color:#8b5cf6">CNN+LSTM</div><div class="mt-desc">Conv1D→LSTM · PyTorch</div></div>
            </div>
            <div class="model-toggle on" id="mt-nb" onclick="toggleModel('nb')">
              <div class="mt-chk">✓</div>
              <div class="mt-info"><div class="mt-name" style="color:#38bdf8">Naïve Bayes</div><div class="mt-desc">GaussianNB · sklearn</div></div>
            </div>
          </div>
          <div class="sdiv" style="margin-top:.9rem">
            <div class="sdiv-line"></div><div class="sdiv-lbl">XAI Method</div><div class="sdiv-line"></div>
          </div>
          <div class="xai-row" id="xaiRow">
            <div class="xai-opt on" onclick="selectXAI(this,'lime')">LIME</div>
            <div class="xai-opt" onclick="selectXAI(this,'shap')">SHAP</div>
            <div class="xai-opt" onclick="selectXAI(this,'both')">LIME + SHAP</div>
          </div>
          <input type="hidden" id="xaiMethod" value="lime">
        </div>
      </div>

      <!-- API info card (single server) -->
      <div class="icard">
        <div class="icard-hdr">
          <div class="icard-dot" style="background:var(--sage)"></div>
          <span class="icard-title">Unified API Info</span>
        </div>
        <div class="icard-body">
          <div style="font-family:var(--mono);font-size:.62rem;color:var(--ink3);line-height:2">
            <div><span style="color:var(--mint)">GET</span>  /health</div>
            <div><span style="color:var(--amber)">POST</span> /predict/{model}</div>
            <div><span style="color:var(--amber)">POST</span> /predict/all</div>
            <div><span style="color:var(--amber)">POST</span> /predict-csv/{model}</div>
            <div><span style="color:var(--amber)">POST</span> /predict-csv/all</div>
            <div><span style="color:var(--amber)">POST</span> /predict-pdf/{model}</div>
            <div><span style="color:var(--amber)">POST</span> /predict-pdf/all</div>
          </div>
          <div style="margin-top:.8rem;padding:.65rem;background:var(--paper3);border-radius:3px;
            font-family:var(--mono);font-size:.57rem;color:var(--ink3);line-height:1.7">
            Start: <span style="color:var(--mint)">uvicorn src.api_unified:app --port 8000</span><br>
            All 4 models served from <span style="color:var(--mint)">one process</span>.
          </div>
        </div>
      </div>
    </div>

    <div class="err-box" id="errBox"></div>
    <div class="bottom-row">
      <button class="sample-btn" onclick="loadSample()">
        <svg width="10" height="10" viewBox="0 0 12 12" fill="none"><circle cx="6" cy="6" r="5" stroke="currentColor" stroke-width="1.1"/><path d="M6 3v3l2 1.5" stroke="currentColor" stroke-width="1" stroke-linecap="round"/></svg>
        Load Sample
      </button>
      <button class="run-btn" id="runBtn" onclick="runAll()">
        <span>Run Analysis</span>
        <svg width="13" height="13" viewBox="0 0 16 16" fill="none">
          <circle cx="8" cy="8" r="7" stroke="currentColor" stroke-width="1.1"/>
          <path d="M6.5 5.5l4 2.5-4 2.5V5.5z" fill="currentColor"/>
        </svg>
      </button>
    </div>
  </div>
</div>

<!-- PAGE 3: LOADING -->
<div class="page" id="p3">
  <div class="load-c">
    <div class="load-eye">Phytochemical Analysis</div>
    <div class="load-name" id="loadName">Analyzing <strong>specimen…</strong></div>
    <div class="prog-cards" id="progCards"></div>
    <div class="spin-outer"><div class="spin-inner"><div class="spin-dot"></div></div></div>
    <div class="load-status" id="loadStatus">Initializing pipeline…</div>
  </div>
</div>

<!-- PAGE 4: RESULTS -->
<div class="page" id="p4">
  <div class="res-wrap">
    <div class="consensus-block" id="cbBlock">
      <div class="cb-left">
        <div class="cb-eye" id="cbEye">Ensemble Consensus</div>
        <div class="cb-label" id="cbLabel">—</div>
        <div class="cb-meta" id="cbMeta">Run analysis first</div>
        <div class="cb-votes" id="cbVotes"></div>
      </div>
      <div class="cb-right">
        <div id="modelMinis" style="display:flex;gap:.5rem;flex-wrap:wrap"></div>
        <div class="v-ring" id="vRing">
          <svg width="90" height="90" viewBox="0 0 90 90">
            <circle cx="45" cy="45" r="38" fill="none" stroke="rgba(245,242,235,.05)" stroke-width="6"/>
            <circle id="vRingC" cx="45" cy="45" r="38" fill="none" stroke="#55b36e" stroke-width="6"
              stroke-dasharray="238.76" stroke-dashoffset="238.76" stroke-linecap="round"
              style="transition:stroke-dashoffset 1.4s cubic-bezier(.34,1.2,.64,1) .3s"/>
          </svg>
          <div class="v-ring-lbl">
            <div class="v-pct" id="vRingPct">—</div>
            <div class="v-sub">avg conf</div>
          </div>
        </div>
      </div>
    </div>
    <div class="score-row" id="scoreRow"></div>
    <div class="tag-strip" id="tagStrip"></div>
    <div class="tabs">
      <button class="tab on" onclick="switchTab(this,'tc0')">Overview</button>
      <button class="tab" onclick="switchTab(this,'tc1')">Compounds</button>
      <button class="tab" onclick="switchTab(this,'tc2')">Charts</button>
      <button class="tab" onclick="switchTab(this,'tc3')">XAI Explain</button>
      <button class="tab" onclick="switchTab(this,'tc4')">Compare Models</button>
      <button class="tab" onclick="switchTab(this,'tc5')">Summary</button>
    </div>
    <div class="tc on" id="tc0"><div id="ov0"></div></div>
    <div class="tc" id="tc1"><div id="cpd1"></div></div>
    <div class="tc" id="tc2"><div id="ch2"></div></div>
    <div class="tc" id="tc3"><div id="xai3"></div></div>
    <div class="tc" id="tc4"><div id="cmp4"></div></div>
    <div class="tc" id="tc5"><div id="sum5"></div></div>
  </div>
</div>

<script>
/* ═══════════════════════════════════════════════
   CONFIG — single unified server
═══════════════════════════════════════════════ */
const MCfg = {
  knn:     {label:'KNN k=3',    short:'KNN', color:'#55b36e'},
  cnn:     {label:'1D CNN',     short:'CNN', color:'#c4922a'},
  cnnlstm: {label:'CNN+LSTM',   short:'C+L', color:'#8b5cf6'},
  nb:      {label:'Naïve Bayes',short:'NB',  color:'#38bdf8'},
};

function getBase(){ return (document.getElementById('srvUrl')?.value||'http://localhost:8000').replace(/\/+$/,''); }

let selModels = new Set(['knn','cnn','cnnlstm','nb']);
let allResults = {}, allXAI = {}, activeModel = null;
let chartIs = {}, csvObj = null, pdfObj = null, inputMode = 'manual';

/* ═══════════════════════════════════════════════
   NAV
═══════════════════════════════════════════════ */
let cpg = 1;
const PG = {1:'p1',2:'p2',3:'p3',4:'p4'};
const DOT_MAP = {1:0,2:1,4:2};
function gp(n){
  document.getElementById(PG[cpg]).classList.remove('active');
  cpg = n;
  document.getElementById(PG[n]).classList.add('active');
  document.querySelectorAll('.nd').forEach((d,i)=>{d.classList.toggle('on',i===DOT_MAP[n])});
  document.getElementById('navDots').style.display = n===3?'none':'flex';
  document.getElementById('backBtn').className = n===4?'back-btn show':'back-btn';
  document.getElementById('tbBrand').className = n===1?'tb-brand':'tb-brand show';
  if(n===4) document.getElementById('p4').scrollTop=0;
}
setTimeout(()=>{const d=document.getElementById('heroDivider');if(d)d.classList.add('x')},900);

/* ═══════════════════════════════════════════════
   HEALTH CHECK — unified /health endpoint
═══════════════════════════════════════════════ */
async function checkHealth(){
  const base = getBase();
  const dot  = document.getElementById('apiDot');
  const stat = document.getElementById('apiStatus');
  const srvS = document.getElementById('srvStatus');
  try{
    const r = await fetch(`${base}/health`,{signal:AbortSignal.timeout(5000)});
    const d = await r.json();
    dot.style.background  = '#55b36e';
    stat.textContent      = `v${d.version} · ${d.evidence_size||0} ev`;
    stat.style.color      = '#55b36e';
    srvS.textContent      = `✓ Online — ${(d.models_ready||[]).length} models ready`;
    srvS.style.color      = 'var(--mint)';
    // update per-model chips
    const statuses = d.models || {};
    ['knn','cnn','cnnlstm','nb'].forEach(id=>{
      const chip = document.getElementById('msc-'+id);
      if(!chip) return;
      const ok = statuses[id]==='ok';
      chip.className = 'ms-chip '+(ok?'ok':'fail');
      const label = id==='cnnlstm'?'C+L':id.toUpperCase();
      chip.innerHTML = `<span style="font-size:8px">●</span> ${label}${ok?'':' ✗'}`;
    });
  }catch(e){
    dot.style.background  = '#c43a3a';
    stat.textContent      = 'API offline';
    stat.style.color      = '#e08080';
    srvS.textContent      = `✗ Cannot reach ${base}`;
    srvS.style.color      = '#e08080';
    ['knn','cnn','cnnlstm','nb'].forEach(id=>{
      const chip = document.getElementById('msc-'+id);
      if(chip){chip.className='ms-chip fail';}
    });
  }
}
checkHealth(); setInterval(checkHealth,20000);

/* ═══════════════════════════════════════════════
   FORM
═══════════════════════════════════════════════ */
window.onload = ()=>{ loadSample(); setupDrop(); };

function setMode(m){
  inputMode=m;
  document.getElementById('mManual').classList.toggle('on',m==='manual');
  document.getElementById('mCsv').classList.toggle('on',m==='csv');
  document.getElementById('mPdf').classList.toggle('on',m==='pdf');
  document.getElementById('manPane').style.display = m==='manual'?'':'none';
  document.getElementById('csvPane').style.display = m==='csv'   ?'':'none';
  document.getElementById('pdfPane').style.display = m==='pdf'   ?'':'none';
}

function addRow(n='',a=''){
  const w=document.getElementById('cpdRows'),d=document.createElement('div');
  d.className='cpd-row';
  d.innerHTML=`<input type="text" placeholder="compound name" value="${n}" class="cn" oninput="updateCount()">
    <input type="number" placeholder="0.00" step="0.01" min="0.01" max="100" value="${a}" class="ca">
    <button class="rm-btn" onclick="rmRow(this)">×</button>`;
  w.appendChild(d); updateCount();
}
function rmRow(b){
  if(document.querySelectorAll('.cpd-row').length>1) b.closest('.cpd-row').remove();
  updateCount();
}
function updateCount(){
  const n=getRows().length;
  const el=document.getElementById('rowCountLabel');
  if(el) el.textContent=n+' compound'+(n===1?'':'s');
}
function getRows(){
  return [...document.querySelectorAll('.cpd-row')]
    .map(r=>({name:r.querySelector('.cn').value.trim(),area:parseFloat(r.querySelector('.ca').value)}))
    .filter(c=>c.name&&!isNaN(c.area)&&c.area>0);
}

function loadSample(){
  setMode('manual');
  document.getElementById('plantName').value='Nigella sativa';
  document.getElementById('cpdRows').innerHTML='';
  [['Thymoquinone','30.85'],['Linolenic acid','12.40'],['Palmitic acid','8.20'],
   ['Oleic acid','7.90'],['Stigmasterol','6.10'],['Beta-sitosterol','5.30'],
   ['Alpha-tocopherol','4.80'],['Squalene','3.20'],['Lauric acid','2.10'],
   ['Carvacrol','1.80'],['Stearic acid','0.90'],['p-Cymene','0.70'],
  ].forEach(([n,a])=>addRow(n,a));
}

function onFile(e,type){if(e.target.files[0])onFileObj(e.target.files[0],type);}
function onFileObj(f,type){
  if(type==='csv'){
    csvObj=f;
    const el=document.getElementById('csvFileName');
    el.textContent='✓ '+f.name; el.classList.add('show');
    document.getElementById('csvCard').classList.add('has-file');
  }else{
    pdfObj=f;
    const el=document.getElementById('pdfFileName');
    el.textContent='✓ '+f.name; el.classList.add('show');
    document.getElementById('pdfCard').classList.add('has-file');
  }
}
function setupDrop(){
  [['dropZ','csv'],['dropPdf','pdf']].forEach(([id,type])=>{
    const dz=document.getElementById(id); if(!dz) return;
    dz.addEventListener('dragover',e=>{e.preventDefault();dz.closest('.upload-card').classList.add('over');});
    dz.addEventListener('dragleave',()=>dz.closest('.upload-card').classList.remove('over'));
    dz.addEventListener('drop',e=>{
      e.preventDefault();dz.closest('.upload-card').classList.remove('over');
      const f=e.dataTransfer.files[0]; if(f) onFileObj(f,type);
    });
  });
}

function toggleModel(id){
  const card=document.getElementById('mt-'+id);
  if(selModels.has(id)){
    if(selModels.size<=1) return;
    selModels.delete(id); card.classList.remove('on'); card.querySelector('.mt-chk').textContent='';
  }else{
    selModels.add(id); card.classList.add('on'); card.querySelector('.mt-chk').textContent='✓';
  }
  document.getElementById('modelCountLabel').textContent=selModels.size+' selected';
}

function selectXAI(el,val){
  document.querySelectorAll('.xai-opt').forEach(o=>o.classList.remove('on'));
  el.classList.add('on');
  document.getElementById('xaiMethod').value=val;
}

function showErr(m){
  const b=document.getElementById('errBox'); b.textContent='⚠ '+m; b.classList.add('show');
  setTimeout(()=>b.classList.remove('show'),8000);
}

/* ═══════════════════════════════════════════════
   PROGRESS CARDS
═══════════════════════════════════════════════ */
function initProgress(ids){
  const g=document.getElementById('progCards'); g.innerHTML='';
  ids.forEach(id=>{
    const m=MCfg[id];
    g.innerHTML+=`<div class="pc" id="pc-${id}">
      <div class="pc-model" style="color:${m.color}">${m.label}</div>
      <div class="pc-status" id="ps-${id}">Connecting…</div>
      <div class="pc-bar-bg"><div class="pc-bar-fill" id="pb-${id}" style="background:${m.color}"></div></div>
    </div>`;
  });
}
function setProg(id,status,pct,state='running'){
  const card=document.getElementById('pc-'+id); if(!card) return;
  card.className='pc '+state;
  document.getElementById('ps-'+id).textContent=status;
  document.getElementById('pb-'+id).style.width=pct+'%';
}

/* ═══════════════════════════════════════════════
   RUN ALL — single API call to /predict/all
═══════════════════════════════════════════════ */
async function runAll(){
  const name=document.getElementById('plantName').value.trim();
  if(!name){showErr('Enter a plant extract name.');return;}
  if(selModels.size===0){showErr('Select at least one model.');return;}
  if(inputMode==='manual'&&getRows().length<1){showErr('Enter at least one compound.');return;}
  if(inputMode==='csv'&&!csvObj){showErr('Upload a CSV file first.');return;}
  if(inputMode==='pdf'&&!pdfObj){showErr('Upload a PDF file first.');return;}

  allResults={}; allXAI={};
  document.getElementById('runBtn').disabled=true;
  document.getElementById('errBox').classList.remove('show');
  const ids=[...selModels];
  document.getElementById('loadName').innerHTML=`Analyzing <strong>${name}</strong>`;
  initProgress(ids); gp(3);
  ids.forEach(id=>setProg(id,'Scoring compounds…',35));

  const base = getBase();
  const cpds = getRows();
  const jBody = {
    plant_name: name,
    compounds:  cpds.map(c=>({name:c.name,area:c.area})),
    models:     ids
  };

  try{
    let res, data;
    document.getElementById('loadStatus').textContent='Running ensemble inference…';
    document.getElementById('loadStatus').classList.add('on');

    if(inputMode==='manual'){
      // /predict/all — single HTTP POST, all models run server-side
      res = await fetch(`${base}/predict/all`,{
        method:'POST',
        headers:{'Content-Type':'application/json'},
        body:JSON.stringify(jBody)
      });
    }else if(inputMode==='csv'){
      const fd=new FormData();
      fd.append('plant_name',name);
      fd.append('file',csvObj);
      fd.append('models',ids.join(','));
      res = await fetch(`${base}/predict-csv/all`,{method:'POST',body:fd});
    }else{
      const fd=new FormData();
      fd.append('plant_name',name);
      fd.append('file',pdfObj);
      fd.append('models',ids.join(','));
      res = await fetch(`${base}/predict-pdf/all`,{method:'POST',body:fd});
    }

    if(!res.ok){
      const e = await res.json().catch(()=>({}));
      throw new Error(e.detail||'HTTP '+res.status);
    }
    data = await res.json();
    const resultMap = data.results || {};

    // distribute results into allResults / allXAI
    ids.forEach(id=>{
      const r = resultMap[id];
      if(r && !r.error){
        allResults[id]=r;
        allXAI[id]=computeXAI(r,id);
        setProg(id,`✓ ${r.label} · ${r.confidence}%`,100,'done');
      }else{
        allResults[id]=null;
        setProg(id,'✗ '+(r?.error||'No result'),100,'error');
      }
    });
  }catch(err){
    ids.forEach(id=>setProg(id,'✗ '+err.message,100,'error'));
    document.getElementById('runBtn').disabled=false;
    showErr('API error: '+err.message); gp(2); return;
  }

  document.getElementById('runBtn').disabled=false;
  const doneIds=ids.filter(id=>allResults[id]!=null);
  if(doneIds.length===0){showErr('All models failed. Check the unified API server.');gp(2);return;}
  activeModel=doneIds[0];
  buildResults(doneIds);
  setTimeout(()=>gp(4),700);
}

/* ═══════════════════════════════════════════════
   XAI ENGINE (client-side approximation)
═══════════════════════════════════════════════ */
const FEAT_NAMES=['Selective CPI (0–10)','Selective Area %','% Selective Compounds'];
function computeXAI(r,modelId){
  const f=r.features||{},conf=r.confidence/100,isC=r.label==='CARDIO';
  const fv=[f.sel_cpi_norm||0,f.sel_area_pct||0,f.pct_selective||0];
  const thresh=[4.0,30.0,35.0],sens=[0.04,0.005,0.008];
  const contrib=fv.map((v,i)=>{const d=(v-thresh[i])*sens[i];return isC?d:-d;});
  const mx=Math.max(...contrib.map(Math.abs),0.001);
  const lime={features:FEAT_NAMES,values:fv,contributions:contrib.map(c=>c/mx),isCardio:isC,confidence:conf};
  const diff=conf-0.5,weights=[0.50,0.30,0.20];
  const phi=weights.map(w=>diff*w),mxP=Math.max(...phi.map(Math.abs),0.001);
  const shap={features:FEAT_NAMES,values:fv,phi:phi.map(p=>p/mxP),baseline:0.5,confidence:conf};
  return{lime,shap};
}

/* ═══════════════════════════════════════════════
   BUILD RESULTS (unchanged rendering logic)
═══════════════════════════════════════════════ */
function buildResults(ids){
  buildConsensus(ids);buildScoreRow();buildTags();
  buildOverview();buildCompounds();buildCharts();
  buildXAI();buildCompare(ids);buildSummary();
}
function K(isC){
  return isC
    ?{color:'var(--mint)',fg:'#2a6b3a',bdr:'rgba(42,107,58,.25)',ring:'#55b36e'}
    :{color:'#e08080',fg:'#c43a3a',bdr:'rgba(196,58,58,.2)',ring:'#e08080'};
}
function evCol(s){return s>=3?'var(--amber)':s===2?'var(--sage)':s===1?'var(--mint)':s===-1?'#e08080':'rgba(125,120,110,.5)';}
function evBg(s){return s>=3?'rgba(196,146,42,.1)':s===2?'rgba(42,107,58,.1)':s===1?'rgba(61,143,82,.07)':s===-1?'rgba(196,58,58,.1)':'rgba(245,242,235,.04)';}
function evLbl(s){return s>=3?'Human Trial':s===2?'Animal Study':s===1?'In Vitro':s===-1?'Toxic':'Not Studied';}
function stCol(t){return t==='direct'?'var(--mint)':t==='inherited'?'var(--amber)':'#e08080';}
function stLbl(t){return t==='direct'?'Direct':t==='inherited'?'Tanimoto':'Review';}

function switchActiveModel(id){
  activeModel=id;
  document.querySelectorAll('.model-mini').forEach(c=>c.classList.toggle('on',c.dataset.mid===id));
  buildScoreRow();buildTags();buildOverview();buildCompounds();buildCharts();buildXAI();buildSummary();
  setTimeout(()=>initCharts(),80);
}

function buildConsensus(ids){
  const labels=ids.map(id=>allResults[id].label);
  const cC=labels.filter(l=>l==='CARDIO').length,nC=ids.length-cC;
  const cons=cC>nC?'CARDIO':nC>cC?'NON-CARDIO':'SPLIT';
  const avgConf=Math.round(ids.reduce((s,id)=>s+allResults[id].confidence,0)/ids.length);
  const isC=cons==='CARDIO',isSplit=cons==='SPLIT';
  const col=isC?'var(--mint)':isSplit?'var(--amber)':'#e08080';
  const bdr=isC?'rgba(42,107,58,.3)':isSplit?'rgba(196,146,42,.3)':'rgba(196,58,58,.25)';
  const cb=document.getElementById('cbBlock');
  cb.style.borderColor=bdr; cb.style.color=col;
  document.getElementById('cbLabel').textContent=cons;
  document.getElementById('cbLabel').style.color=col;
  document.getElementById('cbMeta').textContent=`${cC}/${ids.length} vote CARDIO · avg ${avgConf}% confidence`;
  document.getElementById('cbVotes').innerHTML=
    `<span class="vote-chip" style="color:var(--mint);border-color:rgba(85,179,110,.3);background:rgba(42,107,58,.08)">${cC}C</span>
     <span class="vote-chip" style="color:#e08080;border-color:rgba(196,58,58,.2);background:rgba(196,58,58,.06)">${nC}NC</span>`;
  const rc=document.getElementById('vRingC');
  rc.style.stroke=col;
  const circ=238.76;
  setTimeout(()=>rc.style.strokeDashoffset=circ-(circ*avgConf/100),200);
  document.getElementById('vRingPct').textContent=avgConf+'%';
  document.getElementById('vRingPct').style.color=col;
  const row=document.getElementById('modelMinis');
  row.innerHTML=ids.map(id=>{
    const r2=allResults[id],m=MCfg[id],isC2=r2.label==='CARDIO';
    return `<div class="model-mini${id===activeModel?' on':''}" data-mid="${id}" onclick="switchActiveModel('${id}')">
      <div class="mm-name" style="color:${m.color}">${m.short}</div>
      <div class="mm-verdict" style="color:${isC2?'var(--mint)':'#e08080'}">${r2.label.slice(0,1)}${r2.label.slice(1).toLowerCase()}</div>
      <div class="mm-conf">${r2.confidence}%</div>
    </div>`;
  }).join('');
}

function buildScoreRow(){
  const r=allResults[activeModel]; if(!r) return;
  const f=r.features||{},isC=r.label==='CARDIO',c=K(isC).fg;
  document.getElementById('scoreRow').innerHTML=[
    {l:'Selective CPI',v:(f.sel_cpi_norm||0).toFixed(2),s:'/10',bar:(f.sel_cpi_norm||0)/10,g:isC?'var(--mint)':'#e08080'},
    {l:'Selective Area',v:(f.sel_area_pct||0).toFixed(1),s:'%',bar:(f.sel_area_pct||0)/100,g:'var(--sage)'},
    {l:'% Selective',v:(f.pct_selective||0)+'',s:'%',bar:(f.pct_selective||0)/100,g:'var(--sage)'},
    {l:'Confidence',v:r.confidence+'',s:'%',bar:r.confidence/100,g:c},
  ].map(x=>`<div class="score-cell">
    <div class="sc-label">${x.l}</div>
    <div class="sc-val" style="color:${x.g}">${x.v}${x.s}</div>
    <div class="sc-bar"><div class="sc-fill" style="background:${x.g};width:0" data-w="${Math.round(x.bar*100)}%"></div></div>
  </div>`).join('');
  setTimeout(()=>document.querySelectorAll('.sc-fill').forEach(el=>el.style.width=el.dataset.w),200);
}

function buildTags(){
  const r=allResults[activeModel]; if(!r) return;
  const f=r.features||{},ss=r.scoring_summary||{};
  const tags=[r.label,`${r.confidence}% conf`,`${f.total_compounds||0} compounds`,
    `${f.selective_count||0} selective`,MCfg[activeModel].label];
  if(ss.inherited_count>0) tags.push(`${ss.inherited_count} Tanimoto`);
  if(ss.novel_no_match_count>0) tags.push(`${ss.novel_no_match_count} flagged`);
  document.getElementById('tagStrip').innerHTML=tags.map(t=>`<div class="tag">${t}</div>`).join('');
}

function buildOverview(){
  const r=allResults[activeModel]; if(!r) return;
  const f=r.features||{},ss=r.scoring_summary||{};
  const sel=r.selective_compounds||[],flagged=r.flagged_compounds||[],rag=r.rag_similar_plants||[];
  const isC=r.label==='CARDIO',c=K(isC);
  const warn=ss.reliability_warning||'LOW';
  const wCfg={
    HIGH:{bg:'rgba(196,58,58,.06)',bdr:'rgba(196,58,58,.18)',col:'#e08080',ico:'⚠',t:'HIGH Reliability Warning'},
    MODERATE:{bg:'rgba(196,146,42,.06)',bdr:'rgba(196,146,42,.18)',col:'var(--amber)',ico:'◈',t:'MODERATE Reliability'},
    LOW:{bg:'rgba(42,107,58,.05)',bdr:'rgba(42,107,58,.18)',col:'var(--mint)',ico:'✓',t:'LOW Reliability Concern'}
  };
  const wc=wCfg[warn]||wCfg.LOW;
  function makeGauge(val,max,label,color){
    const pct=Math.min(Math.max(val/max,0),1),r2=30,circ=+(2*Math.PI*r2).toFixed(2);
    const offset=+(circ*(1-pct)).toFixed(2),uid='g'+Math.random().toString(36).slice(2,8);
    setTimeout(()=>{const el=document.getElementById(uid);if(el)el.style.strokeDashoffset=String(offset);},300);
    return `<div class="gauge-item"><div class="ring-wrap">
      <svg width="80" height="80" viewBox="0 0 80 80">
        <circle cx="40" cy="40" r="${r2}" fill="none" stroke="rgba(125,120,110,.1)" stroke-width="5"/>
        <circle id="${uid}" cx="40" cy="40" r="${r2}" fill="none" stroke="${color}" stroke-width="5"
          stroke-linecap="round" stroke-dasharray="${circ}" stroke-dashoffset="${circ}"
          style="transition:stroke-dashoffset 1.4s cubic-bezier(.34,1.56,.64,1) .3s"/>
      </svg>
      <div class="ring-lbl">
        <div class="ring-val" style="color:${color}">${max===10?val.toFixed(2):val.toFixed(0)}${max===10?'':'%'}</div>
        <div class="ring-sub">${label}</div>
      </div>
    </div></div>`;
  }
  document.getElementById('ov0').innerHTML=`
    <div class="ov-grid">
      <div class="ov-card">
        <div class="ov-t">Phytometric Gauges</div>
        <div class="gauge-grid">
          ${makeGauge(f.sel_cpi_norm||0,10,'Sel. CPI',isC?'var(--mint)':'#e08080')}
          ${makeGauge(f.sel_area_pct||0,100,'Sel. Area%',isC?'var(--sage)':'#e08080')}
          ${makeGauge(f.pct_selective||0,100,'% Selective',isC?'var(--sage)':'#e08080')}
          ${makeGauge(r.confidence,100,'Confidence',c.ring)}
        </div>
      </div>
      <div class="ov-card">
        <div class="ov-t">Scoring Breakdown</div>
        ${[['Direct DB match',ss.direct_count||0,'var(--mint)'],
           ['Tanimoto ≥0.70',ss.inherited_count||0,'var(--amber)'],
           ['Flagged (review)',ss.novel_no_match_count||0,'#e08080']
        ].map(([l,v,col2])=>{
          const total=Math.max(f.total_compounds||1,1),pct=Math.round(v/total*100);
          return `<div class="bk-row"><div class="bk-label">${l}</div><div class="bk-val" style="color:${col2}">${v}</div></div>
          <div class="bk-bar-wrap"><div class="bk-bar-bg"><div class="bk-bar-fill" style="width:${pct}%;background:${col2}"></div></div>
          <span style="font-family:var(--mono);font-size:.55rem;color:var(--ink3);width:28px;text-align:right">${pct}%</span></div>`;
        }).join('')}
        <div style="margin-top:.9rem;padding:.5rem;background:var(--paper3);border-radius:3px;font-family:var(--mono);font-size:.58rem;text-align:center">
          Reliability: <span style="color:${wc.col}">${warn}</span>
        </div>
      </div>
      <div class="ov-card">
        <div class="ov-t">Top Cardio Bioactives (${MCfg[activeModel].label})</div>
        ${sel.slice(0,6).map((s2,i)=>`<div class="ba-row">
          <div class="ba-rank">${i+1}</div>
          <div class="ba-name">${s2.compound}${s2.is_novel?'<span class="novel-badge">NOVEL</span>':''}</div>
          <div class="ba-sel" style="color:${s2.selectivity>0?'var(--mint)':'#e08080'}">${s2.selectivity>0?'+':''}${s2.selectivity.toFixed(3)}</div>
          <span class="ev-chip" style="color:${evCol(s2.ev_score)};border-color:${evCol(s2.ev_score)};background:${evBg(s2.ev_score)}">${evLbl(s2.ev_score)}</span>
          <div class="ba-area">${s2.area.toFixed(1)}%</div>
        </div>`).join('')||'<div style="color:var(--ink3);font-size:.75rem;padding:.8rem 0">No selective compounds found.</div>'}
      </div>
      <div class="ov-card">
        <div class="ov-t">${wc.ico} Reliability Status</div>
        <div class="rel-banner" style="background:${wc.bg};border-color:${wc.bdr}">
          <div class="rel-ico" style="color:${wc.col}">${wc.ico}</div>
          <div>
            <div class="rel-title" style="color:${wc.col}">${wc.t}</div>
            <div class="rel-desc">${ss.novel_no_match_count||0} compound(s) flagged for manual review (Tanimoto &lt; 0.70).</div>
          </div>
        </div>
        ${rag.length?rag.slice(0,2).map(p=>`<div class="rag-card">
          <div class="rag-bar" style="background:${p.label==='cardio'?'var(--sage)':'#c43a3a'}"></div>
          <div><div class="rag-name">${p.plant_name.replace(/_/g,' ')}</div>
          <div class="rag-text">${p.summary.slice(0,160)}…</div></div>
        </div>`).join(''):'<div style="color:var(--ink3);font-size:.72rem;margin-top:.5rem">No RAG results.</div>'}
      </div>
    </div>
    ${flagged.length?`<div class="flagged-card" style="margin-top:.8rem">
      <div class="flagged-t">⚠ ${flagged.length} COMPOUND(S) — MANUAL REVIEW</div>
      ${flagged.map(fc=>`<div class="flag-row">
        <div class="flag-name">${fc.compound}</div>
        <div class="flag-detail">Tanimoto: ${fc.tanimoto!=null?fc.tanimoto.toFixed(4):'N/A'}${fc.matched?' · Closest: '+fc.matched:''}</div>
      </div>`).join('')}
    </div>`:''}`;
}

function buildCompounds(){
  const r=allResults[activeModel]; if(!r) return;
  const sel=r.selective_compounds||[],ns=r.non_selective_top5||[];
  const all=[...sel,...ns].sort((a,b)=>{
    if(a.is_selective&&!b.is_selective)return -1;
    if(!a.is_selective&&b.is_selective)return 1;
    return b.area-a.area;
  });
  document.getElementById('cpd1').innerHTML=`<div class="tbl-wrap">
    <div class="tbl-toolbar">
      <div class="tbl-count"><span style="color:var(--mint)">● ${sel.length} selective</span>
        <span style="margin-left:.8rem;color:var(--ink3)">○ ${ns.length} non-selective</span></div>
      <div class="tbl-filter">
        <button class="tf-btn on" onclick="filterTbl(this,'all')">All</button>
        <button class="tf-btn" onclick="filterTbl(this,'sel')">Selective</button>
        <button class="tf-btn" onclick="filterTbl(this,'novel')">Novel</button>
      </div>
    </div>
    <div style="overflow-x:auto">
    <table class="cpd-tbl">
      <thead><tr>
        <th>#</th><th>Compound</th><th style="text-align:right">Area%</th>
        <th style="text-align:right">Selectivity</th><th>Evidence</th>
        <th>Mechanism</th><th>Scoring</th>
        <th style="text-align:right">Tanimoto</th><th style="text-align:right">CPI Score</th>
      </tr></thead>
      <tbody>
        ${all.map((c,i)=>`<tr data-sel="${c.is_selective}" data-novel="${c.is_novel}">
          <td class="mono" style="color:var(--ink3)">${i+1}</td>
          <td style="min-width:200px">
            <span class="cpd-dot" style="background:${evCol(c.ev_score)}"></span>
            <span style="font-weight:${c.is_selective?700:400}">${c.compound}</span>
            ${c.is_novel?'<span class="novel-badge">NOVEL</span>':''}
          </td>
          <td class="mono" style="text-align:right">${c.area.toFixed(2)}%</td>
          <td class="mono ${c.selectivity>0?'sel-pos':c.selectivity<0?'sel-neg':'sel-z'}" style="text-align:right">
            ${c.selectivity>0?'+':''}${c.selectivity.toFixed(4)}</td>
          <td><span class="ev-chip" style="color:${evCol(c.ev_score)};border-color:${evCol(c.ev_score)};background:${evBg(c.ev_score)}">${evLbl(c.ev_score)}</span></td>
          <td style="font-size:.68rem;color:var(--ink3);font-style:italic;max-width:140px;overflow:hidden;text-overflow:ellipsis;white-space:nowrap">
            ${c.mechanism&&c.mechanism!=='Unknown'?c.mechanism:'—'}</td>
          <td><span class="stype-badge" style="color:${stCol(c.scoring_type)};border-color:${stCol(c.scoring_type)}40;background:${stCol(c.scoring_type)}12">${stLbl(c.scoring_type)}</span></td>
          <td class="mono" style="text-align:right;color:${c.scoring_type==='inherited'?'var(--amber)':'var(--ink3)'}">
            ${c.scoring_type==='inherited'&&c.tanimoto!=null?c.tanimoto.toFixed(4):'—'}</td>
          <td class="mono" style="text-align:right;color:var(--mint)">${c.compound_score>0?c.compound_score.toFixed(4):'—'}</td>
        </tr>`).join('')}
      </tbody>
    </table></div>
  </div>`;
}
function filterTbl(btn,mode){
  document.querySelectorAll('.tf-btn').forEach(b=>b.classList.remove('on'));
  btn.classList.add('on');
  document.querySelectorAll('.cpd-tbl tbody tr').forEach(row=>{
    let show=true;
    if(mode==='sel') show=row.dataset.sel==='true';
    if(mode==='novel') show=row.dataset.novel==='true';
    row.style.display=show?'':'none';
  });
}

function buildCharts(){
  document.getElementById('ch2').innerHTML=`<div class="ch-grid">
    <div class="ch-card"><div class="ch-t">Cardioactive Area Distribution</div><div class="ch-wrap"><canvas id="cPie"></canvas></div></div>
    <div class="ch-card"><div class="ch-t">Top Selective Compounds — Area %</div><div class="ch-wrap"><canvas id="cBar"></canvas></div></div>
    <div class="ch-card"><div class="ch-t">Evidence Quality Breakdown</div><div class="ch-wrap"><canvas id="cEv"></canvas></div></div>
    <div class="ch-card"><div class="ch-t">Selectivity Score Distribution</div><div class="ch-wrap"><canvas id="cSel"></canvas></div></div>
  </div>`;
  setTimeout(()=>initCharts(),50);
}
function initCharts(){
  const r=allResults[activeModel]; if(!r) return;
  const f=r.features||{},sel=r.selective_compounds||[],ns=r.non_selective_top5||[],all=[...sel,...ns];
  Object.values(chartIs).forEach(c=>c&&c.destroy()); chartIs={};
  const gc='rgba(125,120,110,.08)',tc='rgba(125,120,110,.55)',mf={family:"'DM Mono'",size:9};
  const base={responsive:true,maintainAspectRatio:false,plugins:{legend:{labels:{color:tc,font:mf,padding:10}}}};
  const pieC=document.getElementById('cPie');
  if(pieC){const sA=+(f.sel_area_pct||0).toFixed(1);
    chartIs.pie=new Chart(pieC,{type:'doughnut',data:{labels:['Cardio-Selective','Non-Selective'],datasets:[{data:[sA,Math.max(0,100-sA)],backgroundColor:['rgba(61,143,82,.55)','rgba(125,120,110,.12)'],borderColor:['rgba(85,179,110,.8)','rgba(125,120,110,.2)'],borderWidth:1}]},options:{...base,cutout:'68%'}});}
  const barC=document.getElementById('cBar');
  if(barC&&sel.length){const t8=sel.slice(0,8);
    chartIs.bar=new Chart(barC,{type:'bar',data:{labels:t8.map(c=>c.compound.length>14?c.compound.slice(0,12)+'…':c.compound),datasets:[{data:t8.map(c=>c.area),backgroundColor:'rgba(61,143,82,.4)',borderColor:'rgba(85,179,110,.8)',borderWidth:1,borderRadius:3}]},options:{...base,plugins:{legend:{display:false}},scales:{x:{ticks:{color:tc,font:mf},grid:{color:gc}},y:{ticks:{color:tc,font:mf,callback:v=>v+'%'},grid:{color:gc}}}}});}
  const evC=document.getElementById('cEv');
  if(evC){const ec=[0,0,0,0,0];
    all.forEach(c=>{if(c.ev_score===3)ec[0]++;else if(c.ev_score===2)ec[1]++;else if(c.ev_score===1)ec[2]++;else if(c.ev_score===-1)ec[4]++;else ec[3]++;});
    chartIs.ev=new Chart(evC,{type:'doughnut',data:{labels:['Human Trial','Animal Study','In Vitro','Not Studied','Toxic'],datasets:[{data:ec,backgroundColor:['rgba(196,146,42,.6)','rgba(42,107,58,.55)','rgba(61,143,82,.4)','rgba(50,55,70,.4)','rgba(196,58,58,.5)'],borderWidth:0}]},options:{...base,cutout:'58%'}});}
  const selC=document.getElementById('cSel');
  if(selC){const srt=[...all].sort((a,b)=>b.selectivity-a.selectivity).slice(0,12);
    chartIs.sel=new Chart(selC,{type:'bar',data:{labels:srt.map(c=>c.compound.length>13?c.compound.slice(0,11)+'…':c.compound),datasets:[{data:srt.map(c=>c.selectivity),backgroundColor:srt.map(c=>c.selectivity>0?'rgba(61,143,82,.45)':'rgba(196,58,58,.4)'),borderColor:srt.map(c=>c.selectivity>0?'rgba(85,179,110,.7)':'rgba(196,58,58,.7)'),borderWidth:1,borderRadius:3}]},options:{...base,indexAxis:'y',plugins:{legend:{display:false}},scales:{x:{ticks:{color:tc,font:mf},grid:{color:gc}},y:{ticks:{color:tc,font:mf}}}}});}
}

function buildXAI(){
  const r=allResults[activeModel]; if(!r||!allXAI[activeModel]) return;
  const xai=allXAI[activeModel],m=MCfg[activeModel];
  const xm=document.getElementById('xaiMethod')?.value||'lime';
  const isC=r.label==='CARDIO',c=K(isC);
  function limeBlock(data,color,title){
    const arr=data.contributions||data.phi;
    return `<div class="xai-card">
      <div class="xai-title" style="color:${color}">⦿ ${title}</div>
      ${data.features.map((feat,i)=>{
        const cv=arr[i],pos=cv>=0,pct=Math.abs(cv)*44,col2=pos?'var(--mint)':'#e08080';
        return `<div class="lime-row">
          <div class="lime-feat">${feat}</div>
          <div class="lime-bar-wrap">
            <div class="lime-center"></div>
            <div class="lime-fill" style="left:${pos?50:50-pct}%;width:${pct}%;background:${col2}"></div>
          </div>
          <div class="lime-val" style="color:${col2}">${pos?'+':'−'}${Math.abs(cv).toFixed(3)}</div>
          <div class="lime-actual">${data.values[i].toFixed(2)}</div>
        </div>`;
      }).join('')}
      <div class="xai-note">Most influential: <em>${data.features[arr.reduce((mi,v,i)=>Math.abs(v)>Math.abs(arr[mi])?i:mi,0)]}</em> · <strong>CPI: ${data.values[0].toFixed(2)}/10</strong> · <strong>Area: ${data.values[1].toFixed(1)}%</strong>.<br>Green = pushes toward CARDIO · Red = opposes CARDIO.</div>
    </div>`;
  }
  let html='<div class="xai-grid">';
  if(xm==='lime'||xm==='both') html+=limeBlock(xai.lime,'var(--mint)','LIME — Local Interpretable');
  if(xm==='shap'||xm==='both') html+=limeBlock(xai.shap,'var(--amber)','SHAP — Shapley Values φ');
  html+=`<div class="xai-card xai-full">
    <div class="xai-title">Why ${m.label} chose <span style="color:${c.color};margin-left:.3rem">${r.label}</span></div>
    <div style="font-size:.78rem;color:var(--ink3);line-height:1.8">
      <strong style="color:var(--ink)">${m.label}</strong> received
      <code style="font-family:var(--mono);font-size:.7rem;background:var(--paper3);padding:.12rem .45rem;border-radius:3px;color:var(--ink)">
        [CPI=${(r.features?.sel_cpi_norm||0).toFixed(2)}, Area=${(r.features?.sel_area_pct||0).toFixed(1)}%, Sel%=${r.features?.pct_selective||0}%]
      </code>
      and classified as <strong style="color:${c.color}">${r.label}</strong> with <strong>${r.confidence}%</strong> confidence.
    </div>
  </div></div>`;
  document.getElementById('xai3').innerHTML=html;
}

function buildCompare(ids){
  if(!ids||!ids.length) ids=Object.keys(allResults).filter(id=>allResults[id]);
  const evIds=ids.filter(id=>allResults[id]); if(!evIds.length) return;
  const labels=evIds.map(id=>allResults[id].label);
  const cC=labels.filter(l=>l==='CARDIO').length;
  const allAgree=labels.every(l=>l===labels[0]);
  const avgConf=Math.round(evIds.reduce((s,id)=>s+allResults[id].confidence,0)/evIds.length);
  const rows=[
    {l:'Classification',fn:(r)=>{const isC=r.label==='CARDIO';return `<span class="verdict-chip" style="color:${isC?'var(--mint)':'#e08080'};border-color:${isC?'rgba(85,179,110,.3)':'rgba(196,58,58,.25)'};background:${isC?'rgba(42,107,58,.08)':'rgba(196,58,58,.06)'}">${r.label}</span>`;}},
    {l:'Confidence',fn:r=>`<span style="font-family:var(--mono);font-weight:700">${r.confidence}%</span>`},
    {l:'Sel. CPI (0–10)',fn:r=>`<span class="mono">${(r.features?.sel_cpi_norm||0).toFixed(3)}</span>`},
    {l:'Selective Area %',fn:r=>`<span class="mono">${(r.features?.sel_area_pct||0).toFixed(2)}%</span>`},
    {l:'% Selective',fn:r=>`<span class="mono">${r.features?.pct_selective||0}%</span>`},
    {l:'Direct Hits',fn:r=>`<span class="mono">${r.scoring_summary?.direct_count||0}/${r.features?.total_compounds||0}</span>`},
    {l:'Tanimoto Inherited',fn:r=>`<span class="mono">${r.scoring_summary?.inherited_count||0}</span>`},
    {l:'Flagged',fn:r=>{const n=r.flagged_compounds?.length||0;return `<span class="mono" style="color:${n>0?'var(--amber)':'var(--ink3)'}">${n}</span>`;}},
    {l:'Reliability',fn:r=>{const w=r.scoring_summary?.reliability_warning||'LOW';return `<span class="mono" style="color:${w==='HIGH'?'#e08080':w==='MODERATE'?'var(--amber)':'var(--mint)'}">${w}</span>`;}},
  ];
  document.getElementById('cmp4').innerHTML=`<div class="cmp-wrap">
    <table class="cmp-tbl">
      <thead><tr>
        <th>Metric</th>
        ${evIds.map(id=>`<th style="color:${MCfg[id].color}">${MCfg[id].label}</th>`).join('')}
      </tr></thead>
      <tbody>
        ${rows.map(row=>`<tr>
          <td class="row-lbl">${row.l}</td>
          ${evIds.map(id=>`<td>${row.fn(allResults[id],id)}</td>`).join('')}
        </tr>`).join('')}
        <tr style="border-top:1px solid var(--border2)">
          <td class="row-lbl">Consensus</td>
          <td colspan="${evIds.length}" style="color:${allAgree?'var(--mint)':'var(--amber)'}">
            ${allAgree?`✓ All ${evIds.length} agree: ${labels[0]}`:`⚠ Split — ${cC} CARDIO / ${evIds.length-cC} NON-CARDIO`} · Avg ${avgConf}%
          </td>
        </tr>
      </tbody>
    </table>
  </div>
  <div class="ch-grid" style="margin-top:1rem">
    <div class="ch-card"><div class="ch-t">Confidence by Model</div><div class="ch-wrap"><canvas id="cmpConf"></canvas></div></div>
    <div class="ch-card"><div class="ch-t">CPI Radar</div><div class="ch-wrap"><canvas id="cmpRadar"></canvas></div></div>
  </div>`;
  setTimeout(()=>{
    const gc='rgba(125,120,110,.08)',tc='rgba(125,120,110,.55)',mf={family:"'DM Mono'",size:9};
    const confC=document.getElementById('cmpConf');
    if(confC) new Chart(confC,{type:'bar',data:{labels:evIds.map(id=>MCfg[id].short),datasets:[{data:evIds.map(id=>allResults[id].confidence),backgroundColor:evIds.map(id=>MCfg[id].color+'60'),borderColor:evIds.map(id=>MCfg[id].color),borderWidth:1,borderRadius:4}]},options:{responsive:true,maintainAspectRatio:false,plugins:{legend:{display:false}},scales:{x:{ticks:{color:tc,font:mf},grid:{color:gc}},y:{min:0,max:100,ticks:{color:tc,font:mf,callback:v=>v+'%'},grid:{color:gc}}}}});
    const radC=document.getElementById('cmpRadar');
    if(radC) new Chart(radC,{type:'radar',data:{labels:['Sel. CPI','Sel. Area','%Selective'],datasets:evIds.map(id=>{const r=allResults[id],m=MCfg[id];return{label:m.short,data:[r.features?.sel_cpi_norm||0,(r.features?.sel_area_pct||0)/10,(r.features?.pct_selective||0)/10],backgroundColor:m.color+'18',borderColor:m.color,pointBackgroundColor:m.color};})},options:{responsive:true,maintainAspectRatio:false,plugins:{legend:{labels:{color:tc,font:mf}}},scales:{r:{grid:{color:gc},angleLines:{color:gc},pointLabels:{color:tc,font:mf},ticks:{display:false}}}}});
  },60);
}

function buildSummary(){
  const r=allResults[activeModel]; if(!r) return;
  const m=MCfg[activeModel],f=r.features||{},ss=r.scoring_summary||{},qf=r.quality_filter||{};
  const sel=r.selective_compounds||[],flagged=r.flagged_compounds||[];
  const isC=r.label==='CARDIO',c=K(isC);
  const top3=sel.slice(0,3);
  function cpd(c2,rank){
    if(!c2) return'';
    const rw=['Primary driver','Secondary driver','Supporting'][rank];
    const evW=c2.ev_score>=3?'human clinical':c2.ev_score===2?'animal study':c2.ev_score===1?'in vitro':'limited';
    const ss2=c2.selectivity>=0.3?'strongly cardioselective':c2.selectivity>=0.1?'moderately cardioselective':'cardioselective';
    return `<li><span class="pt-k">${rw}</span><span class="pt-v"><strong>${c2.compound}</strong> (${c2.area.toFixed(2)}% area) — ${ss2} (sel=${c2.selectivity>0?'+':''}${c2.selectivity.toFixed(4)}). ${evW} evidence.${c2.mechanism&&c2.mechanism!=='Unknown'?' <em>'+c2.mechanism+'</em>':''}</span></li>`;
  }
  document.getElementById('sum5').innerHTML=`
    <div class="sci-block">
      <div class="sci-title"><div class="sci-dot" style="background:${c.fg}"></div>1 — Plant &amp; Quality Filter</div>
      <ul class="pt-list">
        <li><span class="pt-k">Plant Extract</span><span class="pt-v"><strong>${r.plant_name}</strong></span></li>
        <li><span class="pt-k">Active Model</span><span class="pt-v"><strong style="color:${MCfg[activeModel].color}">${m.label}</strong></span></li>
        <li><span class="pt-k">Compounds Analysed</span><span class="pt-v">${f.total_compounds||0} (from ${qf.total_input||0} input)</span></li>
        <li><span class="pt-k">Cardio-Selective</span><span class="pt-v">${f.selective_count||0} compounds (${f.pct_selective||0}%)</span></li>
        <li><span class="pt-k">TMS Removed</span><span class="pt-v">${qf.tms_removed||0} artefacts</span></li>
        <li><span class="pt-k">Scoring Breakdown</span><span class="pt-v">Direct: <strong>${ss.direct_count||0}</strong> · Tanimoto: <strong>${ss.inherited_count||0}</strong> · Review: <strong>${ss.novel_no_match_count||0}</strong></span></li>
      </ul>
    </div>
    <div class="sci-block">
      <div class="sci-title"><div class="sci-dot" style="background:var(--amber)"></div>2 — Cardioprotective Metrics</div>
      <ul class="pt-list">
        <li><span class="pt-k">Selective CPI</span><span class="pt-v"><strong>${(f.sel_cpi_norm||0).toFixed(4)} / 10</strong></span></li>
        <li><span class="pt-k">Selective Area</span><span class="pt-v"><strong>${(f.sel_area_pct||0).toFixed(2)}%</strong> of GC-MS area</span></li>
        <li><span class="pt-k">% Selective</span><span class="pt-v"><strong>${f.pct_selective||0}%</strong> of compounds</span></li>
        <li><span class="pt-k">Raw CPI</span><span class="pt-v">${(f.raw_cpi||0).toFixed(4)}</span></li>
        <li><span class="pt-k">Reliability</span><span class="pt-v"><strong style="color:${ss.reliability_warning==='HIGH'?'#e08080':ss.reliability_warning==='MODERATE'?'var(--amber)':'var(--mint)'}">${ss.reliability_warning||'LOW'}</strong></span></li>
      </ul>
    </div>
    <div class="sci-block">
      <div class="sci-title"><div class="sci-dot" style="background:var(--mint)"></div>3 — ML Classification</div>
      <ul class="pt-list">
        <li><span class="pt-k">Model</span><span class="pt-v">${m.label}</span></li>
        <li><span class="pt-k">Result</span><span class="pt-v"><strong style="font-size:.95rem;color:${c.color}">${r.label}</strong></span></li>
        <li><span class="pt-k">Confidence</span><span class="pt-v"><strong>${r.confidence}%</strong></span></li>
      </ul>
    </div>
    <div class="sci-block">
      <div class="sci-title"><div class="sci-dot" style="background:${c.fg}"></div>4 — Scientific Interpretation</div>
      <ul class="pt-list">
        <li><span class="pt-k">Classification</span><span class="pt-v" style="color:${c.color};font-weight:700">${r.label} — ${r.confidence}%</span></li>
        ${cpd(top3[0],0)}${cpd(top3[1],1)}${cpd(top3[2],2)}
        ${isC?`<li><span class="pt-k">Next Step</span><span class="pt-v">In vitro H9c2 cardiomyocyte assay · isoproterenol-induced model · MTT + LDH + ROS.</span></li>`:''}
        ${flagged.length?`<li><span class="pt-k" style="color:var(--amber)">⚠ Review</span><span class="pt-v">${flagged.length} compound(s) need manual literature review (Tanimoto &lt; 0.70).</span></li>`:''}
      </ul>
    </div>
    <div class="export-bar">
      <button class="exp-btn primary" onclick="downloadAll()">
        <svg width="11" height="11" viewBox="0 0 12 12"><path d="M6 1v7M3.5 5.5L6 8l2.5-2.5M1 9.5h10" stroke="currentColor" stroke-width="1.1" fill="none" stroke-linecap="round"/></svg>
        Export All Models
      </button>
      <button class="exp-btn" onclick="downloadActive()">
        <svg width="11" height="11" viewBox="0 0 12 12"><path d="M6 1v7M3.5 5.5L6 8l2.5-2.5M1 9.5h10" stroke="currentColor" stroke-width="1.1" fill="none" stroke-linecap="round"/></svg>
        Export ${m.label}
      </button>
    </div>`;
}

/* TABS */
function switchTab(btn,tabId){
  document.querySelectorAll('.tab').forEach(t=>t.classList.remove('on'));
  document.querySelectorAll('.tc').forEach(t=>t.classList.remove('on'));
  btn.classList.add('on'); document.getElementById(tabId).classList.add('on');
  if(tabId==='tc2') setTimeout(()=>initCharts(),50);
}

/* EXPORT */
function buildReportHTML(id){
  const r=allResults[id]; if(!r) return null;
  const m=MCfg[id],f=r.features||{},ss=r.scoring_summary||{};
  const isC=r.label==='CARDIO',accent=isC?'#2a6b3a':'#c43a3a';
  const sel=r.selective_compounds||[],flagged=r.flagged_compounds||[];
  return `<!DOCTYPE html><html><head><meta charset="UTF-8">
<title>PhytoCardio AI — ${m.label} — ${r.plant_name}</title>
<style>*{margin:0;padding:0;box-sizing:border-box}body{font-family:'Helvetica Neue',Arial,sans-serif;background:#fff;color:#1a1a1a;font-size:10pt;line-height:1.4}
.pg{max-width:820px;margin:0 auto;padding:32px 24px}
.hdr{display:flex;justify-content:space-between;align-items:flex-end;border-bottom:3px solid ${accent};padding-bottom:14px;margin-bottom:20px}
.logo{font-size:20pt;font-weight:900;color:${accent}}.meta{text-align:right;font-size:7.5pt;color:#888;line-height:1.7}
.verdict{background:${isC?'#f0faf5':'#faf0f2'};border-left:5px solid ${accent};padding:14px 18px;margin-bottom:16px;display:flex;justify-content:space-between;align-items:center}
.vl{font-size:22pt;font-weight:900;color:${accent}}.vc{font-size:8pt;color:#666;margin-top:3px}.vbig{font-size:28pt;font-weight:900;color:${accent};text-align:right}
.metrics{display:grid;grid-template-columns:repeat(4,1fr);gap:1px;background:#ddd;margin-bottom:16px}
.m{background:#fff;padding:9px 11px}.mv{font-size:15pt;font-weight:900;color:${accent}}.ml{font-size:6pt;color:#aaa;margin-top:2px;text-transform:uppercase;letter-spacing:.08em}
table{width:100%;border-collapse:collapse}th{font-size:7pt;background:${accent};color:#fff;padding:5px 8px;text-align:left;font-weight:600}
td{padding:5px 8px;border-bottom:1px solid #f0f0f0;font-size:8.5pt;vertical-align:middle}
.ftr{margin-top:20px;padding-top:8px;border-top:1px solid #eee;display:flex;justify-content:space-between;font-size:7pt;color:#bbb}
@media print{body{-webkit-print-color-adjust:exact;print-color-adjust:exact}}</style></head>
<body><div class="pg">
<div class="hdr"><div><div class="logo">PhytoCardio AI</div><div style="font-size:7.5pt;color:#888">${m.label} · Unified API v8.0</div></div>
<div class="meta">${new Date().toLocaleString()}<br>${r.plant_name}</div></div>
<div class="verdict"><div><div class="vl">${r.label}</div><div class="vc">${r.plant_name} · ${m.label} · ${r.confidence}% confidence</div></div>
<div><div class="vbig">${r.confidence}%</div><div style="font-size:7pt;color:#888;text-align:right">Confidence</div></div></div>
<div class="metrics">
<div class="m"><div class="mv">${(f.sel_cpi_norm||0).toFixed(2)}</div><div class="ml">Sel. CPI /10</div></div>
<div class="m"><div class="mv">${(f.sel_area_pct||0).toFixed(1)}%</div><div class="ml">Sel. Area</div></div>
<div class="m"><div class="mv">${f.pct_selective||0}%</div><div class="ml">% Selective</div></div>
<div class="m"><div class="mv">${f.total_compounds||0}</div><div class="ml">Compounds</div></div></div>
<div style="margin-bottom:18px"><div style="font-size:7pt;text-transform:uppercase;letter-spacing:.12em;color:${accent};margin-bottom:6px;padding-bottom:4px;border-bottom:1px solid #eee;font-weight:700">Top Selective Compounds</div>
<table><thead><tr><th>#</th><th>Compound</th><th>Area%</th><th>Selectivity</th><th>Evidence</th><th>Scoring</th></tr></thead>
<tbody>${sel.slice(0,15).map((c,i)=>`<tr><td>${i+1}</td><td style="font-weight:700">${c.compound}${c.is_novel?' [NOVEL]':''}</td><td style="text-align:right">${c.area.toFixed(2)}%</td><td style="text-align:right;color:${c.selectivity>0?accent:'#aaa'}">${c.selectivity>0?'+':''}${c.selectivity.toFixed(4)}</td><td>${c.ev_score>=3?'Human Trial':c.ev_score===2?'Animal':c.ev_score===1?'In Vitro':'None'}</td><td>${c.scoring_type==='direct'?'Direct':c.scoring_type==='inherited'?'Tanimoto':'Review'}</td></tr>`).join('')}</tbody></table></div>
<div class="ftr"><span>PhytoCardio AI v8.0 · ${m.label}</span><span>${r.plant_name} · ${r.label} · ${r.confidence}%</span></div>
</div></body></html>`;
}
function dlHTML(html,name){
  const blob=new Blob([html],{type:'text/html;charset=utf-8'}),url=URL.createObjectURL(blob);
  const a=document.createElement('a');a.href=url;a.download=name;
  document.body.appendChild(a);a.click();
  setTimeout(()=>{URL.revokeObjectURL(url);document.body.removeChild(a);},2000);
}
function downloadActive(){
  if(!activeModel||!allResults[activeModel])return;
  const html=buildReportHTML(activeModel);
  if(html) dlHTML(html,`PhytoCardio_${MCfg[activeModel].short}_${(allResults[activeModel].plant_name||'Report').replace(/[^a-zA-Z0-9]/g,'_')}.html`);
}
function downloadAll(){
  const doneIds=Object.keys(allResults).filter(id=>allResults[id]);
  if(!doneIds.length)return;
  doneIds.forEach(id=>{
    const html=buildReportHTML(id);
    if(html) dlHTML(html,`PhytoCardio_${MCfg[id].short}_${(allResults[id].plant_name||'Report').replace(/[^a-zA-Z0-9]/g,'_')}.html`);
  });
}

/* MODEL MINI style */
document.head.insertAdjacentHTML('beforeend',`<style>
.model-mini{background:var(--paper3);border:1px solid var(--border);border-radius:var(--r);
  padding:.7rem .9rem;text-align:center;min-width:82px;cursor:pointer;transition:all .2s}
.model-mini.on{border-color:var(--sage)}
.model-mini:hover{border-color:var(--sage)}
.mm-name{font-family:var(--mono);font-size:.55rem;color:var(--ink3);margin-bottom:.28rem}
.mm-verdict{font-family:var(--serif);font-size:.85rem;font-weight:900}
.mm-conf{font-family:var(--mono);font-size:.55rem;color:var(--ink3);margin-top:.15rem}
</style>`);
</script>
</body>
</html>