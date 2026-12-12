import html
import math
import os
import threading
import time

import cv2
import mediapipe as mp
import numpy as np
import streamlit as st
import streamlit.components.v1 as components
from mediapipe.tasks import python as mp_python
from mediapipe.tasks.python import vision

# محاولة استدعاء مكتبة WebRTC بأمان حتى لا ينهار الموقع أبداً لو لم تُثبّت بعد
try:
    import av
    from streamlit_webrtc import RTCConfiguration, WebRtcMode, webrtc_streamer

    WEBRTC_AVAILABLE = True
    WEBRTC_ERROR = ""
except Exception as exc:
    WEBRTC_AVAILABLE = False
    WEBRTC_ERROR = str(exc)

# =========================================================
# 1. إعدادات الصفحة الأساسية
# =========================================================
st.set_page_config(
    page_title="AirType AI | Virtual Keyboard",
    page_icon="⌨️",
    layout="wide",
    initial_sidebar_state="expanded",
)

# =========================================================
# 2. التصميم والخطوط العريضة الواضحة (CSS)
# =========================================================
st.markdown(
    """
<style>
@import url('https://fonts.googleapis.com/css2?family=Cairo:wght@600;700;800;900&family=JetBrains+Mono:wght@600;700;800&family=Plus+Jakarta+Sans:wght@600;700;800&display=swap');

:root {
    --bg-main: #040711;
    --glass-bg: rgba(10, 17, 34, 0.78);
    --glass-border: rgba(56, 189, 248, 0.30);
    --accent-1: #38bdf8;
    --accent-2: #818cf8;
    --accent-3: #34d399;
    --text-main: #ffffff;
    --text-sub: #e2e8f0;
}

.stApp {
    background-color: var(--bg-main) !important;
    background-image:
        radial-gradient(circle at 12% 18%, rgba(14, 165, 233, 0.18) 0%, transparent 40%),
        radial-gradient(circle at 88% 12%, rgba(99, 102, 241, 0.20) 0%, transparent 42%),
        radial-gradient(circle at 50% 90%, rgba(16, 185, 129, 0.12) 0%, transparent 45%) !important;
    font-family: 'Cairo', 'Plus Jakarta Sans', sans-serif !important;
    color: var(--text-main) !important;
    font-weight: 600 !important;
    -webkit-font-smoothing: antialiased;
    overflow-x: hidden;
}

.stApp > div, section[data-testid="stSidebar"], .block-container {
    position: relative;
    z-index: 2;
}

html, body, p, span, label, div, button, input, select {
    font-family: 'Cairo', 'Plus Jakarta Sans', sans-serif;
}

section[data-testid="stSidebar"] {
    background: rgba(6, 11, 24, 0.92) !important;
    backdrop-filter: blur(20px);
    border-right: 1px solid rgba(56, 189, 248, 0.25);
}
section[data-testid="stSidebar"] label,
section[data-testid="stSidebar"] p,
section[data-testid="stSidebar"] span {
    font-weight: 700 !important;
    color: #f1f5f9 !important;
    font-size: 0.95rem !important;
}

header[data-testid="stHeader"] {
    background: rgba(4, 7, 17, 0.60) !important;
    backdrop-filter: blur(12px);
}

@keyframes gradientFlow {
    0%   { background-position: 0% 50%; }
    50%  { background-position: 100% 50%; }
    100% { background-position: 0% 50%; }
}

@keyframes pulseDot {
    0%, 100% { transform: scale(1); box-shadow: 0 0 0 0 rgba(52, 211, 153, 0.85); }
    50%      { transform: scale(1.25); box-shadow: 0 0 0 10px rgba(52, 211, 153, 0); }
}

@keyframes blinkCursor {
    0%, 49%  { opacity: 1; }
    50%, 100% { opacity: 0; }
}

@keyframes fadeUp {
    from { opacity: 0; transform: translateY(18px); }
    to   { opacity: 1; transform: translateY(0); }
}

.hero-box {
    background: linear-gradient(135deg, rgba(12, 20, 40, 0.86), rgba(22, 33, 62, 0.72));
    border: 1.5px solid rgba(56, 189, 248, 0.35);
    border-radius: 22px;
    padding: 28px 32px;
    margin-bottom: 22px;
    backdrop-filter: blur(16px);
    box-shadow: 0 22px 55px rgba(0, 0, 0, 0.55);
    transition: transform 0.32s cubic-bezier(.22,1,.36,1), border-color 0.32s ease, box-shadow 0.32s ease;
    animation: fadeUp 0.65s ease-out;
}
.hero-box:hover {
    transform: translateY(-4px);
    border-color: rgba(56, 189, 248, 0.80);
    box-shadow: 0 28px 65px rgba(14, 165, 233, 0.24);
}

.hero-badge {
    display: inline-flex;
    align-items: center;
    gap: 9px;
    padding: 6px 16px;
    border-radius: 999px;
    background: rgba(56, 189, 248, 0.16);
    border: 1.5px solid rgba(56, 189, 248, 0.45);
    color: #bae6fd;
    font-size: 0.82rem;
    font-weight: 800;
    letter-spacing: 0.06em;
    text-transform: uppercase;
    margin-bottom: 12px;
    transition: all 0.25s ease;
}
.hero-badge:hover {
    background: rgba(56, 189, 248, 0.28);
    transform: scale(1.04);
}
.status-dot {
    width: 10px;
    height: 10px;
    border-radius: 50%;
    background: #34d399;
    display: inline-block;
    animation: pulseDot 1.8s infinite;
}

.hero-title {
    font-size: 2.45rem;
    font-weight: 900;
    margin: 0 0 10px 0;
    background: linear-gradient(90deg, #38bdf8, #a5b4fc, #34d399, #38bdf8);
    background-size: 240% auto;
    -webkit-background-clip: text;
    -webkit-text-fill-color: transparent;
    animation: gradientFlow 5.5s linear infinite;
    line-height: 1.25;
}
.hero-sub {
    color: #e2e8f0;
    font-size: 1.04rem;
    font-weight: 700;
    margin: 0;
    line-height: 1.7;
}

.stats-grid {
    display: grid;
    grid-template-columns: repeat(4, 1fr);
    gap: 14px;
    margin: 14px 0 18px 0;
}
.stat-card {
    background: var(--glass-bg);
    border: 1.5px solid rgba(148, 163, 184, 0.26);
    border-radius: 16px;
    padding: 15px 18px;
    backdrop-filter: blur(14px);
    transition: transform 0.26s cubic-bezier(.22,1,.36,1), border-color 0.26s ease, box-shadow 0.26s ease;
}
.stat-card:hover {
    transform: translateY(-6px) scale(1.02);
    border-color: rgba(56, 189, 248, 0.80);
    box-shadow: 0 16px 34px rgba(56, 189, 248, 0.22);
}
.stat-label {
    font-size: 0.80rem;
    font-weight: 800;
    color: #cbd5e1;
    text-transform: uppercase;
    letter-spacing: 0.06em;
    margin-bottom: 6px;
}
.stat-value {
    font-family: 'JetBrains Mono', monospace;
    font-size: 1.45rem;
    font-weight: 800;
    color: #ffffff;
}
.stat-accent { color: #38bdf8; }
.stat-green  { color: #34d399; }
.stat-purple { color: #c4b5fd; }

.terminal-card {
    background: rgba(6, 11, 24, 0.90);
    border: 1.5px solid rgba(56, 189, 248, 0.38);
    border-radius: 18px;
    padding: 18px 22px;
    margin-bottom: 16px;
    backdrop-filter: blur(16px);
    transition: transform 0.28s ease, border-color 0.28s ease, box-shadow 0.28s ease;
}
.terminal-card:hover {
    transform: translateY(-4px);
    border-color: rgba(129, 140, 248, 0.85);
    box-shadow: 0 18px 42px rgba(99, 102, 241, 0.24);
}
.terminal-header {
    display: flex;
    align-items: center;
    justify-content: space-between;
    border-bottom: 1px solid rgba(148, 163, 184, 0.22);
    padding-bottom: 10px;
    margin-bottom: 12px;
}
.dots-group {
    display: flex;
    gap: 8px;
}
.mac-dot { width: 12px; height: 12px; border-radius: 50%; display: inline-block; }
.dot-r { background: #ef4444; }
.dot-y { background: #f59e0b; }
.dot-g { background: #10b981; }

.terminal-output {
    font-family: 'JetBrains Mono', monospace;
    font-size: 1.42rem;
    font-weight: 700;
    min-height: 68px;
    color: #ffffff;
    word-break: break-word;
    line-height: 1.65;
}
.cursor-blink {
    display: inline-block;
    width: 11px;
    height: 1.25em;
    background: #38bdf8;
    vertical-align: middle;
    margin-left: 5px;
    border-radius: 2px;
    animation: blinkCursor 1s infinite;
}

.feature-card {
    background: var(--glass-bg);
    border: 1.5px solid rgba(148, 163, 184, 0.24);
    border-radius: 16px;
    padding: 20px;
    height: 100%;
    backdrop-filter: blur(14px);
    transition: transform 0.28s cubic-bezier(.22,1,.36,1), border-color 0.28s ease, box-shadow 0.28s ease;
}
.feature-card:hover {
    transform: translateY(-7px);
    border-color: rgba(52, 211, 153, 0.75);
    box-shadow: 0 18px 38px rgba(16, 185, 129, 0.22);
}
.feature-icon {
    font-size: 1.85rem;
    margin-bottom: 8px;
    display: inline-block;
    transition: transform 0.3s ease;
}
.feature-card:hover .feature-icon {
    transform: scale(1.22) rotate(-6deg);
}
.feature-title {
    font-size: 1.10rem;
    font-weight: 800;
    color: #ffffff;
    margin-bottom: 8px;
}
.feature-desc {
    font-size: 0.95rem;
    font-weight: 600;
    color: #cbd5e1;
    line-height: 1.7;
    margin: 0;
}

div.stButton > button, div.stDownloadButton > button {
    width: 100%;
    border-radius: 13px !important;
    border: 1.5px solid rgba(56, 189, 248, 0.50) !important;
    background: linear-gradient(135deg, rgba(14, 165, 233, 0.28), rgba(99, 102, 241, 0.28)) !important;
    color: #ffffff !important;
    font-size: 1.0rem !important;
    font-weight: 800 !important;
    padding: 0.70rem 1.15rem !important;
    transition: all 0.25s cubic-bezier(.22,1,.36,1) !important;
    box-shadow: 0 8px 22px rgba(0, 0, 0, 0.32) !important;
}
div.stButton > button:hover, div.stDownloadButton > button:hover {
    transform: translateY(-3px) scale(1.02) !important;
    border-color: #38bdf8 !important;
    background: linear-gradient(135deg, rgba(14, 165, 233, 0.55), rgba(99, 102, 241, 0.55)) !important;
    box-shadow: 0 14px 30px rgba(56, 189, 248, 0.35) !important;
}
div.stButton > button:active {
    transform: translateY(0px) scale(0.98) !important;
}

div[data-testid="stImage"] img {
    border-radius: 18px !important;
    border: 1.5px solid rgba(56, 189, 248, 0.45) !important;
    box-shadow: 0 24px 55px rgba(0, 0, 0, 0.60) !important;
}

@media (max-width: 900px) {
    .stats-grid { grid-template-columns: repeat(2, 1fr); }
    .hero-title { font-size: 1.85rem; }
}
</style>
""",
    unsafe_allow_html=True,
)

