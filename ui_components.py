"""
ui_components.py - 可复用的 UI 组件（音频控制、立绘渲染、线索通知等）
"""

import os
import html
import uuid
import base64

import streamlit as st

from config import BASE_DIR
from data import CHARACTERS


# ============================================================
# 资源加载（带缓存）
# ============================================================
@st.cache_data(show_spinner=False)
def _load_audio_b64(audio_path: str) -> str:
    with open(audio_path, "rb") as f:
        return base64.b64encode(f.read()).decode("ascii")


@st.cache_data(show_spinner=False)
def _load_image_data_uri(img_path: str) -> str:
    with open(img_path, "rb") as f:
        data = base64.b64encode(f.read()).decode("ascii")
    return f"data:image/png;base64,{data}"


# ============================================================
# 立绘相关
# ============================================================
def get_character_portrait(npc_id: str, assistant_text: str) -> str:
    """根据当前回复内容选择角色立绘路径。"""
    if npc_id == "npc5":
        portrait = "小林_正常.png"
        if any(k in assistant_text for k in ["威胁", "害怕", "消失", "哭", "怕"]):
            portrait = "小林_心虚.png"
        elif any(k in assistant_text for k in ["通风口", "看见", "出来", "主控室"]):
            portrait = "小林_对话.png"
        img_path = os.path.join(BASE_DIR, "persona", "小林", portrait)
        return img_path if os.path.exists(img_path) else ""
    elif npc_id == "npc2":
        portrait = "雷诺_立绘.png"
        img_path = os.path.join(BASE_DIR, "persona", "雷诺", portrait)
        return img_path if os.path.exists(img_path) else ""
    elif npc_id == "npc3":
        portrait = "苏珊_立绘.png"
        img_path = os.path.join(BASE_DIR, "persona", "苏珊", portrait)
        return img_path if os.path.exists(img_path) else ""
    elif npc_id == "npc4":
        portrait = "陈工_立绘.png"
        img_path = os.path.join(BASE_DIR, "persona", "陈工", portrait)
        return img_path if os.path.exists(img_path) else ""
    elif npc_id == "npc1":
        portrait = "艾娃_立绘.png"
        img_path = os.path.join(BASE_DIR, "persona", "艾娃", portrait)
        return img_path if os.path.exists(img_path) else ""
    else:
        return ""


def get_persona_portrait(npc_id: str, assistant_text: str) -> str:
    """根据角色与内容选择立绘路径（persona 目录）。"""
    npc = CHARACTERS.get(npc_id)
    if not npc:
        return ""
    name = npc.get("name", "")
    if not name:
        return ""

    base_dir = os.path.join(BASE_DIR, "persona", name)

    if name == "小林":
        portrait = "小林_正常.png"
        if any(k in assistant_text for k in ["威胁", "害怕", "消失", "哭", "怕"]):
            portrait = "小林_心虚.png"
        elif any(k in assistant_text for k in ["通风口", "看见", "出来", "主控室"]):
            portrait = "小林_对话.png"
        img_path = os.path.join(base_dir, portrait)
    else:
        img_path = os.path.join(base_dir, f"{name}_立绘.png")

    return img_path if os.path.exists(img_path) else ""


def render_portrait_message(npc: dict, text: str, portrait_path: str):
    """使用自定义气泡渲染带立绘的助手消息（无默认头像）。"""
    safe_text = html.escape(text).replace("\n", "<br>")
    data_uri = _load_image_data_uri(portrait_path)
    st.markdown(
        f"""
        <div class="portrait-bubble">
            <div class="portrait-left">
                <img src="{data_uri}" alt="portrait">
            </div>
            <div class="portrait-right">
                <div class="portrait-name">{npc['icon']} {npc['name']}</div>
                <div class="portrait-text">{safe_text}</div>
            </div>
        </div>
        """,
        unsafe_allow_html=True,
    )


