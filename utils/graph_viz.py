import plotly.graph_objects as go
import networkx as nx
import math

def create_network_graph(degree_2_data, main_wallet):
    """
    Create a network graph visualization using Plotly.
    
    Args:
        degree_2_data (list): List of dictionaries containing degree 2 relationship data
        main_wallet (str): The main wallet address being scanned
        
    Returns:
        plotly.graph_objects.Figure: The network graph figure
    """
    if not degree_2_data:
        return None

    # Create graph
    G = nx.Graph()
    
    # Add main wallet node
    main_node = main_wallet[:8] + "..."
    G.add_node(main_node, size=20, color='#1f77b4', title=main_wallet)
    
    # Process edges and nodes
    for item in degree_2_data:
        source = item['source']
        target = item['destination']
        intermediate = item.get('intermediate')
        value = item.get('value_eur', 0)
        
        # Shorten addresses for display
        source_label = source[:8] + "..."
        target_label = target[:8] + "..."
        
        # Add nodes if not exist
        if source_label not in G.nodes:
            G.add_node(source_label, size=10, color='#aec7e8', title=source)
        if target_label not in G.nodes:
            G.add_node(target_label, size=10, color='#ff7f0e', title=target)
            
        # Add edge
        # Width based on value (log scale)
        width = math.log(value + 1) if value > 0 else 0.5
        G.add_edge(source_label, target_label, weight=width, title=f"{value:,.2f} EUR")
        
        # Handle intermediate if present (for true degree 2 visualization)
        if intermediate:
            inter_label = intermediate[:8] + "..."
            if inter_label not in G.nodes:
                G.add_node(inter_label, size=15, color='#2ca02c', title=intermediate)
            
            # If it's source -> intermediate -> destination
            if source == main_wallet:
                 G.add_edge(source_label, inter_label, weight=width/2, title="Degree 1")
                 G.add_edge(inter_label, target_label, weight=width, title=f"{value:,.2f} EUR")
            
    # Position nodes using spring layout
    pos = nx.spring_layout(G, seed=42)
    
    # Create edge traces
    edge_x = []
    edge_y = []
    edge_text = []
    
    for edge in G.edges(data=True):
        x0, y0 = pos[edge[0]]
        x1, y1 = pos[edge[1]]
        edge_x.extend([x0, x1, None])
        edge_y.extend([y0, y1, None])
        edge_text.append(edge[2].get('title', ''))

    edge_trace = go.Scatter(
        x=edge_x, y=edge_y,
        line=dict(width=0.5, color='#888'),
        hoverinfo='text',
        text=edge_text,
        mode='lines')

    # Create node traces
    node_x = []
    node_y = []
    node_text = []
    node_color = []
    node_size = []
    
    for node in G.nodes(data=True):
        x, y = pos[node[0]]
        node_x.append(x)
        node_y.append(y)
        node_text.append(node[1].get('title', node[0]))
        node_color.append(node[1].get('color', '#1f77b4'))
        node_size.append(node[1].get('size', 10))

    node_trace = go.Scatter(
        x=node_x, y=node_y,
        mode='markers',
        hoverinfo='text',
        text=node_text,
        marker=dict(
            showscale=False,
            color=node_color,
            size=node_size,
            line_width=2))

    # Create figure
    fig = go.Figure(data=[edge_trace, node_trace],
                 layout=go.Layout(
                    title='Graphique des flux (Degree 2)',
                    titlefont_size=16,
                    showlegend=False,
                    hovermode='closest',
                    margin=dict(b=20,l=5,r=5,t=40),
                    xaxis=dict(showgrid=False, zeroline=False, showticklabels=False),
                    yaxis=dict(showgrid=False, zeroline=False, showticklabels=False))
                )
                
    return fig

