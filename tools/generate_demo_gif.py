"""Generate an animated README demo GIF for GPT AI Assistant showing LINE chat workflows.

Renders a deterministic LINE-style conversation preview in headless Playwright
(zero external network calls, zero real user data).
"""

from __future__ import annotations

import io
from pathlib import Path

from PIL import Image
from playwright.sync_api import sync_playwright

ROOT = Path(__file__).resolve().parent.parent
OUTPUT = ROOT / "docs" / "screenshots" / "demo.gif"

HTML_TEMPLATE = """<!DOCTYPE html>
<html lang="zh-TW">
<head>
<meta charset="UTF-8" />
<style>
  * { box-sizing: border-box; font-family: "Segoe UI", "Microsoft JhengHei", sans-serif; }
  body { margin: 0; background: #0f172a; display: flex; align-items: center; justify-content: center; height: 100vh; }
  .shell { width: 880px; height: 560px; background: #1e293b; border-radius: 18px; overflow: hidden; box-shadow: 0 24px 60px rgba(0,0,0,.45); display: flex; flex-direction: column; border: 1px solid #334155; }
  .header { background: #06c755; color: #fff; padding: 14px 20px; display: flex; justify-content: space-between; align-items: center; }
  .header .title { font-size: 18px; font-weight: 700; }
  .header .sub { font-size: 12px; opacity: .92; }
  .chat { flex: 1; padding: 20px 24px; background: #7494c0; display: flex; flex-direction: column; gap: 14px; overflow: hidden; }
  .row { display: flex; gap: 10px; align-items: flex-end; }
  .row.user { justify-content: flex-end; }
  .avatar { width: 36px; height: 36px; border-radius: 50%; background: #0f172a; color: #38bdf8; display: flex; align-items: center; justify-content: center; font-weight: 700; font-size: 14px; flex-shrink: 0; }
  .bubble { max-width: 68%; padding: 11px 15px; border-radius: 16px; font-size: 14px; line-height: 1.5; white-space: pre-line; box-shadow: 0 2px 6px rgba(0,0,0,.12); }
  .user .bubble { background: #8de055; color: #0f172a; border-bottom-right-radius: 4px; }
  .bot .bubble { background: #ffffff; color: #0f172a; border-bottom-left-radius: 4px; }
  .card { background: #ffffff; border-radius: 14px; padding: 14px 16px; width: 340px; box-shadow: 0 4px 12px rgba(0,0,0,.14); color: #0f172a; }
  .card .ctitle { font-weight: 700; font-size: 15px; color: #0369a1; margin-bottom: 6px; }
  .card .meta { font-size: 13px; color: #334155; line-height: 1.55; }
  .card .actions { display: flex; gap: 8px; margin-top: 10px; }
  .btn { flex: 1; text-align: center; padding: 6px 10px; border-radius: 8px; font-size: 12px; font-weight: 600; }
  .btn.ok { background: #06c755; color: #fff; }
  .btn.cancel { background: #e2e8f0; color: #334155; }
  .footer { background: #0f172a; color: #94a3b8; padding: 10px 20px; font-size: 12px; display: flex; justify-content: space-between; }
  .tag { background: #1e293b; color: #38bdf8; padding: 2px 8px; border-radius: 999px; font-size: 11px; }
</style>
</head>
<body>
  <div class="shell">
    <div class="header">
      <div>
        <div class="title">GPT AI Assistant (LINE)</div>
        <div class="sub">Self-hosted · Durable Queue · Calendar / Tasks / Weather / Search</div>
      </div>
      <div class="tag" id="stepTag">Step 1/4</div>
    </div>
    <div class="chat" id="chat"></div>
    <div class="footer">
      <span>Your own LINE · OpenAI · Supabase credentials</span>
      <span>github.com/SanHsien/gpt-ai-assistant</span>
    </div>
  </div>
</body>
</html>
"""

