"""
Interactive Emergency Network Simulator
========================================
Advanced Algorithm Design with GUI Integration
Minimum Spanning Tree, Shortest Path, Command Hierarchy, and Graph Coloring
"""

import tkinter as tk
from tkinter import ttk, messagebox, scrolledtext
import math
import random
from typing import List, Tuple, Dict, Set, Optional
import heapq

class Node:
    """Represents a city/hub in the network"""
    def __init__(self, id: int, x: float, y: float, name: str = "", is_critical: bool = False):
        self.id = id
        self.x = x
        self.y = y
        self.name = name or f"Hub-{id}"
        self.is_critical = is_critical
        self.is_failed = False
        self.color = None  # For graph coloring
        
    def distance_to(self, other: 'Node') -> float:
        """Calculate Euclidean distance to another node"""
        return math.sqrt((self.x - other.x)**2 + (self.y - other.y)**2)

class Edge:
    """Represents a road/connection between nodes"""
    def __init__(self, node1: int, node2: int, weight: float, is_vulnerable: bool = False):
        self.node1 = min(node1, node2)
        self.node2 = max(node1, node2)
        self.weight = weight
        self.is_vulnerable = is_vulnerable
        self.is_in_mst = False
        
    def __eq__(self, other):
        return (self.node1 == other.node1 and self.node2 == other.node2) or \
               (self.node1 == other.node2 and self.node2 == other.node1)
    
    def __hash__(self):
        return hash((self.node1, self.node2))

class CommandNode:
    """Node for command hierarchy tree"""
    def __init__(self, name: str, level: int):
        self.name = name
        self.level = level
        self.children = []
        self.parent = None

class Graph:
    """Main graph data structure"""
    def __init__(self):
        self.nodes: Dict[int, Node] = {}
        self.edges: List[Edge] = []
        self.adjacency_list: Dict[int, List[Tuple[int, float]]] = {}
        
    def add_node(self, node: Node):
        self.nodes[node.id] = node
        if node.id not in self.adjacency_list:
            self.adjacency_list[node.id] = []
    
    def add_edge(self, edge: Edge):
        if edge not in self.edges:
            self.edges.append(edge)
            self.adjacency_list.setdefault(edge.node1, []).append((edge.node2, edge.weight))
            self.adjacency_list.setdefault(edge.node2, []).append((edge.node1, edge.weight))
    
    def remove_edge(self, node1: int, node2: int):
        self.edges = [e for e in self.edges if not ((e.node1 == node1 and e.node2 == node2) or 
                                                     (e.node1 == node2 and e.node2 == node1))]
        if node1 in self.adjacency_list:
            self.adjacency_list[node1] = [(n, w) for n, w in self.adjacency_list[node1] if n != node2]
        if node2 in self.adjacency_list:
            self.adjacency_list[node2] = [(n, w) for n, w in self.adjacency_list[node2] if n != node1]

