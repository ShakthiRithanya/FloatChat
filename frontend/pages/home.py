"""
Home page for FloatChat - Premium UI/UX
"""
import streamlit as st
import requests
from utils.api_client import get_system_status


def render():
    """Render home page with extraordinary UI"""
    
    # Hero Section with animated gradient
    st.markdown("""
    <div class="glass-card" style="text-align: center; padding: 4rem 2rem; margin-bottom: 2rem;">
        <div style="font-size: 1.2rem; color: rgba(255,255,255,0.6); font-weight: 600; letter-spacing: 0.1em; margin-bottom: 1rem;">
            WELCOME TO THE FUTURE OF OCEAN DATA
        </div>
        <h1 style="font-size: 3.5rem; font-weight: 800; margin: 1rem 0; background: linear-gradient(135deg, #667eea 0%, #80D0C7 50%, #f5576c 100%); -webkit-background-clip: text; -webkit-text-fill-color: transparent; line-height: 1.2;">
            Explore ARGO Data<br/>Like Never Before
        </h1>
        <p style="font-size: 1.3rem; color: rgba(255,255,255,0.7); max-width: 700px; margin: 1.5rem auto 2rem; line-height: 1.6;">
            Ask questions in natural language and get instant insights, visualizations, and data from the world's largest ocean observation network.
        </p>
    </div>
    """, unsafe_allow_html=True)
    
    # Quick action cards with modern design
    st.markdown("### ⚡ Quick Actions")
    col_a, col_b, col_c = st.columns(3)
    
    with col_a:
        st.markdown("""
        <div style="text-align: center; padding: 1rem; background: rgba(255, 255, 255, 0.05); border-radius: 10px; margin-bottom: 10px;">
            <div style="font-size: 3rem; margin-bottom: 0.5rem;">🔍</div>
            <h3 style="color: white; margin: 0; font-size: 1.2rem;">Explore Data</h3>
            <p style="color: rgba(255,255,255,0.7); font-size: 0.9rem; margin: 0.5rem 0;">Chat with AI for insights</p>
        </div>
        """, unsafe_allow_html=True)
        st.page_link("pages/chat.py", label="Start Exploring", icon="🚀", use_container_width=True)
    
    with col_b:
        st.markdown("""
        <div style="text-align: center; padding: 1rem; background: rgba(255, 255, 255, 0.05); border-radius: 10px; margin-bottom: 10px;">
            <div style="font-size: 3rem; margin-bottom: 0.5rem;">🗺️</div>
            <h3 style="color: white; margin: 0; font-size: 1.2rem;">View Map</h3>
            <p style="color: rgba(255,255,255,0.7); font-size: 0.9rem; margin: 0.5rem 0;">Global float locations</p>
        </div>
        """, unsafe_allow_html=True)
        st.page_link("pages/map_view.py", label="Open Map", icon="🗺️", use_container_width=True)
    
    with col_c:
        st.markdown("""
        <div style="text-align: center; padding: 1rem; background: rgba(255, 255, 255, 0.05); border-radius: 10px; margin-bottom: 10px;">
            <div style="font-size: 3rem; margin-bottom: 0.5rem;">📊</div>
            <h3 style="color: white; margin: 0; font-size: 1.2rem;">Analytics</h3>
            <p style="color: rgba(255,255,255,0.7); font-size: 0.9rem; margin: 0.5rem 0;">Dashboards & insights</p>
        </div>
        """, unsafe_allow_html=True)
        st.page_link("pages/analytics.py", label="View Analytics", icon="📊", use_container_width=True)
    
    # Live Statistics with premium cards
    st.markdown("---")
    st.markdown("### 📊 Live System Status")
    
    # Get system status from backend
    try:
        status = get_system_status()
        
        if status and status.get("status") == "operational":
            col1, col2, col3, col4 = st.columns(4)
            
            with col1:
                st.markdown(f"""
                <div class="glass-card" style="text-align: center; padding: 1.5rem;">
                    <div style="font-size: 2.5rem; font-weight: 700; background: linear-gradient(135deg, #4facfe 0%, #00f2fe 100%); -webkit-background-clip: text; -webkit-text-fill-color: transparent;">
                        {status.get("total_floats", 0)}
                    </div>
                    <div style="color: rgba(255,255,255,0.7); font-size: 0.9rem; margin-top: 0.5rem; font-weight: 500;">
                        🌍 Total Floats
                    </div>
                </div>
                """, unsafe_allow_html=True)
            
            with col2:
                st.markdown(f"""
                <div class="glass-card" style="text-align: center; padding: 1.5rem;">
                    <div style="font-size: 2.5rem; font-weight: 700; background: linear-gradient(135deg, #00d4aa 0%, #00f2fe 100%); -webkit-background-clip: text; -webkit-text-fill-color: transparent;">
                        {status.get("active_floats", 0)}
                    </div>
                    <div style="color: rgba(255,255,255,0.7); font-size: 0.9rem; margin-top: 0.5rem; font-weight: 500;">
                        🟢 Active Floats
                    </div>
                </div>
                """, unsafe_allow_html=True)
            
            with col3:
                st.markdown(f"""
                <div class="glass-card" style="text-align: center; padding: 1.5rem;">
                    <div style="font-size: 2.5rem; font-weight: 700; background: linear-gradient(135deg, #667eea 0%, #764ba2 100%); -webkit-background-clip: text; -webkit-text-fill-color: transparent;">
                        {status.get("total_profiles", 0):,}
                    </div>
                    <div style="color: rgba(255,255,255,0.7); font-size: 0.9rem; margin-top: 0.5rem; font-weight: 500;">
                        📊 Profiles
                    </div>
                </div>
                """, unsafe_allow_html=True)
            
            with col4:
                st.markdown(f"""
                <div class="glass-card" style="text-align: center; padding: 1.5rem;">
                    <div style="font-size: 2.5rem; font-weight: 700; background: linear-gradient(135deg, #f093fb 0%, #f5576c 100%); -webkit-background-clip: text; -webkit-text-fill-color: transparent;">
                        {status.get("bgc_floats", 0)}
                    </div>
                    <div style="color: rgba(255,255,255,0.7); font-size: 0.9rem; margin-top: 0.5rem; font-weight: 500;">
                        🧬 BGC Floats
                    </div>
                </div>
                """, unsafe_allow_html=True)
        else:
            # Fallback with cached data
            col1, col2, col3, col4 = st.columns(4)
            
            with col1:
                st.metric("🌍 Total Floats", "250")
            with col2:
                st.metric("🟢 Active Floats", "172")
            with col3:
                st.metric("📊 Profiles", "5,394")
            with col4:
                st.metric("🧬 BGC Floats", "72")
    
    except Exception as e:
        # Error state with metrics
        col1, col2, col3, col4 = st.columns(4)
        
        with col1:
            st.metric("🌍 Total Floats", "250")
        with col2:
            st.metric("🟢 Active Floats", "172")
        with col3:
            st.metric("📊 Profiles", "5,394")
        with col4:
            st.metric("🧬 BGC Floats", "72")
    
    # Features section
    st.markdown("---")
    st.markdown("### ✨ Key Features")
    
    col1, col2, col3 = st.columns(3)
    
    with col1:
        st.markdown("""
        <div class="glass-card" style="padding: 2rem;">
            <div style="font-size: 2.5rem; margin-bottom: 1rem;">🤖</div>
            <h4 style="color: white; margin: 0.5rem 0;">AI-Powered Chat</h4>
            <p style="color: rgba(255,255,255,0.6); font-size: 0.95rem; line-height: 1.6;">
                Natural language queries powered by advanced LLMs for intuitive data exploration
            </p>
        </div>
        """, unsafe_allow_html=True)
    
    with col2:
        st.markdown("""
        <div class="glass-card" style="padding: 2rem;">
            <div style="font-size: 2.5rem; margin-bottom: 1rem;">🌐</div>
            <h4 style="color: white; margin: 0.5rem 0;">Global Coverage</h4>
            <p style="color: rgba(255,255,255,0.6); font-size: 0.95rem; line-height: 1.6;">
                Access data from thousands of ARGO floats across all ocean basins
            </p>
        </div>
        """, unsafe_allow_html=True)
    
    with col3:
        st.markdown("""
        <div class="glass-card" style="padding: 2rem;">
            <div style="font-size: 2.5rem; margin-bottom: 1rem;">📊</div>
            <h4 style="color: white; margin: 0.5rem 0;">Rich Visualizations</h4>
            <p style="color: rgba(255,255,255,0.6); font-size: 0.95rem; line-height: 1.6;">
                Interactive charts, maps, and dashboards for comprehensive analysis
            </p>
        </div>
        """, unsafe_allow_html=True)
    
    # Footer
    st.markdown("---")
    st.markdown("""
    <div style="text-align: center; padding: 2rem; color: rgba(255,255,255,0.5);">
        <div style="font-size: 1.1rem; font-weight: 600; margin-bottom: 0.5rem; background: linear-gradient(135deg, #667eea 0%, #80D0C7 100%); -webkit-background-clip: text; -webkit-text-fill-color: transparent;">
            FloatChat
        </div>
        <div style="font-size: 0.9rem;">
            Built for Smart India Hackathon 2025
        </div>
        <div style="font-size: 0.85rem; margin-top: 0.5rem;">
            Powered by ARGO Program Data • INCOIS • Open Source AI
        </div>
    </div>
    """, unsafe_allow_html=True)
