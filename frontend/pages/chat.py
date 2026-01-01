"""
Chat Explorer page - Premium conversational interface
"""
import streamlit as st
import requests
from datetime import datetime
from utils.api_client import query_natural_language, API_BASE_URL
import plotly.graph_objects as go
import json


def render():
    """Render chat explorer page with extraordinary UI"""
    
    # Page header
    st.markdown("""
    <div class="glass-card" style="text-align: center; padding: 2rem; margin-bottom: 2rem;">
        <h2 style="color: white; margin: 0; font-size: 2.5rem; font-weight: 700;">
            💬 Chat Explorer
        </h2>
        <p style="color: rgba(255,255,255,0.7); margin-top: 0.75rem; font-size: 1.1rem;">
            Ask questions about ARGO ocean data in natural language
        </p>
    </div>
    """, unsafe_allow_html=True)
    
    # Initialize session state
    if "messages" not in st.session_state:
        st.session_state.messages = []
    
    if "session_id" not in st.session_state:
        st.session_state.session_id = datetime.now().strftime("%Y%m%d_%H%M%S")
    
    # Chat container with custom styling
    chat_container = st.container()
    
    # Display chat history with beautiful message bubbles
    with chat_container:
        if len(st.session_state.messages) == 0:
            # Welcome message
            st.markdown("""
            <div class="glass-card" style="text-align: center; padding: 3rem 2rem;">
                <div style="font-size: 4rem; margin-bottom: 1rem; opacity: 0.5;">🌊</div>
                <h3 style="color: white; margin-bottom: 1rem;">Start Your Ocean Data Journey</h3>
                <p style="color: rgba(255,255,255,0.6); max-width: 500px; margin: 0 auto; line-height: 1.6;">
                    Ask me anything about ARGO floats, ocean temperature, salinity, BGC parameters, or explore specific regions and time periods.
                </p>
            </div>
            """, unsafe_allow_html=True)
        
        for message in st.session_state.messages:
            role = message["role"]
            content = message["content"]
            
            if role == "user":
                st.markdown(f"""
                <div style="display: flex; justify-content: flex-end; margin-bottom: 1.5rem;">
                    <div class="chat-message user-message">
                        <div style="font-weight: 600; margin-bottom: 0.5rem; opacity: 0.9;">You</div>
                        <div style="line-height: 1.5;">{content}</div>
                    </div>
                </div>
                """, unsafe_allow_html=True)
            else:
                st.markdown(f"""
                <div style="display: flex; justify-content: flex-start; margin-bottom: 1.5rem;">
                    <div class="chat-message assistant-message">
                        <div style="font-weight: 600; margin-bottom: 0.5rem; opacity: 0.9; background: linear-gradient(135deg, #667eea 0%, #80D0C7 100%); -webkit-background-clip: text; -webkit-text-fill-color: transparent;">
                            FloatChat AI
                        </div>
                        <div style="line-height: 1.6;">{content}</div>
                    </div>
                </div>
                """, unsafe_allow_html=True)
                
                # Display data if available
                if "data" in message and message["data"]:
                    with st.expander("📊 View Data", expanded=False):
                        st.json(message["data"])
                
                # Display plot if available
                if "plot" in message and message["plot"]:
                    st.plotly_chart(message["plot"], use_container_width=True)
    
    # Query input section with modern design
    st.markdown("---")
    
    # Pre-fill from home page if available
    default_query = st.session_state.get("query", "")
    if default_query:
        del st.session_state["query"]
    
    # Input container
    st.markdown("""
    <div style="margin-bottom: 1rem;">
        <div style="color: rgba(255,255,255,0.7); font-size: 0.9rem; font-weight: 600; margin-bottom: 0.5rem;">
            💭 Ask a Question
        </div>
    </div>
    """, unsafe_allow_html=True)
    
    col1, col2 = st.columns([5, 1])
    
    with col1:
        user_query = st.text_input(
            "Ask a question:",
            value=default_query,
            placeholder="e.g., Show me temperature profiles in the Arabian Sea",
            label_visibility="collapsed"
        )
    
    with col2:
        send_button = st.button("Send 🚀", use_container_width=True)
    
    # Quick suggestions with modern pill design
    st.markdown("""
    <div style="margin-top: 1.5rem; margin-bottom: 0.75rem;">
        <div style="color: rgba(255,255,255,0.6); font-size: 0.85rem; font-weight: 600; letter-spacing: 0.05em;">
            QUICK SUGGESTIONS
        </div>
    </div>
    """, unsafe_allow_html=True)
    
    col_a, col_b, col_c = st.columns(3)
    
    suggestions = [
        {"icon": "🌡️", "text": "Temperature Profiles", "query": "Show me recent temperature profiles"},
        {"icon": "🗺️", "text": "Float Locations", "query": "List all active ARGO floats"},
        {"icon": "📈", "text": "BGC Parameters", "query": "Show BGC-ARGO floats with oxygen data"}
    ]
    
    for idx, (col, suggestion) in enumerate(zip([col_a, col_b, col_c], suggestions)):
        with col:
            if st.button(f"{suggestion['icon']} {suggestion['text']}", use_container_width=True, key=f"suggest_{idx}"):
                user_query = suggestion['query']
                send_button = True
    
    # Process query
    if send_button and user_query:
        # Add user message
        st.session_state.messages.append({
            "role": "user",
            "content": user_query
        })
        
        # Show loading with custom spinner
        with st.spinner("🤔 Analyzing your question..."):
            try:
                # Query backend
                response = query_natural_language(
                    query=user_query,
                    session_id=st.session_state.session_id
                )
                
                if response:
                    # Add assistant response
                    assistant_message = {
                        "role": "assistant",
                        "content": response.get("answer", "I couldn't process that query."),
                        "data": response.get("data"),
                        "context": response.get("context")
                    }
                    
                    # Check if we should generate a plot
                    if "plot" in user_query.lower() or "show" in user_query.lower():
                        # Try to generate visualization
                        if response.get("data"):
                            plot = generate_plot_from_data(response["data"], user_query)
                            if plot:
                                assistant_message["plot"] = plot
                    
                    st.session_state.messages.append(assistant_message)
                    
                else:
                    st.session_state.messages.append({
                        "role": "assistant",
                        "content": "Sorry, I couldn't connect to the backend. Please make sure the server is running."
                    })
            
            except Exception as e:
                st.session_state.messages.append({
                    "role": "assistant",
                    "content": f"Error: {str(e)}"
                })
        
        # Rerun to update chat
        st.rerun()
    
    # Sidebar options with modern design
    with st.sidebar:
        st.markdown("""
        <div class="glass-card" style="padding: 1.5rem; margin-bottom: 1rem;">
            <h3 style="color: white; margin: 0 0 1rem 0; font-size: 1.2rem;">💬 Chat Options</h3>
        </div>
        """, unsafe_allow_html=True)
        
        if st.button("🗑️ Clear Chat History", use_container_width=True):
            st.session_state.messages = []
            st.rerun()
        
        st.markdown("---")
        
        # Chat stats
        if st.session_state.messages:
            st.markdown(f"""
            <div class="glass-card" style="padding: 1.25rem; text-align: center;">
                <div style="font-size: 2rem; font-weight: 700; background: linear-gradient(135deg, #4facfe 0%, #00f2fe 100%); -webkit-background-clip: text; -webkit-text-fill-color: transparent;">
                    {len(st.session_state.messages) // 2}
                </div>
                <div style="color: rgba(255,255,255,0.7); font-size: 0.9rem; margin-top: 0.5rem;">
                    Questions Asked
                </div>
            </div>
            """, unsafe_allow_html=True)
        
        st.markdown("---")
        
        # Export section
        st.markdown("### 📥 Export")
        if st.session_state.messages:
            # Export chat history
            chat_export = json.dumps(st.session_state.messages, indent=2)
            st.download_button(
                "💾 Download Chat History",
                data=chat_export,
                file_name=f"floatchat_{st.session_state.session_id}.json",
                mime="application/json",
                use_container_width=True
            )


