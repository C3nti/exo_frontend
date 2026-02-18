"""Dashboard page for monitoring cluster state."""

import streamlit as st
from streamlit_autorefresh import st_autorefresh
from exo_client import ExoClient
import config
from utils.formatters import format_bytes, get_status_emoji
import json

st.set_page_config(
    page_title="Dashboard - Exo AI",
    page_icon="📊",
    layout=config.LAYOUT
)

st.title("📊 Cluster Dashboard")

# Auto-refresh every 5 seconds
count = st_autorefresh(interval=config.DASHBOARD_REFRESH_INTERVAL * 1000, key="dashboard_refresh")

# Initialize client
if 'exo_client' not in st.session_state:
    st.session_state.exo_client = ExoClient(config.EXO_API_BASE_URL)

client = st.session_state.exo_client

# Connection check
if not client.health_check():
    st.error("❌ Cannot connect to Exo API")
    st.warning(f"Please ensure exo is running at `{config.EXO_API_BASE_URL}`")
    st.stop()

st.success("✅ Connected to Exo Cluster")
st.markdown("---")

# Fetch cluster state
try:
    state = client.get_cluster_state()
    
    # Display cluster overview
    col1, col2, col3, col4 = st.columns(4)
    
    instances = state.get('instances', {})
    nodes = state.get('nodes', {})
    
    with col1:
        instance_count = len(instances) if isinstance(instances, dict) else 0
        st.metric("Active Instances", instance_count, help="Number of running model instances")
    
    with col2:
        node_count = len(nodes) if isinstance(nodes, dict) else 0
        st.metric("Connected Nodes", node_count, help="Number of devices in the cluster")
    
    with col3:
        st.metric("Cluster Status", "Online", delta_color="off")
    
    with col4:
        st.metric("Auto-refresh", f"{config.DASHBOARD_REFRESH_INTERVAL}s", delta_color="off")
    
    st.markdown("---")
    
    # Active Instances Section
    st.subheader("🤖 Active Model Instances")
    
    if instances and isinstance(instances, dict) and len(instances) > 0:
        for instance_id, instance_data in instances.items():
            with st.expander(f"📦 Instance: `{instance_id}`", expanded=True):
                if isinstance(instance_data, dict):
                    col_a, col_b = st.columns(2)
                    
                    with col_a:
                        st.write("**Model ID:**", instance_data.get('model_id', 'N/A'))
                        st.write("**Sharding:**", instance_data.get('sharding', 'N/A'))
                        st.write("**Status:**", get_status_emoji('running') + " Running")
                    
                    with col_b:
                        # Display additional metadata
                        if 'memory_delta_by_node' in instance_data:
                            st.write("**Memory Usage:**")
                            for node, mem in instance_data['memory_delta_by_node'].items():
                                st.write(f"  - {node}: {format_bytes(mem)}")
                    
                    # Show raw data in collapsed section
                    with st.expander("View Raw Data"):
                        st.json(instance_data)
                else:
                    st.write(instance_data)
    else:
        st.info("No active instances. Go to the **Models** page to create one.")
    
    st.markdown("---")
    
    # Nodes/Devices Section
    st.subheader("🖥️ Connected Devices")
    
    if nodes and isinstance(nodes, dict) and len(nodes) > 0:
        for node_id, node_data in nodes.items():
            with st.expander(f"💻 Node: `{node_id}`", expanded=True):
                if isinstance(node_data, dict):
                    col_a, col_b = st.columns(2)
                    
                    with col_a:
                        st.write("**Node ID:**", node_id)
                        st.write("**Status:**", get_status_emoji('connected') + " Connected")
                        
                        # Display capabilities if available
                        if 'capabilities' in node_data:
                            caps = node_data['capabilities']
                            if isinstance(caps, dict):
                                st.write("**Capabilities:**")
                                for key, value in caps.items():
                                    st.write(f"  - {key}: {value}")
                    
                    with col_b:
                        # Display resources if available
                        if 'resources' in node_data:
                            resources = node_data['resources']
                            if isinstance(resources, dict):
                                st.write("**Resources:**")
                                for key, value in resources.items():
                                    if 'memory' in key.lower() or 'ram' in key.lower():
                                        st.write(f"  - {key}: {format_bytes(value)}")
                                    else:
                                        st.write(f"  - {key}: {value}")
                    
                    # Show raw data
                    with st.expander("View Raw Data"):
                        st.json(node_data)
                else:
                    st.write(node_data)
    else:
        st.info("No connected devices detected. Devices running exo should auto-discover each other.")
    
    st.markdown("---")
    
    # Raw Cluster State
    with st.expander("🔍 View Full Cluster State (Raw JSON)"):
        st.json(state)
    
except Exception as e:
    st.error(f"Error fetching cluster state: {str(e)}")
    st.exception(e)

# Footer
st.markdown("---")
st.caption(f"🔄 Auto-refreshing every {config.DASHBOARD_REFRESH_INTERVAL} seconds | Last update: Refresh #{count}")
