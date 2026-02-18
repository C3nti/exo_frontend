"""Main Streamlit application for Exo AI Cluster Frontend."""

import streamlit as st
from exo_client import ExoClient
import config

# Page configuration
st.set_page_config(
    page_title=config.PAGE_TITLE,
    page_icon=config.PAGE_ICON,
    layout=config.LAYOUT,
    initial_sidebar_state="expanded"
)

# Initialize client in session state
if 'exo_client' not in st.session_state:
    st.session_state.exo_client = ExoClient(config.EXO_API_BASE_URL)

# Main page
st.title("🤖 Exo AI Cluster Frontend")
st.markdown("---")

# Connection status check
client = st.session_state.exo_client

col1, col2 = st.columns([3, 1])

with col1:
    st.markdown("""
    Welcome to the Exo AI Cluster Frontend! This application provides a user-friendly interface 
    for managing and interacting with your exo AI cluster.
    
    ### Features:
    - 📊 **Dashboard**: Monitor cluster state and connected devices
    - 🤖 **Models**: Browse and manage AI model instances
    - 💬 **Chat**: Interactive chat interface with deployed models
    - 🎨 **Image Generation**: Generate images from text prompts
    - 🌐 **Topology**: Visualize cluster device connections
    """)

with col2:
    st.markdown("### Connection Status")
    if client.health_check():
        st.success("✅ Connected to Exo API")
        st.info(f"API: `{config.EXO_API_BASE_URL}`")
    else:
        st.error("❌ Cannot connect to Exo API")
        st.warning(f"""
        Please ensure exo is running at:
        `{config.EXO_API_BASE_URL}`
        
        Start exo with:
        ```bash
        python -m exo.main
        ```
        """)

st.markdown("---")

# Quick stats
if client.health_check():
    try:
        state = client.get_cluster_state()
        
        st.markdown("### Quick Stats")
        
        metric_cols = st.columns(4)
        
        # Extract instance count
        instances = state.get('instances', {})
        instance_count = len(instances) if isinstance(instances, dict) else 0
        
        with metric_cols[0]:
            st.metric("Active Instances", instance_count)
        
        with metric_cols[1]:
            # Count nodes/devices
            nodes = state.get('nodes', {})
            node_count = len(nodes) if isinstance(nodes, dict) else 0
            st.metric("Connected Devices", node_count)
        
        with metric_cols[2]:
            st.metric("API Status", "Online", delta_color="off")
        
        with metric_cols[3]:
            st.metric("Cluster Mode", "Distributed", delta_color="off")
        
    except Exception as e:
        st.warning(f"Could not fetch cluster stats: {str(e)}")

st.markdown("---")
st.markdown("""
### Getting Started

1. **Start Exo**: Make sure your exo cluster is running
2. **Navigate**: Use the sidebar to access different features
3. **Chat**: Go to the Chat page to interact with AI models
4. **Monitor**: Check the Dashboard for cluster status

For more information, visit the [exo GitHub repository](https://github.com/exo-explore/exo).
""")