# ============================================================
# 背景音效控制
# ============================================================
def render_audio_control():
    """渲染音效控制（使用 streamlit components 确保 JS 正常执行）"""
    import streamlit.components.v1 as components
    
    audio_path = os.path.join(BASE_DIR, "music.mp3")
    if not os.path.exists(audio_path):
        return

    audio_b64 = _load_audio_b64(audio_path)
    
    audio_html = f"""
    <!DOCTYPE html>
    <html>
    <head>
        <style>
            body {{
                margin: 0;
                padding: 0;
                background: transparent;
                overflow: hidden;
            }}
            .audio-control-container {{
                position: fixed;
                bottom: 20px;
                right: 20px;
                z-index: 9999;
                display: flex;
                align-items: center;
                gap: 10px;
                background-color: #161b22;
                border: 1px solid #30363d;
                border-radius: 25px;
                padding: 8px 16px;
                box-shadow: 0 4px 12px rgba(0, 0, 0, 0.3);
                font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, sans-serif;
            }}
            .audio-btn {{
                background: none;
                border: none;
                color: #58a6ff;
                cursor: pointer;
                font-size: 20px;
                padding: 0;
                display: flex;
                align-items: center;
                justify-content: center;
            }}
            .audio-btn:hover {{
                color: #79c0ff;
            }}
            .audio-label {{
                color: #8b949e;
                font-size: 12px;
            }}
        </style>
    </head>
    <body>
        <div class="audio-control-container">
            <span class="audio-label">🎵 背景音乐</span>
            <button class="audio-btn" id="bgm-toggle">
                <span id="bgm-icon">🔇</span>
            </button>
        </div>
        <audio id="bgm-audio" loop preload="auto">
            <source src="data:audio/mp3;base64,{audio_b64}" type="audio/mp3">
        </audio>
        <script>
            (function() {{
                var audio = document.getElementById('bgm-audio');
                var icon = document.getElementById('bgm-icon');
                var btn = document.getElementById('bgm-toggle');
                
                try {{
                    var savedPlaying = localStorage.getItem('bgm_playing') === 'true';
                    var savedTime = parseFloat(localStorage.getItem('bgm_time') || '0');
                    
                    if (savedTime > 0 && !isNaN(savedTime)) {{
                        audio.currentTime = savedTime;
                    }}
                    
                    if (savedPlaying) {{
                        audio.play().then(function() {{
                            icon.textContent = '🔊';
                        }}).catch(function(e) {{
                            console.log('自动播放被阻止');
                        }});
                    }}
                }} catch(e) {{
                    console.log('读取存储失败', e);
                }}
                
                setInterval(function() {{
                    if (!audio.paused) {{
                        try {{
                            localStorage.setItem('bgm_time', audio.currentTime);
                        }} catch(e) {{}}
                    }}
                }}, 1000);
                
                btn.addEventListener('click', function() {{
                    if (audio.paused) {{
                        audio.play().then(function() {{
                            icon.textContent = '🔊';
                            try {{
                                localStorage.setItem('bgm_playing', 'true');
                            }} catch(e) {{}}
                        }}).catch(function(e) {{
                            console.log('播放失败', e);
                        }});
                    }} else {{
                        audio.pause();
                        icon.textContent = '🔇';
                        try {{
                            localStorage.setItem('bgm_playing', 'false');
                        }} catch(e) {{}}
                    }}
                }});
            }})();
        </script>
    </body>
    </html>
    """
    components.html(audio_html, height=80)


# ============================================================
# 线索解锁通知弹窗
# ============================================================
def render_clue_notification():
    """渲染线索解锁的全屏居中弹窗通知，纯 CSS 动画自动消失。"""
    notifications = st.session_state.get("pending_clue_notifications", [])
    if not notifications:
        return

    uid = uuid.uuid4().hex[:8]

    items_html = ""
    for notif in notifications:
        icon = notif.get("icon", "🔓")
        text = html.escape(notif.get("text", ""))
        color = notif.get("color", "#58a6ff")
        items_html += f'<div style="font-size:20px;font-weight:700;margin:8px 0;color:{color};font-family:-apple-system,BlinkMacSystemFont,Segoe UI,Roboto,sans-serif;">{icon} {text}</div>'

    st.session_state.pending_clue_notifications = []

    notification_html = f"""
    <style>
        @keyframes clueOverlayFade_{uid} {{
            0%   {{ opacity: 0; }}
            8%   {{ opacity: 1; }}
            70%  {{ opacity: 1; }}
            100% {{ opacity: 0; pointer-events: none; }}
        }}
        @keyframes clueBoxPop_{uid} {{
            0%   {{ transform: scale(0.7); opacity: 0; }}
            100% {{ transform: scale(1); opacity: 1; }}
        }}
    </style>
    <div style="
        position: fixed;
        top: 0; left: 0; right: 0; bottom: 0;
        display: flex;
        align-items: center;
        justify-content: center;
        z-index: 99999;
        pointer-events: none;
        animation: clueOverlayFade_{uid} 4s ease forwards;
    ">
        <div style="
            background: rgba(22, 27, 34, 0.96);
            border: 2px solid #58a6ff;
            border-radius: 16px;
            padding: 28px 48px;
            box-shadow: 0 0 60px rgba(88, 166, 255, 0.35), 0 0 120px rgba(88, 166, 255, 0.15);
            text-align: center;
            animation: clueBoxPop_{uid} 0.4s cubic-bezier(0.34, 1.56, 0.64, 1) forwards;
            max-width: 480px;
        ">
            <div style="color:#58a6ff;font-size:14px;font-weight:600;letter-spacing:4px;margin-bottom:16px;text-transform:uppercase;">-- CLUE UNLOCKED --</div>
            {items_html}
        </div>
    </div>
    """
    st.markdown(notification_html, unsafe_allow_html=True)
