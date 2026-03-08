"""
ui_pages.py - 页面级渲染（开场动画、指南、线索笔记、案件推断、指控弹窗）
"""

import os
import time
import json

import streamlit as st

from config import INTRO_VIDEO_PATH
from data import CHARACTERS, CLUE_DATABASE
from state import init_session_state
from game_logic import calculate_score, validate_deduction


# ============================================================
# 开场动画
# ============================================================
def render_intro():
    """渲染开场动画视频"""
    st.markdown("""
    <div style="text-align: center; margin-bottom: 30px;">
        <h1 style="color: #f85149; font-size: 28px; letter-spacing: 4px;">脑机接口谋杀案</h1>
        <p style="color: #6e7681; font-size: 14px;">BRAIN-COMPUTER INTERFACE MURDER CASE</p>
    </div>
    """, unsafe_allow_html=True)
    
    if os.path.exists(INTRO_VIDEO_PATH):
        with open(INTRO_VIDEO_PATH, "rb") as video_file:
            st.video(video_file.read())
    
    st.markdown('<div class="intro-btns">', unsafe_allow_html=True)
    col1, col2, col3 = st.columns([3, 4, 3])
    
    with col2:
        if st.button("开始游戏 ▶", use_container_width=True, key="intro_start"):
            st.session_state.intro_watched = True
            st.session_state.show_intro = False
            st.session_state.show_guide = not st.session_state.guide_watched
            st.rerun()
    st.markdown("</div>", unsafe_allow_html=True)


# ============================================================
# 游戏操作指南
# ============================================================
def render_guide():
    """渲染游戏操作指南"""
    st.markdown("""
    <style>
      .main .stButton > button,
      .main [data-testid="baseButton-primary"],
      .main [data-testid="baseButton-secondary"],
      .main button[kind="primary"],
      .main button[kind="secondary"] {
        background: #0b0b0b !important;
        background-color: #0b0b0b !important;
        color: #ffffff !important;
        border: 1px solid #2b2b2b !important;
        border-radius: 8px !important;
        font-weight: 600 !important;
      }
      .main .stButton > button:hover,
      .main [data-testid="baseButton-primary"]:hover,
      .main [data-testid="baseButton-secondary"]:hover,
      .main button[kind="primary"]:hover,
      .main button[kind="secondary"]:hover {
        background: #111111 !important;
        background-color: #111111 !important;
        border-color: #4b4b4b !important;
      }
    </style>
    """, unsafe_allow_html=True)
    st.markdown("# 游戏操作指南")
    st.markdown("## DETECTIVE GAME GUIDE")
    
    st.markdown("### 🎮 游戏玩法")
    st.markdown("1. **与嫌疑人对话**：点击左侧嫌疑人列表，与每个角色进行对话")
    st.markdown("2. **收集线索**：从对话中获取关键信息，系统会自动提取重要线索")
    st.markdown("3. **分析证据**：查看收集到的线索，分析不同线索之间的关联")
    st.markdown("4. **指认真凶**：当你认为已经找到真凶时，点击\"ACCUSE\"按钮进行指控")
    
    st.markdown("### 💡 提示技巧")
    st.markdown("• 每个嫌疑人都有自己的性格特点，尝试用不同的方式提问")
    st.markdown("• 注意观察嫌疑人的表情和语气变化，可能暗示他们在说谎")
    st.markdown("• 利用系统提供的智能问题建议，获取更多信息")
    st.markdown("• 定期查看任务进度，确保你没有遗漏重要线索")
    
    st.markdown("### 🔍 界面说明")
    st.markdown("• **左侧边栏**：嫌疑人列表和案件档案")
    st.markdown("• **主聊天区域**：与嫌疑人对话的界面")
    st.markdown("• **底部输入框**：输入问题与嫌疑人交流")
    st.markdown("• **任务面板**：显示当前调查进度和待完成任务")
    
    st.markdown("\n---\n")
    st.markdown("准备好开始你的侦探之旅了吗？")
    
    col1, col2, col3 = st.columns([1, 2, 1])
    
    with col2:
        st.markdown('<div class="guide-btns">', unsafe_allow_html=True)
        if st.button("开始调查 🕵️", use_container_width=True, key="start_investigation"):
            st.session_state.guide_watched = True
            st.session_state.show_guide = False
            st.rerun()
        st.markdown("</div>", unsafe_allow_html=True)
    
    with col3:
        st.markdown('<div class="guide-btns">', unsafe_allow_html=True)
        if st.button("跳过指南", use_container_width=True, key="skip_guide"):
            st.session_state.guide_watched = True
            st.session_state.show_guide = False
            st.rerun()
        st.markdown("</div>", unsafe_allow_html=True)
    
    return


