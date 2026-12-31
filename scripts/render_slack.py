#!/usr/bin/env python3
"""SAMPLE DATA. Illustrative scenario, not a real client.

Render the Slack handoff and gate messages locally (no Slack account needed).
Reads the Block Kit templates in slack/templates/, fills them from the current
demo run, and writes slack/rendered/slack-messages.html plus the filled JSON.

  python3 scripts/render_slack.py
"""
import html
import json
import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)
from mock import trails  # noqa: E402

OUT = os.path.join(ROOT, "slack", "rendered")


def mrkdwn(text):
    t = html.escape(text)
    parts = t.split("*")
    if len(parts) > 2:
        t = "".join(p if i % 2 == 0 else f"<b>{p}</b>" for i, p in enumerate(parts))
    return t.replace("\n", "<br>")


def block_html(b):
    if b["type"] == "header":
        return f'<div class="hdr">{html.escape(b["text"]["text"])}</div>'
    if b["type"] == "context":
        return '<div class="ctx">' + " ".join(mrkdwn(e["text"]) for e in b["elements"]) + "</div>"
    if b["type"] == "section":
        if "fields" in b:
            return '<div class="fields">' + "".join(f'<div>{mrkdwn(f["text"])}</div>' for f in b["fields"]) + "</div>"
        return f'<div class="sec">{mrkdwn(b["text"]["text"])}</div>'
    if b["type"] == "actions":
        btns = "".join(f'<span class="btn {e.get("style", "")}">{html.escape(e["text"]["text"])}</span>' for e in b["elements"])
        return f'<div class="acts">{btns}</div>'
    return ""


def message_html(m):
    p = m["payload"]
    who = html.escape(m["actor"])
    body = "".join(block_html(b) for b in p["blocks"]) if p else "<i>template missing</i>"
    return (f'<div class="msg"><div class="meta"><span class="who">{who}</span> '
            f'<span class="time">{html.escape(m["sample_timestamp"])} (sample time)</span> '
            f'<span class="src">audit {html.escape(m["source_event"])}</span></div>{body}</div>')


CSS = """
body{font-family:-apple-system,'Segoe UI',Helvetica,Arial,sans-serif;background:#f8f8f8;margin:0;color:#1d1c1d}
.banner{background:#222;color:#fff;padding:8px 20px;font-weight:600}
.wrap{max-width:980px;margin:0 auto;padding:16px}
.chan{font-weight:700;font-size:20px;margin:8px 0 12px}
.msg{background:#fff;border:1px solid #ddd;border-radius:8px;padding:12px 16px;margin:0 0 14px}
.meta{font-size:14px;color:#616061;margin-bottom:6px}.who{font-weight:700;color:#1d1c1d;font-size:16px;margin-right:8px}
.hdr{font-size:19px;font-weight:700;margin:4px 0}.sec{margin:6px 0}
.fields{display:grid;grid-template-columns:1fr 1fr;gap:8px 18px;margin:8px 0}
.ctx{font-size:13px;color:#616061;margin:4px 0}
.acts{margin:8px 0}.btn{display:inline-block;border:1px solid #bbb;border-radius:4px;padding:6px 12px;margin-right:8px;font-weight:600}
.btn.primary{background:#007a5a;color:#fff;border-color:#007a5a}.btn.danger{color:#e01e5a;border-color:#e01e5a}
.note{color:#555;font-size:14px}
"""


def render_page(messages, title="Slack handoffs and approvals (local rendering)"):
    return (f'<!doctype html><html><head><meta charset="utf-8"><title>{html.escape(title)}</title><style>{CSS}</style></head><body>'
            f'<div class="banner">SAMPLE DATA. Illustrative scenario, not a real client.</div><div class="wrap">'
            f'<div class="chan"># delivery-approvals</div>'
            f'<p class="note">LOCAL FALLBACK: local rendering of the Block Kit templates, not live Slack. Nothing was posted to Slack.</p>'
            + "".join(message_html(m) for m in messages) + "</div></body></html>")


def main():
    os.makedirs(OUT, exist_ok=True)
    msgs = trails.slack_messages()
    for m in msgs:
        if m["payload"]:
            with open(os.path.join(OUT, f'{m["source_event"]}-{os.path.basename(m["template"])}'), "w", encoding="utf-8") as f:
                json.dump(m["payload"], f, indent=2, ensure_ascii=False)
    with open(os.path.join(OUT, "slack-messages.html"), "w", encoding="utf-8") as f:
        f.write(render_page(msgs))
    print(f"Rendered {len(msgs)} Slack messages to slack/rendered/slack-messages.html")


if __name__ == "__main__":
    main()
