"""Models page for browsing and managing model instances."""

import streamlit as st
from exo_client import ExoClient
import config
from utils.formatters import format_bytes, format_model_name, get_status_emoji
import json

st.set_page_config(
    page_title="Models - Exo AI",
    page_icon="🤖",
    layout=config.LAYOUT
)

st.title("🤖 Model Management")

# Initialize client
if 'exo_client' not in st.session_state:
    st.session_state.exo_client = ExoClient(config.EXO_API_BASE_URL)

client = st.session_state.exo_client

# Connection check
if not client.health_check():
    st.error("❌ Cannot connect to Exo API")
    st.warning(f"Please ensure exo is running at `{config.EXO_API_BASE_URL}`")
    st.stop()

# Tabs for different sections
tab1, tab2, tab3 = st.tabs(["📋 Available Models", "➕ Create Instance", "🗑️ Manage Instances"])

# Tab 1: Available Models
with tab1:
    st.subheader("Available Models")
    
    try:
        models = client.list_models()
        
        if models:
            st.success(f"Found {len(models)} available models")
            
            # Display models
            for i, model in enumerate(models):
                if isinstance(model, dict):
                    model_id = model.get('id', model.get('model_id', f'Model {i+1}'))
                    
                    with st.expander(f"📦 {format_model_name(model_id)}", expanded=False):
                        col1, col2 = st.columns(2)
                        
                        with col1:
                            st.write("**Model ID:**", model_id)
                            if 'size' in model:
                                st.write("**Size:**", format_bytes(model['size']))
                            if 'type' in model:
                                st.write("**Type:**", model['type'])
                        
                        with col2:
                            if 'description' in model:
                                st.write("**Description:**", model['description'])
                        
                        # Show all model data
                        with st.expander("View Full Model Info"):
                            st.json(model)
                else:
                    st.write(f"- {model}")
        else:
            st.info("No models found. This may be normal if the models list is managed differently.")
            
    except Exception as e:
        st.warning(f"Could not fetch models list: {str(e)}")
        st.info("You can still create instances using model IDs directly.")

# Tab 2: Create Instance
with tab2:
    st.subheader("Create New Model Instance")
    
    st.markdown("""
    Create a new model instance by entering a model ID. The system will preview 
    available placements and let you choose how to deploy the model.
    """)
    
    # Model ID input
    model_id = st.text_input(
        "Model ID",
        placeholder="e.g., llama-3.2-1b or mlx-community/Llama-3.2-1B-Instruct-4bit",
        help="Enter the model ID you want to deploy"
    )
    
    if st.button("🔍 Preview Placements", disabled=not model_id):
        if model_id:
            try:
                with st.spinner("Fetching placement previews..."):
                    preview_data = client.preview_instance(model_id)
                    
                    previews = preview_data.get('previews', [])
                    
                    if previews:
                        st.success(f"Found {len(previews)} valid placement(s)")
                        
                        # Store previews in session state
                        st.session_state.placement_previews = previews
                        st.session_state.preview_model_id = model_id
                        
                        # Display previews
                        for i, preview in enumerate(previews):
                            error = preview.get('error')
                            
                            if error:
                                st.error(f"Placement {i+1}: {error}")
                                continue
                            
                            with st.expander(f"✅ Placement Option {i+1}", expanded=(i==0)):
                                col1, col2 = st.columns(2)
                                
                                with col1:
                                    st.write("**Model:**", preview.get('model_id', model_id))
                                    st.write("**Sharding:**", preview.get('sharding', 'N/A'))
                                    st.write("**Instance Type:**", preview.get('instance_meta', 'N/A'))
                                
                                with col2:
                                    memory_delta = preview.get('memory_delta_by_node', {})
                                    if memory_delta:
                                        st.write("**Memory Requirements:**")
                                        for node, mem in memory_delta.items():
                                            st.write(f"  - {node}: {format_bytes(mem)}")
                                
                                # Create instance button
                                if st.button(f"🚀 Deploy with Placement {i+1}", key=f"deploy_{i}"):
                                    try:
                                        instance_config = {
                                            "instance": preview.get('instance', {})
                                        }
                                        
                                        with st.spinner("Creating instance..."):
                                            result = client.create_instance(instance_config)
                                            st.success(f"✅ Instance creation initiated!")
                                            st.json(result)
                                            st.info("Go to the Dashboard to see your new instance.")
                                    except Exception as create_error:
                                        st.error(f"Failed to create instance: {str(create_error)}")
                                
                                # Show raw preview data
                                with st.expander("View Raw Preview Data"):
                                    st.json(preview)
                    else:
                        st.warning("No valid placements found for this model.")
                        
            except Exception as e:
                st.error(f"Error previewing placements: {str(e)}")
                st.exception(e)

# Tab 3: Manage Instances
with tab3:
    st.subheader("Manage Active Instances")
    
    try:
        state = client.get_cluster_state()
        instances = state.get('instances', {})
        
        if instances and isinstance(instances, dict) and len(instances) > 0:
            st.info(f"Found {len(instances)} active instance(s)")
            
            for instance_id, instance_data in instances.items():
                with st.expander(f"📦 {instance_id}", expanded=True):
                    if isinstance(instance_data, dict):
                        col1, col2, col3 = st.columns([2, 2, 1])
                        
                        with col1:
                            st.write("**Model:**", instance_data.get('model_id', 'N/A'))
                            st.write("**Sharding:**", instance_data.get('sharding', 'N/A'))
                        
                        with col2:
                            st.write("**Status:**", get_status_emoji('running') + " Running")
                            st.write("**Instance ID:**", instance_id)
                        
                        with col3:
                            if st.button("🗑️ Delete", key=f"delete_{instance_id}", type="secondary"):
                                try:
                                    with st.spinner("Deleting instance..."):
                                        result = client.delete_instance(instance_id)
                                        st.success("Instance deleted!")
                                        st.rerun()
                                except Exception as del_error:
                                    st.error(f"Failed to delete: {str(del_error)}")
                        
                        # Show instance details
                        with st.expander("View Instance Details"):
                            st.json(instance_data)
                    else:
                        st.write(instance_data)
        else:
            st.info("No active instances. Create one in the 'Create Instance' tab.")
            
    except Exception as e:
        st.error(f"Error fetching instances: {str(e)}")

# Footer
st.markdown("---")
st.caption("💡 Tip: Model IDs can be found in the exo documentation or GitHub repository.")