# ============================================================
# 线索笔记
# ============================================================
def render_clue_notes():
    """渲染线索笔记系统"""
    st.markdown("""
    <div style="text-align: center; margin-bottom: 30px;">
        <h1 style="color: #58a6ff; font-size: 28px; letter-spacing: 2px;">线索笔记</h1>
        <p style="color: #6e7681; font-size: 14px;">CLUE NOTES</p>
    </div>
    """, unsafe_allow_html=True)

    total = len(CLUE_DATABASE)
    unlocked_count = sum(1 for s in st.session_state.clue_states.values() if s == "unlocked")
    verified_count = sum(1 for s in st.session_state.clue_states.values() if s == "verified")

    col1, col2, col3 = st.columns(3)
    with col1:
        st.metric("已发现线索", unlocked_count + verified_count)
    with col2:
        st.metric("真相揭露", verified_count)
    with col3:
        st.metric("总线索数", total)

    st.markdown("---")

    st.subheader("📝 线索记录")

    # 渲染线索卡片（缓存 HTML，减少切换卡顿）
    if "clue_notes_cache" not in st.session_state:
        st.session_state.clue_notes_cache = {"sig": None, "html": ""}

    sig = json.dumps(
        {
            "states": st.session_state.clue_states,
            "meta": {
                cid: {
                    "unlocked_by": meta.get("unlocked_by"),
                    "verified_by": meta.get("verified_by"),
                }
                for cid, meta in st.session_state.clue_meta.items()
            },
        },
        ensure_ascii=False,
        sort_keys=True,
    )

    if st.session_state.clue_notes_cache["sig"] != sig:
        if unlocked_count + verified_count == 0:
            html_content = (
                '<div class="empty-state">'
                '<div class="empty-state-icon">📋</div>'
                "<p>还没有收集到线索</p>"
                "<p>与嫌疑人对话，系统会自动提取线索</p>"
                "</div>"
            )
        else:
            blocks = []
            for cid, clue_data in CLUE_DATABASE.items():
                status = st.session_state.clue_states.get(cid, "locked")
                if status == "locked":
                    continue

                if status == "unlocked":
                    icon = clue_data.get("icon", "📝")
                    owner = clue_data.get("owner", "未知")
                    blocks.append(f"""
                    <div style='background-color: #161b22; border: 1px solid #30363d; border-radius: 8px; padding: 16px; margin: 8px 0;'>
                        <div style='display: flex; justify-content: space-between; align-items: center; margin-bottom: 8px;'>
                            <span style='color: #58a6ff; font-weight: 600;'>{icon} {clue_data['title']} (表面线索)</span>
                            <span style='color: #6e7681; font-size: 12px;'>指向：{owner}</span>
                        </div>
                        <p style='color: #c9d1d9; margin-bottom: 12px;'>{clue_data['surface_text']}</p>
                        <div style='color: #8b949e; font-size: 12px;'>提示：去质问 {owner} 以验证真相</div>
                    </div>
                    """)

                if status == "verified":
                    meta = st.session_state.clue_meta.get(cid, {})
                    unlocked_by = meta.get("unlocked_by") or "（未知）"
                    verified_by = meta.get("verified_by") or clue_data.get("owner") or "（未知）"
                    icon = clue_data.get("icon", "✅")
                    blocks.append(f"""
                    <div style='background-color: #161b22; border: 1px solid #00d4aa; border-radius: 8px; padding: 16px; margin: 8px 0;'>
                        <div style='display: flex; justify-content: space-between; align-items: center; margin-bottom: 8px;'>
                            <span style='color: #00d4aa; font-weight: 600;'>{icon} {clue_data['title']} (已验证)</span>
                            <span style='color: #6e7681; font-size: 12px;'>揭露者：{unlocked_by} | 验证者：{verified_by}</span>
                        </div>
                        <div style='color: #8b949e; font-size: 12px; margin-bottom: 8px;'>表面线索</div>
                        <p style='color: #c9d1d9; margin-bottom: 12px;'>{clue_data['surface_text']}</p>
                        <div style='color: #8b949e; font-size: 12px; margin-bottom: 8px;'>真相揭露</div>
                        <p style='color: #f0f6fc; margin-bottom: 0;'>{clue_data['verified_text']}</p>
                    </div>
                    """)
            html_content = "\n".join(blocks)

        st.session_state.clue_notes_cache["html"] = html_content
        st.session_state.clue_notes_cache["sig"] = sig

    st.markdown(st.session_state.clue_notes_cache["html"], unsafe_allow_html=True)
    
    st.markdown("---")
    
    col1, col2 = st.columns(2)
    with col1:
        if st.button("清空线索", use_container_width=True):
            st.session_state.clues = []
            st.session_state.keywords = []
            st.session_state.clue_states = {cid: "locked" for cid in CLUE_DATABASE.keys()}
            st.session_state.clue_meta = {
                cid: {"unlocked_by": None, "verified_by": None, "unlocked_at": None, "verified_at": None}
                for cid in CLUE_DATABASE.keys()
            }
            st.rerun()
    with col2:
        if st.button("返回调查", use_container_width=True):
            st.session_state.show_clue_notes = False
            st.rerun()
    
    return


