"""Chat interface page for interacting with AI models."""

import streamlit as st
from exo_client import ExoClient
import config
from utils.formatters import format_model_name
import requests

st.set_page_config(
    page_title="Chat - Exo AI",
    page_icon="💬",
    layout=config.LAYOUT
)

st.title("💬 Chat with AI Models")

# Initialize client
if 'exo_client' not in st.session_state:
    st.session_state.exo_client = ExoClient(config.EXO_API_BASE_URL)

client = st.session_state.exo_client

# Initialize chat history in session state
if 'chat_messages' not in st.session_state:
    st.session_state.chat_messages = []

if 'selected_model' not in st.session_state:
    st.session_state.selected_model = None

# Sidebar for model selection and settings
with st.sidebar:
    st.header("Chat Settings")
    
    # Check connection
    if not client.health_check():
        st.error("❌ Cannot connect to Exo API")
        st.stop()
    
    # Get active instances
    try:
        state = client.get_cluster_state()
        instances = state.get('instances', {})
        
        if not instances:
            st.warning("⚠️ No active model instances")
            st.info("""
            To chat, you need to create a model instance first.
            
            Go to the **Models** page to create one.
            """)
            st.stop()
        
        # Extract model IDs from instances
        available_models = []
        for instance_id, instance_data in instances.items():
            if isinstance(instance_data, dict):
                # Handle nested MlxRingInstance structure
                if 'MlxRingInstance' in instance_data:
                    mlx_instance = instance_data['MlxRingInstance']
                    if isinstance(mlx_instance, dict):
                        shard_assignments = mlx_instance.get('shardAssignments', {})
                        if isinstance(shard_assignments, dict):
                            model_id = shard_assignments.get('modelId', instance_id)
                            available_models.append(model_id)
                        else:
                            available_models.append(instance_id)
                    else:
                        available_models.append(instance_id)
                else:
                    # Fallback for other instance types
                    model_id = instance_data.get('model_id', instance_id)
                    available_models.append(model_id)
            else:
                available_models.append(str(instance_id))
        
        # Model selection
        selected_model = st.selectbox(
            "Select Model",
            options=available_models,
            format_func=format_model_name,
            key="model_selector"
        )
        
        st.session_state.selected_model = selected_model
        
        st.markdown("---")
        
        # Chat parameters
        st.subheader("Parameters")
        temperature = st.slider(
            "Temperature",
            min_value=0.0,
            max_value=2.0,
            value=config.DEFAULT_TEMPERATURE,
            step=0.1,
            help="Higher values make output more random"
        )
        
        max_tokens = st.number_input(
            "Max Tokens",
            min_value=128,
            max_value=8192,
            value=config.DEFAULT_MAX_TOKENS,
            step=128,
            help="Maximum length of response"
        )
        
        st.markdown("---")
        
        # Clear chat button
        if st.button("🗑️ Clear Chat History", use_container_width=True):
            st.session_state.chat_messages = []
            st.rerun()
        
        # Display message count
        st.caption(f"Messages: {len(st.session_state.chat_messages)}")
        
    except Exception as e:
        st.error(f"Error fetching instances: {str(e)}")
        st.stop()

# Main chat interface
st.markdown(f"**Current Model:** `{format_model_name(st.session_state.selected_model)}`")
st.markdown("---")

# Display chat messages
chat_container = st.container()

with chat_container:
    for message in st.session_state.chat_messages:
        with st.chat_message(message["role"]):
            st.markdown(message["content"])

# Chat input
if prompt := st.chat_input("Type your message here..."):
    # Add user message to history
    st.session_state.chat_messages.append({
        "role": "user",
        "content": prompt
    })
    
    # Display user message
    with chat_container:
        with st.chat_message("user"):
            st.markdown(prompt)
    
    # Generate assistant response
    with chat_container:
        with st.chat_message("assistant"):
            message_placeholder = st.empty()
            full_response = ""
            
            try:
                # Prepare messages for API
                api_messages = [
                    {"role": msg["role"], "content": msg["content"]}
                    for msg in st.session_state.chat_messages
                ]
                
                # Debug: Show what we're sending (can be removed later)
                with st.expander("🔍 Debug Info", expanded=False):
                    st.write("**Model:**", st.session_state.selected_model)
                    st.write("**Temperature:**", temperature)
                    st.write("**Max Tokens:**", max_tokens)
                    st.write("**Messages:**", api_messages)
                
                # Stream response
                for chunk in client.chat_completion(
                    model=st.session_state.selected_model,
                    messages=api_messages,
                    stream=True,
                    temperature=temperature,
                    max_tokens=max_tokens
                ):
                    full_response += chunk
                    message_placeholder.markdown(full_response + "▌")
                
                message_placeholder.markdown(full_response)
                
                # Add assistant response to history
                st.session_state.chat_messages.append({
                    "role": "assistant",
                    "content": full_response
                })
                
            except requests.exceptions.HTTPError as http_err:
                error_msg = f"HTTP Error {http_err.response.status_code}: {http_err.response.text}"
                st.error(f"❌ {error_msg}")
                message_placeholder.error(error_msg)
                # Don't add error to chat history
                # Remove the user message that caused the error
                st.session_state.chat_messages.pop()
                
            except Exception as e:
                error_msg = f"Error generating response: {str(e)}"
                st.error(f"❌ {error_msg}")
                message_placeholder.error(error_msg)
                # Don't add error to chat history
                # Remove the user message that caused the error
                st.session_state.chat_messages.pop()

# Footer
st.markdown("---")
st.caption("💡 Tip: Adjust temperature and max tokens in the sidebar to control response style and length.")
