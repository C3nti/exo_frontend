"""Topology visualization page."""

import streamlit as st
from exo_client import ExoClient
import config
from utils.visualizations import create_topology_graph
from utils.formatters import format_bytes, get_status_emoji

st.set_page_config(
    page_title="Topology - Exo AI",
    page_icon="🌐",
    layout=config.LAYOUT
)

st.title("🌐 Cluster Topology")

# Initialize client
if 'exo_client' not in st.session_state:
    st.session_state.exo_client = ExoClient(config.EXO_API_BASE_URL)

client = st.session_state.exo_client

# Connection check
if not client.health_check():
    st.error("❌ Cannot connect to Exo API")
    st.warning(f"Please ensure exo is running at `{config.EXO_API_BASE_URL}`")
    st.stop()

st.markdown("""
This page visualizes the topology of your exo cluster, showing connected devices 
and their relationships.
""")

st.markdown("---")

try:
    state = client.get_cluster_state()
    nodes = state.get('nodes', {})
    
    if nodes and isinstance(nodes, dict) and len(nodes) > 0:
        # Prepare data for topology graph
        graph_nodes = []
        graph_edges = []
        
        for node_id, node_data in nodes.items():
            graph_nodes.append({
                'id': node_id,
                'label': node_id[:8] + '...' if len(node_id) > 8 else node_id,
                'type': 'device'
            })
        
        # Create simple mesh topology (all nodes connected)
        # In a real scenario, this would come from the cluster state
        for i, node1 in enumerate(graph_nodes):
            for node2 in graph_nodes[i+1:]:
                graph_edges.append({
                    'source': node1['id'],
                    'target': node2['id']
                })
        
        # Display topology graph
        st.subheader("Network Topology")
        fig = create_topology_graph(graph_nodes, graph_edges)
        st.plotly_chart(fig, use_container_width=True)
        
        st.markdown("---")
        
        # Device details
        st.subheader("Device Details")
        
        cols = st.columns(min(len(nodes), 3))
        
        for i, (node_id, node_data) in enumerate(nodes.items()):
            with cols[i % 3]:
                st.markdown(f"### {get_status_emoji('connected')} Node {i+1}")
                st.write("**ID:**", node_id[:16] + '...' if len(node_id) > 16 else node_id)
                
                if isinstance(node_data, dict):
                    if 'capabilities' in node_data:
                        st.write("**Capabilities:**")
                        caps = node_data['capabilities']
                        if isinstance(caps, dict):
                            for key, value in list(caps.items())[:3]:  # Show first 3
                                st.write(f"  - {key}: {value}")
                    
                    if 'resources' in node_data:
                        st.write("**Resources:**")
                        resources = node_data['resources']
                        if isinstance(resources, dict):
                            for key, value in list(resources.items())[:3]:  # Show first 3
                                if 'memory' in key.lower():
                                    st.write(f"  - {key}: {format_bytes(value)}")
                                else:
                                    st.write(f"  - {key}: {value}")
                
                with st.expander("Full Node Data"):
                    st.json(node_data)
        
    else:
        st.info("""
        No devices detected in the cluster topology.
        
        **To add devices:**
        1. Start exo on multiple devices on the same network
        2. Devices will automatically discover each other
        3. Refresh this page to see the updated topology
        """)
        
        # Show example topology
        st.subheader("Example Topology")
        example_nodes = [
            {'id': 'device1', 'label': 'Device 1', 'type': 'device'},
            {'id': 'device2', 'label': 'Device 2', 'type': 'device'},
            {'id': 'device3', 'label': 'Device 3', 'type': 'device'},
        ]
        example_edges = [
            {'source': 'device1', 'target': 'device2'},
            {'source': 'device2', 'target': 'device3'},
            {'source': 'device3', 'target': 'device1'},
        ]
        fig = create_topology_graph(example_nodes, example_edges)
        st.plotly_chart(fig, use_container_width=True)
        st.caption("This is an example of how a 3-device cluster would appear.")

except Exception as e:
    st.error(f"Error fetching topology data: {str(e)}")
    st.exception(e)

# Footer
st.markdown("---")
st.caption("🔄 Refresh the page to update topology information")