# ============================================================
# 案件推断页面
# ============================================================
def render_case_deduction():
    """渲染案件推断页面"""
    st.markdown("""
    <div style="text-align: center; margin-bottom: 30px;">
        <h1 style="color: #58a6ff; font-size: 28px; letter-spacing: 2px;">案件推断</h1>
        <p style="color: #6e7681; font-size: 14px;">CASE DEDUCTION</p>
    </div>
    """, unsafe_allow_html=True)

    # 获取已解锁的线索
    unlocked_clues = []
    for cid, clue_data in CLUE_DATABASE.items():
        if st.session_state.clue_states.get(cid) in ("unlocked", "verified"):
            unlocked_clues.append((cid, clue_data))

    # ---- 步骤1：指认凶手（打字匹配输入框）----
    st.subheader("1. 指认凶手")

    # 构建候选人列表：所有 NPC
    all_candidates = {}
    for npc_id, npc in CHARACTERS.items():
        all_candidates[npc['name']] = npc_id

    suspect_input = st.text_input(
        "请输入你认为的凶手名字",
        placeholder="输入角色名字进行匹配...",
        key="suspect_name_input",
    )

    selected_suspect_id = None
    suspect_input_stripped = suspect_input.strip()
    if suspect_input_stripped:
        # 精确匹配
        if suspect_input_stripped in all_candidates:
            selected_suspect_id = all_candidates[suspect_input_stripped]
            npc = CHARACTERS[selected_suspect_id]
            st.success(f"已匹配: {npc['icon']} {suspect_input_stripped}")
        else:
            # 模糊匹配（部分包含）
            partial_matches = [
                name for name in all_candidates if suspect_input_stripped in name
            ]
            if partial_matches:
                st.info("匹配到以下角色，请输入完整名字：")
                for match_name in partial_matches:
                    cid = all_candidates[match_name]
                    st.markdown(
                        f'<span style="color:#c9d1d9;margin-left:12px;">{CHARACTERS[cid]["icon"]} {match_name}</span>',
                        unsafe_allow_html=True,
                    )
            else:
                st.warning("没有匹配的角色，请重新输入")

    # 步骤2：提交关键线索
    st.subheader("2. 提交关键线索")
    if unlocked_clues:
        clue_options = [f"{clue_data['icon']} {clue_data['title']}" for cid, clue_data in unlocked_clues]
        clue_mapping = {f"{clue_data['icon']} {clue_data['title']}": cid for cid, clue_data in unlocked_clues}
        
        selected_clues = st.multiselect(
            "请选择能证明凶手的关键线索（最多3个）", 
            clue_options, 
            max_selections=3
        )
        selected_clue_ids = [clue_mapping[clue] for clue in selected_clues]
    else:
        st.warning("你还没有解锁任何线索，请先收集线索再进行指认")
        selected_clue_ids = []

    # 步骤3：确定作案手法
    st.subheader("3. 作案手法")
    modus_operandi = st.text_area("请详细描述凶手的作案手法", height=100)

    # 步骤4：确定动机
    st.subheader("4. 作案动机")
    motive = st.text_area("请详细描述凶手的作案动机", height=100)

    # 提交按钮
    st.markdown("---")
    col1, col2 = st.columns(2)
    
    with col1:
        if st.button("返回调查", use_container_width=True):
            st.session_state.show_case_deduction = False
            st.rerun()
    
    with col2:
        if st.button("提交推断", use_container_width=True):
            if selected_suspect_id is None:
                st.error("请先输入并匹配一个有效的凶手名字！")
            else:
                success = validate_deduction(
                    selected_suspect_id, selected_clue_ids, modus_operandi, motive
                )
                
                if success:
                    # 触发真相闪回蒙太奇 + 游戏落幕
                    st.session_state.show_truth_flashback = True
                    st.session_state.show_case_deduction = False
                    st.rerun()
                else:
                    st.markdown("""
                    <div style="position: fixed; top: 0; left: 0; right: 0; bottom: 0; background-color: rgba(0, 0, 0, 0.8); z-index: 1000; display: flex; align-items: center; justify-content: center;">
                    </div>
                    """, unsafe_allow_html=True)
                    
                    st.markdown(f"""
                    <div style="position: fixed; top: 50%; left: 50%; transform: translate(-50%, -50%); background-color: #161b22; border: 1px solid #f85149; border-radius: 12px; padding: 32px; max-width: 400px; width: 90%; z-index: 1001; box-shadow: 0 0 32px rgba(248, 81, 73, 0.3);">
                        <div style="text-align: center; margin-bottom: 24px;">
                            <div style="font-size: 48px; margin-bottom: 16px;">😞</div>
                            <h3 style="color: #f85149; margin-bottom: 16px; font-size: 20px;">指认失败</h3>
                            <p style="color: #c9d1d9;">你的推断还不够完整或准确，请重新分析线索后再试！</p>
                        </div>
                    </div>
                    """, unsafe_allow_html=True)
                    
                    time.sleep(1.5)
                    st.rerun()

    return


