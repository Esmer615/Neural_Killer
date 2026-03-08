"""
ui_main.py - 主游戏界面（侧边栏、游戏状态面板、主聊天区域）
"""

import os
import time
import re
import base64

import streamlit as st
import streamlit.components.v1 as components

from data import CHARACTERS, CLUE_DATABASE, get_question_suggestions
from state import init_session_state
from clue_logic import strip_clue_tags
from game_logic import update_game_status, update_task_progress
from api import call_llm, generate_npc_voice
from config import MINIMAX_TTS_VOICE_IDS
from ui_components import (
    render_audio_control,
    get_character_portrait,
)


# ============================================================
# 游戏状态面板（角色选择 + 进度条）
# ============================================================
def render_game_status():
    """渲染游戏状态面板"""
    update_game_status()
    
    total_clues = len(CLUE_DATABASE)
    unlocked_clues = sum(
        1 for s in st.session_state.clue_states.values() if s in ("unlocked", "verified")
    )
    locked_clues = max(total_clues - unlocked_clues, 0)
    ratio = unlocked_clues / total_clues if total_clues else 0
    
    st.markdown('''
    <div style="background-color: #161b22; border: 1px solid #30363d; border-radius: 8px; padding: 16px; margin-bottom: 20px;">
        <h4 style="color: #58a6ff; margin-bottom: 12px;">🔍 调查进度</h4>
        <div style="margin-bottom: 8px;">
            <div style="width: 100%; height: 8px; background-color: #30363d; border-radius: 4px; overflow: hidden;">
                <div style="width: {ratio}%; height: 100%; background-color: #00d4aa; border-radius: 4px;"></div>
            </div>
        </div>
        <div style="text-align: center;">
            <p style="color: #6e7681; font-size: 12px; margin: 0;">已解锁 {unlocked} / {total} ｜ 未解锁 {locked}</p>
        </div>
    </div>
    '''.format(ratio=ratio*100, unlocked=unlocked_clues, total=total_clues, locked=locked_clues), unsafe_allow_html=True)
    
    # 渲染横向角色列表
    current = st.session_state.current_npc
    cols = st.columns(len(CHARACTERS), gap="small")
    
    for i, (npc_id, npc) in enumerate(CHARACTERS.items()):
        with cols[i]:
            is_active = current == npc_id
            btn_class = "suspect-btn active" if is_active else "suspect-btn"
            
            st.markdown(f'<div class="{btn_class}">', unsafe_allow_html=True)
            btn_label = f"{npc['icon']} {npc['name']}"
            
            if st.button(btn_label, key=f"npc_{npc_id}", use_container_width=True):
                st.session_state.current_npc = npc_id
                st.rerun()
            
            st.markdown('</div>', unsafe_allow_html=True)
            
            # 添加角色立绘
            portrait_path = get_character_portrait(npc_id, "")
            if portrait_path and os.path.exists(portrait_path):
                st.markdown('<div style="position: relative; margin-top: 8px; text-align: center;">', unsafe_allow_html=True)
                st.image(portrait_path, width=200)
                mask_style = "opacity: 0.3;" if not is_active else "opacity: 0;"
                st.markdown(f"""
                <div style="position: absolute; top: 0; left: 0; width: 100%; height: 100%; background-color: #000; border-radius: 4px; {mask_style}; transition: opacity 0.3s ease;"></div>
                </div>
                """, unsafe_allow_html=True)
            else:
                mask_style = "opacity: 0.3;" if not is_active else "opacity: 0;"
                st.markdown(f"""
                <div style="position: relative; margin-top: 8px; text-align: center;">
                    <div style="width: 100px; height: 100px; background-color: #161b22; border: 1px solid #30363d; border-radius: 4px; display: flex; align-items: center; justify-content: center;">
                        <span style="font-size: 32px;">{npc['icon']}</span>
                    </div>
                    <div style="position: absolute; top: 0; left: 0; width: 100%; height: 100%; background-color: #000; border-radius: 4px; {mask_style}; transition: opacity 0.3s ease;"></div>
                </div>
                """, unsafe_allow_html=True)
    
    st.markdown("<br>", unsafe_allow_html=True)


