"""Utility functions for formatting data."""

from typing import Union


def format_bytes(bytes_value: Union[int, float]) -> str:
    """Format bytes to human-readable format.
    
    Args:
        bytes_value: Number of bytes
        
    Returns:
        Formatted string (e.g., "1.5 GB", "512 MB")
    """
    if bytes_value < 1024:
        return f"{bytes_value} B"
    elif bytes_value < 1024 ** 2:
        return f"{bytes_value / 1024:.2f} KB"
    elif bytes_value < 1024 ** 3:
        return f"{bytes_value / (1024 ** 2):.2f} MB"
    else:
        return f"{bytes_value / (1024 ** 3):.2f} GB"


def format_model_name(model_id: str) -> str:
    """Format model ID to a more readable name.
    
    Args:
        model_id: Full model ID (e.g., "mlx-community/Llama-3.2-1B-Instruct-4bit")
        
    Returns:
        Formatted model name
    """
    # Remove organization prefix if present
    if '/' in model_id:
        return model_id.split('/')[-1]
    return model_id


def get_status_emoji(status: str) -> str:
    """Get emoji for status indicator.
    
    Args:
        status: Status string
        
    Returns:
        Emoji character
    """
    status_map = {
        'running': '🟢',
        'stopped': '🔴',
        'pending': '🟡',
        'error': '❌',
        'connected': '✅',
        'disconnected': '⚠️'
    }
    return status_map.get(status.lower(), '⚪')
