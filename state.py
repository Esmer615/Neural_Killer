"""
state.py - 会话状态初始化
"""

import time
import streamlit as st

from data import CHARACTERS, CLUE_DATABASE


def init_session_state():
    """初始化会话状态"""
    # 每个NPC的历史聊天记录
    if "chat_histories" not in st.session_state:
        st.session_state.chat_histories = {
            npc_id: [] for npc_id in CHARACTERS.keys()
        }
    
    if "current_npc" not in st.session_state:
        st.session_state.current_npc = "npc5"  # 默认选中小林（剧情顺序第一个）
    
    # 是否显示指控嫌疑人的面板
    if "show_accuse" not in st.session_state:
        st.session_state.show_accuse = False
    
    # 是否显示案件推断页面
    if "show_case_deduction" not in st.session_state:
        st.session_state.show_case_deduction = False
    
    # 开场动画相关状态
    if "intro_watched" not in st.session_state:
        st.session_state.intro_watched = False
    if "intro_step" not in st.session_state:
        st.session_state.intro_step = 0
    if "show_intro" not in st.session_state:
        st.session_state.show_intro = not st.session_state.intro_watched
    
    # 新手引导相关状态
    if "guide_watched" not in st.session_state:
        st.session_state.guide_watched = True
    if "show_guide" not in st.session_state:
        st.session_state.show_guide = False
    
    # 任务进度相关状态
    if "investigation_progress" not in st.session_state:
        st.session_state.investigation_progress = 0
    if "completed_tasks" not in st.session_state:
        st.session_state.completed_tasks = []
    if "current_tasks" not in st.session_state:
        st.session_state.current_tasks = [
            "与所有嫌疑人进行初步对话",
            "收集关键线索",
            "分析证据并找出矛盾",
            "指认真凶"
        ]
    
    # 线索和关键词相关状态
    if "clues" not in st.session_state:
        st.session_state.clues = []
    if "clue_states" not in st.session_state:
        st.session_state.clue_states = {cid: "locked" for cid in CLUE_DATABASE.keys()}
    if "clue_meta" not in st.session_state:
        st.session_state.clue_meta = {
            cid: {"unlocked_by": None, "verified_by": None, "unlocked_at": None, "verified_at": None}
            for cid in CLUE_DATABASE.keys()
        }
    if "keywords" not in st.session_state:
        st.session_state.keywords = []
    if "show_clue_notes" not in st.session_state:
        st.session_state.show_clue_notes = False
    if "evidence_bag" not in st.session_state:
        st.session_state.evidence_bag = []
    
    # 游戏机制相关状态
    if "game_start_time" not in st.session_state:
        st.session_state.game_start_time = time.time()
    if "time_limit" not in st.session_state:
        st.session_state.time_limit = 60 * 15  
    if "game_over" not in st.session_state:
        st.session_state.game_over = False
    if "score" not in st.session_state:
        st.session_state.score = 0
    if "visited_npcs" not in st.session_state:
        st.session_state.visited_npcs = set()

    # 真相闪回蒙太奇 + 终局页面
    if "show_truth_flashback" not in st.session_state:
        st.session_state.show_truth_flashback = False

    # 线索解锁通知队列（用于屏幕中央弹窗）
    if "pending_clue_notifications" not in st.session_state:
        st.session_state.pending_clue_notifications = []

    # TTS 语音缓存（避免同一消息重复生成导致音色不一致）
    if "tts_audio_cache" not in st.session_state:
        st.session_state.tts_audio_cache = {}

    # TTS 自动播放：存储最新回复的缓存 key，渲染时自动播放后清除
    if "tts_autoplay_key" not in st.session_state:
        st.session_state.tts_autoplay_key = None