def generate_plot_from_data(data, query):
    """Generate a plot from data based on query intent"""
    
    if not data or len(data) == 0:
        return None
    
    try:
        # Simple scatter plot of float locations
        if "float" in query.lower() and "location" in query.lower():
            lats = [d.get("latitude") for d in data if d.get("latitude")]
            lons = [d.get("longitude") for d in data if d.get("longitude")]
            
            if lats and lons:
                fig = go.Figure(go.Scattergeo(
                    lon=lons,
                    lat=lats,
                    mode='markers',
                    marker=dict(
                        size=10,
                        color='#667eea',
                        line=dict(width=1, color='white')
                    ),
                    hovertemplate='<b>Location</b><br>Lat: %{lat}<br>Lon: %{lon}<extra></extra>'
                ))
                
                fig.update_layout(
                    title={
                        'text': "ARGO Float Locations",
                        'font': {'size': 20, 'color': 'white'}
                    },
                    geo=dict(
                        projection_type='natural earth',
                        showland=True,
                        landcolor='#1a1a3e',
                        oceancolor='#0f0f23',
                        showocean=True,
                        coastlinecolor='#667eea',
                        bgcolor='rgba(0,0,0,0)'
                    ),
                    paper_bgcolor='rgba(0,0,0,0)',
                    plot_bgcolor='rgba(0,0,0,0)',
                    font=dict(color='white')
                )
                
                return fig
        
        return None
    
    except Exception as e:
        print(f"Plot generation error: {e}")
        return None
