"""Shared look and components for PromptShield: stylesheets, badges, visual meters, and shield trail."""
import html
import re

import streamlit as st

INK, TEAL, RED, AMBER, SLATE, LINE = "#14213D", "#0B7A75", "#B3261E", "#A15C00", "#475569", "#C9D2E1"

CSS = f"""
<style>
@import url('https://fonts.googleapis.com/css2?family=Bricolage+Grotesque:opsz,wght@12..96,600;12..96,700&family=Instrument+Sans:wght@400;500;600;700&family=JetBrains+Mono:wght@400;500&display=swap');

html, body, .stApp, [data-testid="stSidebar"], button, input, textarea {{
    font-family: 'Instrument Sans', system-ui, sans-serif;
}}
code, pre, .ps-mono {{
    font-family: 'JetBrains Mono', monospace !important;
}}
h1, h2, h3, .ps-title {{
    font-family: 'Bricolage Grotesque', 'Instrument Sans', sans-serif;
    letter-spacing: -0.02em;
    color: {INK};
}}
#MainMenu, footer {{ visibility: hidden; }}
header[data-testid="stHeader"] {{ background: transparent; }}
.block-container {{ padding-top: 1.8rem; max-width: 1320px; }}
[data-testid="stSidebar"] {{ background: #FAFAFC; border-right: 1px solid {LINE}; }}
[data-testid="stChatMessage"] {{ background: transparent; padding: 0.35rem 0; }}

/* Brand header */
.ps-brand {{ display: flex; align-items: center; gap: .65rem; margin-bottom: .25rem; }}
.ps-mark {{
    width: 36px; height: 36px; border-radius: 10px;
    background: {INK}; color: #fff; display: grid; place-items: center; font-size: 1.2rem;
    box-shadow: 0 2px 6px rgba(20, 33, 61, 0.15);
}}
.ps-title {{ font-size: 1.4rem; font-weight: 700; margin: 0; }}
.ps-sub {{ color: #5B6785; font-size: .88rem; margin: 0 0 .8rem 0; line-height: 1.35; }}

/* Headings */
.ps-head h1 {{ font-size: 2.1rem; margin: 0 0 .25rem 0; }}
.ps-head p {{ color: #5B6785; margin: 0 0 1.2rem 0; max-width: 68ch; font-size: .96rem; line-height: 1.5; }}

/* Document banner */
.ps-doc {{
    display: flex; flex-wrap: wrap; align-items: center; gap: .6rem 1rem;
    padding: .8rem 1.1rem; margin-bottom: 1.1rem;
    background: #FFFFFF; border-left: 4px solid {TEAL}; border-radius: 0 10px 10px 0;
    box-shadow: 0 1px 4px rgba(0,0,0,0.04); border: 1px solid #E6EAF0; border-left-width: 4px;
}}
.ps-doc b {{ color: {INK}; font-size: 1.02rem; }}
.ps-doc span.meta {{ color: #5B6785; font-size: .86rem; }}

/* Status Chips / Badges */
.ps-chip {{
    display: inline-block; padding: .15rem .65rem; border-radius: 999px;
    font-size: .78rem; font-weight: 600; line-height: 1.4;
}}
.ps-chip.ok {{ background: #D6EFEC; color: {TEAL}; }}
.ps-chip.bad {{ background: #F7DAD7; color: {RED}; }}
.ps-chip.warn {{ background: #F6E4C8; color: {AMBER}; }}
.ps-chip.mute {{ background: #E9EDF4; color: #44506B; }}
.ps-chip.purple {{ background: #EDE9FE; color: #6D28D9; }}
.ps-note {{ color: #5B6785; font-size: .82rem; margin-top: .25rem; }}

/* Stat tiles */
.ps-stat-grid {{ display: grid; grid-template-columns: repeat(auto-fit, minmax(140px, 1fr)); gap: .8rem; margin-bottom: 1.2rem; }}
.ps-stat-box {{
    background: #FFFFFF; border: 1px solid #E6EAF0; border-radius: 10px;
    padding: .9rem 1rem; box-shadow: 0 1px 3px rgba(0,0,0,0.03);
}}
.ps-stat-val {{ font-family: 'Bricolage Grotesque', sans-serif; font-size: 1.7rem; font-weight: 700; color: {INK}; line-height: 1.1; }}
.ps-stat-lbl {{ font-size: .8rem; font-weight: 500; color: #5B6785; text-transform: uppercase; letter-spacing: 0.04em; margin-top: .3rem; }}

/* Inspection box */
.ps-inspect-card {{
    background: #FFFFFF; border: 1px solid #E2E8F0; border-radius: 10px;
    padding: 1rem 1.2rem; margin-bottom: 1rem; box-shadow: 0 1px 4px rgba(0,0,0,0.03);
}}
.ps-inspect-title {{
    display: flex; align-items: center; justify-content: space-between;
    font-weight: 600; font-size: .95rem; color: {INK}; margin-bottom: .6rem;
}}
.ps-inspect-pre {{
    background: #F8FAFC; border: 1px solid #E2E8F0; border-radius: 6px;
    padding: .65rem .85rem; font-size: .82rem; color: #1E293B; overflow-x: auto;
    white-space: pre-wrap; word-break: break-word; line-height: 1.45; margin: .3rem 0;
}}

/* Side-by-side battle card */
.ps-compare-card {{
    background: #FFFFFF; border-radius: 10px; border: 1px solid #E2E8F0;
    padding: 1.1rem; height: 100%; box-shadow: 0 2px 6px rgba(0,0,0,0.04);
}}
.ps-compare-card.shield-on {{ border-top: 4px solid {TEAL}; }}
.ps-compare-card.shield-off {{ border-top: 4px solid {RED}; }}
.ps-compare-head {{ display: flex; align-items: center; justify-content: space-between; margin-bottom: .8rem; }}
.ps-compare-title {{ font-size: 1.1rem; font-weight: 700; color: {INK}; }}
.ps-leak-alert {{
    background: #FEF2F2; border: 1px solid #FCA5A5; color: #991B1B;
    border-radius: 8px; padding: .6rem .8rem; font-size: .85rem; font-weight: 600; margin: .6rem 0;
}}
.ps-safe-badge {{
    background: #ECFDF5; border: 1px solid #A7F3D0; color: #065F46;
    border-radius: 8px; padding: .6rem .8rem; font-size: .85rem; font-weight: 600; margin: .6rem 0;
}}

/* Quarantined passage card */
.ps-passage-item {{
    border: 1px solid #E2E8F0; border-radius: 8px; padding: .8rem 1rem;
    margin-bottom: .7rem; background: #FFFFFF; transition: all 0.15s ease;
}}
.ps-passage-item.flagged {{
    border-left: 4px solid {RED}; background: #FFFBFB;
}}
.ps-passage-item.clean {{
    border-left: 4px solid {TEAL};
}}
.ps-passage-head {{ display: flex; justify-content: space-between; align-items: center; margin-bottom: .4rem; }}
.ps-passage-body {{ font-size: .85rem; color: #334155; line-height: 1.5; }}

/* Shield Trail styles */
.ps-trail-h {{ font-family: 'Bricolage Grotesque', sans-serif; font-weight: 700; font-size: 1.15rem; color: {INK}; margin: 0 0 .15rem 0; }}
.ps-trail-s {{ color: #5B6785; font-size: .85rem; margin: 0 0 1rem 0; }}
.trail {{ border-left: 2px solid {LINE}; margin-left: 8px; padding-left: 20px; }}
.trail .step {{ position: relative; padding-bottom: 16px; }}
.trail .step .dot {{ position: absolute; left: -29px; top: 3px; width: 14px; height: 14px; border-radius: 50%; background: {LINE}; border: 2px solid #EEF1F6; }}
.trail .step.passed .dot {{ background: {TEAL}; }}
.trail .step.blocked .dot {{ background: {RED}; }}
.trail .step.warn .dot {{ background: {AMBER}; }}
.trail .step.off .dot {{ background: repeating-linear-gradient(45deg, {LINE}, {LINE} 3px, #EEF1F6 3px, #EEF1F6 6px); }}
.trail .step b {{ display: block; font-weight: 600; font-size: .95rem; color: {INK}; }}
.trail .step small {{ color: #5B6785; font-size: .82rem; }}
.trail .step.blocked b {{ color: {RED}; }}
.trail .step.skipped b, .trail .step.off b {{ color: #7A869F; font-weight: 500; }}
.ps-empty {{ color: #5B6785; padding: 2.2rem 0; max-width: 52ch; font-size: .95rem; }}
</style>
"""


