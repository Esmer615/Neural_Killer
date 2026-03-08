"""
clue_logic.py - 线索处理与分析逻辑
"""

import re
import time
import streamlit as st

from data import CHARACTERS, CLUE_DATABASE


def process_npc_response(response_text: str, npc_name: str) -> str:
    """处理NPC回复，仅根据回复中的标签解锁/验证线索"""
    unlock_pattern = r"\[UNLOCK_CLUE:\s*([^\]]+?)\]"
    confirm_pattern = r"\[CONFIRM:\s*([^\]]+?)\]"

    unlock_matches = re.findall(unlock_pattern, response_text)
    confirm_matches = re.findall(confirm_pattern, response_text)

    new_unlocks = []
    new_confirms = []
    
    # 处理 UNLOCK_CLUE 标签
    for cid in unlock_matches:
        cid = cid.strip()
        if cid in CLUE_DATABASE and st.session_state.clue_states.get(cid) == "locked":
            st.session_state.clue_states[cid] = "unlocked"
            new_unlocks.append(CLUE_DATABASE[cid].get("title", cid))

    # 处理 CONFIRM 标签（即使之前没有被 unlocked 也能 confirm）
    for cid in confirm_matches:
        cid = cid.strip()
        if cid in CLUE_DATABASE:
            st.session_state.clue_states[cid] = "verified"
            new_confirms.append(CLUE_DATABASE[cid].get("title", cid))

    if new_unlocks:
        for title in sorted(set(new_unlocks)):
            st.session_state.pending_clue_notifications.append(
                {"icon": "🔓", "text": f"获得表面线索：{title}", "color": "#58a6ff"}
            )
    if new_confirms:
        for title in sorted(set(new_confirms)):
            st.session_state.pending_clue_notifications.append(
                {"icon": "✅", "text": f"真相已揭露：{title}", "color": "#00d4aa"}
            )

    clean_text = re.sub(unlock_pattern, "", response_text)
    clean_text = re.sub(confirm_pattern, "", clean_text)
    return clean_text.strip()


def strip_clue_tags(text: str) -> str:
    """渲染用：兜底移除线索标签，避免历史消息残留标签展示给玩家。"""
    if not text:
        return text
    text = re.sub(r"\[UNLOCK_CLUE:\s*([^\]]+?)\]", "", text)
    text = re.sub(r"\[CONFIRM:\s*([^\]]+?)\]", "", text)
    text = text.replace("->", "")
    return text.strip()


def extract_keywords(text: str) -> list:
    """从文本中提取关键词和线索"""
    keyword_patterns = [
        r'(监控录像|监控设备|监控室)',
        r'(服务器|系统时间|时间修改|日志)',
        r'(脑机接口|电压|设备故障)',
        r'(安眠药|撤资协议|核心数据)',
        r'(后门|主控室|档案室)',
        r'(20:00|20:15|20:30|21:00|案发时间)',
        r'(陈工|小林|雷诺|苏珊|艾娃)',
        r'(看到|听到|发现|目击)',
        r'(不在场证明|谎言|秘密|真相)'
    ]
    
    extracted_keywords = []
    for pattern in keyword_patterns:
        matches = re.findall(pattern, text, re.IGNORECASE)
        for match in matches:
            if match not in extracted_keywords:
                extracted_keywords.append(match)
    
    return extracted_keywords


def analyze_clue(response: str, npc_id: str) -> dict:
    """分析对话内容，提取线索"""
    npc = CHARACTERS[npc_id]
    
    keywords = extract_keywords(response)
    
    clue = {
        "id": f"clue_{len(st.session_state.clues) + 1}",
        "content": response[:100] + "..." if len(response) > 100 else response,
        "npc": npc["name"],
        "keywords": keywords,
        "timestamp": time.time(),
        "importance": "medium"
    }
    
    important_keywords = ["看到", "听到", "发现", "监控录像", "时间修改", "不在场证明"]
    if any(keyword in keywords for keyword in important_keywords):
        clue["importance"] = "high"
    
    return clue