STEPS = [
    (
        "1/4 · Natural-language schedule",
        """
        <div class="row user"><div class="bubble">明天下午三點牙醫回診</div></div>
        <div class="row bot"><div class="avatar">AI</div>
          <div class="card">
            <div class="ctitle">📅 行程草稿確認 / Event Draft</div>
            <div class="meta">標題：牙醫回診<br/>時間：明天 15:00 – 16:00 (Asia/Taipei)<br/>同步：Supabase + Google Calendar</div>
            <div class="actions"><div class="btn ok">✓ 確認建立</div><div class="btn cancel">修改</div></div>
          </div>
        </div>
        """,
        2800,
    ),
    (
        "2/4 · Tasks & Reminders",
        """
        <div class="row user"><div class="bubble">明天下午三點牙醫回診</div></div>
        <div class="row bot"><div class="avatar">AI</div><div class="bubble">✅ 已建立行程「牙醫回診」，並設定開始前 30 分鐘 LINE 提醒。</div></div>
        <div class="row user"><div class="bubble">新增任務 重要 明天交報告 #工作</div></div>
        <div class="row bot"><div class="avatar">AI</div><div class="bubble">📌 已加入待辦：[高優先] 交報告
期限：明天 · 標籤：#工作 · 已同步 Google Tasks</div></div>
        """,
        2800,
    ),
    (
        "3/4 · Live Weather (Open-Meteo)",
        """
        <div class="row user"><div class="bubble">新增任務 重要 明天交報告 #工作</div></div>
        <div class="row bot"><div class="avatar">AI</div><div class="bubble">📌 已加入待辦：[高優先] 交報告（#工作）</div></div>
        <div class="row user"><div class="bubble">天氣 台北</div></div>
        <div class="row bot"><div class="avatar">AI</div><div class="bubble">🌤️ 台北目前 23°C（多雲時晴）
今日預報：20°C – 26°C · 降雨機率 20%
來源：Open-Meteo（免額外天氣 API Key）</div></div>
        """,
        2800,
    ),
    (
        "4/4 · Search with Sources & Voice",
        """
        <div class="row user"><div class="bubble">🎤 [語音訊息 0:06] 幫我查這週 OpenAI 重要更新</div></div>
        <div class="row bot"><div class="avatar">AI</div><div class="bubble">🎙️ 轉錄：「幫我查這週 OpenAI 重要更新」
🔎 已透過 SerpAPI 彙整 3 則最新公告並附上來源連結。
⚡ Durable Queue Checkpoint 已完成，不重複計費。</div></div>
        """,
        3000,
    ),
]


def _png_to_pil(raw: bytes) -> Image.Image:
    return Image.open(io.BytesIO(raw)).convert("RGB")


def generate(output_path: Path = OUTPUT) -> Path:
    frames: list[Image.Image] = []
    durations: list[int] = []
    with sync_playwright() as p:
        browser = p.chromium.launch(headless=True)
        page = browser.new_page(viewport={"width": 920, "height": 600})
        page.set_content(HTML_TEMPLATE)
        for tag, html, ms in STEPS:
            page.evaluate(
                "([t, h]) => { document.getElementById('stepTag').textContent = t; document.getElementById('chat').innerHTML = h; }",
                [tag, html],
            )
            page.wait_for_timeout(150)
            frames.append(_png_to_pil(page.screenshot(type="png")))
            durations.append(ms)
        browser.close()

    output_path.parent.mkdir(parents=True, exist_ok=True)
    pal_frames = [f.quantize(colors=128, method=Image.Quantize.MEDIANCUT) for f in frames]
    pal_frames[0].save(
        output_path,
        save_all=True,
        append_images=pal_frames[1:],
        duration=durations,
        loop=0,
        optimize=True,
    )
    print(f"Wrote {output_path} ({output_path.stat().st_size // 1024} KB, {len(frames)} frames, {sum(durations)/1000:.1f}s)")
    return output_path


if __name__ == "__main__":
    generate()
