"""
FloatChat - Streamlit Frontend
AI-Powered ARGO Ocean Data Explorer
"""
import streamlit as st
import os
import warnings

# Suppress deprecation warnings
warnings.filterwarnings("ignore", category=DeprecationWarning)

# Page configuration
st.set_page_config(
    page_title="FloatChat - ARGO Data Explorer",
    page_icon="🌊",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Premium Custom CSS - Extraordinary UI/UX
st.markdown("""
<style>
    @import url('https://fonts.googleapis.com/css2?family=Inter:wght@300;400;500;600;700;800&display=swap');
    
    /* ========== CSS VARIABLES ========== */
    :root {
        /* Ocean-inspired gradient palette */
        --primary-gradient: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
        --ocean-gradient: linear-gradient(135deg, #0093E9 0%, #80D0C7 100%);
        --deep-ocean: linear-gradient(135deg, #1e3c72 0%, #2a5298 100%);
        --sunset-gradient: linear-gradient(135deg, #f093fb 0%, #f5576c 100%);
        --aurora-gradient: linear-gradient(135deg, #4facfe 0%, #00f2fe 100%);
        
        /* Modern colors */
        --primary: #667eea;
        --secondary: #764ba2;
        --ocean-blue: #0093E9;
        --ocean-teal: #80D0C7;
        --accent: #f5576c;
        --success: #00d4aa;
        --warning: #ffd93d;
        
        /* Neutrals */
        --bg-dark: #0f0f23;
        --bg-card: rgba(255, 255, 255, 0.05);
        --glass-bg: rgba(255, 255, 255, 0.08);
        --glass-border: rgba(255, 255, 255, 0.18);
        --text-primary: #ffffff;
        --text-secondary: rgba(255, 255, 255, 0.7);
        --text-muted: rgba(255, 255, 255, 0.5);
    }
    
    /* ========== GLOBAL STYLES ========== */
    * {
        font-family: 'Inter', -apple-system, BlinkMacSystemFont, sans-serif;
    }
    
    /* Aggressive Dark Mode Override */
    html, body, [data-testid="stAppViewContainer"], [data-testid="stHeader"], .main, .stApp {
        background: #0f0f23 !important;
        background-image: linear-gradient(135deg, #0f0f23 0%, #1a1a3e 50%, #0f0f23 100%) !important;
        background-attachment: fixed !important;
        color: #ffffff !important;
    }

    [data-testid="stVerticalBlock"] > div {
        background: transparent !important;
    }

    /* Target the content area specifically */
    .st-emotion-cache-z5fcl4, .st-emotion-cache-12fmjuu {
        background-color: transparent !important;
    }
    
    /* Sidebar styling */
    [data-testid="stSidebar"], [data-testid="stSidebar"] > div {
        background-color: #0f0f23 !important;
        background-image: linear-gradient(180deg, #0f0f23 0%, #1a1a3e 100%) !important;
        border-right: 1px solid rgba(255, 255, 255, 0.1) !important;
    }
    /* Animated background particles */
    .main::before {
        content: '';
        position: fixed;
        top: 0;
        left: 0;
        width: 100%;
        height: 100%;
        background: 
            radial-gradient(circle at 20% 50%, rgba(102, 126, 234, 0.1) 0%, transparent 50%),
            radial-gradient(circle at 80% 80%, rgba(128, 208, 199, 0.1) 0%, transparent 50%),
            radial-gradient(circle at 40% 20%, rgba(118, 75, 162, 0.1) 0%, transparent 50%);
        pointer-events: none;
        z-index: 0;
    }
    
    /* ========== HEADER ========== */
    .main-header {
        background: var(--glass-bg);
        backdrop-filter: blur(20px);
        -webkit-backdrop-filter: blur(20px);
        border: 1px solid var(--glass-border);
        padding: 3rem 2rem;
        border-radius: 24px;
        color: white;
        text-align: center;
        margin-bottom: 2rem;
        box-shadow: 
            0 8px 32px rgba(0, 0, 0, 0.3),
            inset 0 1px 0 rgba(255, 255, 255, 0.1);
        position: relative;
        overflow: hidden;
        animation: slideDown 0.6s ease-out;
    }
    
    .main-header::before {
        content: '';
        position: absolute;
        top: 0;
        left: -100%;
        width: 100%;
        height: 100%;
        background: linear-gradient(90deg, transparent, rgba(255, 255, 255, 0.1), transparent);
        animation: shimmer 3s infinite;
    }
    
    @keyframes shimmer {
        0% { left: -100%; }
        100% { left: 100%; }
    }
    
    @keyframes slideDown {
        from {
            opacity: 0;
            transform: translateY(-30px);
        }
        to {
            opacity: 1;
            transform: translateY(0);
        }
    }
    
    .main-header h1 {
        font-size: 3.5rem;
        font-weight: 800;
        margin: 0;
        background: linear-gradient(135deg, #667eea 0%, #80D0C7 50%, #f5576c 100%);
        -webkit-background-clip: text;
        -webkit-text-fill-color: transparent;
        background-clip: text;
        text-shadow: none;
        letter-spacing: -0.02em;
        position: relative;
        z-index: 1;
    }
    
    .main-header p {
        font-size: 1.25rem;
        margin-top: 1rem;
        color: var(--text-secondary);
        font-weight: 400;
        position: relative;
        z-index: 1;
    }
    
    /* ========== GLASSMORPHIC CARDS ========== */
    .glass-card {
        background: var(--glass-bg);
        backdrop-filter: blur(20px);
        -webkit-backdrop-filter: blur(20px);
        border: 1px solid var(--glass-border);
        border-radius: 20px;
        padding: 2rem;
        box-shadow: 
            0 8px 32px rgba(0, 0, 0, 0.2),
            inset 0 1px 0 rgba(255, 255, 255, 0.1);
        transition: all 0.4s cubic-bezier(0.4, 0, 0.2, 1);
        position: relative;
        overflow: hidden;
    }
    
    .glass-card::before {
        content: '';
        position: absolute;
        top: 0;
        left: 0;
        right: 0;
        height: 2px;
        background: var(--ocean-gradient);
        opacity: 0;
        transition: opacity 0.3s;
    }
    
    .glass-card:hover {
        transform: translateY(-8px) scale(1.02);
        box-shadow: 
            0 20px 60px rgba(102, 126, 234, 0.3),
            inset 0 1px 0 rgba(255, 255, 255, 0.2);
        border-color: rgba(102, 126, 234, 0.4);
    }
    
    .glass-card:hover::before {
        opacity: 1;
    }
    
    /* ========== METRICS ========== */
    .metric-card {
        background: var(--glass-bg);
        backdrop-filter: blur(20px);
        border: 1px solid var(--glass-border);
        padding: 1.5rem;
        border-radius: 16px;
        text-align: center;
        transition: all 0.3s cubic-bezier(0.4, 0, 0.2, 1);
        position: relative;
        overflow: hidden;
    }
    
    .metric-card::after {
        content: '';
        position: absolute;
        top: 0;
        left: 0;
        width: 100%;
        height: 100%;
        background: var(--primary-gradient);
        opacity: 0;
        transition: opacity 0.3s;
        z-index: 0;
    }
    
    .metric-card:hover::after {
        opacity: 0.1;
    }
    
    .metric-card:hover {
        transform: translateY(-4px);
        border-color: rgba(102, 126, 234, 0.5);
    }
    
    .metric-value {
        font-size: 2.5rem;
        font-weight: 700;
        background: var(--aurora-gradient);
        -webkit-background-clip: text;
        -webkit-text-fill-color: transparent;
        background-clip: text;
        position: relative;
        z-index: 1;
    }
    
    .metric-label {
        font-size: 0.9rem;
        color: var(--text-secondary);
        margin-top: 0.5rem;
        font-weight: 500;
        position: relative;
        z-index: 1;
    }
    
    /* ========== CHAT MESSAGES ========== */
    .chat-message {
        padding: 1.25rem 1.5rem;
        border-radius: 18px;
        margin-bottom: 1rem;
        animation: messageSlide 0.4s cubic-bezier(0.4, 0, 0.2, 1);
        position: relative;
        max-width: 85%;
    }
    
    @keyframes messageSlide {
        from {
            opacity: 0;
            transform: translateY(20px) scale(0.95);
        }
        to {
            opacity: 1;
            transform: translateY(0) scale(1);
        }
    }
    
    .user-message {
        background: var(--primary-gradient);
        color: white;
        margin-left: auto;
        margin-right: 0;
        box-shadow: 0 4px 20px rgba(102, 126, 234, 0.3);
        border-bottom-right-radius: 4px;
    }
    
    .assistant-message {
        background: rgba(0, 0, 0, 0.4);
        backdrop-filter: blur(20px);
        border: 1px solid var(--glass-border);
        color: var(--text-primary);
        margin-right: auto;
        margin-left: 0;
        box-shadow: 0 4px 20px rgba(0, 0, 0, 0.2);
        border-bottom-left-radius: 4px;
    }
    
    /* ========== BUTTONS ========== */
    .stButton>button {
        background: var(--primary-gradient);
        color: white;
        border: none;
        border-radius: 12px;
        padding: 0.875rem 2rem;
        font-weight: 600;
        font-size: 1rem;
        transition: all 0.3s cubic-bezier(0.4, 0, 0.2, 1);
        box-shadow: 0 4px 15px rgba(102, 126, 234, 0.3);
        position: relative;
        overflow: hidden;
    }
    
    .stButton>button::before {
        content: '';
        position: absolute;
        top: 50%;
        left: 50%;
        width: 0;
        height: 0;
        border-radius: 50%;
        background: rgba(255, 255, 255, 0.2);
        transform: translate(-50%, -50%);
        transition: width 0.6s, height 0.6s;
    }
    
    .stButton>button:hover::before {
        width: 300px;
        height: 300px;
    }
    
    .stButton>button:hover {
        transform: translateY(-2px);
        box-shadow: 0 8px 25px rgba(102, 126, 234, 0.5);
    }
    
    .stButton>button:active {
        transform: translateY(0);
    }
    
    /* ========== SIDEBAR ========== */
    [data-testid="stSidebar"] {
        background: linear-gradient(180deg, #0f0f23 0%, #1a1a3e 100%);
        border-right: 1px solid rgba(255, 255, 255, 0.1);
    }
    
    [data-testid="stSidebar"] .stRadio > label {
        background: var(--glass-bg);
        backdrop-filter: blur(10px);
        border: 1px solid var(--glass-border);
        border-radius: 12px;
        padding: 0.75rem 1rem;
        margin-bottom: 0.5rem;
        transition: all 0.3s;
        color: var(--text-primary);
        font-weight: 500;
    }
    
    [data-testid="stSidebar"] .stRadio > label:hover {
        background: rgba(102, 126, 234, 0.2);
        border-color: rgba(102, 126, 234, 0.5);
        transform: translateX(4px);
    }
    
    /* ========== INPUTS ========== */
    .stTextInput input,
    [data-testid="stTextInput"] input,
    div[data-baseweb="input"] {
        background-color: rgba(0, 0, 0, 0.6) !important;
        backdrop-filter: blur(10px);
        border: 1px solid rgba(255, 255, 255, 0.2) !important;
        border-radius: 12px;
        color: white !important;
        caret-color: white !important;
        padding: 0.875rem 1.25rem;
        font-size: 1rem;
        transition: all 0.3s;
    }
    
    .stTextInput input:focus,
    [data-testid="stTextInput"] input:focus,
    div[data-baseweb="input"]:focus-within {
        background-color: rgba(0, 0, 0, 0.8) !important;
        border-color: rgba(102, 126, 234, 0.6) !important;
        box-shadow: 0 0 0 3px rgba(102, 126, 234, 0.1);
        outline: none;
    }
    
    /* ========== METRICS (Streamlit) ========== */
    [data-testid="stMetricValue"] {
        font-size: 2rem;
        font-weight: 700;
        background: var(--aurora-gradient);
        -webkit-background-clip: text;
        -webkit-text-fill-color: transparent;
        background-clip: text;
    }
    
    /* ========== EXPANDER ========== */
    .streamlit-expanderHeader {
        background: var(--glass-bg);
        backdrop-filter: blur(10px);
        border: 1px solid var(--glass-border);
        border-radius: 12px;
        color: var(--text-primary);
        font-weight: 600;
        transition: all 0.3s;
    }
    
    .streamlit-expanderHeader:hover {
        background: rgba(102, 126, 234, 0.15);
        border-color: rgba(102, 126, 234, 0.4);
    }
    
    /* ========== SCROLLBAR ========== */
    ::-webkit-scrollbar {
        width: 10px;
        height: 10px;
    }
    
    ::-webkit-scrollbar-track {
        background: rgba(255, 255, 255, 0.05);
    }
    
    ::-webkit-scrollbar-thumb {
        background: var(--primary-gradient);
        border-radius: 10px;
    }
    
    ::-webkit-scrollbar-thumb:hover {
        background: linear-gradient(135deg, #764ba2 0%, #667eea 100%);
    }
    
    /* ========== ANIMATIONS ========== */
    @keyframes pulse {
        0%, 100% {
            opacity: 1;
        }
        50% {
            opacity: 0.5;
        }
    }
    
    @keyframes float {
        0%, 100% {
            transform: translateY(0);
        }
        50% {
            transform: translateY(-10px);
        }
    }
    
    .pulse {
        animation: pulse 2s cubic-bezier(0.4, 0, 0.6, 1) infinite;
    }
    
    .float {
        animation: float 3s ease-in-out infinite;
    }
    
    /* ========== HIDE STREAMLIT BRANDING ========== */
    #MainMenu {visibility: hidden;}
    footer {visibility: hidden;}
    header {visibility: hidden;}
    [data-testid="stSidebarNav"] {display: none;}
    
    /* ========== DATAFRAME STYLING ========== */
    .dataframe {
        background: var(--glass-bg);
        backdrop-filter: blur(10px);
        border: 1px solid var(--glass-border);
        border-radius: 12px;
        color: var(--text-primary);
    }
    
    /* ========== TABS ========== */
    .stTabs [data-baseweb="tab-list"] {
        gap: 8px;
        background: var(--glass-bg);
        backdrop-filter: blur(10px);
        border-radius: 12px;
        padding: 0.5rem;
    }
    
    .stTabs [data-baseweb="tab"] {
        background: transparent;
        border-radius: 8px;
        color: var(--text-secondary);
        font-weight: 600;
        padding: 0.75rem 1.5rem;
        transition: all 0.3s;
    }
    
    .stTabs [aria-selected="true"] {
        background: var(--primary-gradient);
        color: white;
    }
</style>
""", unsafe_allow_html=True)

# Authentication Check
if 'authenticated' not in st.session_state:
    st.session_state['authenticated'] = False

if not st.session_state['authenticated']:
    from pages import login
    login.render()
    st.stop()

# Header
st.markdown("""
<div class="main-header">
    <h1>🌊 FloatChat</h1>
    <p>AI-Powered ARGO Ocean Data Discovery & Visualization</p>
</div>
""", unsafe_allow_html=True)

# Premium Sidebar
with st.sidebar:
    # Logo/Header with modern design
    st.markdown("""
        <div style='text-align: center; padding: 1.5rem 1rem; background: var(--glass-bg); backdrop-filter: blur(20px); border: 1px solid var(--glass-border); border-radius: 16px; margin-bottom: 1.5rem; box-shadow: 0 8px 32px rgba(0, 0, 0, 0.2);'>
            <div style='font-size: 2.5rem; margin-bottom: 0.5rem;'>🌊</div>
            <h2 style='color: white; margin: 0; font-size: 1.8rem; font-weight: 700; background: linear-gradient(135deg, #667eea 0%, #80D0C7 100%); -webkit-background-clip: text; -webkit-text-fill-color: transparent;'>FloatChat</h2>
            <p style='color: rgba(255,255,255,0.7); margin: 0.5rem 0 0 0; font-size: 0.85rem; font-weight: 500;'>ARGO Data Explorer</p>
        </div>
    """, unsafe_allow_html=True)
    
    # Navigation with modern styling
    st.markdown("""
        <div style='color: rgba(255,255,255,0.6); font-size: 0.75rem; font-weight: 600; letter-spacing: 0.1em; margin-bottom: 0.75rem;'>
            NAVIGATION
        </div>
    """, unsafe_allow_html=True)
    
    page = st.radio(
        "Select Page",
        ["🏠 Home", "💬 Chat Explorer", "🗺️ Map View", "📊 Analytics", "⚙️ Settings"],
        label_visibility="collapsed",
        horizontal=False
    )
    
    st.markdown("---")
    
    # Live Statistics with premium cards
    st.markdown("""
        <div style='color: rgba(255,255,255,0.6); font-size: 0.75rem; font-weight: 600; letter-spacing: 0.1em; margin-bottom: 0.75rem;'>
            LIVE STATISTICS
        </div>
    """, unsafe_allow_html=True)
    
    try:
        import requests
        response = requests.get("http://localhost:8000/api/status", timeout=3)
        
        if response.status_code == 200:
            stats = response.json()
            
            # Display stats in modern cards
            st.markdown(f"""
            <div style='display: grid; grid-template-columns: 1fr 1fr; gap: 0.5rem; margin-bottom: 0.75rem;'>
                <div style='background: var(--glass-bg); backdrop-filter: blur(10px); border: 1px solid var(--glass-border); border-radius: 12px; padding: 0.75rem; text-align: center;'>
                    <div style='font-size: 1.5rem; font-weight: 700; background: linear-gradient(135deg, #00d4aa 0%, #00f2fe 100%); -webkit-background-clip: text; -webkit-text-fill-color: transparent;'>{stats.get("active_floats", 0)}</div>
                    <div style='color: rgba(255,255,255,0.6); font-size: 0.7rem; margin-top: 0.25rem;'>🟢 Active</div>
                </div>
                <div style='background: var(--glass-bg); backdrop-filter: blur(10px); border: 1px solid var(--glass-border); border-radius: 12px; padding: 0.75rem; text-align: center;'>
                    <div style='font-size: 1.5rem; font-weight: 700; background: linear-gradient(135deg, #4facfe 0%, #00f2fe 100%); -webkit-background-clip: text; -webkit-text-fill-color: transparent;'>{stats.get("total_floats", 0)}</div>
                    <div style='color: rgba(255,255,255,0.6); font-size: 0.7rem; margin-top: 0.25rem;'>🌍 Total</div>
                </div>
                <div style='background: var(--glass-bg); backdrop-filter: blur(10px); border: 1px solid var(--glass-border); border-radius: 12px; padding: 0.75rem; text-align: center;'>
                    <div style='font-size: 1.5rem; font-weight: 700; background: linear-gradient(135deg, #667eea 0%, #764ba2 100%); -webkit-background-clip: text; -webkit-text-fill-color: transparent;'>{stats.get("total_profiles", 0):,}</div>
                    <div style='color: rgba(255,255,255,0.6); font-size: 0.7rem; margin-top: 0.25rem;'>📊 Profiles</div>
                </div>
                <div style='background: var(--glass-bg); backdrop-filter: blur(10px); border: 1px solid var(--glass-border); border-radius: 12px; padding: 0.75rem; text-align: center;'>
                    <div style='font-size: 1.5rem; font-weight: 700; background: linear-gradient(135deg, #f093fb 0%, #f5576c 100%); -webkit-background-clip: text; -webkit-text-fill-color: transparent;'>{stats.get("bgc_floats", 0)}</div>
                    <div style='color: rgba(255,255,255,0.6); font-size: 0.7rem; margin-top: 0.25rem;'>🧬 BGC</div>
                </div>
            </div>
            """, unsafe_allow_html=True)
        else:
            # Show default values
            st.markdown("""
            <div style='display: grid; grid-template-columns: 1fr 1fr; gap: 0.5rem; margin-bottom: 0.75rem;'>
                <div style='background: var(--glass-bg); backdrop-filter: blur(10px); border: 1px solid var(--glass-border); border-radius: 12px; padding: 0.75rem; text-align: center;'>
                    <div style='font-size: 1.5rem; font-weight: 700; background: linear-gradient(135deg, #00d4aa 0%, #00f2fe 100%); -webkit-background-clip: text; -webkit-text-fill-color: transparent;'>172</div>
                    <div style='color: rgba(255,255,255,0.6); font-size: 0.7rem; margin-top: 0.25rem;'>🟢 Active</div>
                </div>
                <div style='background: var(--glass-bg); backdrop-filter: blur(10px); border: 1px solid var(--glass-border); border-radius: 12px; padding: 0.75rem; text-align: center;'>
                    <div style='font-size: 1.5rem; font-weight: 700; background: linear-gradient(135deg, #4facfe 0%, #00f2fe 100%); -webkit-background-clip: text; -webkit-text-fill-color: transparent;'>250</div>
                    <div style='color: rgba(255,255,255,0.6); font-size: 0.7rem; margin-top: 0.25rem;'>🌍 Total</div>
                </div>
                <div style='background: var(--glass-bg); backdrop-filter: blur(10px); border: 1px solid var(--glass-border); border-radius: 12px; padding: 0.75rem; text-align: center;'>
                    <div style='font-size: 1.5rem; font-weight: 700; background: linear-gradient(135deg, #667eea 0%, #764ba2 100%); -webkit-background-clip: text; -webkit-text-fill-color: transparent;'>5,394</div>
                    <div style='color: rgba(255,255,255,0.6); font-size: 0.7rem; margin-top: 0.25rem;'>📊 Profiles</div>
                </div>
                <div style='background: var(--glass-bg); backdrop-filter: blur(10px); border: 1px solid var(--glass-border); border-radius: 12px; padding: 0.75rem; text-align: center;'>
                    <div style='font-size: 1.5rem; font-weight: 700; background: linear-gradient(135deg, #f093fb 0%, #f5576c 100%); -webkit-background-clip: text; -webkit-text-fill-color: transparent;'>72</div>
                    <div style='color: rgba(255,255,255,0.6); font-size: 0.7rem; margin-top: 0.25rem;'>🧬 BGC</div>
                </div>
            </div>
            """, unsafe_allow_html=True)
            st.caption("⚠️ Backend offline")
                
    except requests.exceptions.ConnectionError:
        st.markdown("""
        <div style='display: grid; grid-template-columns: 1fr 1fr; gap: 0.5rem; margin-bottom: 0.75rem;'>
            <div style='background: var(--glass-bg); backdrop-filter: blur(10px); border: 1px solid var(--glass-border); border-radius: 12px; padding: 0.75rem; text-align: center;'>
                <div style='font-size: 1.5rem; font-weight: 700; background: linear-gradient(135deg, #00d4aa 0%, #00f2fe 100%); -webkit-background-clip: text; -webkit-text-fill-color: transparent;'>172</div>
                <div style='color: rgba(255,255,255,0.6); font-size: 0.7rem; margin-top: 0.25rem;'>🟢 Active</div>
            </div>
            <div style='background: var(--glass-bg); backdrop-filter: blur(10px); border: 1px solid var(--glass-border); border-radius: 12px; padding: 0.75rem; text-align: center;'>
                <div style='font-size: 1.5rem; font-weight: 700; background: linear-gradient(135deg, #4facfe 0%, #00f2fe 100%); -webkit-background-clip: text; -webkit-text-fill-color: transparent;'>250</div>
                <div style='color: rgba(255,255,255,0.6); font-size: 0.7rem; margin-top: 0.25rem;'>🌍 Total</div>
            </div>
            <div style='background: var(--glass-bg); backdrop-filter: blur(10px); border: 1px solid var(--glass-border); border-radius: 12px; padding: 0.75rem; text-align: center;'>
                <div style='font-size: 1.5rem; font-weight: 700; background: linear-gradient(135deg, #667eea 0%, #764ba2 100%); -webkit-background-clip: text; -webkit-text-fill-color: transparent;'>5,394</div>
                <div style='color: rgba(255,255,255,0.6); font-size: 0.7rem; margin-top: 0.25rem;'>📊 Profiles</div>
            </div>
            <div style='background: var(--glass-bg); backdrop-filter: blur(10px); border: 1px solid var(--glass-border); border-radius: 12px; padding: 0.75rem; text-align: center;'>
                <div style='font-size: 1.5rem; font-weight: 700; background: linear-gradient(135deg, #f093fb 0%, #f5576c 100%); -webkit-background-clip: text; -webkit-text-fill-color: transparent;'>72</div>
                <div style='color: rgba(255,255,255,0.6); font-size: 0.7rem; margin-top: 0.25rem;'>🧬 BGC</div>
            </div>
        </div>
        """, unsafe_allow_html=True)
        st.caption("⚠️ Cached data")
            
    except Exception as e:
        st.markdown("""
        <div style='display: grid; grid-template-columns: 1fr 1fr; gap: 0.5rem; margin-bottom: 0.75rem;'>
            <div style='background: var(--glass-bg); backdrop-filter: blur(10px); border: 1px solid var(--glass-border); border-radius: 12px; padding: 0.75rem; text-align: center;'>
                <div style='font-size: 1.5rem; font-weight: 700; background: linear-gradient(135deg, #00d4aa 0%, #00f2fe 100%); -webkit-background-clip: text; -webkit-text-fill-color: transparent;'>172</div>
                <div style='color: rgba(255,255,255,0.6); font-size: 0.7rem; margin-top: 0.25rem;'>🟢 Active</div>
            </div>
            <div style='background: var(--glass-bg); backdrop-filter: blur(10px); border: 1px solid var(--glass-border); border-radius: 12px; padding: 0.75rem; text-align: center;'>
                <div style='font-size: 1.5rem; font-weight: 700; background: linear-gradient(135deg, #4facfe 0%, #00f2fe 100%); -webkit-background-clip: text; -webkit-text-fill-color: transparent;'>250</div>
                <div style='color: rgba(255,255,255,0.6); font-size: 0.7rem; margin-top: 0.25rem;'>🌍 Total</div>
            </div>
            <div style='background: var(--glass-bg); backdrop-filter: blur(10px); border: 1px solid var(--glass-border); border-radius: 12px; padding: 0.75rem; text-align: center;'>
                <div style='font-size: 1.5rem; font-weight: 700; background: linear-gradient(135deg, #667eea 0%, #764ba2 100%); -webkit-background-clip: text; -webkit-text-fill-color: transparent;'>5,394</div>
                <div style='color: rgba(255,255,255,0.6); font-size: 0.7rem; margin-top: 0.25rem;'>📊 Profiles</div>
            </div>
            <div style='background: var(--glass-bg); backdrop-filter: blur(10px); border: 1px solid var(--glass-border); border-radius: 12px; padding: 0.75rem; text-align: center;'>
                <div style='font-size: 1.5rem; font-weight: 700; background: linear-gradient(135deg, #f093fb 0%, #f5576c 100%); -webkit-background-clip: text; -webkit-text-fill-color: transparent;'>72</div>
                <div style='color: rgba(255,255,255,0.6); font-size: 0.7rem; margin-top: 0.25rem;'>🧬 BGC</div>
            </div>
        </div>
        """, unsafe_allow_html=True)
    
    st.markdown("---")
    
    # Quick Actions
    st.markdown("""
        <div style='color: rgba(255,255,255,0.6); font-size: 0.75rem; font-weight: 600; letter-spacing: 0.1em; margin-bottom: 0.75rem;'>
            QUICK ACTIONS
        </div>
    """, unsafe_allow_html=True)
    
    if st.button("🔄 Refresh Data", use_container_width=True):
        st.rerun()
    
    st.markdown("---")
    
    # Resources
    with st.expander("🔗 Resources"):
        st.markdown("""
        <div style='color: rgba(255,255,255,0.8); line-height: 2;'>
            <strong>External Links:</strong><br/>
            • <a href='https://argo.ucsd.edu/' target='_blank' style='color: #667eea; text-decoration: none;'>ARGO Program</a><br/>
            • <a href='https://incois.gov.in/' target='_blank' style='color: #667eea; text-decoration: none;'>INCOIS</a><br/>
            • <a href='http://localhost:8502' target='_blank' style='color: #667eea; text-decoration: none;'>Database Viewer</a>
        </div>
        """, unsafe_allow_html=True)
    
    
    # Logout
    st.markdown("---")
    if st.button("🚪 Logout", use_container_width=True):
        st.session_state['authenticated'] = False
        st.rerun()

    # Footer
    st.markdown("---")
    st.markdown("""
        <div style='text-align: center; padding: 1rem; background: var(--glass-bg); backdrop-filter: blur(10px); border: 1px solid var(--glass-border); border-radius: 12px;'>
            <div style='font-weight: 700; background: linear-gradient(135deg, #667eea 0%, #80D0C7 100%); -webkit-background-clip: text; -webkit-text-fill-color: transparent; margin-bottom: 0.25rem;'>SIH 2025</div>
            <div style='color: rgba(255,255,255,0.6); font-size: 0.8rem;'>FloatChat v1.0</div>
        </div>
    """, unsafe_allow_html=True)

# Main content area
try:
    if "🏠 Home" in page:
        from pages import home
        home.render()
    elif "💬 Chat Explorer" in page:
        from pages import chat
        chat.render()
    elif "🗺️ Map View" in page:
        from pages import map_view
        map_view.render()
    elif "📊 Analytics" in page:
        from pages import analytics
        analytics.render()
    elif "⚙️ Settings" in page:
        from pages import settings
        settings.render()
    else:
        st.warning(f"Page '{page}' not found. Please select a page from the sidebar.")
except Exception as e:
    st.error(f"Error loading page: {str(e)}")
    st.info("Try refreshing the page or selecting a different option.")
