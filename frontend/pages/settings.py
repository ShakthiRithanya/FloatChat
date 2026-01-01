"""
Settings page - Premium configuration and data management
"""
import streamlit as st
from utils.api_client import upload_netcdf, get_system_status, API_BASE_URL


def render():
    """Render settings page with extraordinary UI"""
    
    # Page header
    st.markdown("""
    <div class="glass-card" style="text-align: center; padding: 2rem; margin-bottom: 2rem;">
        <h2 style="color: white; margin: 0; font-size: 2.5rem; font-weight: 700;">
            ⚙️ Settings
        </h2>
        <p style="color: rgba(255,255,255,0.7); margin-top: 0.75rem; font-size: 1.1rem;">
            Configure FloatChat and manage your ocean data
        </p>
    </div>
    """, unsafe_allow_html=True)
    
    # Tabs for different settings
    tab1, tab2, tab3 = st.tabs(["📥 Data Upload", "🔧 Configuration", "ℹ️ About"])
    
    with tab1:
        st.markdown("### 📥 Upload ARGO NetCDF Files")
        
        st.markdown("""
        <div class="glass-card" style="padding: 1.5rem; margin-bottom: 1.5rem;">
            <p style="color: rgba(255,255,255,0.8); margin: 0; line-height: 1.6;">
                Upload ARGO float data in NetCDF format (.nc files) to start exploring ocean observations.
                You can upload multiple files at once for batch processing.
            </p>
        </div>
        """, unsafe_allow_html=True)
        
        uploaded_files = st.file_uploader(
            "Choose NetCDF files",
            type=["nc"],
            accept_multiple_files=True,
            help="Select one or more ARGO NetCDF files to upload"
        )
        
        if uploaded_files:
            st.markdown(f"""
            <div class="glass-card" style="padding: 1.25rem; margin-bottom: 1rem; text-align: center;">
                <span style="font-size: 1.1rem; color: rgba(255,255,255,0.9);">
                    📁 <strong style="background: linear-gradient(135deg, #4facfe 0%, #00f2fe 100%); -webkit-background-clip: text; -webkit-text-fill-color: transparent; font-size: 1.3rem;">{len(uploaded_files)}</strong> file(s) selected
                </span>
            </div>
            """, unsafe_allow_html=True)
            
            if st.button("🚀 Upload Files", use_container_width=True):
                progress_bar = st.progress(0)
                status_text = st.empty()
                
                results = []
                for i, file in enumerate(uploaded_files):
                    status_text.markdown(f"""
                    <div class="glass-card" style="padding: 1rem; text-align: center;">
                        <span style="color: rgba(255,255,255,0.9);">
                            🔄 Uploading <strong>{file.name}</strong>...
                        </span>
                    </div>
                    """, unsafe_allow_html=True)
                    
                    try:
                        result = upload_netcdf(file)
                        if result:
                            results.append({"file": file.name, "status": "✅ Success", "details": result})
                        else:
                            results.append({"file": file.name, "status": "❌ Failed", "details": "No response"})
                    except Exception as e:
                        results.append({"file": file.name, "status": "❌ Error", "details": str(e)})
                    
                    progress_bar.progress((i + 1) / len(uploaded_files))
                
                status_text.markdown("""
                <div class="glass-card" style="padding: 1rem; text-align: center; background: rgba(0, 212, 170, 0.1); border-color: rgba(0, 212, 170, 0.3);">
                    <span style="color: #00d4aa; font-weight: 600; font-size: 1.1rem;">
                        ✅ Upload complete!
                    </span>
                </div>
                """, unsafe_allow_html=True)
                
                # Show results
                st.markdown("### 📊 Upload Results")
                for result in results:
                    with st.expander(f"{result['status']} - {result['file']}"):
                        st.json(result["details"])
        
        st.markdown("---")
        st.markdown("### 🌐 Fetch from ARGO FTP")
        
        st.markdown("""
        <div class="glass-card" style="padding: 1.5rem; margin-bottom: 1.5rem;">
            <p style="color: rgba(255,255,255,0.8); margin: 0; line-height: 1.6;">
                Download data directly from ARGO repositories using Float ID or WMO number.
            </p>
        </div>
        """, unsafe_allow_html=True)
        
        col1, col2 = st.columns([3, 1])
        with col1:
            float_id = st.text_input("Float ID / WMO Number", placeholder="e.g., 2903321")
        with col2:
            st.markdown("<br>", unsafe_allow_html=True)
            fetch_button = st.button("Fetch", use_container_width=True)
        
        if fetch_button and float_id:
            st.info(f"🔄 Fetching data for float {float_id}...")
            st.warning("⚠️ This feature requires FTP access and may take several minutes")
    
    with tab2:
        st.markdown("### 🔧 Configuration")
        
        # Backend URL
        st.markdown("""
        <div class="glass-card" style="padding: 1.5rem; margin-bottom: 1.5rem;">
            <div style="color: rgba(255,255,255,0.6); font-size: 0.85rem; font-weight: 600; margin-bottom: 0.5rem;">
                BACKEND API URL
            </div>
            <div style="color: white; font-size: 1.1rem; font-family: monospace;">
                {api_url}
            </div>
        </div>
        """.format(api_url=API_BASE_URL), unsafe_allow_html=True)
        
        # System status
        st.markdown("---")
        st.markdown("### 🏥 System Health")
        
        if st.button("🔄 Refresh Status", use_container_width=True):
            with st.spinner("Checking system status..."):
                status = get_system_status()
                
                if status:
                    st.markdown("""
                    <div class="glass-card" style="padding: 1rem; text-align: center; background: rgba(0, 212, 170, 0.1); border-color: rgba(0, 212, 170, 0.3); margin-bottom: 1.5rem;">
                        <span style="color: #00d4aa; font-weight: 600; font-size: 1.1rem;">
                            ✅ Backend is online
                        </span>
                    </div>
                    """, unsafe_allow_html=True)
                    
                    col1, col2 = st.columns(2)
                    
                    with col1:
                        st.markdown("#### 💾 Database")
                        db_stats = status.get("database", {})
                        
                        st.markdown(f"""
                        <div class="glass-card" style="padding: 1.5rem; margin-bottom: 1rem;">
                            <div style="display: flex; justify-content: space-between; align-items: center; margin-bottom: 1rem;">
                                <span style="color: rgba(255,255,255,0.7);">Floats</span>
                                <span style="font-size: 1.5rem; font-weight: 700; background: linear-gradient(135deg, #4facfe 0%, #00f2fe 100%); -webkit-background-clip: text; -webkit-text-fill-color: transparent;">
                                    {db_stats.get("floats", 0):,}
                                </span>
                            </div>
                            <div style="display: flex; justify-content: space-between; align-items: center;">
                                <span style="color: rgba(255,255,255,0.7);">Profiles</span>
                                <span style="font-size: 1.5rem; font-weight: 700; background: linear-gradient(135deg, #667eea 0%, #764ba2 100%); -webkit-background-clip: text; -webkit-text-fill-color: transparent;">
                                    {db_stats.get("profiles", 0):,}
                                </span>
                            </div>
                        </div>
                        """, unsafe_allow_html=True)
                    
                    with col2:
                        st.markdown("#### 💻 System Resources")
                        sys_stats = status.get("system", {})
                        
                        st.markdown(f"""
                        <div class="glass-card" style="padding: 1.5rem; margin-bottom: 1rem;">
                            <div style="display: flex; justify-content: space-between; align-items: center; margin-bottom: 1rem;">
                                <span style="color: rgba(255,255,255,0.7);">CPU</span>
                                <span style="font-size: 1.5rem; font-weight: 700; background: linear-gradient(135deg, #00d4aa 0%, #00f2fe 100%); -webkit-background-clip: text; -webkit-text-fill-color: transparent;">
                                    {sys_stats.get('cpu_percent', 0):.1f}%
                                </span>
                            </div>
                            <div style="display: flex; justify-content: space-between; align-items: center;">
                                <span style="color: rgba(255,255,255,0.7);">Memory</span>
                                <span style="font-size: 1.5rem; font-weight: 700; background: linear-gradient(135deg, #f093fb 0%, #f5576c 100%); -webkit-background-clip: text; -webkit-text-fill-color: transparent;">
                                    {sys_stats.get('memory_percent', 0):.1f}%
                                </span>
                            </div>
                        </div>
                        """, unsafe_allow_html=True)
                else:
                    st.markdown("""
                    <div class="glass-card" style="padding: 2rem; text-align: center; background: rgba(245, 87, 108, 0.1); border-color: rgba(245, 87, 108, 0.3);">
                        <div style="font-size: 3rem; margin-bottom: 1rem;">❌</div>
                        <h3 style="color: #f5576c; margin-bottom: 1rem;">Cannot Connect to Backend</h3>
                        <div style="text-align: left; color: rgba(255,255,255,0.7); line-height: 1.8;">
                            <p style="margin: 0.5rem 0;"><strong>Troubleshooting:</strong></p>
                            <ol style="margin: 0.5rem 0; padding-left: 1.5rem;">
                                <li>Make sure the backend server is running</li>
                                <li>Check the backend URL in configuration</li>
                                <li>Verify network connectivity</li>
                            </ol>
                        </div>
                    </div>
                    """, unsafe_allow_html=True)
        
        st.markdown("---")
        st.markdown("### 🗑️ Data Management")
        
        col1, col2 = st.columns(2)
        
        with col1:
            if st.button("Clear Vector Store Cache", use_container_width=True):
                st.warning("⚠️ This will clear the vector embeddings cache")
        
        with col2:
            if st.button("Reset Database", use_container_width=True):
                st.error("⚠️ This will delete all data! (Not implemented in demo)")
    
    with tab3:
        st.markdown("### ℹ️ About FloatChat")
        
        st.markdown("""
        <div class="glass-card" style="padding: 2rem; margin-bottom: 1.5rem;">
            <p style="color: rgba(255,255,255,0.9); font-size: 1.1rem; line-height: 1.8; margin: 0;">
                <strong style="background: linear-gradient(135deg, #667eea 0%, #80D0C7 100%); -webkit-background-clip: text; -webkit-text-fill-color: transparent; font-size: 1.3rem;">FloatChat</strong> 
                is an AI-powered conversational interface for exploring ARGO ocean data with natural language queries and interactive visualizations.
            </p>
        </div>
        """, unsafe_allow_html=True)
        
        # Features
        st.markdown("#### 🎯 Key Features")
        
        col1, col2 = st.columns(2)
        
        with col1:
            st.markdown("""
            <div class="glass-card" style="padding: 1.5rem; margin-bottom: 1rem;">
                <ul style="color: rgba(255,255,255,0.8); line-height: 2; margin: 0; padding-left: 1.5rem;">
                    <li>Natural language queries using RAG pipeline</li>
                    <li>Interactive visualizations and maps</li>
                    <li>Real-time data ingestion from NetCDF files</li>
                </ul>
            </div>
            """, unsafe_allow_html=True)
        
        with col2:
            st.markdown("""
            <div class="glass-card" style="padding: 1.5rem; margin-bottom: 1rem;">
                <ul style="color: rgba(255,255,255,0.8); line-height: 2; margin: 0; padding-left: 1.5rem;">
                    <li>Semantic search with vector embeddings</li>
                    <li>Export capabilities for research</li>
                    <li>Global ocean data coverage</li>
                </ul>
            </div>
            """, unsafe_allow_html=True)
        
        # Technology Stack
        st.markdown("#### 🛠️ Technology Stack")
        
        st.markdown("""
        <div class="glass-card" style="padding: 1.5rem; margin-bottom: 1.5rem;">
            <div style="display: grid; grid-template-columns: 1fr 1fr; gap: 1rem; color: rgba(255,255,255,0.8);">
                <div>
                    <strong style="color: white;">Backend:</strong> FastAPI, PostgreSQL, FAISS
                </div>
                <div>
                    <strong style="color: white;">Frontend:</strong> Streamlit, Plotly, Folium
                </div>
                <div>
                    <strong style="color: white;">AI/ML:</strong> Ollama, LangChain, Sentence Transformers
                </div>
                <div>
                    <strong style="color: white;">Data:</strong> xarray, NetCDF4, Parquet
                </div>
            </div>
        </div>
        """, unsafe_allow_html=True)
        
        # Data Sources
        st.markdown("#### 📚 Data Sources")
        
        st.markdown("""
        <div class="glass-card" style="padding: 1.5rem; margin-bottom: 1.5rem;">
            <ul style="color: rgba(255,255,255,0.8); line-height: 2; margin: 0; padding-left: 1.5rem;">
                <li><strong>ARGO FTP:</strong> ftp.ifremer.fr/ifremer/argo</li>
                <li><strong>INCOIS:</strong> https://incois.gov.in/OON/</li>
            </ul>
        </div>
        """, unsafe_allow_html=True)
        
        # Project Info
        st.markdown("""
        <div class="glass-card" style="padding: 2rem; text-align: center;">
            <div style="font-size: 1.2rem; font-weight: 600; margin-bottom: 1rem; background: linear-gradient(135deg, #667eea 0%, #80D0C7 100%); -webkit-background-clip: text; -webkit-text-fill-color: transparent;">
                Built for Smart India Hackathon 2025
            </div>
            <div style="color: rgba(255,255,255,0.6); margin-bottom: 0.5rem;">
                <strong>Version:</strong> 1.0.0
            </div>
            <div style="color: rgba(255,255,255,0.6);">
                <strong>License:</strong> MIT License
            </div>
        </div>
        """, unsafe_allow_html=True)
        
        st.markdown("---")
        
        # Links
        col1, col2, col3 = st.columns(3)
        with col1:
            st.markdown("[![GitHub](https://img.shields.io/badge/GitHub-Repository-blue)](https://github.com)")
        with col2:
            st.markdown("[![Docs](https://img.shields.io/badge/Docs-Documentation-green)](https://docs.example.com)")
        with col3:
            st.markdown("[![Support](https://img.shields.io/badge/Support-Contact-orange)](mailto:support@example.com)")
