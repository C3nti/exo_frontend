# Exo AI Cluster Frontend

A Python-based Streamlit frontend application for managing and interacting with [exo](https://github.com/exo-explore/exo) AI clusters.

## Features

- 🤖 **Chat Interface**: Interactive chat with AI models using streaming responses
- 🎨 **Image Generation**: Generate images from text prompts using AI models
- 📊 **Dashboard**: Real-time cluster monitoring with auto-refresh
- 🎯 **Model Management**: Browse, create, and delete model instances
- 🌐 **Topology Visualization**: View cluster device connections
- ⚡ **Real-time Updates**: Auto-refreshing dashboard and streaming chat

## Prerequisites

- Python 3.12+ (required by exo)
- Running exo cluster at `http://192.168.1.139:52415`

## Installation

1. **Clone or navigate to the project directory:**
   ```bash
   cd C:\Users\SEPETERSENMA\.gemini\antigravity\scratch\exo_frontend
   ```

2. **Install dependencies:**
   ```bash
   pip install -r requirements.txt
   ```

## Usage

1. **Start your exo cluster** (in a separate terminal):
   ```bash
   python -m exo.main
   ```

2. **Launch the frontend application:**
   ```bash
   streamlit run app.py
   ```

3. **Open your browser** to `http://192.168.1.139:8501`

## Application Pages

### 🏠 Home
- Connection status check
- Quick cluster statistics
- Getting started guide

### 📊 Dashboard
- View active model instances
- Monitor connected devices
- Real-time cluster state (auto-refreshes every 5 seconds)
- View raw cluster data

### 🤖 Models
- **Available Models**: Browse models supported by your cluster
- **Create Instance**: Preview placements and deploy new model instances
- **Manage Instances**: View and delete active instances

### 💬 Chat
- Select from active model instances
- Interactive chat with streaming responses
- Adjustable parameters (temperature, max tokens)
- Persistent chat history
- Clear conversation option

### 🎨 Image Generation
- Generate images from text prompts
- Multiple model support (FLUX, Stable Diffusion, DALL-E)
- Adjustable parameters (number of images, size)
- Image preview and download
- Generation history
- Helpful prompt tips

### 🌐 Topology
- Visualize cluster device network
- View device details and capabilities
- Network graph visualization

## Configuration

Edit `config.py` to customize:

```python
# Exo API Configuration
EXO_API_BASE_URL = "http://192.168.1.139:52415"

# Refresh Intervals
DASHBOARD_REFRESH_INTERVAL = 5  # seconds

# Chat Settings
DEFAULT_TEMPERATURE = 0.7
DEFAULT_MAX_TOKENS = 2048
```

## Project Structure

```
exo_frontend/
├── app.py                  # Main Streamlit application
├── config.py              # Configuration settings
├── requirements.txt       # Python dependencies
├── exo_client/           # API client module
│   ├── __init__.py
│   └── client.py         # Exo API wrapper
├── utils/                # Utility functions
│   ├── formatters.py     # Data formatting helpers
│   └── visualizations.py # Plotly chart functions
└── pages/                # Streamlit pages
    ├── 1_📊_Dashboard.py
    ├── 2_🤖_Models.py
    ├── 3_💬_Chat.py
    ├── 4_🌐_Topology.py
    └── 5_🎨_Image_Generation.py
```

## Example Workflow

1. **Start exo** on one or more devices
2. **Launch the frontend** with `streamlit run app.py`
3. **Create a model instance**:
   - Go to Models → Create Instance
   - Enter model ID (e.g., `llama-3.2-1b`)
   - Preview placements
   - Deploy the model
4. **Chat with the model**:
   - Go to Chat page
   - Select your model instance
   - Start chatting!

## Common Model IDs

### Chat Models
- `llama-3.2-1b` - Llama 3.2 1B (small, fast)
- `llama-3.2-3b` - Llama 3.2 3B (medium)
- `mlx-community/Llama-3.2-1B-Instruct-4bit` - Quantized version

### Image Generation Models
- `flux-schnell` - FLUX Schnell (fast, high quality)
- `stable-diffusion-xl` - Stable Diffusion XL
- `stable-diffusion-2.1` - Stable Diffusion 2.1
- `dall-e-3` - DALL-E 3 (if supported)

For more models, see the [exo documentation](https://github.com/exo-explore/exo).

## Troubleshooting

### Cannot connect to Exo API

**Error:** `❌ Cannot connect to Exo API`

**Solution:**
1. Ensure exo is running: `python -m exo.main`
2. Check that exo is accessible at `http://192.168.1.139:52415`
3. Verify no firewall is blocking the connection

### No models available

**Issue:** Models list is empty

**Solution:**
- This is normal - you can still create instances using model IDs directly
- Enter model IDs manually in the "Create Instance" tab

### Chat not working

**Issue:** Cannot send messages in chat

**Solution:**
1. Ensure you have created a model instance first (Models page)
2. Select the model instance in the chat sidebar
3. Wait for the instance to fully deploy

## Contributing

This is a frontend interface for exo. For issues with the exo cluster itself, 
please visit the [exo repository](https://github.com/exo-explore/exo).

## License

This frontend application is provided as-is. The exo project is licensed under Apache-2.0.

## Links

- [Exo GitHub Repository](https://github.com/exo-explore/exo)
- [Exo Documentation](https://github.com/exo-explore/exo/blob/main/README.md)
- [Streamlit Documentation](https://docs.streamlit.io)