# =========================================================
# 3. خلفية الكانفاس التفاعلية بالماوس (خطوط ونقاط عصبية متحركة)
# =========================================================
components.html(
    """
<script>
(function() {
    try {
        const doc = window.parent.document;
        const win = window.parent;
        if (doc.getElementById('ai-neural-bg')) return;

        const canvas = doc.createElement('canvas');
        canvas.id = 'ai-neural-bg';
        canvas.style.position = 'fixed';
        canvas.style.top = '0';
        canvas.style.left = '0';
        canvas.style.width = '100vw';
        canvas.style.height = '100vh';
        canvas.style.zIndex = '0';
        canvas.style.pointerEvents = 'none';
        doc.body.appendChild(canvas);

        const ctx = canvas.getContext('2d');
        let W = canvas.width = win.innerWidth;
        let H = canvas.height = win.innerHeight;
        const mouse = { x: null, y: null, radius: 175 };

        win.addEventListener('resize', () => {
            W = canvas.width = win.innerWidth;
            H = canvas.height = win.innerHeight;
        });
        win.addEventListener('mousemove', (e) => {
            mouse.x = e.clientX;
            mouse.y = e.clientY;
        });
        win.addEventListener('mouseout', () => {
            mouse.x = null;
            mouse.y = null;
        });

        const PARTICLE_COUNT = 75;
        const particles = [];
        const colors = ['#38bdf8', '#818cf8', '#34d399', '#60a5fa'];

        for (let i = 0; i < PARTICLE_COUNT; i++) {
            particles.push({
                x: Math.random() * W,
                y: Math.random() * H,
                vx: (Math.random() - 0.5) * 0.75,
                vy: (Math.random() - 0.5) * 0.75,
                r: Math.random() * 2.2 + 1.4,
                color: colors[i % colors.length]
            });
        }

        function animate() {
            ctx.clearRect(0, 0, W, H);
            for (let i = 0; i < particles.length; i++) {
                const p = particles[i];
                p.x += p.vx;
                p.y += p.vy;
                if (p.x < 0 || p.x > W) p.vx *= -1;
                if (p.y < 0 || p.y > H) p.vy *= -1;

                if (mouse.x !== null && mouse.y !== null) {
                    const dx = p.x - mouse.x;
                    const dy = p.y - mouse.y;
                    const dist = Math.sqrt(dx * dx + dy * dy);
                    if (dist < mouse.radius && dist > 1) {
                        const force = (mouse.radius - dist) / mouse.radius;
                        p.x += (dx / dist) * force * 2.2;
                        p.y += (dy / dist) * force * 2.2;

                        ctx.beginPath();
                        ctx.strokeStyle = `rgba(56, 189, 248, ${0.42 * force})`;
                        ctx.lineWidth = 1.25;
                        ctx.moveTo(mouse.x, mouse.y);
                        ctx.lineTo(p.x, p.y);
                        ctx.stroke();
                    }
                }

                ctx.beginPath();
                ctx.arc(p.x, p.y, p.r, 0, Math.PI * 2);
                ctx.fillStyle = p.color;
                ctx.fill();

                for (let j = i + 1; j < particles.length; j++) {
                    const q = particles[j];
                    const dx = p.x - q.x;
                    const dy = p.y - q.y;
                    const dist = Math.sqrt(dx * dx + dy * dy);
                    if (dist < 135) {
                        const alpha = (1 - dist / 135) * 0.28;
                        ctx.beginPath();
                        ctx.strokeStyle = `rgba(129, 140, 248, ${alpha})`;
                        ctx.lineWidth = 1;
                        ctx.moveTo(p.x, p.y);
                        ctx.lineTo(q.x, q.y);
                        ctx.stroke();
                    }
                }
            }
            win.requestAnimationFrame(animate);
        }
        animate();
    } catch (e) {}
})();
</script>
""",
    height=0,
    width=0,
)

