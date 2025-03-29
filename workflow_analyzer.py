import xml.etree.ElementTree as ET
import networkx as nx
import glob
import os
from pathlib import Path
import matplotlib.pyplot as plt
from collections import deque

def parse_workflow_calls(xml_path):
    """Parse a single XML file and extract workflow calls."""
    try:
        tree = ET.parse(xml_path)
        root = tree.getroot()
        
        # Store the current workflow name (from filename or XML attribute)
        current_workflow = Path(xml_path).stem
        
        # Store relationships as (caller, callee) tuples
        relationships = []
        
        # Adjust these XPath expressions based on your XML structure
        for workflow_call in root.findall(".//workflowId"):  # Adjust path as needed
            called_workflow = workflow_call.get("workflow")  # Adjust attribute name as needed
            if called_workflow:
                relationships.append((current_workflow, called_workflow))
        
        return relationships
    except ET.ParseError as e:
        print(f"Error parsing {xml_path}: {e}")
        return []

def find_workflow_file(workflow_name, xml_directory):
    """Find the XML file for a given workflow name recursively in directory structure.
    
    Args:
        workflow_name (str): Name of the workflow file (with or without .xml extension)
        xml_directory (str): Root directory to start the search
        
    Returns:
        str or None: Full path to the workflow file if found, None otherwise
    """
    # Ensure workflow_name has .xml extension
    if not workflow_name.endswith('.xml'):
        workflow_name = f"{workflow_name}.xml"
    
    # First try direct match
    direct_match = os.path.join(xml_directory, workflow_name)
    if os.path.exists(direct_match):
        return direct_match
    
    # If not found, search recursively
    for root, _, files in os.walk(xml_directory):
        for file in files:
            if file == workflow_name:
                return os.path.join(root, file)
    
    return None

def build_recursive_workflow_graph(start_workflow, xml_directory):
    """Build a directed graph of workflow relationships recursively."""
    G = nx.DiGraph()
    processed_workflows = set()
    workflow_queue = deque([start_workflow])
    
    # Keep track of workflow locations to optimize subsequent searches
    workflow_locations = {}
    
    while workflow_queue:
        current_workflow = workflow_queue.popleft()
        if current_workflow in processed_workflows:
            continue
            
        processed_workflows.add(current_workflow)
        
        # Use cached location if available
        if current_workflow in workflow_locations:
            workflow_file = workflow_locations[current_workflow]
        else:
            workflow_file = find_workflow_file(current_workflow, xml_directory)
            if workflow_file:
                workflow_locations[current_workflow] = workflow_file
                # Cache the directory for this workflow for future searches
                workflow_locations[current_workflow] = workflow_file
        
        if workflow_file:
            relationships = parse_workflow_calls(workflow_file)
            for caller, callee in relationships:
                G.add_edge(caller, callee)
                if callee not in processed_workflows:
                    workflow_queue.append(callee)
        else:
            print(f"Warning: Could not find workflow file for {current_workflow}")
    
    return G

def analyze_workflow_graph(G, start_workflow):
    """Analyze the workflow graph and print interesting metrics."""
    print(f"\nAnalysis starting from workflow: {start_workflow}")
    print(f"Total number of workflows: {G.number_of_nodes()}")
    print(f"Total number of calls: {G.number_of_edges()}")
    
    # Find all paths from start_workflow
    all_paths = []
    for node in G.nodes():
        try:
            paths = list(nx.all_simple_paths(G, start_workflow, node))
            all_paths.extend(paths)
        except nx.NetworkXNoPath:
            continue
    
    print("\nAll possible execution paths:")
    for path in all_paths:
        print(f"  {' -> '.join(path)}")
    
    # Find cycles (circular dependencies)
    cycles = list(nx.simple_cycles(G))
    if cycles:
        print("\nWarning: Circular dependencies found:")
        for cycle in cycles:
            print(f"  {' -> '.join(cycle + [cycle[0]])}")
    
    # Calculate depth of each workflow from start
    try:
        depths = nx.shortest_path_length(G, source=start_workflow)
        print("\nWorkflow depths from start:")
        for workflow, depth in sorted(depths.items(), key=lambda x: x[1]):
            print(f"  {'  ' * depth}Level {depth}: {workflow}")
    except nx.NetworkXError:
        print("\nCould not calculate depths due to disconnected components")
    
    # Most called workflows
    most_called = sorted(G.nodes(), key=lambda x: G.in_degree(x), reverse=True)[:5]
    print("\nMost called workflows:")
    for workflow in most_called:
        print(f"  {workflow}: {G.in_degree(workflow)} calls")

def visualize_graph(G, start_workflow, output_file="workflow_graph.png"):
    """Create a visualization of the workflow graph with hierarchical layout."""
    plt.figure(figsize=(15, 10))
    
    # Use hierarchical layout
    pos = nx.spring_layout(G, k=2, iterations=50)
    
    # Calculate node colors based on distance from start_workflow
    try:
        path_lengths = nx.shortest_path_length(G, source=start_workflow)
        max_length = max(path_lengths.values())
        node_colors = [path_lengths.get(node, 0) / max_length for node in G.nodes()]
    except nx.NetworkXError:
        node_colors = 'lightblue'
    
    # Draw nodes
    nx.draw_networkx_nodes(G, pos, node_color=node_colors, 
                          node_size=2000, alpha=0.7,
                          cmap=plt.cm.viridis)
    
    # Draw edges
    nx.draw_networkx_edges(G, pos, edge_color='gray', 
                          arrows=True, arrowsize=20)
    
    # Add labels
    nx.draw_networkx_labels(G, pos)
    
    plt.title(f"Workflow Call Graph (starting from {start_workflow})")
    plt.axis('off')
    plt.savefig(output_file)
    plt.close()

def main():
    # Directory containing your XML workflow files
    xml_dir = "/data/rgeressu/rgeressu/Forecast/fews_sas/sa_hefs/Config_gefs_14d/"
    

    xml_dir2 = "/data/rgeressu/rgeressu/Forecast/fews_sas/sa_hefs/Config_gefs_14d/WorkflowFiles/brazos/"
    # Starting workflow
    start_workflow = "Brazos_HEFS_Forecast.xml"  # Replace with your starting workflow name
    start_workflow = os.path.join(xml_dir2, start_workflow)
    # Build the recursive graph
    G = build_recursive_workflow_graph(start_workflow , xml_dir)
    # First, find the starting workflow file
    start_workflow_file = find_workflow_file(start_workflow, xml_dir)
    if not start_workflow_file:
        print(f"Error: Could not find starting workflow file '{start_workflow}' in directory tree starting at '{xml_dir}'")
        return
    
    print(f"Found starting workflow at: {start_workflow_file}")
    
    # Build the recursive graph
    G = build_recursive_workflow_graph(start_workflow, xml_dir)
    
    if G.number_of_nodes() == 0:
        print("No workflows were found or processed.")
        return
    
    # Analyze the graph
    analyze_workflow_graph(G, start_workflow)
    
    # Visualize the graph
    visualize_graph(G, start_workflow)
    
    # Optional: Save the graph data for later use
    nx.write_gexf(G, "workflow_graph.gexf")

if __name__ == "__main__":
    main()
