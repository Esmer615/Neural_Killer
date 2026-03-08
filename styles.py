"""
styles.py - 自定义深色主题 CSS 样式
"""

CUSTOM_CSS = """
<style>
    /* 全局深色背景 */
    .stApp {
        background-color: #0d1117;
    }
    
    /* 页面切换优化 - 添加淡入动画 */
    .main .block-container {
        animation: fadeIn 0.15s ease-in-out;
    }
    
    @keyframes fadeIn {
        from {
            opacity: 0.7;
        }
        to {
            opacity: 1;
        }
    }
    
    /* 减少重绘闪烁 */
    .stApp, [data-testid="stSidebar"], .main {
        will-change: contents;
        transform: translateZ(0);
        backface-visibility: hidden;
    }
    
    /* 只隐藏 footer，保留 header 用于侧边栏切换 */
    #MainMenu {visibility: hidden;}
    footer {visibility: hidden;}
    
    /* 侧边栏收起按钮样式 */
    [data-testid="collapsedControl"] {
        background-color: #161b22 !important;
        color: #58a6ff !important;
    }
    
    /* 侧边栏样式 */
    [data-testid="stSidebar"] {
        background-color: #161b22;
        border-right: 1px solid #30363d;
    }
    
    [data-testid="stSidebar"] [data-testid="stVerticalBlock"] {
        padding-top: 1rem;
    }
    
    /* 主区域标题样式 */
    .main-header {
        color: #f0f6fc;
        font-size: 14px;
        font-weight: 600;
        letter-spacing: 2px;
        padding: 16px 0;
        border-bottom: 1px solid #30363d;
        display: flex;
        align-items: center;
        gap: 12px;
        margin-bottom: 20px;
    }
    
    .header-dot {
        width: 10px;
        height: 10px;
        background-color: #f85149;
        border-radius: 50%;
        display: inline-block;
    }
    
    /* 空状态样式 */
    .empty-state {
        display: flex;
        flex-direction: column;
        align-items: center;
        justify-content: center;
        min-height: 300px;
        color: #8b949e;
        text-align: center;
    }
    
    .empty-state-icon {
        font-size: 64px;
        margin-bottom: 16px;
        opacity: 0.6;
    }
    
    /* 聊天消息样式 */
    [data-testid="stChatMessage"] {
        background-color: #161b22 !important;
        border: 1px solid #30363d !important;
        border-radius: 8px !important;
        padding: 16px !important;
        margin: 8px 0 !important;
    }

    /* 立绘聊天气泡样式 */
    .portrait-bubble {
        background-color: #161b22;
        border: 1px solid #30363d;
        border-radius: 8px;
        padding: 16px;
        margin: 8px 0;
        display: flex;
        gap: 16px;
        align-items: flex-start;
    }
    .portrait-left {
        width: 180px;
        flex: 0 0 180px;
    }
    .portrait-left img {
        width: 100%;
        height: auto;
        display: block;
    }
    .portrait-right {
        flex: 1 1 auto;
    }
    .portrait-name {
        color: #c9d1d9;
        font-weight: 700;
        margin-bottom: 8px;
    }
    .portrait-text {
        color: #c9d1d9;
        line-height: 1.6;
        word-break: break-word;
    }
    
    /* 聊天容器样式 */
    [data-testid="stVerticalBlockBorderWrapper"] {
        background-color: #0d1117 !important;
        border: 1px solid #30363d !important;
        border-radius: 8px !important;
        box-shadow: 0 4px 16px rgba(0, 0, 0, 0.2);
    }
    
    /* --- 修改点：适配 st.chat_input 的深色样式 --- */
    [data-testid="stChatInput"] {
        background-color: #0d1117 !important;
    }
    
    [data-testid="stChatInput"] textarea {
        background-color: #161b22 !important;
        color: #f0f6fc !important;
        border: 1px solid #30363d !important;
        border-radius: 8px !important;
    }
    
    [data-testid="stChatInput"] textarea:focus {
        border-color: #58a6ff !important;
        box-shadow: 0 0 0 2px rgba(88, 166, 255, 0.3) !important;
    }
    /* ----------------------------------------- */
    
    /* 主区域按钮样式 */
    .main .stButton > button {
        background-color: #0b0b0b !important;
        color: #ffffff !important;
        border: 1px solid #2b2b2b !important;
        border-radius: 6px !important;
        font-weight: 600 !important;
        letter-spacing: 1px !important;
    }
    
    .main .stButton > button:hover {
        background-color: #0b0b0b !important;
        border-color: #2b2b2b !important;
    }
    
    /* 分隔线 */
    hr {
        border-color: #30363d !important;
        margin: 16px 0 !important;
    }
    
    /* 标题颜色 */
    h1, h2, h3, h4 {
        color: #f0f6fc !important;
    }
    
    /* 文本颜色 */
    p, span, label, .stMarkdown {
        color: #c9d1d9 !important;
    }
    
    /* Spinner 样式 */
    .stSpinner > div {
        border-top-color: #58a6ff !important;
    }
    
    /* CASE FILE 标题 */
    .case-file-title {
        color: #58a6ff;
        font-size: 18px;
        font-weight: 700;
        letter-spacing: 3px;
        margin-bottom: 20px;
        padding-left: 4px;
    }
    
    /* 嫌疑人卡片按钮 - 统一样式 */
    .suspect-btn button {
        background-color: #21262d !important;
        border: 1px solid #30363d !important;
        border-radius: 8px !important;
        padding: 12px 16px !important;
        text-align: left !important;
        width: 100% !important;
    }
    
    .suspect-btn button:hover {
        background-color: #1c2128 !important;
        border-color: #58a6ff !important;
    }
    
    .suspect-btn.active button {
        border-color: #00d4aa !important;
        border-left: 3px solid #00d4aa !important;
        background-color: rgba(0, 212, 170, 0.08) !important;
    }
    
    /* 底部操作按钮 */
    .action-btn button {
        background-color: #21262d !important;
        color: #c9d1d9 !important;
        border: 1px solid #30363d !important;
    }
    
    .action-btn button:hover {
        background-color: #0b0b0b !important;
        border-color: #2b2b2b !important;
    }
    
    /* 指控按钮 */
    .accuse-btn button {
        background-color: #f85149 !important;
        color: #ffffff !important;
        border: none !important;
        font-weight: 700 !important;
    }
    
    .accuse-btn button:hover {
        background-color: #da3633 !important;
    }

    /* 过场动画按钮样式（白字黑底） */
    .intro-btns .stButton > button {
        background: #0b0b0b !important;
        background-color: #0b0b0b !important;
        color: #ffffff !important;
        border: 1px solid #2b2b2b !important;
        border-radius: 8px !important;
        font-weight: 600 !important;
    }
    .intro-btns .stButton > button:hover {
        background: #0b0b0b !important;
        background-color: #0b0b0b !important;
        border-color: #2b2b2b !important;
    }

    /* 直接按按钮文案锁定样式（避免被默认样式覆盖） */
    button[aria-label="继续 ▶"],
    button[aria-label="跳过"],
    button[aria-label="开始调查 🕵️"],
    button[aria-label="跳过指南"] {
        background: #0b0b0b !important;
        background-color: #0b0b0b !important;
        color: #ffffff !important;
        border: 1px solid #2b2b2b !important;
        border-radius: 8px !important;
        font-weight: 600 !important;
    }
    button[aria-label="继续 ▶"]:hover,
    button[aria-label="跳过"]:hover,
    button[aria-label="开始调查 🕵️"]:hover,
    button[aria-label="跳过指南"]:hover {
        background: #0b0b0b !important;
        background-color: #0b0b0b !important;
        border-color: #2b2b2b !important;
    }

    /* 指南页面按钮样式（默认即黑底白字） */
    .guide-btns .stButton > button {
        background: #0b0b0b !important;
        background-color: #0b0b0b !important;
        color: #ffffff !important;
        border: 1px solid #2b2b2b !important;
        border-radius: 8px !important;
        font-weight: 600 !important;
    }
    .guide-btns .stButton > button:hover {
        background: #0b0b0b !important;
        background-color: #0b0b0b !important;
        border-color: #2b2b2b !important;
    }
    
    /* Radio 隐藏 */
    [data-testid="stRadio"] {
        display: none !important;
    }
    
    /* ===== 开场动画样式 ===== */
    .intro-container {
        background: linear-gradient(135deg, #0d1117 0%, #161b22 100%);
        min-height: 80vh;
        display: flex;
        flex-direction: column;
        justify-content: center;
        align-items: center;
        padding: 20px;
        position: relative;
        width: 100%;
        box-sizing: border-box;
        margin: 0;
    }
    
    .intro-scene {
        background-color: #161b22;
        border: 1px solid #30363d;
        border-radius: 12px;
        padding: 30px;
        max-width: 700px;
        width: 100%;
        box-shadow: 0 8px 32px rgba(0, 0, 0, 0.4);
        position: relative;
        z-index: 1;
        box-sizing: border-box;
        margin: 0 auto;
    }
    
    .intro-bg {
        color: #6e7681;
        font-size: 12px;
        font-style: italic;
        margin-bottom: 16px;
        padding: 8px 12px;
        background-color: #0d1117;
        border-radius: 6px;
        border-left: 3px solid #30363d;
    }
    
    .intro-speaker {
        display: flex;
        align-items: center;
        gap: 12px;
        margin-bottom: 16px;
    }
    
    .intro-speaker-icon {
        font-size: 32px;
    }
    
    .intro-speaker-name {
        color: #58a6ff;
        font-size: 16px;
        font-weight: 600;
    }
    
    .intro-text {
        color: #f0f6fc;
        font-size: 18px;
        line-height: 1.8;
        margin: 20px 0;
    }
    
    .intro-progress {
        color: #6e7681;
        font-size: 12px;
        text-align: center;
        margin-top: 20px;
    }
    
    .intro-hint {
        color: #8b949e;
        font-size: 14px;
        text-align: center;
        margin-top: 16px;
    }
    
    /* 响应式布局 */
    @media (max-width: 768px) {
        .main-header {
            font-size: 12px;
            padding: 12px 0;
        }
        
        .intro-scene {
            padding: 20px;
            margin: 0 10px;
        }
        
        .intro-text {
            font-size: 16px;
        }
    }
    
    /* 滚动条样式 */
    ::-webkit-scrollbar {
        width: 8px;
    }
    
    ::-webkit-scrollbar-track {
        background: #161b22;
    }
    
    ::-webkit-scrollbar-thumb {
        background: #30363d;
        border-radius: 4px;
    }
    
    ::-webkit-scrollbar-thumb:hover {
        background: #484f58;
    }
    
    /* 音效控制 */
    .audio-control {
        position: fixed;
        bottom: 20px;
        right: 20px;
        background-color: #161b22;
        border: 1px solid #30363d;
        border-radius: 50%;
        width: 50px;
        height: 50px;
        display: flex;
        align-items: center;
        justify-content: center;
        cursor: pointer;
        z-index: 1000;
        box-shadow: 0 4px 12px rgba(0, 0, 0, 0.3);
    }
</style>
"""
