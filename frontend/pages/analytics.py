"""
Analytics page - Premium dashboard with insights
"""
import streamlit as st
from utils.api_client import get_floats, get_system_status
import plotly.express as px
import plotly.graph_objects as go
import pandas as pd


def render():
    """Render analytics page with extraordinary UI"""
    
    # Page header
    st.markdown("""
    <div class="glass-card" style="text-align: center; padding: 2rem; margin-bottom: 2rem;">
        <h2 style="color: white; margin: 0; font-size: 2.5rem; font-weight: 700;">
            📊 Analytics Dashboard
        </h2>
        <p style="color: rgba(255,255,255,0.7); margin-top: 0.75rem; font-size: 1.1rem;">
            Pre-built visualizations and insights from ARGO data
        </p>
    </div>
    """, unsafe_allow_html=True)
    
    # Get data
    with st.spinner("🔄 Loading analytics..."):
        status_data = get_system_status()
        floats_data = get_floats(limit=1000)
    
    if status_data:
        # Overview metrics with premium cards
        st.markdown("### 📈 System Overview")
        
        db_stats = status_data.get("database", {})
        sys_stats = status_data.get("system", {})
        
        col1, col2, col3, col4 = st.columns(4)
        
        with col1:
            st.markdown(f"""
            <div class="glass-card" style="text-align: center; padding: 1.75rem;">
                <div style="font-size: 0.75rem; color: rgba(255,255,255,0.5); font-weight: 600; letter-spacing: 0.1em; margin-bottom: 0.75rem;">
                    DATABASE
                </div>
                <div style="font-size: 2.5rem; font-weight: 700; background: linear-gradient(135deg, #4facfe 0%, #00f2fe 100%); -webkit-background-clip: text; -webkit-text-fill-color: transparent; margin-bottom: 0.5rem;">
                    {db_stats.get("floats", 0):,}
                </div>
                <div style="color: rgba(255,255,255,0.7); font-size: 0.9rem; font-weight: 500;">
                    Total Floats
                </div>
            </div>
            """, unsafe_allow_html=True)
        
        with col2:
            st.markdown(f"""
            <div class="glass-card" style="text-align: center; padding: 1.75rem;">
                <div style="font-size: 0.75rem; color: rgba(255,255,255,0.5); font-weight: 600; letter-spacing: 0.1em; margin-bottom: 0.75rem;">
                    MEASUREMENTS
                </div>
                <div style="font-size: 2.5rem; font-weight: 700; background: linear-gradient(135deg, #667eea 0%, #764ba2 100%); -webkit-background-clip: text; -webkit-text-fill-color: transparent; margin-bottom: 0.5rem;">
                    {db_stats.get("profiles", 0):,}
                </div>
                <div style="color: rgba(255,255,255,0.7); font-size: 0.9rem; font-weight: 500;">
                    Total Profiles
                </div>
            </div>
            """, unsafe_allow_html=True)
        
        with col3:
            st.markdown(f"""
            <div class="glass-card" style="text-align: center; padding: 1.75rem;">
                <div style="font-size: 0.75rem; color: rgba(255,255,255,0.5); font-weight: 600; letter-spacing: 0.1em; margin-bottom: 0.75rem;">
                    SYSTEM
                </div>
                <div style="font-size: 2.5rem; font-weight: 700; background: linear-gradient(135deg, #00d4aa 0%, #00f2fe 100%); -webkit-background-clip: text; -webkit-text-fill-color: transparent; margin-bottom: 0.5rem;">
                    {sys_stats.get('cpu_percent', 0):.1f}%
                </div>
                <div style="color: rgba(255,255,255,0.7); font-size: 0.9rem; font-weight: 500;">
                    CPU Usage
                </div>
            </div>
            """, unsafe_allow_html=True)
        
        with col4:
            st.markdown(f"""
            <div class="glass-card" style="text-align: center; padding: 1.75rem;">
                <div style="font-size: 0.75rem; color: rgba(255,255,255,0.5); font-weight: 600; letter-spacing: 0.1em; margin-bottom: 0.75rem;">
                    MEMORY
                </div>
                <div style="font-size: 2.5rem; font-weight: 700; background: linear-gradient(135deg, #f093fb 0%, #f5576c 100%); -webkit-background-clip: text; -webkit-text-fill-color: transparent; margin-bottom: 0.5rem;">
                    {sys_stats.get('memory_percent', 0):.1f}%
                </div>
                <div style="color: rgba(255,255,255,0.7); font-size: 0.9rem; font-weight: 500;">
                    Memory Usage
                </div>
            </div>
            """, unsafe_allow_html=True)
    
    if floats_data and floats_data.get("floats"):
        floats = floats_data["floats"]
        df = pd.DataFrame(floats)
        
        st.markdown("---")
        st.markdown("### 🌍 Geographic Distribution")
        
        # Map of float locations with modern styling
        if "latitude" in df.columns and "longitude" in df.columns:
            st.markdown("""
            <div class="glass-card" style="padding: 1.5rem;">
            """, unsafe_allow_html=True)
            
            fig = px.scatter_geo(
                df,
                lat="latitude",
                lon="longitude",
                color="status",
                hover_name="float_id",
                title="ARGO Float Locations Worldwide",
                projection="natural earth",
                color_discrete_map={
                    "active": "#00d4aa",
                    "inactive": "#f5576c",
                    "unknown": "#ffd93d"
                }
            )
            
            # Update layout for dark theme
            fig.update_layout(
                title={
                    'font': {'size': 20, 'color': 'white'}
                },
                geo=dict(
                    bgcolor='rgba(0,0,0,0)',
                    landcolor='#1a1a3e',
                    oceancolor='#0f0f23',
                    showocean=True,
                    coastlinecolor='#667eea',
                    showland=True,
                    showcountries=True,
                    countrycolor='rgba(255,255,255,0.2)'
                ),
                paper_bgcolor='rgba(0,0,0,0)',
                plot_bgcolor='rgba(0,0,0,0)',
                font=dict(color='white'),
                legend=dict(
                    bgcolor='rgba(255,255,255,0.05)',
                    bordercolor='rgba(255,255,255,0.18)',
                    borderwidth=1
                )
            )
            
            st.plotly_chart(fig, use_container_width=True)
            st.markdown("</div>", unsafe_allow_html=True)
        
        st.markdown("---")
        st.markdown("### 📊 Float Statistics")
        
        col1, col2 = st.columns(2)
        
        with col1:
            # Status distribution with modern pie chart
            if "status" in df.columns:
                st.markdown("""
                <div class="glass-card" style="padding: 1.5rem;">
                """, unsafe_allow_html=True)
                
                status_counts = df["status"].value_counts()
                fig = px.pie(
                    values=status_counts.values,
                    names=status_counts.index,
                    title="Float Status Distribution",
                    color_discrete_sequence=['#00d4aa', '#f5576c', '#ffd93d']
                )
                
                fig.update_layout(
                    title={'font': {'size': 18, 'color': 'white'}},
                    paper_bgcolor='rgba(0,0,0,0)',
                    plot_bgcolor='rgba(0,0,0,0)',
                    font=dict(color='white'),
                    legend=dict(
                        bgcolor='rgba(255,255,255,0.05)',
                        bordercolor='rgba(255,255,255,0.18)',
                        borderwidth=1
                    )
                )
                
                st.plotly_chart(fig, use_container_width=True)
                st.markdown("</div>", unsafe_allow_html=True)
        
        with col2:
            # BGC capability with modern bar chart
            if "has_bgc" in df.columns:
                st.markdown("""
                <div class="glass-card" style="padding: 1.5rem;">
                """, unsafe_allow_html=True)
                
                bgc_counts = df["has_bgc"].value_counts()
                fig = go.Figure(data=[
                    go.Bar(
                        x=["Standard", "BGC"],
                        y=[bgc_counts.get(False, 0), bgc_counts.get(True, 0)],
                        marker=dict(
                            color=['#667eea', '#00d4aa'],
                            line=dict(color='rgba(255,255,255,0.2)', width=1)
                        )
                    )
                ])
                
                fig.update_layout(
                    title={
                        'text': "BGC Capability Distribution",
                        'font': {'size': 18, 'color': 'white'}
                    },
                    xaxis=dict(
                        title="Type",
                        color='white',
                        gridcolor='rgba(255,255,255,0.1)'
                    ),
                    yaxis=dict(
                        title="Count",
                        color='white',
                        gridcolor='rgba(255,255,255,0.1)'
                    ),
                    paper_bgcolor='rgba(0,0,0,0)',
                    plot_bgcolor='rgba(0,0,0,0)',
                    font=dict(color='white')
                )
                
                st.plotly_chart(fig, use_container_width=True)
                st.markdown("</div>", unsafe_allow_html=True)
        
        st.markdown("---")
        st.markdown("### 📋 Float Data Table")
        
        # Display data table in glass card
        st.markdown("""
        <div class="glass-card" style="padding: 1.5rem;">
        """, unsafe_allow_html=True)
        
        st.dataframe(
            df,
            use_container_width=True,
            hide_index=True
        )
        
        st.markdown("</div>", unsafe_allow_html=True)
        
        # Download option with modern button
        st.markdown("<br>", unsafe_allow_html=True)
        csv = df.to_csv(index=False)
        st.download_button(
            "📥 Download Data (CSV)",
            data=csv,
            file_name="argo_floats.csv",
            mime="text/csv",
            use_container_width=True
        )
    
    else:
        # No data state with helpful message
        st.markdown("""
        <div class="glass-card" style="text-align: center; padding: 4rem 2rem;">
            <div style="font-size: 4rem; margin-bottom: 1.5rem; opacity: 0.3;">📊</div>
            <h3 style="color: white; margin-bottom: 1rem;">No Data Available Yet</h3>
            <p style="color: rgba(255,255,255,0.6); max-width: 500px; margin: 0 auto 2rem; line-height: 1.6;">
                Upload ARGO NetCDF files to start seeing analytics and visualizations.
            </p>
            
            <div style="background: rgba(255,255,255,0.05); border: 1px solid rgba(255,255,255,0.1); border-radius: 12px; padding: 2rem; max-width: 600px; margin: 0 auto; text-align: left;">
                <h4 style="color: white; margin: 0 0 1rem 0;">🚀 Get Started:</h4>
                <ol style="color: rgba(255,255,255,0.7); line-height: 2; margin: 0; padding-left: 1.5rem;">
                    <li>Navigate to the <strong>Settings</strong> page</li>
                    <li>Upload your ARGO NetCDF (.nc) files</li>
                    <li>Wait for processing to complete</li>
                    <li>Return here to view comprehensive analytics</li>
                </ol>
            </div>
        </div>
        """, unsafe_allow_html=True)
        
        if st.button("⚙️ Go to Settings", use_container_width=True):
            st.switch_page("pages/settings.py")
