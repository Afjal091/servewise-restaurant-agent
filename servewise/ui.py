"""Shared visual system for the ServeWise demo pages."""

import streamlit as st


GLOBAL_CSS = """
<style>
@import url('https://fonts.googleapis.com/css2?family=DM+Sans:wght@400;500;600;700&family=Manrope:wght@500;600;700;800&display=swap');
:root { --sw-ink:#18372b; --sw-green:#276b4b; --sw-green-dark:#153f2d; --sw-lime:#d8f17f; --sw-paper:#f5f3ec; --sw-card:#fffefa; --sw-muted:#66776c; --sw-line:#dedfd5; --sw-orange:#e88d61; }
html, body, [class*="css"] { font-family:'DM Sans',-apple-system,BlinkMacSystemFont,'Segoe UI',sans-serif; }
[data-testid="stAppViewContainer"] { background:var(--sw-paper); color:var(--sw-ink); }
[data-testid="stHeader"] { background:transparent; }
[data-testid="stToolbar"] { right:1rem; }
.block-container { max-width:1200px; padding:1.35rem 2.2rem 4rem; }
h1,h2,h3,h4 { color:var(--sw-ink); font-family:'Manrope','DM Sans',sans-serif; letter-spacing:-.035em; }
h1 { font-size:clamp(2.5rem,5vw,4.25rem)!important; line-height:1.02!important; font-weight:800!important; }
h2 { font-size:2.1rem!important; line-height:1.1!important; font-weight:800!important; }
p,li { color:#44594d; }
div[data-testid="stPageLink"] a, div[data-testid="stLinkButton"] a, div[data-testid="stButton"] button { border-radius:999px!important; font-weight:700!important; min-height:2.8rem; }
div[data-testid="stPageLink"] a, div[data-testid="stLinkButton"] a { background:var(--sw-green)!important; color:#fff!important; border:1px solid var(--sw-green)!important; padding:.72rem 1.2rem!important; }
div[data-testid="stPageLink"] a p, div[data-testid="stPageLink"] a span, div[data-testid="stLinkButton"] a p, div[data-testid="stLinkButton"] a span { color:#fff!important; }
div[data-testid="stPageLink"] a:hover, div[data-testid="stLinkButton"] a:hover { background:var(--sw-green-dark)!important; border-color:var(--sw-green-dark)!important; }
div[data-testid="stButton"] button { color:var(--sw-green-dark)!important; background:var(--sw-card)!important; border:1px solid var(--sw-line)!important; }
div[data-testid="stButton"] button p { color:var(--sw-green-dark)!important; background:transparent!important; border:0!important; padding:0!important; }
div[data-testid="stButton"] button:hover { border-color:var(--sw-green)!important; color:var(--sw-green-dark)!important; }
[data-testid="stSidebar"] { background:#eeece3; border-right:1px solid var(--sw-line); }
[data-testid="stSidebar"] h1,[data-testid="stSidebar"] h2,[data-testid="stSidebar"] h3 { color:var(--sw-ink); }
[data-testid="stSidebarNav"] a, [data-testid="stSidebarNav"] a p, [data-testid="stSidebarNav"] span { color:var(--sw-ink)!important; }
[data-testid="stSidebarNav"] a { border-radius:12px; margin:.15rem .5rem; }
[data-testid="stSidebarNav"] a:hover { background:#e2e7dc!important; }
[data-testid="stSidebarNav"] li[aria-current="page"] a { background:#dce9dc!important; font-weight:800!important; }
[data-testid="stSidebar"] [data-baseweb="select"] > div { background:#fffefa!important; border-color:#cbd5c9!important; color:var(--sw-ink)!important; }
[data-testid="stSidebar"] [data-baseweb="select"] input, [data-testid="stSidebar"] [data-baseweb="select"] div { color:var(--sw-ink); }
[data-testid="stSidebar"] [data-baseweb="select"] svg { fill:var(--sw-ink)!important; }
[data-testid="stSidebar"] [data-baseweb="select"]:focus-within > div { border-color:var(--sw-green)!important; box-shadow:0 0 0 2px #276b4b24!important; }
[data-testid="stChatInput"] { border-color:#bfd0c3!important; border-radius:18px!important; background:var(--sw-card)!important; }
[data-testid="stChatInput"] textarea { color:var(--sw-ink)!important; }
[data-testid="stChatInput"] textarea::placeholder { color:#68786d!important; opacity:1!important; }
[data-testid="stChatInput"] button { color:var(--sw-green-dark)!important; }
[data-testid="stChatMessage"] { background:transparent; }
.sw-brandbar { display:flex; align-items:center; gap:.7rem; margin:.1rem 0 2.3rem; }
.sw-mark { display:grid; place-items:center; width:2.55rem; height:2.55rem; border-radius:13px; background:var(--sw-green); color:#fff; font-family:'Manrope',sans-serif; font-weight:800; font-size:1rem; letter-spacing:-.06em; box-shadow:0 5px 15px #276b4b2a; }
.sw-brandname { color:var(--sw-ink); font-family:'Manrope',sans-serif; font-size:1.12rem; font-weight:800; letter-spacing:-.04em; }
.sw-brandtag { color:var(--sw-muted); font-size:.73rem; margin-left:auto; border:1px solid var(--sw-line); border-radius:99px; padding:.35rem .72rem; background:#fffefa9c; }
.sw-eyebrow { display:inline-flex; align-items:center; gap:.5rem; color:var(--sw-green); font-size:.75rem; text-transform:uppercase; letter-spacing:.12em; font-weight:800; margin-bottom:.8rem; }
.sw-eyebrow:before { content:''; display:inline-block; width:.42rem; height:.42rem; background:var(--sw-orange); border-radius:50%; }
.sw-copy { font-size:1.08rem; line-height:1.7; color:#526459; max-width:38rem; }
.sw-hero-visual { min-height:425px; position:relative; overflow:hidden; border-radius:30px; background:radial-gradient(circle at 78% 18%,#e1f2b2 0 10%,transparent 11%),linear-gradient(145deg,#dfe9cf,#b8d3b9 55%,#8eb29a); padding:2rem; display:flex; align-items:center; justify-content:center; }
.sw-orbit { position:absolute; border:1px solid #ffffff99; border-radius:50%; width:360px;height:360px;right:-65px;top:-94px; }
.sw-orbit.orbit-two { width:480px;height:480px;right:-120px;top:-160px; }
.sw-order-card { position:relative; width:min(100%,350px); background:var(--sw-card); border:1px solid #ffffffd9; border-radius:24px; padding:1.25rem; box-shadow:0 24px 55px #18372b27; transform:rotate(-2deg); }
.sw-order-head { display:flex; align-items:center; justify-content:space-between; padding-bottom:.85rem; border-bottom:1px solid #eceee7; color:var(--sw-ink); font-weight:800; }
.sw-live { background:#e6f3da; color:#387444; border-radius:99px; padding:.3rem .58rem; font-size:.66rem; letter-spacing:.06em; text-transform:uppercase; }
.sw-dish-row { display:flex; align-items:center; gap:.8rem; padding:.95rem 0; }
.sw-food-icon { display:grid; place-items:center; width:3rem;height:3rem; flex:0 0 auto; border-radius:15px; background:#f4e5cb; font-size:1.55rem; }
.sw-dish-title { color:var(--sw-ink);font-weight:800; }
.sw-dish-sub { color:var(--sw-muted);font-size:.77rem;margin-top:.15rem; }
.sw-price { margin-left:auto; color:var(--sw-ink);font-weight:800; }
.sw-confirm { background:#edf5e5; border-radius:15px; padding:.85rem .95rem; color:#355c3e; font-size:.85rem; line-height:1.5; }
.sw-confirm strong { color:#235b36; }
.sw-total { display:flex;justify-content:space-between;align-items:center;margin-top:1rem;padding-top:.9rem;border-top:1px dashed #d9dfd2;color:var(--sw-ink);font-weight:800; }
.sw-float { position:absolute; z-index:2; border:1px solid #ffffffb8; background:#fffefa; border-radius:15px; padding:.65rem .85rem; box-shadow:0 12px 25px #18372b1c; color:var(--sw-ink);font-weight:700;font-size:.78rem; }
.sw-float.top { top:2.2rem;left:1.15rem; }.sw-float.bottom { bottom:2rem;right:1rem; }
.sw-section-head { display:flex;align-items:end;justify-content:space-between;gap:1rem;margin:3.2rem 0 1.15rem; }
.sw-section-kicker { color:var(--sw-green);font-size:.72rem;text-transform:uppercase;letter-spacing:.13em;font-weight:800;margin-bottom:.45rem; }
.sw-section-title { color:var(--sw-ink);font-family:'Manrope',sans-serif;font-size:1.85rem;line-height:1.1;font-weight:800;letter-spacing:-.05em; }
.sw-section-note { color:var(--sw-muted);font-size:.88rem; }
.sw-feature-card,.sw-step-card,.sw-persona-card,.sw-menu-card,.sw-order-shell,.sw-receipt-card { background:var(--sw-card);border:1px solid var(--sw-line);border-radius:22px;padding:1.25rem;height:100%;box-shadow:0 5px 20px #18372b07; }
div[data-testid="stVerticalBlockBorderWrapper"] { background:var(--sw-card);border:1px solid var(--sw-line);border-radius:22px;padding:1.05rem 1.15rem .8rem;box-shadow:0 5px 20px #18372b07; }
.sw-feature-icon { display:grid;place-items:center;width:2.45rem;height:2.45rem;background:#edf3e4;border-radius:13px;font-size:1.15rem;margin-bottom:.95rem; }
.sw-card-title { color:var(--sw-ink);font-family:'Manrope',sans-serif;font-weight:800;font-size:1.02rem;margin-bottom:.38rem; }
.sw-card-copy { color:var(--sw-muted);font-size:.88rem;line-height:1.55; }
.sw-step-card { position:relative;min-height:142px; }
.sw-step-number { color:#9ab498;font-family:'Manrope';font-size:.8rem;font-weight:800;margin-bottom:.85rem; }
.sw-footer { margin-top:3rem;border-top:1px solid var(--sw-line);padding:1.2rem 0;color:var(--sw-muted);font-size:.77rem; }
.sw-page-title { font-family:'Manrope',sans-serif;font-size:2.65rem;font-weight:800;letter-spacing:-.055em;line-height:1.05;color:var(--sw-ink);margin:.25rem 0 .65rem; }
.sw-page-copy { color:var(--sw-muted);line-height:1.6;max-width:54rem;margin-bottom:1.3rem; }
.sw-status { display:inline-block;border-radius:99px;background:#e5f0de;color:#396542;padding:.35rem .65rem;font-size:.72rem;text-transform:uppercase;letter-spacing:.08em;font-weight:800; }
.sw-menu-card { display:flex;align-items:center;gap:.8rem;padding:.85rem;margin-bottom:.7rem; }
.sw-menu-emoji { display:grid;place-items:center;flex:0 0 auto;width:2.8rem;height:2.8rem;border-radius:14px;background:#f3e7d2;font-size:1.35rem; }
.sw-menu-name { color:var(--sw-ink);font-weight:800;font-size:.9rem; }
.sw-menu-desc { color:var(--sw-muted);font-size:.73rem;margin-top:.12rem; }
.sw-menu-cost { margin-left:auto;text-align:right;color:var(--sw-ink);font-weight:800;white-space:nowrap; }
.sw-stock { display:block;font-size:.64rem;font-weight:700;color:#608067; }
.sw-stock.low { color:#b56a44; }
.sw-chat-title { color:var(--sw-ink);font-family:'Manrope';font-size:1.15rem;font-weight:800;margin-bottom:.2rem; }
.sw-chat-sub { color:var(--sw-muted);font-size:.8rem;margin-bottom:1rem; }
.sw-receipt-label { color:var(--sw-muted);font-size:.7rem;text-transform:uppercase;letter-spacing:.1em;font-weight:800; }
.sw-receipt-value { color:var(--sw-ink);font-family:'Manrope';font-size:1.35rem;font-weight:800;margin:.25rem 0 1rem; }
.sw-receipt-total { background:var(--sw-green-dark);color:white;border-radius:17px;padding:1rem;margin:1rem 0; }
.sw-receipt-total small { display:block;color:#cce1ce;font-size:.7rem;text-transform:uppercase;letter-spacing:.1em; }
.sw-receipt-total strong { display:block;font-family:'Manrope';font-size:1.8rem;margin-top:.15rem; }
.sw-prompt-chip { display:inline-block;border:1px solid var(--sw-line);background:#fffefa;border-radius:99px;padding:.5rem .75rem;color:#536659;font-size:.76rem;margin:.2rem .25rem .2rem 0; }
@media(max-width:760px){ .block-container{padding:1rem 1rem 3rem}.sw-brandbar{margin-bottom:1.4rem}.sw-hero-visual{min-height:330px;margin-top:1.4rem;padding:1rem}.sw-float.top{left:.5rem}.sw-float.bottom{right:.4rem}.sw-section-head{display:block}.sw-section-title{font-size:1.6rem}.sw-brandtag{font-size:.62rem} }
</style>
"""


def apply_theme() -> None:
    st.markdown(GLOBAL_CSS, unsafe_allow_html=True)


def brand_bar(tag: str = "Restaurant ordering, made clearer") -> None:
    st.markdown(
        f"""<div class="sw-brandbar"><div class="sw-mark">SW</div><div class="sw-brandname">ServeWise</div><div class="sw-brandtag">{tag}</div></div>""",
        unsafe_allow_html=True,
    )

