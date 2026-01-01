"""
Login Page
"""
import streamlit as st
import time

def render():
    """Render the login page"""
    
    # Custom CSS for Login Page
    st.markdown("""
    <style>
        .login-container {
            display: flex;
            justify-content: center;
            align-items: center;
            height: 80vh;
        }
        
        .login-card {
            background: rgba(255, 255, 255, 0.05);
            backdrop-filter: blur(20px);
            -webkit-backdrop-filter: blur(20px);
            border: 1px solid rgba(255, 255, 255, 0.1);
            border-radius: 24px;
            padding: 3rem;
            width: 100%;
            max-width: 450px;
            box-shadow: 0 20px 60px rgba(0, 0, 0, 0.4);
            animation: fadeIn 0.8s ease-out;
            position: relative;
            overflow: hidden;
            margin: auto;
        }
        
        .login-card::before {
            content: '';
            position: absolute;
            top: 0;
            left: 0;
            right: 0;
            height: 4px;
            background: linear-gradient(90deg, #667eea, #764ba2, #f5576c);
        }
        
        .login-header {
            text-align: center;
            margin-bottom: 2rem;
        }
        
        .login-title {
            font-size: 2rem;
            font-weight: 700;
            background: linear-gradient(135deg, #fff 0%, #a5b4fc 100%);
            -webkit-background-clip: text;
            -webkit-text-fill-color: transparent;
            margin-bottom: 0.5rem;
        }
        
        .login-subtitle {
            color: rgba(255, 255, 255, 0.6);
            font-size: 0.9rem;
        }
        
        .stButton>button {
            width: 100%;
            margin-top: 1rem;
            background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
            border: none;
            padding: 0.75rem;
            font-weight: 600;
            letter-spacing: 0.5px;
        }
        
        .stButton>button:hover {
            transform: translateY(-2px);
            box-shadow: 0 8px 25px rgba(102, 126, 234, 0.4);
        }
        
        /* Input styling overrides */
        [data-testid="stTextInput"] input {
            background: rgba(0, 0, 0, 0.3) !important;
            border: 1px solid rgba(255, 255, 255, 0.1) !important;
        }
        
        [data-testid="stTextInput"] input:focus {
            border-color: #667eea !important;
            box-shadow: 0 0 0 2px rgba(102, 126, 234, 0.2) !important;
        }
        
        @keyframes fadeIn {
            from { opacity: 0; transform: translateY(20px); }
            to { opacity: 1; transform: translateY(0); }
        }
        
        /* Hide sidebar on login page */
        [data-testid="stSidebar"] {
            display: none;
        }
        
        /* Particles background */
        .particles {
            position: fixed;
            top: 0;
            left: 0;
            width: 100%;
            height: 100%;
            z-index: -1;
            pointer-events: none;
            background: radial-gradient(circle at 50% 50%, rgba(102, 126, 234, 0.1) 0%, transparent 60%);
        }
    </style>
    """, unsafe_allow_html=True)
    
    # Background Ambience
    st.markdown('<div class="particles"></div>', unsafe_allow_html=True)
    
    # Layout - Centering mechanism using columns
    col1, col2, col3 = st.columns([1, 2, 1])
    
    with col2:
        st.markdown("""
        <div class='login-container'>
        """, unsafe_allow_html=True)
        
        # Login Card
        st.markdown("""
        <div class='login-card'>
            <div class='login-header'>
                <div style='font-size: 3rem; margin-bottom: 1rem;'>🌊</div>
                <div class='login-title'>Welcome Back</div>
                <div class='login-subtitle'>Sign in to FloatChat ARGO Explorer</div>
            </div>
        </div>
        """, unsafe_allow_html=True)
        
        # Form
        with st.form("login_form", clear_on_submit=False):
            username = st.text_input("Username", placeholder="admin")
            password = st.text_input("Password", type="password", placeholder="••••••••")
            
            submitted = st.form_submit_button("Sign In")
            
            if submitted:
                # Simulate loading
                with st.spinner("Authenticating..."):
                    time.sleep(1)  # UX delay
                    
                    if username == "admin" and password == "admin":
                        st.session_state['authenticated'] = True
                        st.session_state['username'] = username
                        st.success("Login successful!")
                        time.sleep(0.5)
                        st.rerun()
                    else:
                        st.error("Invalid username or password")

        st.markdown("""
        <div style='text-align: center; margin-top: 1.5rem;'>
            <a href='#' style='color: rgba(255,255,255,0.4); text-decoration: none; font-size: 0.8rem;'>Forgot Password?</a>
        </div>
        """, unsafe_allow_html=True)
        
        st.markdown("</div>", unsafe_allow_html=True) # End login-container