# ============================================================
# 真相闪回蒙太奇 + 游戏落幕
# ============================================================

# 6条核心反转线索的闪回数据
_FLASHBACK_CLUES = [
    {
        "title": "短接的继电器", "icon": "⚡",
        "surface": "继电器被极其专业的手法短接，切口显示这需要左撇子发力。",
        "flashback": "画面闪回片头CG，你正是用左手签下了侦探协议!",
    },
    {
        "title": "风衣纤维", "icon": "🧥",
        "surface": "通风口挂着一根深蓝色防水材质的衣物纤维。",
        "flashback": "画面定格在你刚进门脱下深蓝风衣时，衣角刮过通风网!",
    },
    {
        "title": "访客IP日志", "icon": "🌐",
        "surface": "触发系统后门的指令包，来自于局域网的Guest（访客）Wi-Fi段。",
        "flashback": "画面闪回你连着Guest_WiFi，一键将病历发给了陈工!",
    },
    {
        "title": "离奇解密的病历", "icon": "🏥",
        "surface": "陈工电脑里突然跳出妹妹的绝密病历，这是诱发他产生杀意的源头。",
        "flashback": "是你黑入系统将病历推给陈工，完美\u201c激活\u201d了这把杀人的刀!",
    },
    {
        "title": "反光中的风衣人影", "icon": "👁\ufe0f",
        "surface": "雷诺看到反光里有一个穿长风衣、戴眼镜的人走进了主控室。",
        "flashback": "那个轮廓其实就是你\u2014\u2014侦探本人，在断电瞬间精准切入了线路!",
    },
    {
        "title": "系统时间回滚", "icon": "⏳",
        "surface": "主服务器的时间戳被人为回滚了5分钟。",
        "flashback": "你在断电瞬间切入系统，回滚时间，完美破坏了陈工的逻辑线!",
    },
]


