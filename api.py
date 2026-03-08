"""
api.py - LLM API 调用 & 语音合成
"""

import streamlit as st
from openai import OpenAI
import requests

from config import (
    API_KEY,
    BASE_URL,
    MODEL_NAME,
    MINIMAX_TTS_API_KEY,
    MINIMAX_TTS_API_KEY_2,
    MINIMAX_TTS_BASE_URL,
    MINIMAX_TTS_MODEL,
    MINIMAX_TTS_VOICE_IDS,
    _TTS_ACCOUNT2_NPCS,
)
from data import CHARACTERS
from clue_logic import process_npc_response, analyze_clue


def call_llm(npc_id: str, user_message: str) -> str:
    """调用大模型 API"""
    # 记录访问的NPC
    st.session_state.visited_npcs.add(npc_id)
    
    npc = CHARACTERS[npc_id]
    
    client = OpenAI(
        api_key=API_KEY,
        base_url=BASE_URL
    )
    
    system_prompt = CHARACTERS[npc_id]["prompt"]
    
    # 系统提示词 + 历史对话
    messages = [{"role": "system", "content": system_prompt}]
    messages.extend(st.session_state.chat_histories[npc_id])
    messages.append({"role": "user", "content": user_message})
    
    try:
        response = client.chat.completions.create(
            model=MODEL_NAME,
            messages=messages,
        )
        
        content = response.choices[0].message.content

        # 处理回复（仅依赖标签解锁线索）
        clean_content = process_npc_response(content, npc["name"])
        
        # 分析线索并添加到线索列表
        clue = analyze_clue(clean_content, npc_id)
        if clue["keywords"]:
            existing_clue = False
            for existing in st.session_state.clues:
                if existing["content"] == clue["content"]:
                    existing_clue = True
                    break
            
            if not existing_clue:
                st.session_state.clues.append(clue)
                for keyword in clue["keywords"]:
                    if keyword not in st.session_state.keywords:
                        st.session_state.keywords.append(keyword)
        
        return clean_content
    except Exception as e:
        return f"API 调用出错: {str(e)}"


def generate_npc_voice(text: str, npc_id: str) -> bytes | None:
    """
    调用 MiniMax t2a_v2 接口，为指定NPC生成语音。
    根据 npc_id 自动选择对应的自定义音色。
    返回 MP3 音频的二进制数据；如果失败则返回 None。
    """
    if not MINIMAX_TTS_API_KEY:
        return None

    voice_id = MINIMAX_TTS_VOICE_IDS.get(npc_id)
    if not voice_id:
        return None

    api_key = MINIMAX_TTS_API_KEY_2 if npc_id in _TTS_ACCOUNT2_NPCS else MINIMAX_TTS_API_KEY

    headers = {
        "Authorization": f"Bearer {api_key}",
        "Content-Type": "application/json",
    }
    payload = {
        "model": MINIMAX_TTS_MODEL,
        "text": text,
        "stream": False,
        "voice_setting": {
            "voice_id": voice_id,
            "speed": 1,
            "vol": 1,
            "pitch": 0,
        },
        "audio_setting": {
            "sample_rate": 32000,
            "bitrate": 128000,
            "format": "mp3",
            "channel": 1,
        },
        "subtitle_enable": False,
    }

    try:
        resp = requests.post(
            MINIMAX_TTS_BASE_URL,
            json=payload,
            headers=headers,
            timeout=20,
        )
        resp.raise_for_status()
        data = resp.json()
        audio_hex = data.get("data", {}).get("audio")
        if not audio_hex:
            return None
        return bytes.fromhex(audio_hex)
    except Exception:
        return None