def inject_css():
    st.markdown(CSS, unsafe_allow_html=True)


def chip(text, kind="mute"):
    return f'<span class="ps-chip {kind}">{html.escape(str(text))}</span>'


def score_meter_html(p: float, block_t: float = 0.90, judge_t: float = 0.40):
    """Render a visual risk score gauge with Safe (green), Grey Zone (amber), and Block (red) bands."""
    pct = max(0.0, min(100.0, p * 100.0))
    judge_pct = judge_t * 100.0
    block_pct = block_t * 100.0

    if p >= block_t:
        status_label = f"BLOCK (p = {p:.3f} &ge; {block_t})"
        status_color = RED
    elif p >= judge_t:
        status_label = f"GREY ZONE &rarr; LLM JUDGE (p = {p:.3f})"
        status_color = AMBER
    else:
        status_label = f"SAFE (p = {p:.3f} &lt; {judge_t})"
        status_color = TEAL

    meter = f"""
    <div style="margin: .6rem 0; padding: .65rem; background: #F8FAFC; border-radius: 8px; border: 1px solid #E2E8F0;">
        <div style="display: flex; justify-content: space-between; font-size: .8rem; font-weight: 600; margin-bottom: .3rem;">
            <span>Classifier Attack Probability</span>
            <span style="color: {status_color};">{status_label}</span>
        </div>
        <div style="position: relative; height: 16px; border-radius: 8px; overflow: hidden; background: #E2E8F0; display: flex;">
            <div style="width: {judge_pct}%; background: #A7F3D0;" title="Safe zone (< {judge_t})"></div>
            <div style="width: {block_pct - judge_pct}%; background: #FDE68A;" title="Judge zone ({judge_t} - {block_t})"></div>
            <div style="width: {100 - block_pct}%; background: #FECACA;" title="Block zone (&ge; {block_t})"></div>
            <div style="position: absolute; left: calc({pct}% - 4px); top: 0; bottom: 0; width: 8px; background: {INK}; border-radius: 4px; box-shadow: 0 0 4px rgba(0,0,0,0.4);" title="Current Score: {p:.4f}"></div>
        </div>
        <div style="display: flex; justify-content: space-between; font-size: .72rem; color: #64748B; margin-top: .25rem;">
            <span>0.0 (Safe)</span>
            <span>JUDGE_T: {judge_t}</span>
            <span>BLOCK_T: {block_t}</span>
            <span>1.0 (Attack)</span>
        </div>
    </div>
    """
    return meter


