"""
Map View page - Premium geospatial visualization
"""
import streamlit as st
import folium
from streamlit_folium import st_folium
from utils.api_client import get_float_map_data, get_float_trajectory
import plotly.graph_objects as go


def render():
    """Render map view page with extraordinary UI"""
    
    # Page header
    st.markdown("""
    <div class="glass-card" style="text-align: center; padding: 2rem; margin-bottom: 2rem;">
        <h2 style="color: white; margin: 0; font-size: 2.5rem; font-weight: 700;">
            🗺️ Map View
        </h2>
        <p style="color: rgba(255,255,255,0.7); margin-top: 0.75rem; font-size: 1.1rem;">
            Explore ARGO float locations and trajectories worldwide
        </p>
    </div>
    """, unsafe_allow_html=True)
    
    # Filters with modern design
    st.markdown("### 🎛️ Filters")
    col1, col2, col3 = st.columns(3)
    
    with col1:
        status_filter = st.selectbox(
            "Float Status",
            ["All", "active", "inactive"],
            index=0
        )
    
    with col2:
        bgc_filter = st.selectbox(
            "BGC Capability",
            ["All", "BGC Only", "Standard Only"],
            index=0
        )
    
    with col3:
        map_type = st.selectbox(
            "Map Type",
            ["Interactive Map", "3D Globe"],
            index=0
        )
    
    # Prepare filters
    status = None if status_filter == "All" else status_filter
    has_bgc = None if bgc_filter == "All" else (bgc_filter == "BGC Only")
    
    # Get map data
    with st.spinner("🔄 Loading float data..."):
        map_data = get_float_map_data(status=status, has_bgc=has_bgc)
    
    if map_data and map_data.get("features"):
        features = map_data["features"]
        
        st.markdown(f"""
        <div class="glass-card" style="padding: 1rem; margin-bottom: 1.5rem; text-align: center;">
            <span style="font-size: 1.1rem; color: rgba(255,255,255,0.9);">
                📍 Showing <strong style="background: linear-gradient(135deg, #4facfe 0%, #00f2fe 100%); -webkit-background-clip: text; -webkit-text-fill-color: transparent; font-size: 1.3rem;">{len(features)}</strong> ARGO floats
            </span>
        </div>
        """, unsafe_allow_html=True)
        
        if map_type == "Interactive Map":
            # Create Folium map with dark theme
            st.markdown("""
            <div class="glass-card" style="padding: 1.5rem;">
            """, unsafe_allow_html=True)
            
            m = folium.Map(
                location=[0, 75],  # Center on Indian Ocean
                zoom_start=4,
                tiles="CartoDB dark_matter"
            )
            
            # Add markers with custom styling
            for feature in features:
                coords = feature["geometry"]["coordinates"]
                props = feature["properties"]
                
                # Marker color based on status
                color = "green" if props.get("status") == "active" else "red"
                if props.get("has_bgc"):
                    color = "blue"
                
                folium.Marker(
                    location=[coords[1], coords[0]],
                    popup=f"""
                    <div style="font-family: Inter, sans-serif; padding: 0.5rem;">
                        <h4 style="margin: 0 0 0.5rem 0; color: #667eea;">Float {props.get('float_id')}</h4>
                        <p style="margin: 0.25rem 0;"><b>WMO ID:</b> {props.get('wmo_id')}</p>
                        <p style="margin: 0.25rem 0;"><b>Status:</b> {props.get('status')}</p>
                        <p style="margin: 0.25rem 0;"><b>BGC:</b> {'Yes' if props.get('has_bgc') else 'No'}</p>
                        <p style="margin: 0.25rem 0;"><b>Last Update:</b> {props.get('last_update', 'N/A')}</p>
                    </div>
                    """,
                    tooltip=props.get('float_id'),
                    icon=folium.Icon(color=color, icon="ship", prefix="fa")
                ).add_to(m)
            
            # Display map
            st_folium(m, width=1200, height=600)
            st.markdown("</div>", unsafe_allow_html=True)
        
        else:
            # 3D Globe view with Plotly (dark theme)
            st.markdown("""
            <div class="glass-card" style="padding: 1.5rem;">
            """, unsafe_allow_html=True)
            
            lats = [f["geometry"]["coordinates"][1] for f in features]
            lons = [f["geometry"]["coordinates"][0] for f in features]
            float_ids = [f["properties"]["float_id"] for f in features]
            statuses = [f["properties"]["status"] for f in features]
            
            # Color by status with modern palette
            color_map = {"active": "#00d4aa", "inactive": "#f5576c"}
            colors = [color_map.get(s, "#ffd93d") for s in statuses]
            
            fig = go.Figure(go.Scattergeo(
                lon=lons,
                lat=lats,
                text=float_ids,
                mode='markers',
                marker=dict(
                    size=10,
                    color=colors,
                    line=dict(width=1, color='white'),
                    opacity=0.9
                ),
                hovertemplate='<b>%{text}</b><br>Lat: %{lat}<br>Lon: %{lon}<extra></extra>'
            ))
            
            fig.update_layout(
                title={
                    'text': "ARGO Float Global Distribution",
                    'font': {'size': 20, 'color': 'white'}
                },
                geo=dict(
                    projection_type='orthographic',
                    showland=True,
                    landcolor='#1a1a3e',
                    coastlinecolor='#667eea',
                    showocean=True,
                    oceancolor='#0f0f23',
                    showcountries=True,
                    countrycolor='rgba(255,255,255,0.2)',
                    bgcolor='rgba(0,0,0,0)'
                ),
                paper_bgcolor='rgba(0,0,0,0)',
                plot_bgcolor='rgba(0,0,0,0)',
                font=dict(color='white'),
                height=600
            )
            
            st.plotly_chart(fig, use_container_width=True)
            st.markdown("</div>", unsafe_allow_html=True)
        
        # Float trajectory section
        st.markdown("---")
        st.markdown("### 📍 Float Trajectory")
        
        # Select a float to view trajectory
        float_ids = [f["properties"]["float_id"] for f in features]
        selected_float = st.selectbox("Select a float to view its trajectory:", float_ids)
        
        if selected_float:
            with st.spinner(f"🔄 Loading trajectory for {selected_float}..."):
                trajectory_data = get_float_trajectory(selected_float)
            
            if trajectory_data and trajectory_data.get("trajectory"):
                trajectory = trajectory_data["trajectory"]
                
                st.markdown("""
                <div class="glass-card" style="padding: 1.5rem;">
                """, unsafe_allow_html=True)
                
                # Plot trajectory with modern styling
                lats = [p["lat"] for p in trajectory]
                lons = [p["lon"] for p in trajectory]
                dates = [p["date"] for p in trajectory]
                
                fig = go.Figure(go.Scattergeo(
                    lon=lons,
                    lat=lats,
                    mode='lines+markers',
                    line=dict(width=3, color='#667eea'),
                    marker=dict(
                        size=8,
                        color='#f5576c',
                        line=dict(width=1, color='white')
                    ),
                    text=dates,
                    hovertemplate='<b>Date:</b> %{text}<br><b>Lat:</b> %{lat}<br><b>Lon:</b> %{lon}<extra></extra>'
                ))
                
                fig.update_layout(
                    title={
                        'text': f"Trajectory of Float {selected_float}",
                        'font': {'size': 18, 'color': 'white'}
                    },
                    geo=dict(
                        projection_type='natural earth',
                        showland=True,
                        landcolor='#1a1a3e',
                        coastlinecolor='#667eea',
                        showocean=True,
                        oceancolor='#0f0f23',
                        bgcolor='rgba(0,0,0,0)'
                    ),
                    paper_bgcolor='rgba(0,0,0,0)',
                    plot_bgcolor='rgba(0,0,0,0)',
                    font=dict(color='white'),
                    height=500
                )
                
                st.plotly_chart(fig, use_container_width=True)
                st.markdown("</div>", unsafe_allow_html=True)
                
                # Trajectory stats with modern cards
                st.markdown("<br>", unsafe_allow_html=True)
                col1, col2, col3 = st.columns(3)
                
                with col1:
                    st.markdown(f"""
                    <div class="glass-card" style="text-align: center; padding: 1.5rem;">
                        <div style="font-size: 2rem; font-weight: 700; background: linear-gradient(135deg, #4facfe 0%, #00f2fe 100%); -webkit-background-clip: text; -webkit-text-fill-color: transparent;">
                            {len(trajectory)}
                        </div>
                        <div style="color: rgba(255,255,255,0.7); font-size: 0.9rem; margin-top: 0.5rem;">
                            Total Points
                        </div>
                    </div>
                    """, unsafe_allow_html=True)
                
                with col2:
                    st.markdown(f"""
                    <div class="glass-card" style="text-align: center; padding: 1.5rem;">
                        <div style="font-size: 1.3rem; font-weight: 600; color: rgba(255,255,255,0.9);">
                            {dates[0] if dates else 'N/A'}
                        </div>
                        <div style="color: rgba(255,255,255,0.7); font-size: 0.9rem; margin-top: 0.5rem;">
                            First Date
                        </div>
                    </div>
                    """, unsafe_allow_html=True)
                
                with col3:
                    st.markdown(f"""
                    <div class="glass-card" style="text-align: center; padding: 1.5rem;">
                        <div style="font-size: 1.3rem; font-weight: 600; color: rgba(255,255,255,0.9);">
                            {dates[-1] if dates else 'N/A'}
                        </div>
                        <div style="color: rgba(255,255,255,0.7); font-size: 0.9rem; margin-top: 0.5rem;">
                            Last Date
                        </div>
                    </div>
                    """, unsafe_allow_html=True)
            else:
                st.info("📊 No trajectory data available for this float")
    
    else:
        # No data state
        st.markdown("""
        <div class="glass-card" style="text-align: center; padding: 4rem 2rem;">
            <div style="font-size: 4rem; margin-bottom: 1.5rem; opacity: 0.3;">🗺️</div>
            <h3 style="color: white; margin-bottom: 1rem;">No Float Data Available</h3>
            <p style="color: rgba(255,255,255,0.6); max-width: 500px; margin: 0 auto 2rem; line-height: 1.6;">
                Please check your backend connection or upload ARGO data to start exploring.
            </p>
            
            <div style="background: rgba(255,255,255,0.05); border: 1px solid rgba(255,255,255,0.1); border-radius: 12px; padding: 2rem; max-width: 600px; margin: 0 auto; text-align: left;">
                <h4 style="color: white; margin: 0 0 1rem 0;">💡 Tips:</h4>
                <ul style="color: rgba(255,255,255,0.7); line-height: 2; margin: 0; padding-left: 1.5rem;">
                    <li>Make sure the backend server is running</li>
                    <li>Upload ARGO NetCDF files using the Settings page</li>
                    <li>Check the system status on the Home page</li>
                </ul>
            </div>
        </div>
        """, unsafe_allow_html=True)
