"""
Simple SQLite Database Viewer for FloatChat
This script provides a simple web interface to view database tables
"""

import streamlit as st
import sqlite3
import pandas as pd
import os

# Database connection parameters
DATABASE_DIR = os.path.join(os.path.dirname(__file__), "backend", "data")
DATABASE_PATH = os.path.join(DATABASE_DIR, "floatchat.db")

st.set_page_config(
    page_title="FloatChat Database Viewer",
    page_icon="🗄️",
    layout="wide"
)

st.title("🗄️ FloatChat Database Viewer")
st.markdown("---")

@st.cache_resource
def get_connection():
    """Create database connection"""
    try:
        if not os.path.exists(DATABASE_PATH):
            st.error(f"Database file not found at: {DATABASE_PATH}")
            st.info("The database will be created when you start the backend server.")
            return None
        conn = sqlite3.connect(DATABASE_PATH, check_same_thread=False)
        return conn
    except Exception as e:
        st.error(f"Failed to connect to database: {e}")
        return None

def get_tables(conn):
    """Get list of all tables in the database"""
    query = """
        SELECT name 
        FROM sqlite_master 
        WHERE type='table' AND name NOT LIKE 'sqlite_%'
        ORDER BY name;
    """
    try:
        cursor = conn.cursor()
        cursor.execute(query)
        tables = [row[0] for row in cursor.fetchall()]
        cursor.close()
        return tables
    except Exception as e:
        st.error(f"Error fetching tables: {e}")
        return []

def get_table_data(conn, table_name, limit=100):
    """Get data from a specific table"""
    query = f"SELECT * FROM {table_name} LIMIT {limit};"
    try:
        df = pd.read_sql_query(query, conn)
        return df
    except Exception as e:
        st.error(f"Error fetching data from {table_name}: {e}")
        return None

def get_table_info(conn, table_name):
    """Get column information for a table"""
    try:
        cursor = conn.cursor()
        cursor.execute(f"PRAGMA table_info({table_name})")
        columns_raw = cursor.fetchall()
        cursor.close()
        
        # Convert to dict format similar to PostgreSQL output
        columns = []
        for col in columns_raw:
            columns.append({
                'column_name': col[1],
                'data_type': col[2],
                'is_nullable': 'YES' if col[3] == 0 else 'NO',
                'column_default': col[4]
            })
        return columns
    except Exception as e:
        st.error(f"Error fetching table info: {e}")
        return []

def get_table_count(conn, table_name):
    """Get row count for a table"""
    query = f"SELECT COUNT(*) FROM {table_name};"
    try:
        cursor = conn.cursor()
        cursor.execute(query)
        count = cursor.fetchone()[0]
        cursor.close()
        return count
    except Exception as e:
        st.error(f"Error counting rows: {e}")
        return 0

# Main app
conn = get_connection()

if conn:
    # Sidebar
    st.sidebar.header("📊 Database Explorer")
    
    # Get all tables
    tables = get_tables(conn)
    
    if tables:
        st.sidebar.success(f"Found {len(tables)} tables")
        
        # Table selector
        selected_table = st.sidebar.selectbox(
            "Select a table:",
            tables,
            index=0
        )
        
        # Row limit selector
        row_limit = st.sidebar.slider(
            "Number of rows to display:",
            min_value=10,
            max_value=1000,
            value=100,
            step=10
        )
        
        # Refresh button
        if st.sidebar.button("🔄 Refresh Data"):
            st.cache_resource.clear()
            st.rerun()
        
        # Display table info
        if selected_table:
            st.header(f"📋 Table: `{selected_table}`")
            
            # Get table statistics
            col1, col2 = st.columns(2)
            
            with col1:
                total_rows = get_table_count(conn, selected_table)
                st.metric("Total Rows", f"{total_rows:,}")
            
            with col2:
                st.metric("Displaying", f"{min(row_limit, total_rows):,} rows")
            
            # Table schema
            with st.expander("📐 Table Schema", expanded=False):
                columns_info = get_table_info(conn, selected_table)
                if columns_info:
                    schema_df = pd.DataFrame(columns_info)
                    st.dataframe(schema_df, use_container_width=True)
            
            # Table data
            st.subheader("📊 Table Data")
            df = get_table_data(conn, selected_table, row_limit)
            
            if df is not None and not df.empty:
                st.dataframe(df, use_container_width=True, height=500)
                
                # Download button
                csv = df.to_csv(index=False)
                st.download_button(
                    label="📥 Download as CSV",
                    data=csv,
                    file_name=f"{selected_table}.csv",
                    mime="text/csv"
                )
                
                # Show data types
                with st.expander("ℹ️ Data Types", expanded=False):
                    st.write(df.dtypes)
                
                # Show basic statistics for numeric columns
                numeric_cols = df.select_dtypes(include=['number']).columns
                if len(numeric_cols) > 0:
                    with st.expander("📈 Statistics (Numeric Columns)", expanded=False):
                        st.write(df[numeric_cols].describe())
            else:
                st.info(f"Table `{selected_table}` is empty or could not be loaded.")
    else:
        st.warning("No tables found in the database.")
    
    # Custom SQL Query section
    st.sidebar.markdown("---")
    st.sidebar.header("🔍 Custom Query")
    
    with st.sidebar.expander("Run Custom SQL", expanded=False):
        st.warning("⚠️ Be careful with custom queries!")
        custom_query = st.text_area(
            "Enter SQL query:",
            height=100,
            placeholder="SELECT * FROM table_name LIMIT 10;"
        )
        
        if st.button("▶️ Execute Query"):
            if custom_query.strip():
                try:
                    df = pd.read_sql_query(custom_query, conn)
                    st.success("Query executed successfully!")
                    st.dataframe(df, use_container_width=True)
                except Exception as e:
                    st.error(f"Query error: {e}")
            else:
                st.warning("Please enter a query.")
    
    # Connection info
    st.sidebar.markdown("---")
    st.sidebar.info(f"🔗 Connected to SQLite database:\n`{DATABASE_PATH}`")
    
else:
    st.error("❌ Could not connect to the database.")
    st.info(f"Database file should be at: `{DATABASE_PATH}`")
    st.info("The database will be created automatically when you start the backend server.")