def _build_flashback_card_html(clue, index, total):
    """构建单张闪回线索卡片的 HTML（含 3D 翻转动画）- 仅供旧版调用保留"""
    pass


def _build_ending_html():
    """构建游戏落幕黑屏 HTML - 仅供旧版调用保留"""
    pass


def _build_full_flashback_html():
    """构建完整的真相闪回蒙太奇 HTML（6张卡片翻转 + 终局黑屏），
    全部由 JavaScript 控制时序，通过 components.html() 渲染在 iframe 中。"""
    import json
    clues_json = json.dumps(_FLASHBACK_CLUES, ensure_ascii=False)

    # 使用纯字符串拼接，避免 f-string 与 JS/CSS 花括号冲突
    html = (
        '<!DOCTYPE html>'
        '<html><head><meta charset="utf-8">'
        '<style>'
        '*, *::before, *::after { margin:0; padding:0; box-sizing:border-box; }'
        'body {'
        '  background: #000; overflow:hidden;'
        '  font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, sans-serif;'
        '  display:flex; align-items:center; justify-content:center;'
        '  width:100%; height:100vh;'
        '}'
        '#stage {'
        '  width:100%; height:100%;'
        '  display:flex; flex-direction:column;'
        '  align-items:center; justify-content:center;'
        '  position:relative;'
        '  background: radial-gradient(ellipse at center, rgba(13,17,23,0.98) 0%, #000 70%);'
        '}'
        '.counter {'
        '  position:absolute; top:20px; right:30px;'
        '  color:#30363d; font-size:14px; font-family:monospace;'
        '  letter-spacing:2px;'
        '}'
        ''
        '/* 卡片容器 */'
        '.card-wrap {'
        '  width:700px; max-width:90vw; height:420px;'
        '  perspective:1200px;'
        '  opacity:0; transform:scale(0.8);'
        '  transition: opacity 0.6s ease, transform 0.6s ease;'
        '}'
        '.card-wrap.visible { opacity:1; transform:scale(1); }'
        '.card-wrap.fadeout  { opacity:0; transform:scale(0.9); }'
        ''
        '.card-inner {'
        '  width:100%; height:100%;'
        '  position:relative;'
        '  transform-style:preserve-3d;'
        '  transition: transform 2s ease-in-out;'
        '}'
        '.card-inner.flipped { transform: rotateY(180deg); }'
        ''
        '.card-face {'
        '  position:absolute; width:100%; height:100%;'
        '  backface-visibility:hidden;'
        '  border-radius:12px;'
        '  display:flex; flex-direction:column;'
        '  align-items:center; justify-content:center;'
        '  padding:36px; text-align:center;'
        '}'
        '.card-front {'
        '  background:#161b22; border:2px solid #58a6ff;'
        '  box-shadow: 0 0 40px rgba(88,166,255,0.3);'
        '}'
        '.card-back {'
        '  background:#161b22; border:2px solid #f85149;'
        '  transform: rotateY(180deg);'
        '  box-shadow: 0 0 40px rgba(248,81,73,0.4);'
        '}'
        '@keyframes glow {'
        '  0%,100% { box-shadow: 0 0 30px rgba(248,81,73,0.3); }'
        '  50%     { box-shadow: 0 0 60px rgba(248,81,73,0.6); }'
        '}'
        '.card-back.glowing { animation: glow 2s ease-in-out infinite; }'
        ''
        '/* 终局 */'
        '#ending {'
        '  position:absolute; top:0; left:0; right:0; bottom:0;'
        '  display:flex; flex-direction:column;'
        '  align-items:center; justify-content:center;'
        '  opacity:0; transition: opacity 1.5s ease;'
        '  pointer-events:none;'
        '}'
        '#ending.visible { opacity:1; }'
        '@keyframes lineGrow { 0%{width:0} 100%{width:300px} }'
        '@keyframes textReveal { 0%{opacity:0;transform:translateY(20px);letter-spacing:8px}'
        ' 100%{opacity:1;transform:translateY(0);letter-spacing:4px} }'
        '@keyframes subReveal { 0%{opacity:0} 100%{opacity:1} }'
        '.end-line { max-width:300px; height:1px;'
        '  background:linear-gradient(90deg,transparent,#f85149,transparent);'
        '  width:0; animation: lineGrow 2s 0.3s ease forwards; }'
        '.end-title { font-size:28px; font-weight:900; color:#f85149;'
        '  letter-spacing:4px; margin:40px 0 24px 0; opacity:0;'
        '  animation: textReveal 1.5s 0.5s ease forwards; }'
        '.end-sub { font-size:18px; color:#8b949e; letter-spacing:2px;'
        '  opacity:0; animation: subReveal 1.5s 1.5s ease forwards; }'
        '</style></head>'
        '<body><div id="stage">'
        '  <div class="counter" id="counter"></div>'
        '  <div class="card-wrap" id="card">'
        '    <div class="card-inner" id="cardInner">'
        '      <div class="card-face card-front" id="cardFront"></div>'
        '      <div class="card-face card-back" id="cardBack"></div>'
        '    </div>'
        '  </div>'
        '  <div id="ending">'
        '    <div class="end-line"></div>'
        '    <div class="end-title">终局：完美处刑。</div>'
        '    <div class="end-sub">真相，只是你手里的玩具。</div>'
        '    <div class="end-line" style="margin-top:40px;"></div>'
        '  </div>'
        '</div>'
        '<script>'
        'var clues = ' + clues_json + ';'
        'var total = clues.length;'
        'var card = document.getElementById("card");'
        'var cardInner = document.getElementById("cardInner");'
        'var cardFront = document.getElementById("cardFront");'
        'var cardBack  = document.getElementById("cardBack");'
        'var counter   = document.getElementById("counter");'
        'var ending    = document.getElementById("ending");'
        ''
        'function showCard(idx){'
        '  if(idx >= total){ card.style.display="none"; counter.style.display="none";'
        '    ending.classList.add("visible"); return; }'
        '  var c = clues[idx];'
        '  counter.textContent = (idx+1)+" / "+total;'
        '  card.className = "card-wrap";'
        '  cardInner.className = "card-inner";'
        '  cardBack.className = "card-face card-back";'
        '  cardFront.innerHTML = '
        '    \'<div style="font-size:48px;margin-bottom:20px;">\'+c.icon+\'</div>\''
        '    +\'<div style="font-size:24px;font-weight:700;color:#58a6ff;margin-bottom:18px;">\'+c.title+\'</div>\''
        '    +\'<div style="font-size:17px;color:#c9d1d9;line-height:1.7;">\'+c.surface+\'</div>\';'
        '  cardBack.innerHTML = '
        '    \'<div style="font-size:16px;letter-spacing:4px;color:#f85149;margin-bottom:24px;font-weight:600;">【隐藏真相】</div>\''
        '    +\'<div style="font-size:20px;color:#f0f6fc;line-height:1.8;font-weight:600;">\'+c.flashback+\'</div>\';'
        '  setTimeout(function(){ card.classList.add("visible"); }, 100);'
        '  setTimeout(function(){'
        '    cardInner.classList.add("flipped");'
        '    setTimeout(function(){ cardBack.classList.add("glowing"); }, 2000);'
        '  }, 3500);'
        '  setTimeout(function(){'
        '    card.classList.remove("visible"); card.classList.add("fadeout");'
        '    setTimeout(function(){ showCard(idx+1); }, 700);'
        '  }, 10000);'
        '}'
        'showCard(0);'
        '</script></body></html>'
    )
    return html