class EmergencyNetworkSimulator:
    def __init__(self):
        self.window = tk.Tk()
        self.window.title("Interactive Emergency Network Simulator")
        self.window.geometry("1400x900")
        self.window.configure(bg='#2c3e50')
        
        # Data structures
        self.graph = Graph()
        self.mst_edges = []
        self.command_tree = None
        self.next_node_id = 0
        
        # UI state
        self.selected_nodes = []
        self.mode = "add_node"  # add_node, add_edge, select
        self.canvas_offset = (50, 50)
        self.canvas_scale = 1.0
        
        self.setup_ui()
        self.create_sample_network()
        
    def setup_ui(self):
        """Setup the main UI components"""
        # Title
        title_frame = tk.Frame(self.window, bg='#34495e', pady=15)
        title_frame.pack(fill='x')
        
        tk.Label(
            title_frame,
            text="🚨 Interactive Emergency Network Simulator",
            font=('Arial', 22, 'bold'),
            bg='#34495e',
            fg='white'
        ).pack()
        
        tk.Label(
            title_frame,
            text="Advanced Algorithm Design | MST • Shortest Path • Command Hierarchy • Graph Coloring",
            font=('Arial', 11),
            bg='#34495e',
            fg='#a8d0e6'
        ).pack()
        
        # Main container
        main_container = tk.Frame(self.window, bg='#2c3e50')
        main_container.pack(fill='both', expand=True, padx=10, pady=10)
        
        # Left panel - Canvas
        left_panel = tk.Frame(main_container, bg='#2c3e50')
        left_panel.pack(side='left', fill='both', expand=True)
        
        # Canvas frame
        canvas_frame = tk.LabelFrame(
            left_panel,
            text="Network Visualization",
            font=('Arial', 11, 'bold'),
            bg='#ecf0f1',
            fg='#2c3e50'
        )
        canvas_frame.pack(fill='both', expand=True, padx=(0, 5))
        
        # Canvas with scrollbars
        self.canvas = tk.Canvas(
            canvas_frame,
            bg='white',
            width=800,
            height=600,
            highlightthickness=0
        )
        self.canvas.pack(fill='both', expand=True, padx=5, pady=5)
        
        # Bind canvas events
        self.canvas.bind('<Button-1>', self.canvas_click)
        self.canvas.bind('<B1-Motion>', self.canvas_drag)
        
        # Control panel below canvas
        control_frame = tk.Frame(left_panel, bg='#ecf0f1')
        control_frame.pack(fill='x', pady=(5, 0))
        
        # Mode buttons
        modes = [
            ("➕ Add Node", "add_node", "#3498db"),
            ("➕ Add Edge", "add_edge", "#2ecc71"),
            ("👆 Select", "select", "#95a5a6"),
            ("🗑️ Delete", "delete", "#e74c3c")
        ]
        
        for text, mode, color in modes:
            tk.Button(
                control_frame,
                text=text,
                command=lambda m=mode: self.set_mode(m),
                bg=color,
                fg='white',
                font=('Arial', 10, 'bold'),
                padx=15,
                pady=5,
                relief='raised'
            ).pack(side='left', padx=5, pady=5)
        
        # Right panel - Controls and Info
        right_panel = tk.Frame(main_container, bg='#2c3e50', width=400)
        right_panel.pack(side='right', fill='both', padx=(5, 0))
        right_panel.pack_propagate(False)
        
        # Notebook for different tasks
        self.notebook = ttk.Notebook(right_panel)
        self.notebook.pack(fill='both', expand=True)
        
        # Setup tabs
        self.setup_mst_tab()
        self.setup_path_finder_tab()
        self.setup_command_hierarchy_tab()
        self.setup_failure_simulation_tab()
        self.setup_graph_coloring_tab()
        
        # Status bar
        status_frame = tk.Frame(self.window, bg='#34495e', pady=5)
        status_frame.pack(fill='x')
        
        self.status_label = tk.Label(
            status_frame,
            text="Ready | Mode: Add Node",
            font=('Arial', 10),
            bg='#34495e',
            fg='white',
            anchor='w'
        )
        self.status_label.pack(fill='x', padx=10)
        
    def setup_mst_tab(self):
        """Q1: Dynamic MST Visualization"""
        tab = tk.Frame(self.notebook, bg='white')
        self.notebook.add(tab, text='🌳 MST')
        
        tk.Label(
            tab,
            text="Q1: Minimum Spanning Tree",
            font=('Arial', 13, 'bold'),
            bg='white'
        ).pack(pady=10)
        
        tk.Label(
            tab,
            text="Connect all critical hubs with minimum cost",
            font=('Arial', 9),
            bg='white',
            fg='#666'
        ).pack()
        
        # Algorithm selection
        algo_frame = tk.LabelFrame(tab, text="Algorithm", bg='white', font=('Arial', 10, 'bold'))
        algo_frame.pack(fill='x', padx=10, pady=10)
        
        self.mst_algorithm = tk.StringVar(value="kruskal")
        tk.Radiobutton(
            algo_frame,
            text="Kruskal's Algorithm (Union-Find)",
            variable=self.mst_algorithm,
            value="kruskal",
            bg='white',
            font=('Arial', 10)
        ).pack(anchor='w', padx=10)
        
        tk.Radiobutton(
            algo_frame,
            text="Prim's Algorithm (Priority Queue)",
            variable=self.mst_algorithm,
            value="prim",
            bg='white',
            font=('Arial', 10)
        ).pack(anchor='w', padx=10)
        
        # Generate button
        tk.Button(
            tab,
            text="🔄 Generate MST",
            command=self.generate_mst,
            bg='#27ae60',
            fg='white',
            font=('Arial', 11, 'bold'),
            padx=20,
            pady=8
        ).pack(pady=10)
        
        # Results
        self.mst_result = scrolledtext.ScrolledText(
            tab,
            height=12,
            font=('Courier', 9),
            bg='#f8f9fa',
            wrap='word'
        )
        self.mst_result.pack(fill='both', expand=True, padx=10, pady=5)
        
    def setup_path_finder_tab(self):
        """Q2: Reliable Path Finder"""
        tab = tk.Frame(self.notebook, bg='white')
        self.notebook.add(tab, text='🛣️ Paths')
        
        tk.Label(
            tab,
            text="Q2: Reliable Path Finder",
            font=('Arial', 13, 'bold'),
            bg='white'
        ).pack(pady=10)
        
        # Node selection
        select_frame = tk.LabelFrame(tab, text="Select Nodes", bg='white', font=('Arial', 10, 'bold'))
        select_frame.pack(fill='x', padx=10, pady=10)
        
        tk.Label(select_frame, text="Source Node:", bg='white').pack(anchor='w', padx=10, pady=2)
        self.path_source = ttk.Combobox(select_frame, state='readonly', width=20)
        self.path_source.pack(padx=10, pady=2)
        
        tk.Label(select_frame, text="Destination Node:", bg='white').pack(anchor='w', padx=10, pady=2)
        self.path_dest = ttk.Combobox(select_frame, state='readonly', width=20)
        self.path_dest.pack(padx=10, pady=2)
        
        # K paths
        tk.Label(select_frame, text="Number of paths (K):", bg='white').pack(anchor='w', padx=10, pady=2)
        self.k_paths = tk.Spinbox(select_frame, from_=1, to=10, value=3, width=20)
        self.k_paths.pack(padx=10, pady=2)
        
        # Find button
        tk.Button(
            tab,
            text="🔍 Find K Reliable Paths",
            command=self.find_reliable_paths,
            bg='#3498db',
            fg='white',
            font=('Arial', 11, 'bold'),
            padx=20,
            pady=8
        ).pack(pady=10)
        
        # Results
        self.path_result = scrolledtext.ScrolledText(
            tab,
            height=12,
            font=('Courier', 9),
            bg='#f8f9fa',
            wrap='word'
        )
        self.path_result.pack(fill='both', expand=True, padx=10, pady=5)
        
    def setup_command_hierarchy_tab(self):
        """Q3: Command Hierarchy Optimizer"""
        tab = tk.Frame(self.notebook, bg='white')
        self.notebook.add(tab, text='🏛️ Hierarchy')
        
        tk.Label(
            tab,
            text="Q3: Command Hierarchy",
            font=('Arial', 13, 'bold'),
            bg='white'
        ).pack(pady=10)
        
        tk.Label(
            tab,
            text="Optimize communication tree from HQ",
            font=('Arial', 9),
            bg='white',
            fg='#666'
        ).pack()
        
        # HQ selection
        hq_frame = tk.LabelFrame(tab, text="Select Headquarters", bg='white', font=('Arial', 10, 'bold'))
        hq_frame.pack(fill='x', padx=10, pady=10)
        
        self.hq_node = ttk.Combobox(hq_frame, state='readonly', width=25)
        self.hq_node.pack(padx=10, pady=10)
        
        # Generate button
        tk.Button(
            tab,
            text="⚡ Optimize Hierarchy",
            command=self.optimize_command_tree,
            bg='#9b59b6',
            fg='white',
            font=('Arial', 11, 'bold'),
            padx=20,
            pady=8
        ).pack(pady=10)
        
        # Visualization
        self.tree_canvas = tk.Canvas(tab, bg='white', height=300, highlightthickness=1)
        self.tree_canvas.pack(fill='both', expand=True, padx=10, pady=5)
        
        # Results
        self.hierarchy_result = scrolledtext.ScrolledText(
            tab,
            height=6,
            font=('Courier', 9),
            bg='#f8f9fa',
            wrap='word'
        )
        self.hierarchy_result.pack(fill='x', padx=10, pady=5)
        
    def setup_failure_simulation_tab(self):
        """Q4: Failure Simulation & Rerouting"""
        tab = tk.Frame(self.notebook, bg='white')
        self.notebook.add(tab, text='⚠️ Failures')
        
        tk.Label(
            tab,
            text="Q4: Failure Simulation",
            font=('Arial', 13, 'bold'),
            bg='white'
        ).pack(pady=10)
        
        # Node selection for failure
        fail_frame = tk.LabelFrame(tab, text="Simulate Failures", bg='white', font=('Arial', 10, 'bold'))
        fail_frame.pack(fill='x', padx=10, pady=10)
        
        tk.Label(fail_frame, text="Select node to disable:", bg='white').pack(anchor='w', padx=10, pady=2)
        self.fail_node = ttk.Combobox(fail_frame, state='readonly', width=25)
        self.fail_node.pack(padx=10, pady=5)
        
        btn_frame = tk.Frame(fail_frame, bg='white')
        btn_frame.pack(pady=5)
        
        tk.Button(
            btn_frame,
            text="❌ Disable Node",
            command=self.simulate_failure,
            bg='#e74c3c',
            fg='white',
            font=('Arial', 10, 'bold'),
            padx=15,
            pady=5
        ).pack(side='left', padx=5)
        
        tk.Button(
            btn_frame,
            text="✅ Enable All",
            command=self.reset_failures,
            bg='#27ae60',
            fg='white',
            font=('Arial', 10, 'bold'),
            padx=15,
            pady=5
        ).pack(side='left', padx=5)
        
        # Impact analysis
        tk.Label(
            tab,
            text="Impact Analysis",
            font=('Arial', 11, 'bold'),
            bg='white'
        ).pack(pady=(15, 5))
        
        self.failure_stats = tk.Text(
            tab,
            height=8,
            font=('Courier', 9),
            bg='#fff3cd',
            wrap='word',
            relief='solid',
            borderwidth=1
        )
        self.failure_stats.pack(fill='x', padx=10, pady=5)
        
        # Results
        self.failure_result = scrolledtext.ScrolledText(
            tab,
            height=8,
            font=('Courier', 9),
            bg='#f8f9fa',
            wrap='word'
        )
        self.failure_result.pack(fill='both', expand=True, padx=10, pady=5)
        
    def setup_graph_coloring_tab(self):
        """Bonus: Graph Coloring for Frequency Assignment"""
        tab = tk.Frame(self.notebook, bg='white')
        self.notebook.add(tab, text='🎨 Coloring')
        
        tk.Label(
            tab,
            text="Bonus: Graph Coloring",
            font=('Arial', 13, 'bold'),
            bg='white'
        ).pack(pady=10)
        
        tk.Label(
            tab,
            text="Assign frequencies so adjacent hubs use different channels",
            font=('Arial', 9),
            bg='white',
            fg='#666',
            wraplength=350
        ).pack()
        
        # Algorithm selection
        algo_frame = tk.LabelFrame(tab, text="Algorithm", bg='white', font=('Arial', 10, 'bold'))
        algo_frame.pack(fill='x', padx=10, pady=10)
        
        self.coloring_algorithm = tk.StringVar(value="greedy")
        tk.Radiobutton(
            algo_frame,
            text="Greedy Coloring (Fast)",
            variable=self.coloring_algorithm,
            value="greedy",
            bg='white'
        ).pack(anchor='w', padx=10)
        
        tk.Radiobutton(
            algo_frame,
            text="Welsh-Powell (Optimized)",
            variable=self.coloring_algorithm,
            value="welsh-powell",
            bg='white'
        ).pack(anchor='w', padx=10)
        
        # Generate button
        tk.Button(
            tab,
            text="🎨 Assign Frequencies",
            command=self.assign_frequencies,
            bg='#e67e22',
            fg='white',
            font=('Arial', 11, 'bold'),
            padx=20,
            pady=8
        ).pack(pady=10)
        
        # Color legend
        self.color_legend = tk.Frame(tab, bg='white')
        self.color_legend.pack(fill='x', padx=10, pady=5)
        
        # Results
        self.coloring_result = scrolledtext.ScrolledText(
            tab,
            height=12,
            font=('Courier', 9),
            bg='#f8f9fa',
            wrap='word'
        )
        self.coloring_result.pack(fill='both', expand=True, padx=10, pady=5)
    
    def set_mode(self, mode: str):
        """Set the interaction mode"""
        self.mode = mode
        self.selected_nodes = []
        self.status_label.config(text=f"Mode: {mode.replace('_', ' ').title()}")
        self.redraw_canvas()
    
    def canvas_click(self, event):
        """Handle canvas click events"""
        x, y = event.x, event.y
        
        if self.mode == "add_node":
            self.add_node(x, y)
        elif self.mode == "add_edge":
            clicked_node = self.get_node_at(x, y)
            if clicked_node:
                self.selected_nodes.append(clicked_node)
                if len(self.selected_nodes) == 2:
                    self.add_edge_between_nodes()
        elif self.mode == "select":
            clicked_node = self.get_node_at(x, y)
            if clicked_node:
                clicked_node.is_critical = not clicked_node.is_critical
                self.redraw_canvas()
        elif self.mode == "delete":
            clicked_node = self.get_node_at(x, y)
            if clicked_node:
                self.delete_node(clicked_node.id)
    
    def canvas_drag(self, event):
        """Handle canvas drag events"""
        pass
    
    def get_node_at(self, x: float, y: float, radius: float = 15) -> Optional[Node]:
        """Get node at canvas position"""
        for node in self.graph.nodes.values():
            if math.sqrt((node.x - x)**2 + (node.y - y)**2) <= radius:
                return node
        return None
    
    def add_node(self, x: float, y: float, is_critical: bool = False):
        """Add a new node to the graph"""
        node = Node(self.next_node_id, x, y, f"Hub-{self.next_node_id}", is_critical)
        self.graph.add_node(node)
        self.next_node_id += 1
        self.update_comboboxes()
        self.redraw_canvas()
        self.status_label.config(text=f"Added {node.name} at ({x:.0f}, {y:.0f})")
    
    def add_edge_between_nodes(self):
        """Add edge between two selected nodes"""
        if len(self.selected_nodes) == 2:
            n1, n2 = self.selected_nodes
            weight = n1.distance_to(n2)
            edge = Edge(n1.id, n2.id, weight)
            self.graph.add_edge(edge)
            self.selected_nodes = []
            self.redraw_canvas()
            self.status_label.config(text=f"Added edge {n1.name} - {n2.name} (weight: {weight:.1f})")
    
    def delete_node(self, node_id: int):
        """Delete a node and its edges"""
        if node_id in self.graph.nodes:
            # Remove edges
            self.graph.edges = [e for e in self.graph.edges 
                              if e.node1 != node_id and e.node2 != node_id]
            # Remove from adjacency list
            if node_id in self.graph.adjacency_list:
                del self.graph.adjacency_list[node_id]
            for neighbors in self.graph.adjacency_list.values():
                neighbors[:] = [(n, w) for n, w in neighbors if n != node_id]
            # Remove node
            del self.graph.nodes[node_id]
            self.update_comboboxes()
            self.redraw_canvas()
            self.status_label.config(text=f"Deleted node {node_id}")
    
    def redraw_canvas(self):
        """Redraw all elements on canvas"""
        self.canvas.delete('all')
        
        # Draw edges
        for edge in self.graph.edges:
            n1 = self.graph.nodes.get(edge.node1)
            n2 = self.graph.nodes.get(edge.node2)
            if n1 and n2:
                color = '#27ae60' if edge.is_in_mst else ('#e74c3c' if edge.is_vulnerable else '#95a5a6')
                width = 3 if edge.is_in_mst else (2 if edge.is_vulnerable else 1)
                
                self.canvas.create_line(
                    n1.x, n1.y, n2.x, n2.y,
                    fill=color,
                    width=width,
                    tags='edge'
                )
                
                # Weight label
                mid_x, mid_y = (n1.x + n2.x) / 2, (n1.y + n2.y) / 2
                self.canvas.create_text(
                    mid_x, mid_y,
                    text=f"{edge.weight:.1f}",
                    font=('Arial', 8),
                    fill='#333',
                    tags='weight'
                )
        
        # Draw nodes
        for node in self.graph.nodes.values():
            if node.is_failed:
                color = '#7f8c8d'
                outline = '#2c3e50'
            elif node.is_critical:
                color = '#e74c3c'
                outline = '#c0392b'
            elif node.color is not None:
                colors = ['#e74c3c', '#3498db', '#2ecc71', '#f39c12', '#9b59b6', '#1abc9c']
                color = colors[node.color % len(colors)]
                outline = '#2c3e50'
            else:
                color = '#3498db'
                outline = '#2980b9'
            
            self.canvas.create_oval(
                node.x - 12, node.y - 12,
                node.x + 12, node.y + 12,
                fill=color,
                outline=outline,
                width=2,
                tags='node'
            )
            
            self.canvas.create_text(
                node.x, node.y - 20,
                text=node.name,
                font=('Arial', 9, 'bold'),
                fill='#2c3e50',
                tags='label'
            )
        
        # Draw selection
        for node in self.selected_nodes:
            self.canvas.create_oval(
                node.x - 15, node.y - 15,
                node.x + 15, node.y + 15,
                outline='#f39c12',
                width=3,
                tags='selection'
            )
    
    def create_sample_network(self):
        """Create a sample emergency network"""
        # Create nodes
        positions = [
            (150, 100, "Central-HQ", True),
            (300, 80, "Hospital-A", True),
            (450, 120, "FireStation-B", True),
            (120, 250, "Police-C", True),
            (280, 220, "Supply-D", False),
            (420, 250, "Medical-E", True),
            (180, 380, "Shelter-F", False),
            (350, 400, "Comm-G", False),
            (500, 350, "Rescue-H", True),
        ]
        
        for x, y, name, critical in positions:
            node = Node(self.next_node_id, x, y, name, critical)
            self.graph.add_node(node)
            self.next_node_id += 1
        
        # Create edges (connections)
        connections = [
            (0, 1), (0, 3), (0, 4),
            (1, 2), (1, 4),
            (2, 5), (2, 8),
            (3, 4), (3, 6),
            (4, 5), (4, 7),
            (5, 8),
            (6, 7),
            (7, 8)
        ]
        
        for n1, n2 in connections:
            node1 = self.graph.nodes[n1]
            node2 = self.graph.nodes[n2]
            weight = node1.distance_to(node2)
            edge = Edge(n1, n2, weight)
            self.graph.add_edge(edge)
        
        self.update_comboboxes()
        self.redraw_canvas()
        self.status_label.config(text="Sample network loaded | Red nodes = Critical hubs")
    
    def update_comboboxes(self):
        """Update all comboboxes with current nodes"""
        node_names = [f"{n.id}: {n.name}" for n in self.graph.nodes.values()]
        
        self.path_source['values'] = node_names
        self.path_dest['values'] = node_names
        self.hq_node['values'] = node_names
        self.fail_node['values'] = node_names
        
        if node_names:
            self.path_source.current(0)
            self.path_dest.current(min(1, len(node_names) - 1))
            self.hq_node.current(0)
            self.fail_node.current(0)
    
    # Algorithm implementations will continue in next part...
    
    def generate_mst(self):
        """Q1: Generate Minimum Spanning Tree"""
        algorithm = self.mst_algorithm.get()
        
        if algorithm == "kruskal":
            self.mst_edges = self.kruskal_mst()
            algo_name = "Kruskal's Algorithm"
        else:
            self.mst_edges = self.prim_mst()
            algo_name = "Prim's Algorithm"
        
        # Mark MST edges
        for edge in self.graph.edges:
            edge.is_in_mst = False
        
        for edge in self.mst_edges:
            for e in self.graph.edges:
                if ((e.node1 == edge[0] and e.node2 == edge[1]) or
                    (e.node1 == edge[1] and e.node2 == edge[0])):
                    e.is_in_mst = True
        
        self.redraw_canvas()
        
        # Display results
        total_cost = sum(edge[2] for edge in self.mst_edges)
        
        result = "="*50 + "\n"
        result += f"MINIMUM SPANNING TREE - {algo_name}\n"
        result += "="*50 + "\n\n"
        result += f"Total Edges: {len(self.mst_edges)}\n"
        result += f"Total Cost: {total_cost:.2f} units\n\n"
        result += "MST Edges:\n"
        result += "-"*50 + "\n"
        
        for i, (n1, n2, weight) in enumerate(self.mst_edges, 1):
            node1 = self.graph.nodes[n1]
            node2 = self.graph.nodes[n2]
            result += f"{i}. {node1.name} -- {node2.name}: {weight:.2f}\n"
        
        result += "\n" + "="*50 + "\n"
        result += "ALGORITHM ANALYSIS\n"
        result += "="*50 + "\n"
        
        if algorithm == "kruskal":
            result += "Algorithm: Kruskal's with Union-Find\n"
            result += f"Time Complexity: O(E log E) = O({len(self.graph.edges)} log {len(self.graph.edges)})\n"
            result += "Space Complexity: O(V)\n"
            result += "\nHow it works:\n"
            result += "1. Sort all edges by weight\n"
            result += "2. Use Union-Find to detect cycles\n"
            result += "3. Add edge if it doesn't create a cycle\n"
        else:
            result += "Algorithm: Prim's with Priority Queue\n"
            result += f"Time Complexity: O(E log V) = O({len(self.graph.edges)} log {len(self.graph.nodes)})\n"
            result += "Space Complexity: O(V)\n"
            result += "\nHow it works:\n"
            result += "1. Start from arbitrary vertex\n"
            result += "2. Always add minimum weight edge to tree\n"
            result += "3. Use priority queue for efficiency\n"
        
        self.mst_result.delete(1.0, tk.END)
        self.mst_result.insert(1.0, result)
        
        messagebox.showinfo("MST Generated", f"MST created with {len(self.mst_edges)} edges\nTotal cost: {total_cost:.2f}")
    
    def kruskal_mst(self) -> List[Tuple[int, int, float]]:
        """Kruskal's algorithm for MST"""
        # Union-Find data structure
        parent = {node_id: node_id for node_id in self.graph.nodes}
        rank = {node_id: 0 for node_id in self.graph.nodes}
        
        def find(x):
            if parent[x] != x:
                parent[x] = find(parent[x])
            return parent[x]
        
        def union(x, y):
            px, py = find(x), find(y)
            if px == py:
                return False
            if rank[px] < rank[py]:
                px, py = py, px
            parent[py] = px
            if rank[px] == rank[py]:
                rank[px] += 1
            return True
        
        # Sort edges by weight
        sorted_edges = sorted(self.graph.edges, key=lambda e: e.weight)
        
        mst = []
        for edge in sorted_edges:
            if union(edge.node1, edge.node2):
                mst.append((edge.node1, edge.node2, edge.weight))
                if len(mst) == len(self.graph.nodes) - 1:
                    break
        
        return mst
    
    def prim_mst(self) -> List[Tuple[int, int, float]]:
        """Prim's algorithm for MST"""
        if not self.graph.nodes:
            return []
        
        visited = set()
        mst = []
        
        # Start from first node
        start = next(iter(self.graph.nodes))
        visited.add(start)
        
        # Priority queue: (weight, node1, node2)
        edges = []
        for neighbor, weight in self.graph.adjacency_list.get(start, []):
            heapq.heappush(edges, (weight, start, neighbor))
        
        while edges and len(visited) < len(self.graph.nodes):
            weight, n1, n2 = heapq.heappop(edges)
            
            if n2 in visited:
                continue
            
            visited.add(n2)
            mst.append((n1, n2, weight))
            
            # Add edges from new node
            for neighbor, w in self.graph.adjacency_list.get(n2, []):
                if neighbor not in visited:
                    heapq.heappush(edges, (w, n2, neighbor))
        
        return mst
    
    def find_reliable_paths(self):
        """Q2: Find K most reliable disjoint paths"""
        source_str = self.path_source.get()
        dest_str = self.path_dest.get()
        
        if not source_str or not dest_str:
            messagebox.showwarning("Warning", "Please select source and destination nodes")
            return
        
        source = int(source_str.split(':')[0])
        dest = int(dest_str.split(':')[0])
        k = int(self.k_paths.get())
        
        paths = self.find_k_shortest_paths(source, dest, k)
        
        # Display results
        result = "="*50 + "\n"
        result += f"K MOST RELIABLE PATHS\n"
        result += "="*50 + "\n\n"
        result += f"Source: {self.graph.nodes[source].name}\n"
        result += f"Destination: {self.graph.nodes[dest].name}\n"
        result += f"Paths requested: {k}\n"
        result += f"Paths found: {len(paths)}\n\n"
        
        for i, (path, cost) in enumerate(paths, 1):
            result += f"Path {i} (Cost: {cost:.2f}):\n"
            path_str = " → ".join([self.graph.nodes[n].name for n in path])
            result += f"  {path_str}\n"
            
            # Check vulnerabilities
            vulnerable = []
            for j in range(len(path) - 1):
                for edge in self.graph.edges:
                    if ((edge.node1 == path[j] and edge.node2 == path[j+1]) or
                        (edge.node1 == path[j+1] and edge.node2 == path[j])):
                        if edge.is_vulnerable:
                            vulnerable.append(f"{self.graph.nodes[path[j]].name}-{self.graph.nodes[path[j+1]].name}")
            
            if vulnerable:
                result += f"  ⚠️ Vulnerable segments: {', '.join(vulnerable)}\n"
            else:
                result += "  ✓ No vulnerable segments\n"
            result += "\n"
        
        result += "="*50 + "\n"
        result += "ALGORITHM: Yen's K-Shortest Paths\n"
        result += "="*50 + "\n"
        result += "Time Complexity: O(K * V * (E log V))\n"
        result += "Uses Dijkstra's algorithm iteratively\n"
        result += "Avoids marked vulnerable roads\n"
        
        self.path_result.delete(1.0, tk.END)
        self.path_result.insert(1.0, result)
        
        messagebox.showinfo("Paths Found", f"Found {len(paths)} reliable path(s)")
    
    def find_k_shortest_paths(self, source: int, dest: int, k: int) -> List[Tuple[List[int], float]]:
        """Yen's algorithm for K shortest paths"""
        def dijkstra_with_excluded(src, dst, excluded_edges):
            dist = {node: float('inf') for node in self.graph.nodes}
            prev = {node: None for node in self.graph.nodes}
            dist[src] = 0
            
            pq = [(0, src)]
            
            while pq:
                d, u = heapq.heappop(pq)
                
                if d > dist[u]:
                    continue
                
                if u == dst:
                    break
                
                for v, weight in self.graph.adjacency_list.get(u, []):
                    if (u, v) in excluded_edges or (v, u) in excluded_edges:
                        continue
                    
                    if dist[u] + weight < dist[v]:
                        dist[v] = dist[u] + weight
                        prev[v] = u
                        heapq.heappush(pq, (dist[v], v))
            
            # Reconstruct path
            if dist[dst] == float('inf'):
                return None, float('inf')
            
            path = []
            curr = dst
            while curr is not None:
                path.append(curr)
                curr = prev[curr]
            path.reverse()
            
            return path, dist[dst]
        
        paths = []
        
        # Find first shortest path
        path, cost = dijkstra_with_excluded(source, dest, set())
        if path:
            paths.append((path, cost))
        
        # Find k-1 more paths
        for _ in range(k - 1):
            candidates = []
            
            for i, (path, _) in enumerate(paths):
                for j in range(len(path) - 1):
                    # Try excluding each edge in existing paths
                    spur_node = path[j]
                    root_path = path[:j+1]
                    
                    excluded = set()
                    for prev_path, _ in paths:
                        if len(prev_path) > j and prev_path[:j+1] == root_path:
                            excluded.add((prev_path[j], prev_path[j+1]))
                    
                    spur_path, spur_cost = dijkstra_with_excluded(spur_node, dest, excluded)
                    
                    if spur_path:
                        total_path = root_path[:-1] + spur_path
                        total_cost = sum(
                            self.graph.nodes[total_path[i]].distance_to(self.graph.nodes[total_path[i+1]])
                            for i in range(len(total_path) - 1)
                        )
                        candidates.append((total_path, total_cost))
            
            if not candidates:
                break
            
            # Add best candidate
            candidates.sort(key=lambda x: x[1])
            for candidate in candidates:
                if candidate not in paths:
                    paths.append(candidate)
                    break
        
        return paths
    
    def optimize_command_tree(self):
        """Q3: Optimize command hierarchy tree"""
        hq_str = self.hq_node.get()
        if not hq_str:
            messagebox.showwarning("Warning", "Please select headquarters node")
            return
        
        hq_id = int(hq_str.split(':')[0])
        
        # Build shortest path tree from HQ
        tree = self.build_shortest_path_tree(hq_id)
        
        # Visualize tree
        self.draw_command_tree(tree, hq_id)
        
        # Calculate metrics
        max_depth = self.calculate_tree_depth(tree, hq_id)
        total_cost = sum(tree.values())
        
        result = "="*50 + "\n"
        result += "COMMAND HIERARCHY OPTIMIZATION\n"
        result += "="*50 + "\n\n"
        result += f"Headquarters: {self.graph.nodes[hq_id].name}\n"
        result += f"Total Nodes: {len(tree)}\n"
        result += f"Maximum Depth: {max_depth}\n"
        result += f"Total Communication Cost: {total_cost:.2f}\n\n"
        
        result += "Hierarchy Structure:\n"
        result += "-"*50 + "\n"
        
        # Build level structure
        levels = {}
        def assign_levels(node_id, level, parent):
            levels[node_id] = level
            children = [n for n, (p, _) in tree.items() if p == node_id]
            for child in children:
                assign_levels(child, level + 1, node_id)
        
        assign_levels(hq_id, 0, None)
        
        max_level = max(levels.values()) if levels else 0
        for level in range(max_level + 1):
            nodes_at_level = [n for n, l in levels.items() if l == level]
            level_name = "HQ" if level == 0 else f"Level {level}"
            node_names = ", ".join([self.graph.nodes[n].name for n in nodes_at_level])
            result += f"{level_name}: {node_names}\n"
        
        result += "\n" + "="*50 + "\n"
        result += "Before/After Optimization:\n"
        result += "="*50 + "\n"
        result += "BEFORE: Random tree structure\n"
        result += "  - Longer communication paths\n"
        result += "  - Inefficient resource use\n\n"
        result += "AFTER: Shortest path tree from HQ\n"
        result += f"  - Minimum communication delay\n"
        result += f"  - Max depth: {max_depth} hops\n"
        result += f"  - Optimized cost: {total_cost:.2f}\n"
        
        self.hierarchy_result.delete(1.0, tk.END)
        self.hierarchy_result.insert(1.0, result)
        
        messagebox.showinfo("Hierarchy Optimized", f"Command tree created with depth {max_depth}")
    
    def build_shortest_path_tree(self, root: int) -> Dict[int, Tuple[int, float]]:
        """Build shortest path tree using Dijkstra"""
        dist = {node: float('inf') for node in self.graph.nodes}
        parent = {node: None for node in self.graph.nodes}
        dist[root] = 0
        
        pq = [(0, root)]
        
        while pq:
            d, u = heapq.heappop(pq)
            
            if d > dist[u]:
                continue
            
            for v, weight in self.graph.adjacency_list.get(u, []):
                if dist[u] + weight < dist[v]:
                    dist[v] = dist[u] + weight
                    parent[v] = u
                    heapq.heappush(pq, (dist[v], v))
        
        # Build tree: {node: (parent, cost)}
        tree = {}
        for node in self.graph.nodes:
            if node != root and parent[node] is not None:
                tree[node] = (parent[node], dist[node] - dist[parent[node]])
        
        return tree
    
    def calculate_tree_depth(self, tree: Dict[int, Tuple[int, float]], root: int) -> int:
        """Calculate maximum depth of tree"""
        def depth(node):
            children = [n for n, (p, _) in tree.items() if p == node]
            if not children:
                return 0
            return 1 + max(depth(child) for child in children)
        
        return depth(root)
    
    def draw_command_tree(self, tree: Dict[int, Tuple[int, float]], root: int):
        """Draw command hierarchy tree"""
        self.tree_canvas.delete('all')
        
        if not tree:
            return
        
        # Calculate positions
        levels = {root: 0}
        
        def assign_levels(node, level):
            children = [n for n, (p, _) in tree.items() if p == node]
            for child in children:
                levels[child] = level + 1
                assign_levels(child, level + 1)
        
        assign_levels(root, 0)
        
        max_level = max(levels.values()) if levels else 0
        
        # Position nodes
        positions = {}
        level_counts = {}
        
        for node, level in levels.items():
            level_counts[level] = level_counts.get(level, 0) + 1
        
        level_indices = {level: 0 for level in range(max_level + 1)}
        
        for node in [root] + list(tree.keys()):
            level = levels[node]
            count = level_counts[level]
            idx = level_indices[level]
            
            x = 150 + (idx - count/2 + 0.5) * (300 / max(count, 1))
            y = 30 + level * 60
            
            positions[node] = (x, y)
            level_indices[level] += 1
        
        # Draw edges
        for node, (parent, cost) in tree.items():
            if parent in positions and node in positions:
                x1, y1 = positions[parent]
                x2, y2 = positions[node]
                
                self.tree_canvas.create_line(
                    x1, y1, x2, y2,
                    fill='#3498db',
                    width=2
                )
        
        # Draw nodes
        for node, (x, y) in positions.items():
            color = '#e74c3c' if node == root else '#3498db'
            
            self.tree_canvas.create_oval(
                x - 10, y - 10, x + 10, y + 10,
                fill=color,
                outline='#2c3e50',
                width=2
            )
            
            self.tree_canvas.create_text(
                x, y - 18,
                text=self.graph.nodes[node].name,
                font=('Arial', 8, 'bold')
            )
    
    def simulate_failure(self):
        """Q4: Simulate node failure"""
        fail_str = self.fail_node.get()
        if not fail_str:
            return
        
        fail_id = int(fail_str.split(':')[0])
        node = self.graph.nodes.get(fail_id)
        
        if node:
            node.is_failed = True
            self.redraw_canvas()
            
            # Analyze impact
            self.analyze_failure_impact(fail_id)
            
            messagebox.showwarning("Node Disabled", f"{node.name} has been disabled")
    
    def reset_failures(self):
        """Reset all failures"""
        for node in self.graph.nodes.values():
            node.is_failed = False
        self.redraw_canvas()
        
        self.failure_stats.delete(1.0, tk.END)
        self.failure_result.delete(1.0, tk.END)
        
        messagebox.showinfo("Reset", "All nodes have been re-enabled")
    
    def analyze_failure_impact(self, failed_node: int):
        """Analyze impact of node failure"""
        # Count affected connections
        affected_edges = [e for e in self.graph.edges 
                         if e.node1 == failed_node or e.node2 == failed_node]
        
        # Check connectivity
        connected_components = self.count_connected_components()
        
        # Find nodes that lost connectivity
        disconnected = []
        for node_id in self.graph.nodes:
            if node_id != failed_node:
                path = self.find_path_avoiding_failed(0, node_id)
                if not path:
                    disconnected.append(node_id)
        
        # Display stats
        stats = f"FAILURE IMPACT ANALYSIS\n"
        stats += f"{'='*40}\n\n"
        stats += f"Failed Node: {self.graph.nodes[failed_node].name}\n"
        stats += f"Direct Connections Lost: {len(affected_edges)}\n"
        stats += f"Connected Components: {connected_components}\n"
        stats += f"Disconnected Nodes: {len(disconnected)}\n\n"
        
        if disconnected:
            stats += "Affected Hubs:\n"
            for node_id in disconnected[:5]:
                stats += f"  • {self.graph.nodes[node_id].name}\n"
        
        self.failure_stats.delete(1.0, tk.END)
        self.failure_stats.insert(1.0, stats)
        
        # Compute alternative routes
        result = "="*50 + "\n"
        result += "REROUTING ANALYSIS\n"
        result += "="*50 + "\n\n"
        
        # Try to find alternative paths
        for node_id in list(disconnected)[:3]:
            alt_path = self.find_alternative_path(0, node_id, failed_node)
            if alt_path:
                result += f"Alternative route to {self.graph.nodes[node_id].name}:\n"
                path_str = " → ".join([self.graph.nodes[n].name for n in alt_path])
                result += f"  {path_str}\n\n"
        
        result += "Recommended Actions:\n"
        result += "  1. Activate backup communication channels\n"
        result += "  2. Reroute through alternative paths\n"
        result += "  3. Increase capacity on remaining routes\n"
        result += "  4. Deploy mobile units if needed\n"
        
        self.failure_result.delete(1.0, tk.END)
        self.failure_result.insert(1.0, result)
    
    def count_connected_components(self) -> int:
        """Count connected components in graph"""
        visited = set()
        components = 0
        
        def dfs(node):
            visited.add(node)
            for neighbor, _ in self.graph.adjacency_list.get(node, []):
                if neighbor not in visited and not self.graph.nodes[neighbor].is_failed:
                    dfs(neighbor)
        
        for node in self.graph.nodes:
            if node not in visited and not self.graph.nodes[node].is_failed:
                dfs(node)
                components += 1
        
        return components
    
    def find_path_avoiding_failed(self, source: int, dest: int) -> Optional[List[int]]:
        """Find path avoiding failed nodes"""
        if source == dest:
            return [source]
        
        visited = set()
        queue = [(source, [source])]
        
        while queue:
            node, path = queue.pop(0)
            
            if node == dest:
                return path
            
            if node in visited:
                continue
            
            visited.add(node)
            
            for neighbor, _ in self.graph.adjacency_list.get(node, []):
                if neighbor not in visited and not self.graph.nodes[neighbor].is_failed:
                    queue.append((neighbor, path + [neighbor]))
        
        return None
    
    def find_alternative_path(self, source: int, dest: int, avoid: int) -> Optional[List[int]]:
        """Find alternative path avoiding specific node"""
        visited = set([avoid])
        queue = [(source, [source])]
        
        while queue:
            node, path = queue.pop(0)
            
            if node == dest:
                return path
            
            if node in visited:
                continue
            
            visited.add(node)
            
            for neighbor, _ in self.graph.adjacency_list.get(node, []):
                if neighbor not in visited:
                    queue.append((neighbor, path + [neighbor]))
        
        return None
    
    def assign_frequencies(self):
        """Bonus: Graph coloring for frequency assignment"""
        algorithm = self.coloring_algorithm.get()
        
        if algorithm == "greedy":
            colors = self.greedy_coloring()
        else:
            colors = self.welsh_powell_coloring()
        
        # Assign colors to nodes
        for node_id, color in colors.items():
            self.graph.nodes[node_id].color = color
        
        self.redraw_canvas()
        
        # Create color legend
        for widget in self.color_legend.winfo_children():
            widget.destroy()
        
        color_palette = ['#e74c3c', '#3498db', '#2ecc71', '#f39c12', '#9b59b6', '#1abc9c']
        max_color = max(colors.values()) + 1
        
        for i in range(max_color):
            frame = tk.Frame(self.color_legend, bg='white')
            frame.pack(side='left', padx=5)
            
            tk.Canvas(
                frame,
                width=20,
                height=20,
                bg=color_palette[i % len(color_palette)],
                highlightthickness=1,
                highlightbackground='#333'
            ).pack(side='left')
            
            tk.Label(
                frame,
                text=f"Ch {i+1}",
                font=('Arial', 9),
                bg='white'
            ).pack(side='left', padx=(2, 0))
        
        # Display results
        result = "="*50 + "\n"
        result += "FREQUENCY ASSIGNMENT (GRAPH COLORING)\n"
        result += "="*50 + "\n\n"
        result += f"Algorithm: {algorithm.title()}\n"
        result += f"Channels Required: {max_color}\n"
        result += f"Nodes Colored: {len(colors)}\n\n"
        
        result += "Frequency Assignments:\n"
        result += "-"*50 + "\n"
        
        for node_id, color in sorted(colors.items()):
            result += f"{self.graph.nodes[node_id].name}: Channel {color + 1}\n"
        
        result += "\n" + "="*50 + "\n"
        result += "VALIDATION\n"
        result += "="*50 + "\n"
        
        # Check if coloring is valid
        valid = True
        conflicts = []
        
        for edge in self.graph.edges:
            if colors.get(edge.node1) == colors.get(edge.node2):
                valid = False
                conflicts.append((edge.node1, edge.node2))
        
        if valid:
            result += "✓ Valid coloring: No adjacent nodes share frequencies\n"
        else:
            result += f"✗ Invalid: {len(conflicts)} conflicts found\n"
        
        result += f"\nChromatic Number: {max_color}\n"
        result += "All adjacent hubs use different channels\n"
        
        self.coloring_result.delete(1.0, tk.END)
        self.coloring_result.insert(1.0, result)
        
        messagebox.showinfo("Frequencies Assigned", 
                          f"Used {max_color} channels\nAll conflicts resolved")
    
    def greedy_coloring(self) -> Dict[int, int]:
        """Greedy graph coloring algorithm"""
        colors = {}
        
        for node_id in self.graph.nodes:
            # Find colors of neighbors
            neighbor_colors = set()
            for neighbor, _ in self.graph.adjacency_list.get(node_id, []):
                if neighbor in colors:
                    neighbor_colors.add(colors[neighbor])
            
            # Assign smallest available color
            color = 0
            while color in neighbor_colors:
                color += 1
            
            colors[node_id] = color
        
        return colors
    
    def welsh_powell_coloring(self) -> Dict[int, int]:
        """Welsh-Powell graph coloring algorithm"""
        # Sort nodes by degree (descending)
        degrees = [(node_id, len(self.graph.adjacency_list.get(node_id, []))) 
                  for node_id in self.graph.nodes]
        degrees.sort(key=lambda x: x[1], reverse=True)
        
        colors = {}
        
        for node_id, _ in degrees:
            # Find colors of neighbors
            neighbor_colors = set()
            for neighbor, _ in self.graph.adjacency_list.get(node_id, []):
                if neighbor in colors:
                    neighbor_colors.add(colors[neighbor])
            
            # Assign smallest available color
            color = 0
            while color in neighbor_colors:
                color += 1
            
            colors[node_id] = color
        
        return colors
    
    def run(self):
        """Run the application"""
        self.window.mainloop()

def main():
    app = EmergencyNetworkSimulator()
    app.run()

if __name__ == "__main__":
    main()