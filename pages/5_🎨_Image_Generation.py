"""Image Generation page for Exo AI Cluster Frontend."""

import streamlit as st
from exo_client import ExoClient
import config
import base64
from io import BytesIO
from PIL import Image
import requests

# Page configuration
st.set_page_config(
    page_title="Image Generation - Exo AI",
    page_icon="🎨",
    layout="wide"
)

# Initialize client
if 'exo_client' not in st.session_state:
    st.session_state.exo_client = ExoClient(config.EXO_API_BASE_URL)

client = st.session_state.exo_client

# Initialize session state for generated images
if 'generated_images' not in st.session_state:
    st.session_state.generated_images = []

st.title("🎨 Image Generation")
st.markdown("Generate images from text prompts using AI models.")
st.markdown("---")

# Check connection
if not client.health_check():
    st.error("❌ Cannot connect to Exo API. Please ensure the cluster is running.")
    st.stop()

# Sidebar - Generation Settings
with st.sidebar:
    st.header("⚙️ Generation Settings")
    
    # Model selection
    model = st.selectbox(
        "Model",
        options=[
            "flux-schnell",
            "stable-diffusion-xl",
            "stable-diffusion-2.1",
            "dall-e-3"
        ],
        help="Select the image generation model"
    )
    
    # Number of images
    num_images = st.slider(
        "Number of Images",
        min_value=1,
        max_value=4,
        value=1,
        help="Number of images to generate (1-4)"
    )
    
    # Image size
    size = st.selectbox(
        "Image Size",
        options=["256x256", "512x512", "1024x1024"],
        index=1,
        help="Dimensions of the generated image"
    )
    
    st.markdown("---")
    
    # Clear history button
    if st.button("🗑️ Clear History", use_container_width=True):
        st.session_state.generated_images = []
        st.rerun()

# Main content area
col1, col2 = st.columns([2, 1])

with col1:
    st.subheader("📝 Prompt")
    
    # Prompt input
    prompt = st.text_area(
        "Describe the image you want to generate:",
        height=150,
        placeholder="e.g., A beautiful sunset over mountains with a lake in the foreground, photorealistic, 4k",
        help="Be specific and descriptive for better results"
    )
    
    # Generate button
    generate_button = st.button("🎨 Generate Image", type="primary", use_container_width=True)

with col2:
    st.subheader("💡 Tips")
    st.markdown("""
    - Be specific and descriptive
    - Include style keywords (e.g., "photorealistic", "oil painting", "digital art")
    - Mention lighting and mood
    - Specify details and composition
    - Use quality modifiers (e.g., "4k", "highly detailed")
    """)

st.markdown("---")

# Generate images
if generate_button:
    if not prompt.strip():
        st.error("⚠️ Please enter a prompt to generate an image.")
    else:
        with st.spinner(f"🎨 Generating {num_images} image(s)... This may take a moment."):
            try:
                # Call the image generation API
                response = client.generate_image(
                    prompt=prompt,
                    model=model,
                    n=num_images,
                    size=size
                )
                
                # Process the response
                if 'data' in response:
                    for img_data in response['data']:
                        # Store the generated image data
                        image_info = {
                            'prompt': prompt,
                            'model': model,
                            'size': size,
                            'data': img_data
                        }
                        st.session_state.generated_images.insert(0, image_info)
                    
                    st.success(f"✅ Successfully generated {len(response['data'])} image(s)!")
                    st.rerun()
                else:
                    st.error("❌ Unexpected response format from the API.")
                    
            except requests.exceptions.HTTPError as e:
                st.error(f"❌ HTTP Error: {e}")
                st.error("The image generation endpoint may not be available or the model may not support image generation.")
            except Exception as e:
                st.error(f"❌ Error generating image: {str(e)}")

# Display generated images
if st.session_state.generated_images:
    st.subheader("🖼️ Generated Images")
    
    # Display images in a grid
    for idx, img_info in enumerate(st.session_state.generated_images):
        with st.container():
            st.markdown(f"**Prompt:** {img_info['prompt']}")
            st.caption(f"Model: {img_info['model']} | Size: {img_info['size']}")
            
            # Create columns for multiple images from the same generation
            cols = st.columns(min(4, num_images))
            
            img_data = img_info['data']
            
            # Handle different response formats
            if 'url' in img_data:
                # URL-based image
                st.image(img_data['url'], use_container_width=True)
                
            elif 'b64_json' in img_data:
                # Base64-encoded image
                try:
                    image_bytes = base64.b64decode(img_data['b64_json'])
                    image = Image.open(BytesIO(image_bytes))
                    st.image(image, use_container_width=True)
                    
                    # Download button
                    st.download_button(
                        label="⬇️ Download Image",
                        data=image_bytes,
                        file_name=f"generated_image_{idx}.png",
                        mime="image/png",
                        key=f"download_{idx}"
                    )
                except Exception as e:
                    st.error(f"Error displaying image: {str(e)}")
            else:
                st.warning("⚠️ Unknown image format in response.")
            
            st.markdown("---")
else:
    st.info("👆 Enter a prompt above and click 'Generate Image' to get started!")

# Footer
st.markdown("---")
st.caption("💡 Tip: Experiment with different models and prompts to get the best results!")
