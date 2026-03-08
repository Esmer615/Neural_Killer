"""
config.py - 全局配置常量（API、路径等）
"""

import os

# 基础路径
BASE_DIR = os.path.dirname(os.path.abspath(__file__))

# 开场动画视频路径
INTRO_VIDEO_PATH = os.path.join(BASE_DIR, "入场动画.mp4")

# API 配置（优先读取环境变量）
API_KEY = (
    os.environ.get("API_KEY")
    or "sk-f2e357b79e544be08d5538ed63d6ff24"
)
BASE_URL = "https://api.deepseek.com"
MODEL_NAME = "deepseek-chat"

# MiniMax 语音合成配置
MINIMAX_TTS_API_KEY = (
    os.environ.get("MINIMAX_TTS_API_KEY")
    or "sk-api-f5EEEwdG4hfZ-OWwkhSlQPUO7T5RNQFr8EfswG_AyDPyC7YBQeo1XR2-pSVxo3cGzHBJOkHKACCPh-fU6-f6sRLmY90E8_MFy4rz7HmE7YpvHa5YQsVJeIU"
)
MINIMAX_TTS_API_KEY_2 = (
    os.environ.get("MINIMAX_TTS_API_KEY_2")
    or "sk-api-uStXxWuQPENpMmg58nAiw_haS7g6-EpxqofJzYOLPWH7FOwtUkxSs2StZcyd8wIxiQvcGNPvQvzOhoJgNcV9nc71f3qiV_3rTYeuiPbwu6jKqGxHKFBrtDQ"
)
MINIMAX_TTS_BASE_URL = "https://api.minimaxi.com/v1/t2a_v2"
MINIMAX_TTS_MODEL = "speech-02-hd"
# 每个NPC独立的音色ID（通过Voice Design API创建，绑定对应API Key账户）
MINIMAX_TTS_VOICE_IDS = {
    "npc3": "ttv-voice-2026030800314526-OXjUeJXt",  # 苏珊
    "npc2": "ttv-voice-2026030800344826-Ctn56RuR",  # 雷诺
    "npc5": "ttv-voice-2026030800415726-hVpJcMAW",  # 小林
    "npc1": "ttv-voice-2026030800563126-AVDGKO5n",  # 艾娃（账户2）
    "npc4": "ttv-voice-2026030800590726-o9Tx9eXO",  # 陈工（账户2）
}
# 使用第二个API Key的NPC
_TTS_ACCOUNT2_NPCS = {"npc1", "npc4"}
