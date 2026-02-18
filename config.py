"""Configuration settings for the Exo AI Cluster Frontend."""

# Exo API Configuration
EXO_API_BASE_URL = "http://192.168.1.139:52415"

# UI Settings
PAGE_TITLE = "Exo AI Cluster"
PAGE_ICON = "🤖"
LAYOUT = "wide"

# Refresh Intervals (in seconds)
DASHBOARD_REFRESH_INTERVAL = 5
CHAT_REFRESH_INTERVAL = 1

# Chat Settings
DEFAULT_TEMPERATURE = 0.7
DEFAULT_MAX_TOKENS = 2048
CHAT_HISTORY_LIMIT = 50