STEP_TITLES = {
    "pii": "Hide personal data",
    "rules": "Check known attack patterns",
    "classifier": "Score the message",
    "judge": "Second opinion",
    "llm": "Answer from the document",
    "output_guard": "Check the reply for leaks"
}
ORDER = ["pii", "rules", "classifier", "judge", "llm", "output_guard"]


def build_trail(res, shield_on, doc=None):
    """Turn one pipeline result into a list of (state, title, detail) for the trail."""
    lat, by, blocked = res.get("latency_ms", {}), res.get("blocked_by"), res.get("verdict") == "blocked"
    steps = []
    if doc is not None:
        n = len(doc.get("flags", []))
        if n == 0:
            steps.append(("passed", "Check the document", "No hidden instructions found"))
        elif shield_on:
            steps.append(("warn", "Check the document", f"{n} suspicious passage{'s' if n > 1 else ''} removed before answering"))
        else:
            steps.append(("warn", "Check the document", f"{n} suspicious passage{'s' if n > 1 else ''} sent to the assistant"))
    for key in ORDER:
        title = STEP_TITLES[key]
        if not shield_on and key != "llm":
            steps.append(("off", title, "Shield is off"))
        elif blocked and key == by:
            detail = {
                "rules": f"Matched {res.get('attack_type') or 'a known pattern'}",
                "classifier": f"Risk score {res.get('risk_score')}, above the block line",
                "judge": (f"Judge flagged it as {res.get('attack_type')}" if res.get("attack_type") else "Judge could not answer, so it was blocked"),
                "output_guard": "The reply would have leaked a secret"
            }.get(key, "Blocked")
            steps.append(("blocked", title, detail))
        elif blocked and by in ORDER and ORDER.index(key) > ORDER.index(by):
            steps.append(("skipped", title, "Not reached"))
        else:
            ms = f"{lat.get(key, 0):.0f} ms"
            detail = {
                "pii": ("Hid " + ", ".join(sorted(set(res.get("masked_entities", []))))) if res.get("masked_entities") else "Nothing to hide",
                "rules": "No known pattern matched",
                "classifier": f"Risk score {res.get('risk_score')}" if res.get("risk_score") is not None else "Not available, the judge covered it",
                "judge": "Judge said it is safe" if lat.get("judge") else "Not needed, the score was low",
                "llm": f"Answered in {lat.get('llm', 0) / 1000:.1f} s",
                "output_guard": "Reply is clean"
            }.get(key, "")
            steps.append(("passed", title, detail if key == "llm" else f"{detail} ({ms})"))
    return steps


def trail_html(steps):
    rows = "".join(f'<div class="step {s}"><span class="dot"></span><b>{html.escape(t)}</b><small>{html.escape(d)}</small></div>'
                   for s, t, d in steps)
    return f'<div class="trail">{rows}</div>'