# ============================================================
# 侧边栏
# ============================================================
def render_sidebar():
    """渲染侧边栏"""
    with st.sidebar:
        st.markdown('<div class="case-file-title">CASE FILE</div>', unsafe_allow_html=True)
        
        render_audio_control()
        
        # 计算剩余秒数，传给前端 JS 倒计时
        game_start_time = st.session_state.game_start_time
        time_limit = st.session_state.time_limit
        elapsed = time.time() - game_start_time
        remaining = max(0, time_limit - elapsed)
        
        discovered_clues = sum(1 for s in st.session_state.clue_states.values() if s != "locked")
        
        # 使用 JS 实现实时倒计时（每秒刷新，无需 Streamlit rerun）
        remaining_int = int(remaining)
        components.html(f"""
        <div id="sidebar-status" style="background-color: #161b22; border: 1px solid #30363d; border-radius: 8px; padding: 16px; font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, sans-serif;">
            <div style="display: flex; flex-direction: column; gap: 12px;">
                <div style="display: flex; justify-content: space-between; align-items: center;">
                    <div style="color: #8b949e; font-size: 12px;">剩余时间</div>
                    <div id="countdown-display" style="font-weight: 600; font-size: 16px;">--:--</div>
                </div>
                <div style="width: 100%; height: 1px; background-color: #30363d;"></div>
                <div style="display: flex; justify-content: space-between; align-items: center;">
                    <div style="color: #8b949e; font-size: 12px;">得分</div>
                    <div style="color: #58a6ff; font-weight: 600; font-size: 16px;">{st.session_state.score}</div>
                </div>
                <div style="width: 100%; height: 1px; background-color: #30363d;"></div>
                <div style="display: flex; justify-content: space-between; align-items: center;">
                    <div style="color: #8b949e; font-size: 12px;">线索</div>
                    <div style="color: #00d4aa; font-weight: 600; font-size: 16px;">{discovered_clues}</div>
                </div>
            </div>
        </div>
        <script>
        (function() {{
            var remaining = {remaining_int};
            var display = document.getElementById('countdown-display');
            function update() {{
                var m = Math.floor(remaining / 60);
                var s = remaining % 60;
                var mm = m < 10 ? '0' + m : '' + m;
                var ss = s < 10 ? '0' + s : '' + s;
                display.textContent = mm + ':' + ss;
                display.style.color = remaining > 300 ? '#00d4aa' : '#f85149';
                if (remaining <= 0) {{
                    display.textContent = '00:00';
                    display.style.color = '#f85149';
                    clearInterval(timer);
                    try {{
                        var pd = window.parent.document;
                        if (!pd.getElementById('timeup-js-overlay')) {{
                            var ov = pd.createElement('div');
                            ov.id = 'timeup-js-overlay';
                            ov.style.cssText = 'position:fixed;top:0;left:0;right:0;bottom:0;background:rgba(0,0,0,0.95);z-index:99999;display:flex;flex-direction:column;align-items:center;justify-content:center;animation:tuFade 1s ease forwards;';
                            ov.innerHTML = '<style>@keyframes tuFade{{0%{{opacity:0}}100%{{opacity:1}}}}@keyframes tuPulse{{0%,100%{{opacity:.6}}50%{{opacity:1}}}}</style>'
                                + '<div style="font-size:72px;margin-bottom:20px;animation:tuPulse 2s ease-in-out infinite">⏰</div>'
                                + '<div style="font-size:42px;font-weight:900;color:#f85149;letter-spacing:8px;margin-bottom:16px;font-family:sans-serif">挑战失败</div>'
                                + '<div style="font-size:14px;color:#f85149;letter-spacing:6px;margin-bottom:32px;opacity:.7;font-family:sans-serif">INVESTIGATION FAILED</div>'
                                + '<div style="font-size:18px;color:#c9d1d9;text-align:center;line-height:1.8;font-family:sans-serif">调查时间已耗尽。<br><span style="color:#8b949e;font-size:15px">真相被永远地埋葬在了暴风雪之中...</span></div>';
                            pd.body.appendChild(ov);
                        }}
                    }} catch(e) {{}}
                }}
                remaining--;
            }}
            update();
            var timer = setInterval(update, 1000);
        }})();
        </script>
        """, height=140)
        
        st.markdown("<br>", unsafe_allow_html=True)
        
        # 底部按钮
        st.markdown('<div style="display: flex; flex-direction: column; gap: 8px; margin-top: 16px;">', unsafe_allow_html=True)
        
        if st.button("前情回顾", use_container_width=True, key="rewatch_btn"):
            st.session_state.show_intro = True
            st.rerun()
        
        if st.button("线索笔记 📝", use_container_width=True, key="clue_notes_btn"):
            st.session_state.show_clue_notes = True
            st.rerun()
        
        st.markdown('<div class="accuse-btn" style="margin-top: 8px;">', unsafe_allow_html=True)
        if st.button("指认凶手", use_container_width=True, key="accuse_btn"):
            st.session_state.show_case_deduction = True
            st.rerun()
        st.markdown('</div>', unsafe_allow_html=True)
        
        st.markdown('</div>', unsafe_allow_html=True)
        
        # 游戏指南
        st.markdown("<br>", unsafe_allow_html=True)
        st.markdown('<div style="background-color: #161b22; border: 1px solid #30363d; border-radius: 8px; padding: 16px;">', unsafe_allow_html=True)
        st.markdown('<h4 style="color: #58a6ff; margin-bottom: 12px;">🎮 游戏指南</h4>', unsafe_allow_html=True)
        st.markdown('<p style="color: #c9d1d9; font-size: 12px; line-height: 1.4;">', unsafe_allow_html=True)
        st.markdown('1. **与嫌疑人对话**：点击上方角色列表，与每个角色进行对话', unsafe_allow_html=True)
        st.markdown('2. **收集线索**：从对话中获取关键信息，系统会自动提取重要线索', unsafe_allow_html=True)
        st.markdown('3. **分析证据**：查看收集到的线索，分析不同线索之间的关联', unsafe_allow_html=True)
        st.markdown('4. **指认真凶**：当你认为已经找到真凶时，点击"ACCUSE"按钮进行指控', unsafe_allow_html=True)
        st.markdown('</p>', unsafe_allow_html=True)
        st.markdown('</div>', unsafe_allow_html=True)
        
        # 调查进度
        st.markdown("<br>", unsafe_allow_html=True)
        st.markdown('<div style="background-color: #161b22; border: 1px solid #30363d; border-radius: 8px; padding: 16px;">', unsafe_allow_html=True)
        st.markdown('<h4 style="color: #58a6ff; margin-bottom: 12px;">🔍 调查进度</h4>', unsafe_allow_html=True)

        total_clues = len(CLUE_DATABASE)
        unlocked_clues = sum(
            1 for s in st.session_state.clue_states.values() if s in ("unlocked", "verified")
        )
        locked_clues = max(total_clues - unlocked_clues, 0)
        ratio = unlocked_clues / total_clues if total_clues else 0

        st.progress(ratio)
        st.markdown(
            f'<p style="color: #6e7681; font-size: 12px; text-align: center;">'  
            f'已解锁 {unlocked_clues} / {total_clues} ｜ 未解锁 {locked_clues}'  
            f'</p>',
            unsafe_allow_html=True
        )

        st.markdown('</div>', unsafe_allow_html=True)