def render_truth_flashback():
    """渲染真相闪回蒙太奇（6条核心线索翻转动画）+ 游戏落幕黑屏"""
    import streamlit.components.v1 as components

    # 全屏黑底，隐藏侧边栏和顶栏
    st.markdown("""
    <style>
        .stApp { background: #000 !important; }
        [data-testid="stSidebar"] { display: none !important; }
        [data-testid="stHeader"] { display: none !important; }
        .main .block-container { padding: 0 !important; max-width: 100% !important; }
    </style>
    """, unsafe_allow_html=True)

    if not st.session_state.get("flashback_played", False):
        st.session_state.flashback_played = True
        # 使用 components.html 渲染完整动画（iframe 内独立运行，JS 控制时序）
        components.html(_build_full_flashback_html(), height=800, scrolling=False)
        return

    # 动画播放完毕后的静态终局页面（带重新开始按钮）
    st.markdown("""
    <div style="
        min-height: 80vh;
        display: flex; flex-direction: column;
        align-items: center; justify-content: center;
        font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, sans-serif;
    ">
        <div style="
            max-width: 300px; width: 100%; height: 1px;
            background: linear-gradient(90deg, transparent, #f85149, transparent);
            margin-bottom: 40px;
        "></div>

        <div style="
            font-size: 28px; font-weight: 900;
            color: #f85149; letter-spacing: 4px;
            margin-bottom: 24px;
        ">终局：完美处刑。</div>

        <div style="
            font-size: 18px; color: #8b949e;
            letter-spacing: 2px; margin-bottom: 40px;
        ">真相，只是你手里的玩具。</div>

        <div style="
            max-width: 300px; width: 100%; height: 1px;
            background: linear-gradient(90deg, transparent, #f85149, transparent);
            margin-bottom: 48px;
        "></div>
    </div>
    """, unsafe_allow_html=True)

    col1, col2, col3 = st.columns([1, 2, 1])
    with col2:
        if st.button("重新开始", use_container_width=True, key="restart_final"):
            st.session_state.clear()
            init_session_state()
            st.rerun()


