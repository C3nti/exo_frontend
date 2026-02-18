"""Visualization utilities using Plotly."""

import plotly.graph_objects as go
import plotly.express as px
from typing import Dict, List, Any
import pandas as pd


def create_resource_usage_chart(devices: List[Dict[str, Any]]) -> go.Figure:
    """Create a bar chart showing resource usage across devices.
    
    Args:
        devices: List of device information dictionaries
        
    Returns:
        Plotly figure object
    """
    if not devices:
        fig = go.Figure()
        fig.add_annotation(
            text="No devices connected",
            xref="paper", yref="paper",
            x=0.5, y=0.5, showarrow=False,
            font=dict(size=16)
        )
        return fig
    
    df = pd.DataFrame(devices)
    
    fig = go.Figure()
    
    if 'memory_used' in df.columns and 'memory_total' in df.columns:
        fig.add_trace(go.Bar(
            name='Memory Used',
            x=df['name'],
            y=df['memory_used'],
            marker_color='lightblue'
        ))
    
    fig.update_layout(
        title="Device Resource Usage",
        xaxis_title="Device",
        yaxis_title="Memory (GB)",
        barmode='group',
        height=400
    )
    
    return fig


def create_topology_graph(nodes: List[Dict[str, Any]], edges: List[Dict[str, Any]]) -> go.Figure:
    """Create a network graph showing cluster topology.
    
    Args:
        nodes: List of node dictionaries with 'id', 'label', 'type'
        edges: List of edge dictionaries with 'source', 'target'
        
    Returns:
        Plotly figure object
    """
    if not nodes:
        fig = go.Figure()
        fig.add_annotation(
            text="No topology data available",
            xref="paper", yref="paper",
            x=0.5, y=0.5, showarrow=False,
            font=dict(size=16)
        )
        return fig
    
    # Simple circular layout
    import math
    n = len(nodes)
    node_positions = {}
    for i, node in enumerate(nodes):
        angle = 2 * math.pi * i / n
        node_positions[node['id']] = (math.cos(angle), math.sin(angle))
    
    # Create edge traces
    edge_trace = go.Scatter(
        x=[], y=[],
        line=dict(width=2, color='#888'),
        hoverinfo='none',
        mode='lines'
    )
    
    for edge in edges:
        x0, y0 = node_positions[edge['source']]
        x1, y1 = node_positions[edge['target']]
        edge_trace['x'] += (x0, x1, None)
        edge_trace['y'] += (y0, y1, None)
    
    # Create node trace
    node_trace = go.Scatter(
        x=[node_positions[node['id']][0] for node in nodes],
        y=[node_positions[node['id']][1] for node in nodes],
        mode='markers+text',
        hoverinfo='text',
        text=[node['label'] for node in nodes],
        textposition="top center",
        marker=dict(
            size=20,
            color='lightblue',
            line=dict(width=2, color='darkblue')
        )
    )
    
    fig = go.Figure(data=[edge_trace, node_trace])
    fig.update_layout(
        title="Cluster Topology",
        showlegend=False,
        hovermode='closest',
        height=500,
        xaxis=dict(showgrid=False, zeroline=False, showticklabels=False),
        yaxis=dict(showgrid=False, zeroline=False, showticklabels=False)
    )
    
    return fig