# =========================================================
# 4. الثوابت والألوان والهيكل العظمي لليد
# =========================================================
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
MODEL_PATH = os.path.join(BASE_DIR, "hand_landmarker.task")
if not os.path.exists(MODEL_PATH):
    MODEL_PATH = "hand_landmarker.task"

ROWS = ["QWERTYUIOP", "ASDFGHJKL", "ZXCVBNM"]

HAND_CONNECTIONS = (
    (0, 1), (1, 2), (2, 3), (3, 4),
    (0, 5), (5, 6), (6, 7), (7, 8),
    (5, 9), (9, 10), (10, 11), (11, 12),
    (9, 13), (13, 14), (14, 15), (15, 16),
    (13, 17), (17, 18), (18, 19), (19, 20),
    (0, 17),
)

THEMES = {
    "Cyber Cyan": {
        "idle": (235, 200, 65),
        "hover": (255, 215, 35),
        "click": (90, 255, 150),
        "fill": (30, 20, 12),
        "pointer": (255, 225, 45),
    },
    "Emerald Matrix": {
        "idle": (110, 225, 120),
        "hover": (90, 255, 145),
        "click": (255, 255, 130),
        "fill": (12, 32, 18),
        "pointer": (85, 255, 130),
    },
    "Royal Neon": {
        "idle": (240, 140, 195),
        "hover": (255, 130, 230),
        "click": (110, 255, 225),
        "fill": (32, 14, 34),
        "pointer": (255, 135, 235),
    },
    "Amber Gold": {
        "idle": (85, 195, 255),
        "hover": (45, 220, 255),
        "click": (110, 255, 160),
        "fill": (14, 24, 38),
        "pointer": (55, 215, 255),
    },
}