# ============================================================
# 主聊天区域
# ============================================================
def render_main_area():
    """渲染主聊天区域"""
    npc_id = st.session_state.current_npc
    npc = CHARACTERS[npc_id]
    
    # 检查游戏是否结束
    if st.session_state.game_over:
        st.markdown("""
        <style>
            @keyframes timeup-overlay-fade {
                0% { opacity: 0; }
                100% { opacity: 1; }
            }
            @keyframes timeup-glitch {
                0%, 100% { text-shadow: 2px 0 #f85149, -2px 0 #58a6ff; }
                25% { text-shadow: -2px -2px #f85149, 2px 2px #58a6ff; }
                50% { text-shadow: 2px 2px #f85149, -2px -2px #58a6ff; }
                75% { text-shadow: -2px 0 #f85149, 2px 0 #58a6ff; }
            }
            @keyframes timeup-pulse {
                0%, 100% { opacity: 0.6; }
                50% { opacity: 1; }
            }
            @keyframes timeup-scanline {
                0% { top: -10%; }
                100% { top: 110%; }
            }
        </style>
        <div style="
            position: fixed; top: 0; left: 0; right: 0; bottom: 0;
            background: radial-gradient(ellipse at center, rgba(13,17,23,0.95) 0%, rgba(0,0,0,0.98) 100%);
            z-index: 99999;
            display: flex; flex-direction: column;
            align-items: center; justify-content: center;
            animation: timeup-overlay-fade 1s ease forwards;
            pointer-events: none;
            overflow: hidden;
        ">
            <!-- 扫描线特效 -->
            <div style="
                position: absolute; left: 0; right: 0; height: 4px;
                background: linear-gradient(transparent, rgba(248,81,73,0.15), transparent);
                animation: timeup-scanline 3s linear infinite;
                pointer-events: none;
            "></div>

            <div style="
                font-size: 72px; margin-bottom: 20px;
                animation: timeup-pulse 2s ease-in-out infinite;
            ">⏰</div>

            <div style="
                font-size: 42px; font-weight: 900;
                color: #f85149; letter-spacing: 8px;
                margin-bottom: 16px;
                animation: timeup-glitch 0.8s ease-in-out infinite;
                font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, sans-serif;
            ">挑战失败</div>

            <div style="
                font-size: 14px; color: #f85149;
                letter-spacing: 6px; text-transform: uppercase;
                margin-bottom: 32px; opacity: 0.7;
                font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, sans-serif;
            ">INVESTIGATION FAILED</div>

            <div style="
                width: 400px; max-width: 80vw; height: 1px;
                background: linear-gradient(90deg, transparent, #f85149, transparent);
                margin-bottom: 32px;
            "></div>

            <div style="
                font-size: 18px; color: #c9d1d9;
                text-align: center; line-height: 1.8;
                max-width: 500px;
                font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, sans-serif;
            ">
                调查时间已耗尽。<br>
                <span style="color: #8b949e; font-size: 15px;">真相被永远地埋葬在了暴风雪之中...</span>
            </div>

            <div style="
                margin-top: 48px; padding: 12px 32px;
                background: rgba(248,81,73,0.1);
                border: 1px solid rgba(248,81,73,0.3);
                border-radius: 8px;
                font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, sans-serif;
            ">
                <span style="color: #f85149; font-size: 13px; letter-spacing: 2px;">CASE STATUS: COLD</span>
            </div>
        </div>
        """, unsafe_allow_html=True)
        
        st.markdown("<div style='height: 50vh;'></div>", unsafe_allow_html=True)
        col1, col2, col3 = st.columns([1, 2, 1])
        with col2:
            if st.button("重新开始", use_container_width=True):
                st.session_state.clear()
                init_session_state()
                st.rerun()
        
        return
    
    # 游戏状态面板
    render_game_status()
    
    # 主区域标题
    st.markdown(f"""
    <div class="main-header">
        <span class="header-dot"></span>
        <span>FORMAL INTERROGATION TRANSCRIPT</span>
    </div>
    """, unsafe_allow_html=True)
    
    # 聊天历史区域
    history = st.session_state.chat_histories[npc_id]

    right_col = st.container()

    with right_col:
        chat_container = st.container(height=450)
        
        with chat_container:
            if not history:
                st.markdown(f"""
                <div class="empty-state">
                    <div class="empty-state-icon">🕵️</div>
                    <p style="font-size: 14px; margin: 8px 0;">点击下方建议问题开始审讯，</p>
                    <p style="font-size: 14px; margin: 8px 0;">或在底部输入框输入你的问题</p>
                </div>
                """, unsafe_allow_html=True)
            else:
                # 简单工具函数：去掉括号内的舞台说明（如：（冷笑））
                def _strip_stage_directions(text: str) -> str:
                    return re.sub(r"[（(][^）)]*[）)]", "", text).strip()

                for i, msg in enumerate(history):
                    if msg["role"] == "user":
                        with st.chat_message("user", avatar="🕵️"):
                            st.write(msg["content"])
                    else:
                        if npc_id in MINIMAX_TTS_VOICE_IDS:
                            # 苏珊：每条回复增加“播放语音”按钮（括号内容不读出来）
                            clean_text = strip_clue_tags(msg["content"])
                            tts_text = _strip_stage_directions(clean_text)
                            with st.chat_message("assistant", avatar=npc["icon"]):
                                st.write(clean_text)
                                if st.button(
                                    "▶ 播放语音",
                                    key=f"npc_tts_{npc_id}_{i}",
                                    use_container_width=False,
                                ):
                                    cache_key = f"{npc_id}_{i}"
                                    if cache_key not in st.session_state.tts_audio_cache:
                                        audio_bytes = generate_npc_voice(tts_text, npc_id)
                                        if audio_bytes:
                                            st.session_state.tts_audio_cache[cache_key] = audio_bytes
                                    cached_audio = st.session_state.tts_audio_cache.get(cache_key)
                                    if cached_audio:
                                        audio_b64 = base64.b64encode(cached_audio).decode("ascii")
                                        audio_id = f"npc_audio_{npc_id}_{i}"
                                        components.html(
                                            f"""
                                            <audio id="{audio_id}" autoplay style="display:none">
                                                <source src="data:audio/mp3;base64,{audio_b64}" type="audio/mp3">
                                            </audio>
                                            <script>
                                                var a = document.getElementById("{audio_id}");
                                                if (a) {{
                                                    a.play().catch(function(e){{console.log(e);}});
                                                }}
                                            </script>
                                            """,
                                            height=0,
                                        )
                        else:
                            with st.chat_message("assistant", avatar=npc["icon"]):
                                st.write(strip_clue_tags(msg["content"]))

            # 自动播放最新回复的语音
            autoplay_key = st.session_state.get("tts_autoplay_key")
            if autoplay_key:
                cached_audio = st.session_state.tts_audio_cache.get(autoplay_key)
                if cached_audio:
                    audio_b64 = base64.b64encode(cached_audio).decode("ascii")
                    audio_id = f"autoplay_{autoplay_key}"
                    components.html(
                        f"""
                        <audio id="{audio_id}" autoplay style="display:none">
                            <source src="data:audio/mp3;base64,{audio_b64}" type="audio/mp3">
                        </audio>
                        <script>
                            var a = document.getElementById("{audio_id}");
                            if (a) {{
                                a.play().catch(function(e){{console.log(e);}});
                            }}
                        </script>
                        """,
                        height=0,
                    )
                st.session_state.tts_autoplay_key = None
        
        # 建议问题
        with st.expander("💡 建议问题（点击展开）", expanded=False):
            suggestions = get_question_suggestions(npc_id)
            cols = st.columns(2)
            for i, suggestion in enumerate(suggestions):
                with cols[i % 2]:
                    if st.button(suggestion, key=f"suggestion_{i}", use_container_width=True):
                        st.session_state.chat_histories[npc_id].append({
                            "role": "user",
                            "content": suggestion
                        })
                        
                        response = call_llm(npc_id, suggestion)
                        
                        st.session_state.chat_histories[npc_id].append({
                            "role": "assistant",
                            "content": response
                        })
                        
                        # 有自定义音色的NPC：收到回复后立即预生成语音缓存
                        if npc_id in MINIMAX_TTS_VOICE_IDS:
                            clean = strip_clue_tags(response)
                            tts_text = re.sub(r"[（(][^）)]*[）)]", "", clean).strip()
                            audio_bytes = generate_npc_voice(tts_text, npc_id)
                            if audio_bytes:
                                idx = len(st.session_state.chat_histories[npc_id]) - 1
                                cache_key = f"{npc_id}_{idx}"
                                st.session_state.tts_audio_cache[cache_key] = audio_bytes
                                st.session_state.tts_autoplay_key = cache_key
                        
                        update_task_progress()
                        st.rerun()
    
    # 底部输入框
    if prompt := st.chat_input(f"向 {npc['name']} ({npc['en_name']}) 提问..."):
        with chat_container:
            with st.chat_message("user", avatar="🕵️"):
                st.write(prompt)
                
        st.session_state.chat_histories[npc_id].append({
            "role": "user",
            "content": prompt
        })
        
        with chat_container:
            with st.chat_message("assistant", avatar=npc["icon"]):
                st.write("...")
                response = call_llm(npc_id, prompt)
                st.empty()
        with chat_container:
            with st.chat_message("assistant", avatar=npc["icon"]):
                st.write(strip_clue_tags(response))
        
        st.session_state.chat_histories[npc_id].append({
            "role": "assistant",
            "content": response
        })
        
        # 有自定义音色的NPC：收到回复后立即预生成语音缓存
        if npc_id in MINIMAX_TTS_VOICE_IDS:
            clean = strip_clue_tags(response)
            tts_text = re.sub(r"[（(][^）)]*[）)]", "", clean).strip()
            audio_bytes = generate_npc_voice(tts_text, npc_id)
            if audio_bytes:
                idx = len(st.session_state.chat_histories[npc_id]) - 1
                cache_key = f"{npc_id}_{idx}"
                st.session_state.tts_audio_cache[cache_key] = audio_bytes
                st.session_state.tts_autoplay_key = cache_key
        
        update_task_progress()
        st.rerun()
