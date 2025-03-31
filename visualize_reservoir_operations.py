import json
import networkx as nx
import matplotlib.pyplot as plt

def load_operations():
    with open('testData/LRI2res/operation_types.json', 'r') as f:
        return json.load(f)

def create_operation_graph(data):
    G = nx.DiGraph()
    
    # Create nodes for each reservoir
    reservoirs = ['GGL', 'GNG', 'BLN', 'STI']
    for res in reservoirs:
        G.add_node(res, node_type='reservoir', shape='box')
    
    # Process operations
    for op in data['operations']:
        name = op['name']
        op_type = op['type']
        
        # Add operation node
        G.add_node(name, node_type='operation', op_type=op_type)
        
        # Add edges based on operation type and methods
        if 'methods' in op:
            for method in op['methods']:
                G.add_edge(method, name)
                
        # Add edges for LAGK routing
        if op_type == 'LAGK':
            if 'GGL_TO_GNG' in name:
                G.add_edge('GGL', 'GNG')
            elif 'GNG_TO_CMN' in name:
                G.add_edge('GNG', 'CMN')
        
        # Connect reservoirs to their operations
        for res in reservoirs:
            if res in name:
                G.add_edge(res, name)

    return G

def visualize_graph(G):
    plt.figure(figsize=(20, 15))
    
    # Use different colors and shapes for different node types
    colors = []
    shapes = []
    for node in G.nodes():
        if G.nodes[node].get('node_type') == 'reservoir':
            colors.append('lightblue')
            shapes.append('s')  # square for reservoirs
        else:
            colors.append('lightgreen')
            shapes.append('o')  # circle for operations
    
    # Position nodes using spring layout with more space
    pos = nx.spring_layout(G, k=1.5, iterations=50)
    
    # Draw the graph
    nx.draw(G, pos, 
           with_labels=True,
           node_color=colors,
           node_shape='o',
           node_size=3000,
           font_size=8,
           font_weight='bold',
           arrows=True,
           edge_color='gray',
           width=1)
    
    # Draw reservoir nodes separately with square shape
    reservoir_nodes = [node for node in G.nodes() if G.nodes[node].get('node_type') == 'reservoir']
    nx.draw_networkx_nodes(G, pos,
                          nodelist=reservoir_nodes,
                          node_color='lightblue',
                          node_shape='s',
                          node_size=3000)
    
    # Add a title
    plt.title('Reservoir Operations Network', fontsize=16, pad=20)
    
    # Add a legend
    legend_elements = [plt.Line2D([0], [0], marker='o', color='w', label='Operation',
                                 markerfacecolor='lightgreen', markersize=15),
                      plt.Line2D([0], [0], marker='s', color='w', label='Reservoir',
                                 markerfacecolor='lightblue', markersize=15)]
    plt.legend(handles=legend_elements, loc='upper left', fontsize=12)
    
    # Save the plot
    plt.savefig('testData/LRI2res/reservoir_operations_network.png', format='png', dpi=300, bbox_inches='tight')
    plt.close()

def main():
    # Load data
    data = load_operations()
    
    # Create and visualize graph
    G = create_operation_graph(data)
    visualize_graph(G)
    
    print("Graph visualization has been saved as 'reservoir_operations_network.png'")

if __name__ == "__main__":
    main()