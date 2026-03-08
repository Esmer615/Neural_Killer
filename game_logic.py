"""
game_logic.py - 游戏机制（成就、得分、验证、进度更新）
"""

from pickletools import read_uint1
import time
import streamlit as st

from data import CHARACTERS, CLUE_DATABASE


def update_game_status():
    """更新游戏状态，检查时间限制"""
    elapsed_time = time.time() - st.session_state.game_start_time
    remaining_time = st.session_state.time_limit - elapsed_time
    
    if remaining_time <= 0:
        st.session_state.game_over = True
    
    return remaining_time


def calculate_score():
    """计算最终得分"""
    base_score = sum(1 for s in st.session_state.clue_states.values() if s != "locked") * 10
    
    elapsed_time = time.time() - st.session_state.game_start_time
    time_bonus = max(0, 500 - int(elapsed_time / 60) * 10)
    
    total_score = base_score + time_bonus
    st.session_state.score = total_score
    return total_score


def update_task_progress():
    """根据调查进展更新任务进度"""
    all_talked = all(len(st.session_state.chat_histories[npc_id]) > 0 for npc_id in CHARACTERS.keys())
    
    discovered_clues = sum(1 for s in st.session_state.clue_states.values() if s != "locked")
    key_clue_ids = {"clue_03", "clue_04", "clue_09", "clue_11", "clue_19"}
    key_clues_collected = any(
        st.session_state.clue_states.get(cid) in {"unlocked", "verified"} for cid in key_clue_ids
    )
    
    evidence_analyzed = discovered_clues >= 8
    
    progress = 0
    if all_talked:
        progress += 33
    if key_clues_collected:
        progress += 33
    if evidence_analyzed:
        progress += 34
    
    st.session_state.investigation_progress = progress


def validate_deduction(suspect_id, clue_ids, modus_operandi, motive):
    """验证用户的推断是否正确"""
    # 1. 验证凶手是否正确（陈工是凶手）
    if suspect_id != "npc4":
        return False
    
    # 2. 验证是否选择了关键线索
    key_clues = ["clue_01", "clue_06", "clue_09", "clue_13"]
    selected_key_clues = [cid for cid in clue_ids if cid in key_clues]
    if len(selected_key_clues) < 2:
        return False
    
    # 3. 验证作案手法描述
    mo_keywords = ["通风口", "Root权限", "电压过载", "时间回滚", "绕过监控", "物理手段", "监控线路"]
    mo_match = sum(1 for keyword in mo_keywords if keyword in modus_operandi)
    if mo_match < 2:
        return False
    
    # 4. 验证动机描述
    motive_keywords = ["剽窃", "论文", "开除", "愤怒", "仇恨", "心血", "死有余辜"]
    motive_match = sum(1 for keyword in motive_keywords if keyword in motive)
    if motive_match < 2:
        return False
    
    return True