# ============================================================
# 指控弹窗（旧版，保留兼容）
# ============================================================
def render_accuse_dialog():
    """渲染指控弹窗"""
    if st.session_state.show_accuse:
        st.markdown("""
        <div style="position: fixed; top: 0; left: 0; right: 0; bottom: 0; background-color: rgba(0, 0, 0, 0.8); z-index: 1000; display: flex; align-items: center; justify-content: center;">
        </div>
        """, unsafe_allow_html=True)
        
        st.markdown("""
        <div style="position: fixed; top: 50%; left: 50%; transform: translate(-50%, -50%); background-color: #161b22; border: 1px solid #30363d; border-radius: 12px; padding: 32px; max-width: 600px; width: 90%; z-index: 1001; box-shadow: 0 8px 32px rgba(0, 0, 0, 0.6);">
            <h3 style="color: #58a6ff; text-align: center; margin-bottom: 24px; font-size: 20px;">指控嫌疑人</h3>
            <p style="color: #c9d1d9; text-align: center; margin-bottom: 32px;">你认为谁是凶手？</p>
        """, unsafe_allow_html=True)
        
        cols = st.columns(5)
        for i, (npc_id, npc) in enumerate(CHARACTERS.items()):
            with cols[i]:
                if st.button(f"{npc['icon']}\n{npc['name']}", key=f"accuse_{npc_id}"):
                    if npc_id == "npc4":  # 陈工是凶手
                        elapsed_time = time.time() - st.session_state.game_start_time
                        final_score = calculate_score()
                        
                        st.markdown("""
                        <div style="position: fixed; top: 0; left: 0; right: 0; bottom: 0; background-color: rgba(0, 0, 0, 0.8); z-index: 1000; display: flex; align-items: center; justify-content: center;">
                        </div>
                        """, unsafe_allow_html=True)
                        
                        st.markdown(f"""
                        <div style="position: fixed; top: 50%; left: 50%; transform: translate(-50%, -50%); background-color: #161b22; border: 1px solid #00d4aa; border-radius: 12px; padding: 32px; max-width: 600px; width: 90%; z-index: 1001; box-shadow: 0 0 32px rgba(0, 212, 170, 0.3);">
                            <div style="text-align: center; margin-bottom: 24px;">
                                <div style="font-size: 48px; margin-bottom: 16px;">🎉</div>
                                <h3 style="color: #00d4aa; margin-bottom: 16px; font-size: 24px;">恭喜你！</h3>
                                <p style="color: #c9d1d9; margin-bottom: 8px;">你找到了真凶——陈工！</p>
                            </div>
                            <div style="background-color: #0d1117; border-radius: 8px; padding: 20px; margin-bottom: 24px;">
                                <div style="display: flex; justify-content: space-between; margin-bottom: 12px;">
                                    <span style="color: #8b949e;">最终得分：</span>
                                    <span style="color: #58a6ff; font-weight: 600;">{final_score}</span>
                                </div>
                                <div style="display: flex; justify-content: space-between;">
                                    <span style="color: #8b949e;">调查用时：</span>
                                    <span style="color: #00d4aa; font-weight: 600;">{int(elapsed_time // 60)}分{int(elapsed_time % 60)}秒</span>
                                </div>
                            </div>
                            <p style="color: #c9d1d9; text-align: center; margin-bottom: 24px;">你成功破解了脑机接口谋杀案！真相终于大白于天下。</p>
                        </div>
                        """, unsafe_allow_html=True)
                        
                        st.balloons()
                        
                        col_a, col_b = st.columns(2)
                        with col_a:
                            if st.button("返回主页面", use_container_width=True):
                                st.session_state.clear()
                                init_session_state()
                                st.rerun()
                        with col_b:
                            if st.button("重新开始", use_container_width=True):
                                st.session_state.clear()
                                init_session_state()
                                st.rerun()
                    else:
                        st.markdown("""
                        <div style="position: fixed; top: 0; left: 0; right: 0; bottom: 0; background-color: rgba(0, 0, 0, 0.8); z-index: 1000; display: flex; align-items: center; justify-content: center;">
                        </div>
                        """, unsafe_allow_html=True)
                        
                        st.markdown(f"""
                        <div style="position: fixed; top: 50%; left: 50%; transform: translate(-50%, -50%); background-color: #161b22; border: 1px solid #f85149; border-radius: 12px; padding: 32px; max-width: 400px; width: 90%; z-index: 1001; box-shadow: 0 0 32px rgba(248, 81, 73, 0.3);">
                            <div style="text-align: center; margin-bottom: 24px;">
                                <div style="font-size: 48px; margin-bottom: 16px;">😞</div>
                                <h3 style="color: #f85149; margin-bottom: 16px; font-size: 20px;">很遗憾</h3>
                                <p style="color: #c9d1d9;">{npc['name']} 不是凶手。继续调查吧！</p>
                            </div>
                        </div>
                        """, unsafe_allow_html=True)
                        
                        time.sleep(1.5)
                        st.session_state.show_accuse = False
                        st.rerun()
        
        if st.button("取消", use_container_width=True):
            st.session_state.show_accuse = False
            st.rerun()
