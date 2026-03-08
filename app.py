"""
AI 侦探游戏 - MVP 原型
玩家通过与 5 个 AI NPC 对话，找出凶案真凶

入口文件 - 负责页面配置和路由调度
"""

import streamlit as st

from styles import CUSTOM_CSS
from state import init_session_state
from ui_pages import render_intro, render_guide, render_clue_notes, render_case_deduction, render_truth_flashback
from ui_main import render_sidebar, render_main_area
from ui_components import render_clue_notification


def main():
    st.set_page_config(
        page_title="AI 侦探游戏 - Case File",
        page_icon="🔍",
        layout="wide",
        initial_sidebar_state="expanded"
    )
    
    # 注入自定义 CSS
    st.markdown(CUSTOM_CSS, unsafe_allow_html=True)
    
    # 初始化状态
    init_session_state()
    
    # 页面路由
    if st.session_state.show_intro:
        render_intro()
    elif st.session_state.show_guide:
        render_guide()
    elif st.session_state.show_clue_notes:
        render_clue_notes()
    elif st.session_state.show_case_deduction:
        render_case_deduction()
    elif st.session_state.show_truth_flashback:
        render_truth_flashback()
    else:
        # 渲染正常游戏界面
        render_sidebar()
        render_main_area()
        # 渲染线索解锁通知弹窗
        render_clue_notification()


if __name__ == "__main__":
    main()