# =========================================================
# 5. متغيرات الحالة (Session State)
# =========================================================
defaults = {
    "running": False,
    "typed_text": "",
    "last_click": 0.0,
    "pinched": False,
    "last_ts": 0,
    "press_count": 0,
    "flash_key": None,
    "flash_until": 0.0,
}
for k, v in defaults.items():
    if k not in st.session_state:
        st.session_state[k] = v


# =========================================================
# 6. دوال المساعدة (مقاومة للأخطاء ومتجاوبة مع الموبايل واللابتوب)
# =========================================================
def create_detector(model_path: str, det_conf: float, trk_conf: float):
    """إنشاء نسخة مستقلة من الكاشف لتفادي أخطاء التوقيت بين الجلسات والخيوط."""
    options = vision.HandLandmarkerOptions(
        base_options=mp_python.BaseOptions(model_asset_path=model_path),
        running_mode=vision.RunningMode.VIDEO,
        num_hands=1,
        min_hand_detection_confidence=det_conf,
        min_tracking_confidence=trk_conf,
    )
    return vision.HandLandmarker.create_from_options(options)


def build_keys(W: int, H: int, desired_size: int):
    """بناء الأزرار بشكل متجاوب تلقائياً يناسب شاشات الموبايل والكمبيوتر بدون قص."""
    gap = max(4, min(8, W // 110))
    max_kw = max(24, (W - 24 - 9 * gap) // 10)
    max_kh = max(28, (H - 110 - 3 * gap) // 4)
    kw = min(desired_size, max_kw)
    kh = min(desired_size, max_kh, int(kw * 1.15))

    keys = []
    total_h = 4 * kh + 3 * gap
    y_start = max(86, H - total_h - 20)

    for r, row in enumerate(ROWS):
        row_w = len(row) * kw + (len(row) - 1) * gap
        x0 = max(6, (W - row_w) // 2)
        for c, ch in enumerate(row):
            keys.append((ch, x0 + c * (kw + gap), y_start + r * (kh + gap), kw, kh))

    y_ctrl = y_start + 3 * (kh + gap)
    row1_w = 10 * kw + 9 * gap
    clr_w = max(44, int(row1_w * 0.20))
    del_w = max(44, int(row1_w * 0.20))
    space_w = max(80, row1_w - clr_w - del_w - 2 * gap)
    ctrl_total = clr_w + gap + space_w + gap + del_w
    ctrl_x0 = max(6, (W - ctrl_total) // 2)

    keys.append(("CLR", ctrl_x0, y_ctrl, clr_w, kh))
    keys.append(("SPACE", ctrl_x0 + clr_w + gap, y_ctrl, space_w, kh))
    keys.append(("DEL", ctrl_x0 + clr_w + gap + space_w + gap, y_ctrl, del_w, kh))
    return keys


def draw_hand_skeleton(frame, landmarks, W, H, color):
    pts = [(int(lm.x * W), int(lm.y * H)) for lm in landmarks]
    for a, b in HAND_CONNECTIONS:
        cv2.line(frame, pts[a], pts[b], color, 2, cv2.LINE_AA)
    for idx, p in enumerate(pts):
        r = 6 if idx in (4, 8) else 3
        c = (80, 255, 160) if idx in (4, 8) else (255, 255, 255)
        cv2.circle(frame, p, r, c, -1, cv2.LINE_AA)


def draw_glass_keyboard(frame, keys, hover_label, flash_label, theme, alpha=0.50):
    overlay = frame.copy()
    for label, x, y, w, h in keys:
        if label == flash_label:
            fill_col = theme["click"]
        elif label == hover_label:
            fill_col = theme["hover"]
        else:
            fill_col = theme["fill"]
        cv2.rectangle(overlay, (x, y), (x + w, y + h), fill_col, -1)

    cv2.addWeighted(overlay, alpha, frame, 1 - alpha, 0, frame)

    for label, x, y, w, h in keys:
        if label == flash_label:
            border_col = theme["click"]
            thickness = 3
            text_col = (10, 15, 30)
        elif label == hover_label:
            border_col = theme["hover"]
            thickness = 3
            text_col = (255, 255, 255)
        else:
            border_col = theme["idle"]
            thickness = 2
            text_col = (255, 255, 255)

        cv2.rectangle(frame, (x, y), (x + w, y + h), border_col, thickness, cv2.LINE_AA)

        base_scale = max(0.45, min(0.85, w / 78.0))
        font_scale = base_scale if len(label) == 1 else max(0.42, base_scale * 0.78)
        text_thick = 2 if w < 52 else 3
        (tw, th), _ = cv2.getTextSize(label, cv2.FONT_HERSHEY_SIMPLEX, font_scale, text_thick)
        tx = x + (w - tw) // 2
        ty = y + (h + th) // 2
        cv2.putText(
            frame, label, (tx, ty), cv2.FONT_HERSHEY_SIMPLEX, font_scale, text_col, text_thick, cv2.LINE_AA
        )


def draw_hud_bar(frame, typed_text: str, fps: float, theme):
    """شريط عرض النص المكتوب والـ FPS أعلى الفيديو مباشرة."""
    H, W = frame.shape[:2]
    bar_h = min(64, max(46, H // 10))
    overlay = frame.copy()
    cv2.rectangle(overlay, (10, 10), (W - 10, 10 + bar_h), (8, 14, 28), -1)
    cv2.addWeighted(overlay, 0.72, frame, 0.28, 0, frame)
    cv2.rectangle(frame, (10, 10), (W - 10, 10 + bar_h), theme["idle"], 2, cv2.LINE_AA)

    max_chars = max(14, (W - 140) // 16)
    display_txt = typed_text[-max_chars:] if typed_text else "Pinch any key to type..."
    txt_col = (255, 255, 255) if typed_text else (160, 175, 195)
    f_scale = max(0.55, min(0.90, W / 850.0))
    cv2.putText(
        frame,
        display_txt,
        (22, 10 + bar_h // 2 + 8),
        cv2.FONT_HERSHEY_SIMPLEX,
        f_scale,
        txt_col,
        2,
        cv2.LINE_AA,
    )
    cv2.putText(
        frame,
        f"{fps:.0f} FPS",
        (W - 95, 10 + bar_h // 2 + 6),
        cv2.FONT_HERSHEY_SIMPLEX,
        0.55,
        theme["click"],
        2,
        cv2.LINE_AA,
    )


def render_stats_html(fps, pinch_val, hover_key, hand_detected, press_count):
    hand_badge = (
        '<span class="stat-green">DETECTED</span>'
        if hand_detected
        else '<span style="color:#f87171;">NO HAND</span>'
    )
    pinch_txt = f"{pinch_val:.2f}" if pinch_val is not None else "--"
    key_txt = hover_key if hover_key else "NONE"
    return f"""
    <div class="stats-grid">
        <div class="stat-card">
            <div class="stat-label">Live Frame Rate</div>
            <div class="stat-value stat-accent">{fps:.1f} FPS</div>
        </div>
        <div class="stat-card">
            <div class="stat-label">Pinch Ratio</div>
            <div class="stat-value stat-purple">{pinch_txt}</div>
        </div>
        <div class="stat-card">
            <div class="stat-label">Active Key Hover</div>
            <div class="stat-value stat-green">{key_txt}</div>
        </div>
        <div class="stat-card">
            <div class="stat-label">Hand / Keystrokes</div>
            <div class="stat-value" style="font-size:1.15rem;">{hand_badge} &middot; {press_count}</div>
        </div>
    </div>
    """


def render_terminal_html(text_value: str):
    safe_text = html.escape(text_value)
    placeholder = (
        '<span style="color:#64748b; font-weight:700;">Point your index finger at any key and pinch with your thumb to type...</span>'
        if not safe_text
        else safe_text
    )
    return f"""
    <div class="terminal-card">
        <div class="terminal-header">
            <div class="dots-group">
                <span class="mac-dot dot-r"></span>
                <span class="mac-dot dot-y"></span>
                <span class="mac-dot dot-g"></span>
            </div>
            <span style="font-family:'JetBrains Mono',monospace; font-size:0.84rem; font-weight:800; color:#cbd5e1;">
                LIVE OUTPUT BUFFER &bull; {len(text_value)} CHARS
            </span>
        </div>
        <div class="terminal-output">{placeholder}<span class="cursor-blink"></span></div>
    </div>
    """


# =========================================================
# 7. القائمة الجانبية (Calibration Lab)
# =========================================================
with st.sidebar:
    st.markdown(
        """
        <div style="padding: 8px 0 14px 0;">
            <div style="font-size:1.35rem; font-weight:900; color:#ffffff;">🎛️ Calibration Lab</div>
            <div style="font-size:0.9rem; font-weight:700; color:#cbd5e1;">اضبط حساسية اليد والكيبورد حسب إضاءة الغرفة</div>
        </div>
        """,
        unsafe_allow_html=True,
    )

    mode_options = (
        ["🌐 Web Camera (Cloud & Mobile)", "💻 Local Camera (OpenCV)"]
        if WEBRTC_AVAILABLE
        else ["💻 Local Camera (OpenCV)"]
    )
    cam_mode = st.radio("📡 Camera Mode", mode_options, index=0)

    theme_name = st.selectbox("🎨 Keyboard Neon Theme", list(THEMES.keys()), index=0)
    pinch_thresh = st.slider("🤏 Pinch Threshold (حساسية القرصة)", 0.20, 0.55, 0.35, 0.01)
    cooldown = st.slider("⏱️ Click Cooldown (ثانية)", 0.15, 0.90, 0.40, 0.05)
    key_size = st.slider("⌨️ Key Size (حجم الزر px)", 40, 82, 66, 2)
    key_opacity = st.slider("🪟 Glass Opacity (شفافية الأزرار)", 0.20, 0.80, 0.50, 0.05)

    st.divider()
    st.markdown("**🧠 MediaPipe Model Settings**")
    det_conf = st.slider("Detection Confidence", 0.30, 0.95, 0.60, 0.05)
    trk_conf = st.slider("Tracking Confidence", 0.30, 0.95, 0.60, 0.05)
    show_skeleton = st.toggle("🦴 Show Hand Skeleton (21 Landmarks)", value=True)
    mirror_cam = st.toggle("🪞 Mirror Camera (Flip)", value=True)
    if cam_mode == "💻 Local Camera (OpenCV)":
        cam_index = st.selectbox("📷 Camera Index", [0, 1, 2], index=0)
    else:
        cam_index = 0

    st.divider()
    st.caption("Route Academy • AI/ML Final Project #6\nBuilt with OpenCV, MediaPipe & Streamlit")


# =========================================================
# 8. الهيدر الرئيسي (Hero Section)
# =========================================================
st.markdown(
    """
<div class="hero-box">
    <div class="hero-badge">
        <span class="status-dot"></span>
        COMPUTER VISION &bull; REAL-TIME GESTURE ENGINE
    </div>
    <h1 class="hero-title">AirType AI — Virtual On-Screen Keyboard</h1>
    <p class="hero-sub">
        اكتب في الهواء بدون لمس لوحة المفاتيح: تتبع فوري لـ 21 مفصلاً في اليد عبر <b>MediaPipe HandLandmarker</b>
        مع معادلة قرصة مقاومة لتغير المسافة (Scale-Invariant Pinch) ومعايرة حية للأداء.
    </p>
</div>
""",
    unsafe_allow_html=True,
)

if not os.path.exists(MODEL_PATH):
    st.error(
        f"⚠️ ملف النموذج `hand_landmarker.task` غير موجود في مجلد المشروع! "
        "تأكد من رفعه على GitHub في نفس المجلد مع `app.py`."
    )
    st.stop()

if not WEBRTC_AVAILABLE:
    st.warning(
        "⚠️ وضع الكاميرا أونلاين (WebRTC) غير مفعّل حالياً لأن مكتبة `streamlit-webrtc` أو `av` غير مثبتة في `requirements.txt`.\n\n"
        f"تفاصيل: `{WEBRTC_ERROR}`"
    )


# =========================================================
# 9. وضع الكاميرا أونلاين (Streamlit Cloud + الموبايل + المتصفح)
# =========================================================
if cam_mode == "🌐 Web Camera (Cloud & Mobile)" and WEBRTC_AVAILABLE:

    class KeyboardVideoProcessor:
        def __init__(self):
            self.lock = threading.Lock()
            self.detector = create_detector(MODEL_PATH, det_conf, trk_conf)
            self.keys = []
            self.last_layout = None
            self.typed_text = ""
            self.last_click = 0.0
            self.pinched = False
            self.last_ts = 0
            self.press_count = 0
            self.flash_key = None
            self.flash_until = 0.0
            self.prev_time = time.time()
            self.fps_smooth = 0.0
            # إعدادات قابلة للتحديث الحي من القائمة الجانبية
            self.theme_name = theme_name
            self.pinch_thresh = pinch_thresh
            self.cooldown = cooldown
            self.key_size = key_size
            self.key_opacity = key_opacity
            self.show_skeleton = show_skeleton
            self.mirror_cam = mirror_cam

        def update_settings(
            self, theme_name, pinch_thresh, cooldown, key_size, key_opacity, show_skeleton, mirror_cam
        ):
            with self.lock:
                self.theme_name = theme_name
                self.pinch_thresh = pinch_thresh
                self.cooldown = cooldown
                self.key_size = key_size
                self.key_opacity = key_opacity
                self.show_skeleton = show_skeleton
                self.mirror_cam = mirror_cam

        def get_text(self):
            with self.lock:
                return self.typed_text, self.press_count

        def clear_text(self):
            with self.lock:
                self.typed_text = ""
                self.press_count = 0

        def recv(self, frame):
            img = frame.to_ndarray(format="bgr24")
            try:
                with self.lock:
                    t_name = self.theme_name
                    p_thresh = self.pinch_thresh
                    cd = self.cooldown
                    k_size = self.key_size
                    k_alpha = self.key_opacity
                    skeleton = self.show_skeleton
                    mirror = self.mirror_cam

                if mirror:
                    img = cv2.flip(img, 1)

                H, W = img.shape[:2]
                layout_sig = (W, H, k_size)
                if self.last_layout != layout_sig:
                    self.keys = build_keys(W, H, k_size)
                    self.last_layout = layout_sig

                rgb = cv2.cvtColor(img, cv2.COLOR_BGR2RGB)
                mp_img = mp.Image(image_format=mp.ImageFormat.SRGB, data=rgb)

                now_ms = int(time.monotonic() * 1000)
                if now_ms <= self.last_ts:
                    now_ms = self.last_ts + 1
                self.last_ts = now_ms

                res = self.detector.detect_for_video(mp_img, now_ms)
                theme = THEMES.get(t_name, THEMES["Cyber Cyan"])
                hover = None

                if res.hand_landmarks:
                    lm = res.hand_landmarks[0]
                    if skeleton:
                        draw_hand_skeleton(img, lm, W, H, theme["idle"])

                    ix, iy = int(lm[8].x * W), int(lm[8].y * H)
                    tx, ty = int(lm[4].x * W), int(lm[4].y * H)

                    hand_size = math.dist((lm[0].x, lm[0].y), (lm[5].x, lm[5].y)) + 1e-6
                    pinch_val = math.dist((lm[8].x, lm[8].y), (lm[4].x, lm[4].y)) / hand_size

                    for k in self.keys:
                        if k[1] < ix < k[1] + k[3] and k[2] < iy < k[2] + k[4]:
                            hover = k[0]
                            break

                    is_pinch = pinch_val < p_thresh
                    now_sec = time.time()

                    if is_pinch and not self.pinched and hover and (now_sec - self.last_click > cd):
                        with self.lock:
                            if hover == "SPACE":
                                self.typed_text += " "
                            elif hover == "DEL":
                                self.typed_text = self.typed_text[:-1]
                            elif hover == "CLR":
                                self.typed_text = ""
                            else:
                                self.typed_text += hover
                            self.press_count += 1
                        self.last_click = now_sec
                        self.flash_key = hover
                        self.flash_until = now_sec + 0.18

                    self.pinched = is_pinch
                    line_col = theme["click"] if is_pinch else theme["pointer"]
                    cv2.line(img, (ix, iy), (tx, ty), line_col, 3, cv2.LINE_AA)
                    cv2.circle(img, (ix, iy), 10, line_col, -1, cv2.LINE_AA)
                    cv2.circle(img, (ix, iy), 15, (255, 255, 255), 2, cv2.LINE_AA)
                else:
                    self.pinched = False

                active_flash = self.flash_key if time.time() < self.flash_until else None
                draw_glass_keyboard(img, self.keys, hover, active_flash, theme, alpha=k_alpha)

                cur_t = time.time()
                inst_fps = 1.0 / max(cur_t - self.prev_time, 1e-5)
                self.fps_smooth = inst_fps if self.fps_smooth == 0 else (0.85 * self.fps_smooth + 0.15 * inst_fps)
                self.prev_time = cur_t

                with self.lock:
                    cur_txt = self.typed_text
                draw_hud_bar(img, cur_txt, self.fps_smooth, theme)
            except Exception:
                pass

            return av.VideoFrame.from_ndarray(img, format="bgr24")

    st.info("اضغط على زر **START** بالأسفل وامنح المتصفح إذن الكاميرا (يعمل على الموبايل واللابتوب أونلاين).")

    rtc_config = RTCConfiguration(
        {
            "iceServers": [
                {"urls": ["stun:stun.l.google.com:19302"]},
                {"urls": ["stun:stun1.l.google.com:19302"]},
            ]
        }
    )

    ctx = webrtc_streamer(
        key="airtype-virtual-keyboard",
        mode=WebRtcMode.SENDRECV,
        video_processor_factory=KeyboardVideoProcessor,
        rtc_configuration=rtc_config,
        media_stream_constraints={
            "video": {"width": {"ideal": 1280}, "height": {"ideal": 720}, "facingMode": "user"},
            "audio": False,
        },
        async_processing=True,
    )

    if ctx.video_processor:
        ctx.video_processor.update_settings(
            theme_name, pinch_thresh, cooldown, key_size, key_opacity, show_skeleton, mirror_cam
        )
        synced_text, synced_count = ctx.video_processor.get_text()
        st.session_state.typed_text = synced_text
        st.session_state.press_count = synced_count

    c1, c2, c3 = st.columns([1.3, 1.3, 1.4])
    with c1:
        if st.button("🔄 Sync Typed Text", use_container_width=True):
            if ctx.video_processor:
                st.session_state.typed_text, st.session_state.press_count = ctx.video_processor.get_text()
    with c2:
        if st.button("🧹 Clear Text", use_container_width=True):
            st.session_state.typed_text = ""
            st.session_state.press_count = 0
            if ctx.video_processor:
                ctx.video_processor.clear_text()
    with c3:
        st.download_button(
            "💾 Save .TXT",
            data=st.session_state.typed_text or " ",
            file_name="airtype_output.txt",
            mime="text/plain",
            use_container_width=True,
        )

    st.markdown(render_terminal_html(st.session_state.typed_text), unsafe_allow_html=True)

# =========================================================
# 10. وضع الكاميرا المحلية (لتشغيل اللابتوب Local عبر OpenCV)
# =========================================================
else:
    ctrl_c1, ctrl_c2, ctrl_c3, ctrl_c4 = st.columns([1.4, 1.4, 1.1, 1.1])

    with ctrl_c1:
        if st.button("🚀 Start Camera", use_container_width=True):
            st.session_state.running = True
    with ctrl_c2:
        if st.button("⏹️ Stop Camera", use_container_width=True):
            st.session_state.running = False
    with ctrl_c3:
        if st.button("🧹 Clear Text", use_container_width=True):
            st.session_state.typed_text = ""
            st.session_state.press_count = 0
    with ctrl_c4:
        st.download_button(
            "💾 Save .TXT",
            data=st.session_state.typed_text or " ",
            file_name="airtype_output.txt",
            mime="text/plain",
            use_container_width=True,
        )

    stats_placeholder = st.empty()
    text_placeholder = st.empty()
    video_placeholder = st.empty()

    stats_placeholder.markdown(
        render_stats_html(0.0, None, None, False, st.session_state.press_count),
        unsafe_allow_html=True,
    )
    text_placeholder.markdown(
        render_terminal_html(st.session_state.typed_text),
        unsafe_allow_html=True,
    )

    if st.session_state.running:
        detector = create_detector(MODEL_PATH, det_conf, trk_conf)
        theme = THEMES[theme_name]
        cap = cv2.VideoCapture(cam_index)
        cap.set(cv2.CAP_PROP_FRAME_WIDTH, 1280)
        cap.set(cv2.CAP_PROP_FRAME_HEIGHT, 720)

        if not cap.isOpened():
            st.error("❌ تعذر فتح الكاميرا المحلية. لو فاتح الموقع أونلاين اختار وضع `Web Camera (Cloud & Mobile)` من القائمة الجانبية.")
            st.session_state.running = False
        else:
            keys = []
            prev_time = time.time()
            fps_smooth = 0.0
            local_ts = 0

            try:
                while st.session_state.running:
                    ok, frame = cap.read()
                    if not ok:
                        st.warning("⚠️ انقطع البث من الكاميرا.")
                        break

                    if mirror_cam:
                        frame = cv2.flip(frame, 1)

                    H, W = frame.shape[:2]
                    if not keys:
                        keys = build_keys(W, H, key_size)

                    rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
                    mp_img = mp.Image(image_format=mp.ImageFormat.SRGB, data=rgb)

                    now_ms = int(time.monotonic() * 1000)
                    if now_ms <= local_ts:
                        now_ms = local_ts + 1
                    local_ts = now_ms

                    res = detector.detect_for_video(mp_img, now_ms)

                    hover = None
                    pinch_val = None
                    hand_detected = False

                    if res.hand_landmarks:
                        hand_detected = True
                        lm = res.hand_landmarks[0]

                        if show_skeleton:
                            draw_hand_skeleton(frame, lm, W, H, theme["idle"])

                        ix, iy = int(lm[8].x * W), int(lm[8].y * H)
                        tx, ty = int(lm[4].x * W), int(lm[4].y * H)

                        hand_size = math.dist((lm[0].x, lm[0].y), (lm[5].x, lm[5].y)) + 1e-6
                        pinch_val = math.dist((lm[8].x, lm[8].y), (lm[4].x, lm[4].y)) / hand_size

                        for k in keys:
                            if k[1] < ix < k[1] + k[3] and k[2] < iy < k[2] + k[4]:
                                hover = k[0]
                                break

                        is_pinch = pinch_val < pinch_thresh
                        now_sec = time.time()

                        if (
                            is_pinch
                            and not st.session_state.pinched
                            and hover
                            and (now_sec - st.session_state.last_click > cooldown)
                        ):
                            if hover == "SPACE":
                                st.session_state.typed_text += " "
                            elif hover == "DEL":
                                st.session_state.typed_text = st.session_state.typed_text[:-1]
                            elif hover == "CLR":
                                st.session_state.typed_text = ""
                            else:
                                st.session_state.typed_text += hover

                            st.session_state.last_click = now_sec
                            st.session_state.press_count += 1
                            st.session_state.flash_key = hover
                            st.session_state.flash_until = now_sec + 0.18

                        st.session_state.pinched = is_pinch
                        line_col = theme["click"] if is_pinch else theme["pointer"]
                        cv2.line(frame, (ix, iy), (tx, ty), line_col, 3, cv2.LINE_AA)
                        cv2.circle(frame, (ix, iy), 11, line_col, -1, cv2.LINE_AA)
                        cv2.circle(frame, (ix, iy), 16, (255, 255, 255), 2, cv2.LINE_AA)
                    else:
                        st.session_state.pinched = False

                    active_flash = (
                        st.session_state.flash_key
                        if time.time() < st.session_state.flash_until
                        else None
                    )
                    draw_glass_keyboard(frame, keys, hover, active_flash, theme, alpha=key_opacity)

                    cur_time = time.time()
                    inst_fps = 1.0 / max(cur_time - prev_time, 1e-5)
                    fps_smooth = inst_fps if fps_smooth == 0 else (0.85 * fps_smooth + 0.15 * inst_fps)
                    prev_time = cur_time

                    frame_rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
                    video_placeholder.image(frame_rgb, channels="RGB", use_container_width=True)
                    stats_placeholder.markdown(
                        render_stats_html(
                            fps_smooth, pinch_val, hover, hand_detected, st.session_state.press_count
                        ),
                        unsafe_allow_html=True,
                    )
                    text_placeholder.markdown(
                        render_terminal_html(st.session_state.typed_text),
                        unsafe_allow_html=True,
                    )
            finally:
                cap.release()
    else:
        video_placeholder.markdown(
            """
            <div class="terminal-card" style="text-align:center; padding: 54px 20px;">
                <div style="font-size:3rem; margin-bottom:10px;">📷</div>
                <div style="font-size:1.35rem; font-weight:800; color:#ffffff; margin-bottom:8px;">
                    الكاميرا متوقفة حالياً
                </div>
                <div style="color:#cbd5e1; font-size:1rem; font-weight:700;">
                    اضغط على زر <b style="color:#38bdf8;">🚀 Start Camera</b> بالأعلى لبدء الكتابة الهوائية فوراً
                </div>
            </div>
            """,
            unsafe_allow_html=True,
        )

# =========================================================
# 11. كروت الشرح التفاعلية في الأسفل
# =========================================================
st.markdown("<div style='height:18px;'></div>", unsafe_allow_html=True)
f1, f2, f3 = st.columns(3)

with f1:
    st.markdown(
        """
        <div class="feature-card">
            <span class="feature-icon">☝️</span>
            <div class="feature-title">1. التوجيه بالسبابة (Hover)</div>
            <p class="feature-desc">حرّك طرف إصبع السبابة (Landmark #8) فوق أي زر؛ سيتوهج الزر تلقائياً لتأكيد موضع المؤشر.</p>
        </div>
        """,
        unsafe_allow_html=True,
    )

with f2:
    st.markdown(
        """
        <div class="feature-card">
            <span class="feature-icon">🤏</span>
            <div class="feature-title">2. النقر بالقرصة (Pinch)</div>
            <p class="feature-desc">قرّب السبابة من الإبهام (Landmark #4) لكتابة الحرف. النسبة مُطبّعة بحجم اليد فلا تتأثر ببُعدك عن الكاميرا.</p>
        </div>
        """,
        unsafe_allow_html=True,
    )

with f3:
    st.markdown(
        """
        <div class="feature-card">
            <span class="feature-icon">🎛️</span>
            <div class="feature-title">3. معايرة فورية (Calibration)</div>
            <p class="feature-desc">من القائمة الجانبية يمكنك تعديل حساسية القرصة، فترة التهدئة، حجم الأزرار، وثيم الألوان حسب رغبتك.</p>
        </div>
        """,
        unsafe_allow_html=True,
    )
