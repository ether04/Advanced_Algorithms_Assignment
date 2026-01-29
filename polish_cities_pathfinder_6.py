import tkinter as tk
from tkinter import ttk, messagebox, scrolledtext
import heapq
from collections import deque
import math


class PolishCitiesPathfinder:
    def __init__(self, root):
        self.root = root
        self.root.title("Polish Cities Pathfinding - DFS, BFS & A* Algorithms")
        self.root.geometry("1400x900")
        
        # Graph data from diagram (a)
        self.graph_a = {
            'Glogow': [('Legnica', 49), ('Wroclaw', 87)],
            'Legnica': [('Glogow', 49), ('Poznan', 103), ('Wroclaw', 67)],
            'Poznan': [('Legnica', 103), ('Bydgoszcz', 107), ('Konin', 98)],
            'Bydgoszcz': [('Poznan', 107), ('Wloclawek', 138), ('Torun', 46)],
            'Torun': [('Bydgoszcz', 46), ('Wloclawek', 55), ('Plock', 95)],
            'Wloclawek': [('Bydgoszcz', 138), ('Torun', 55), ('Plock', 87)],
            'Plock': [('Torun', 95), ('Wloclawek', 87), ('Warsaw', 95)],
            'Warsaw': [('Plock', 95), ('Lodz', 118), ('Radom', 91)],
            'Wroclaw': [('Glogow', 87), ('Legnica', 67), ('Opole', 80), ('Kalisz', 95)],
            'Opole': [('Wroclaw', 80), ('Czestochowa', 90), ('Katowice', 61)],
            'Kalisz': [('Wroclaw', 95), ('Konin', 95), ('Lodz', 128)],
            'Konin': [('Poznan', 98), ('Kalisz', 95)],
            'Czestochowa': [('Opole', 90), ('Katowice', 68), ('Lodz', 107)],
            'Katowice': [('Opole', 61), ('Czestochowa', 68), ('Krakow', 70)],
            'Krakow': [('Katowice', 70), ('Kielce', 102), ('Radom', 190)],
            'Lodz': [('Warsaw', 118), ('Kalisz', 128), ('Czestochowa', 107), ('Radom', 124)],
            'Radom': [('Warsaw', 91), ('Lodz', 124), ('Krakow', 190), ('Kielce', 82)],
            'Kielce': [('Radom', 82), ('Krakow', 102)]
        }
        
        # Graph data from diagram (b)
        self.graph_b = {
            'Grzno': [('Leszno', 45), ('Wroclaw', 100)],
            'Leszno': [('Grzno', 45), ('Poznan', 140), ('Kalisz', 100)],
            'Poznan': [('Leszno', 140), ('Bydgoszcz', 159), ('Wloclawek', 120)],
            'Bydgoszcz': [('Poznan', 159), ('Torun', 120)],
            'Torun': [('Bydgoszcz', 120), ('Wloclawek', 130), ('Plock', 130)],
            'Wloclawek': [('Poznan', 120), ('Torun', 130), ('Plock', 70)],
            'Plock': [('Torun', 130), ('Wloclawek', 70), ('Warsaw', 105)],
            'Warsaw': [('Plock', 105), ('Lodz', 150)],
            'Wroclaw': [('Grzno', 100), ('Kalisz', 160), ('Opole', 107)],
            'Opole': [('Wroclaw', 107), ('Czestochowa', 118), ('Katowice', 80)],
            'Kalisz': [('Leszno', 100), ('Wroclaw', 160), ('Lodz', 120), ('Czestochowa', 180)],
            'Czestochowa': [('Opole', 118), ('Kalisz', 180), ('Katowice', 80), ('Lodz', 128)],
            'Katowice': [('Opole', 80), ('Czestochowa', 80), ('Krakow', 85)],
            'Krakow': [('Katowice', 85), ('Lodz', 282), ('Radom', 282)],
            'Lodz': [('Warsaw', 150), ('Kalisz', 120), ('Czestochowa', 128), ('Krakow', 282)],
            'Radom': [('Warsaw', 105), ('Krakow', 282), ('Kielce', 82)],
            'Kielce': [('Radom', 82), ('Krakow', 120)]
        }
        
        # Heuristic values (straight-line distances to goal) for A* - Using diagram (b)
        # These are estimated coordinates based on the diagram
        self.heuristic_to_plock = {
            'Grzno': 200, 'Leszno': 180, 'Poznan': 120, 'Bydgoszcz': 120,
            'Torun': 130, 'Wloclawek': 70, 'Plock': 0, 'Warsaw': 105,
            'Wroclaw': 250, 'Opole': 230, 'Kalisz': 200, 'Czestochowa': 280,
            'Katowice': 300, 'Krakow': 350, 'Lodz': 180, 'Radom': 250, 'Kielce': 280
        }
        
        self.current_graph = self.graph_a
        self.setup_ui()
        
    def setup_ui(self):
        # Main container
        main_container = ttk.Frame(self.root, padding="10")
        main_container.grid(row=0, column=0, sticky=(tk.W, tk.E, tk.N, tk.S))
        
        # Configure grid weights
        self.root.columnconfigure(0, weight=1)
        self.root.rowconfigure(0, weight=1)
        main_container.columnconfigure(0, weight=1)
        main_container.rowconfigure(2, weight=1)
        
        # Title
        title_frame = ttk.Frame(main_container)
        title_frame.grid(row=0, column=0, sticky=(tk.W, tk.E), pady=(0, 10))
        
        title_label = ttk.Label(title_frame, text="Polish Cities Pathfinding System",
                               font=("Arial", 18, "bold"), foreground="#2c3e50")
        title_label.pack()
        
        subtitle_label = ttk.Label(title_frame, 
                                   text="Graph Search Algorithms: DFS, BFS & A*",
                                   font=("Arial", 11), foreground="#34495e")
        subtitle_label.pack()
        
        # Control Panel
        control_frame = ttk.LabelFrame(main_container, text="Control Panel", padding="15")
        control_frame.grid(row=1, column=0, sticky=(tk.W, tk.E), pady=(0, 10))
        
        # Graph selection
        graph_frame = ttk.Frame(control_frame)
        graph_frame.grid(row=0, column=0, columnspan=4, pady=(0, 10), sticky=tk.W)
        
        ttk.Label(graph_frame, text="Select Graph:", font=("Arial", 10, "bold")).pack(side=tk.LEFT, padx=(0, 10))
        
        self.graph_var = tk.StringVar(value="a")
        ttk.Radiobutton(graph_frame, text="Diagram (a) - Glogow to Plock", 
                       variable=self.graph_var, value="a",
                       command=self.change_graph).pack(side=tk.LEFT, padx=5)
        ttk.Radiobutton(graph_frame, text="Diagram (b) - Grzno to Plock", 
                       variable=self.graph_var, value="b",
                       command=self.change_graph).pack(side=tk.LEFT, padx=5)
        
        # Start and Goal selection
        ttk.Label(control_frame, text="Start City:", font=("Arial", 10)).grid(
            row=1, column=0, sticky=tk.W, padx=(0, 5), pady=5)
        
        self.start_var = tk.StringVar(value="Glogow")
        self.start_combo = ttk.Combobox(control_frame, textvariable=self.start_var,
                                       values=sorted(self.graph_a.keys()), width=15, state="readonly")
        self.start_combo.grid(row=1, column=1, padx=5, pady=5, sticky=tk.W)
        
        ttk.Label(control_frame, text="Goal City:", font=("Arial", 10)).grid(
            row=1, column=2, sticky=tk.W, padx=(20, 5), pady=5)
        
        self.goal_var = tk.StringVar(value="Plock")
        self.goal_combo = ttk.Combobox(control_frame, textvariable=self.goal_var,
                                      values=sorted(self.graph_a.keys()), width=15, state="readonly")
        self.goal_combo.grid(row=1, column=3, padx=5, pady=5, sticky=tk.W)
        
        # Algorithm buttons
        button_frame = ttk.Frame(control_frame)
        button_frame.grid(row=2, column=0, columnspan=4, pady=(10, 0))
        
        btn_style = {"width": 18, "padding": 8}
        
        self.dfs_btn = ttk.Button(button_frame, text="🔍 Run DFS", 
                                 command=self.run_dfs, **btn_style)
        self.dfs_btn.pack(side=tk.LEFT, padx=5)
        
        self.bfs_btn = ttk.Button(button_frame, text="🔍 Run BFS", 
                                 command=self.run_bfs, **btn_style)
        self.bfs_btn.pack(side=tk.LEFT, padx=5)
        
        self.astar_btn = ttk.Button(button_frame, text="⭐ Run A*", 
                                   command=self.run_astar, **btn_style)
        self.astar_btn.pack(side=tk.LEFT, padx=5)
        
        ttk.Button(button_frame, text="📊 Compare All", 
                  command=self.compare_algorithms, **btn_style).pack(side=tk.LEFT, padx=5)
        
        ttk.Button(button_frame, text="🗑️ Clear", 
                  command=self.clear_results, **btn_style).pack(side=tk.LEFT, padx=5)
        
        # Results Area
        results_frame = ttk.Frame(main_container)
        results_frame.grid(row=2, column=0, sticky=(tk.W, tk.E, tk.N, tk.S))
        results_frame.columnconfigure(0, weight=1)
        results_frame.columnconfigure(1, weight=1)
        results_frame.rowconfigure(0, weight=1)
        
        # Left panel - Algorithm Output
        left_panel = ttk.LabelFrame(results_frame, text="Algorithm Execution Details", padding="10")
        left_panel.grid(row=0, column=0, sticky=(tk.W, tk.E, tk.N, tk.S), padx=(0, 5))
        left_panel.rowconfigure(0, weight=1)
        left_panel.columnconfigure(0, weight=1)
        
        self.output_text = scrolledtext.ScrolledText(left_panel, wrap=tk.WORD, 
                                                     font=("Courier New", 10),
                                                     width=60, height=25)
        self.output_text.grid(row=0, column=0, sticky=(tk.W, tk.E, tk.N, tk.S))
        
        # Configure text tags for colored output
        self.output_text.tag_configure("header", font=("Courier New", 11, "bold"), 
                                      foreground="#2c3e50")
        self.output_text.tag_configure("success", foreground="#27ae60", font=("Courier New", 10, "bold"))
        self.output_text.tag_configure("path", foreground="#2980b9", font=("Courier New", 10, "bold"))
        self.output_text.tag_configure("warning", foreground="#e67e22")
        self.output_text.tag_configure("info", foreground="#34495e")
        self.output_text.tag_configure("step", foreground="#8e44ad")
        
        # Right panel - Graph Information and Statistics
        right_panel = ttk.Frame(results_frame)
        right_panel.grid(row=0, column=1, sticky=(tk.W, tk.E, tk.N, tk.S), padx=(5, 0))
        right_panel.rowconfigure(1, weight=1)
        right_panel.columnconfigure(0, weight=1)
        
        # Statistics panel
        stats_panel = ttk.LabelFrame(right_panel, text="Path Statistics", padding="10")
        stats_panel.grid(row=0, column=0, sticky=(tk.W, tk.E), pady=(0, 10))
        
        self.stats_text = tk.Text(stats_panel, height=10, wrap=tk.WORD, 
                                 font=("Arial", 10), relief=tk.FLAT, 
                                 background="#ecf0f1", state=tk.DISABLED)
        self.stats_text.grid(row=0, column=0, sticky=(tk.W, tk.E))
        
        # Graph structure panel
        graph_panel = ttk.LabelFrame(right_panel, text="Graph Structure", padding="10")
        graph_panel.grid(row=1, column=0, sticky=(tk.W, tk.E, tk.N, tk.S))
        graph_panel.rowconfigure(0, weight=1)
        graph_panel.columnconfigure(0, weight=1)
        
        self.graph_text = scrolledtext.ScrolledText(graph_panel, wrap=tk.WORD, 
                                                    font=("Courier New", 9),
                                                    width=50)
        self.graph_text.grid(row=0, column=0, sticky=(tk.W, tk.E, tk.N, tk.S))
        
        # Display initial graph
        self.display_graph_structure()
        
    def change_graph(self):
        """Change between graph diagrams"""
        if self.graph_var.get() == "a":
            self.current_graph = self.graph_a
            self.start_var.set("Glogow")
            cities = sorted(self.graph_a.keys())
        else:
            self.current_graph = self.graph_b
            self.start_var.set("Grzno")
            cities = sorted(self.graph_b.keys())
        
        self.goal_var.set("Plock")
        self.start_combo['values'] = cities
        self.goal_combo['values'] = cities
        self.display_graph_structure()
        self.clear_results()
    
    def display_graph_structure(self):
        """Display the current graph structure"""
        self.graph_text.delete(1.0, tk.END)
        
        diagram = "Diagram (a)" if self.graph_var.get() == "a" else "Diagram (b)"
        self.graph_text.insert(tk.END, f"=== {diagram} Graph Structure ===\n\n", "header")
        
        total_edges = 0
        for city in sorted(self.current_graph.keys()):
            neighbors = self.current_graph[city]
            self.graph_text.insert(tk.END, f"{city}:\n", "city")
            for neighbor, distance in sorted(neighbors, key=lambda x: x[1]):
                self.graph_text.insert(tk.END, f"  → {neighbor}: {distance} km\n")
                total_edges += 1
            self.graph_text.insert(tk.END, "\n")
        
        self.graph_text.insert(tk.END, f"\nTotal Cities: {len(self.current_graph)}\n")
        self.graph_text.insert(tk.END, f"Total Edges: {total_edges // 2}\n")
        
        self.graph_text.tag_configure("header", font=("Courier New", 10, "bold"))
        self.graph_text.tag_configure("city", font=("Courier New", 9, "bold"), foreground="#2980b9")
    
    def log_output(self, message, tag="info"):
        """Add message to output text widget"""
        self.output_text.insert(tk.END, message + "\n", tag)
        self.output_text.see(tk.END)
        self.root.update()
    
    def update_stats(self, stats_dict):
        """Update statistics panel"""
        self.stats_text.config(state=tk.NORMAL)
        self.stats_text.delete(1.0, tk.END)
        
        for key, value in stats_dict.items():
            self.stats_text.insert(tk.END, f"{key}: ", "bold")
            self.stats_text.insert(tk.END, f"{value}\n", "normal")
        
        self.stats_text.tag_configure("bold", font=("Arial", 10, "bold"))
        self.stats_text.tag_configure("normal", font=("Arial", 10))
        self.stats_text.config(state=tk.DISABLED)
    
    def dfs_search(self, start, goal):
        """Depth-First Search implementation"""
        visited = set()
        stack = [(start, [start], 0)]  # (current_node, path, cost)
        nodes_explored = 0
        max_stack_size = 1
        
        self.log_output("=" * 70, "header")
        self.log_output("DEPTH-FIRST SEARCH (DFS)", "header")
        self.log_output("=" * 70, "header")
        self.log_output(f"Start: {start} → Goal: {goal}\n", "info")
        self.log_output("Using LIFO (Stack) - explores depth before breadth\n", "info")
        
        while stack:
            max_stack_size = max(max_stack_size, len(stack))
            current, path, cost = stack.pop()
            nodes_explored += 1
            
            self.log_output(f"Step {nodes_explored}: Exploring '{current}'", "step")
            self.log_output(f"  Current Path: {' → '.join(path)}", "info")
            self.log_output(f"  Current Cost: {cost} km", "info")
            
            if current == goal:
                self.log_output(f"\n✓ Goal '{goal}' found!", "success")
                self.log_output(f"  Final Path: {' → '.join(path)}", "path")
                self.log_output(f"  Total Distance: {cost} km", "success")
                
                stats = {
                    "Algorithm": "DFS (Depth-First Search)",
                    "Path Found": " → ".join(path),
                    "Total Distance": f"{cost} km",
                    "Nodes Explored": nodes_explored,
                    "Path Length": len(path),
                    "Max Stack Size": max_stack_size
                }
                return path, cost, nodes_explored, stats
            
            if current in visited:
                self.log_output(f"  ✗ Already visited, skipping\n", "warning")
                continue
            
            visited.add(current)
            self.log_output(f"  ✓ Marked as visited", "info")
            
            # Get neighbors and sort by distance (descending) to explore closer nodes first
            neighbors = sorted(self.current_graph.get(current, []), 
                             key=lambda x: x[1], reverse=True)
            
            if neighbors:
                self.log_output(f"  Adding neighbors to stack:", "info")
                for neighbor, distance in neighbors:
                    if neighbor not in visited:
                        new_path = path + [neighbor]
                        new_cost = cost + distance
                        stack.append((neighbor, new_path, new_cost))
                        self.log_output(f"    • {neighbor} (distance: {distance} km)", "info")
            
            self.log_output(f"  Open Nodes: {[n[0] for n in stack]}\n", "info")
        
        self.log_output("\n✗ No path found!", "warning")
        return None, None, nodes_explored, {}
    
    def bfs_search(self, start, goal):
        """Breadth-First Search implementation"""
        visited = set([start])
        queue = deque([(start, [start], 0)])  # (current_node, path, cost)
        nodes_explored = 0
        max_queue_size = 1
        
        self.log_output("=" * 70, "header")
        self.log_output("BREADTH-FIRST SEARCH (BFS)", "header")
        self.log_output("=" * 70, "header")
        self.log_output(f"Start: {start} → Goal: {goal}\n", "info")
        self.log_output("Using FIFO (Queue) - explores level by level\n", "info")
        
        while queue:
            max_queue_size = max(max_queue_size, len(queue))
            current, path, cost = queue.popleft()
            nodes_explored += 1
            
            self.log_output(f"Step {nodes_explored}: Exploring '{current}'", "step")
            self.log_output(f"  Current Path: {' → '.join(path)}", "info")
            self.log_output(f"  Current Cost: {cost} km", "info")
            
            if current == goal:
                self.log_output(f"\n✓ Goal '{goal}' found!", "success")
                self.log_output(f"  Final Path: {' → '.join(path)}", "path")
                self.log_output(f"  Total Distance: {cost} km", "success")
                
                stats = {
                    "Algorithm": "BFS (Breadth-First Search)",
                    "Path Found": " → ".join(path),
                    "Total Distance": f"{cost} km",
                    "Nodes Explored": nodes_explored,
                    "Path Length": len(path),
                    "Max Queue Size": max_queue_size
                }
                return path, cost, nodes_explored, stats
            
            neighbors = self.current_graph.get(current, [])
            
            if neighbors:
                self.log_output(f"  Adding neighbors to queue:", "info")
                for neighbor, distance in neighbors:
                    if neighbor not in visited:
                        visited.add(neighbor)
                        new_path = path + [neighbor]
                        new_cost = cost + distance
                        queue.append((neighbor, new_path, new_cost))
                        self.log_output(f"    • {neighbor} (distance: {distance} km)", "info")
            
            self.log_output(f"  Open Nodes: {[n[0] for n in queue]}\n", "info")
        
        self.log_output("\n✗ No path found!", "warning")
        return None, None, nodes_explored, {}
    
    def astar_search(self, start, goal):
        """A* Search implementation"""
        # Priority queue: (f_score, counter, current, path, g_score)
        counter = 0
        open_set = [(0, counter, start, [start], 0)]
        closed_set = set()
        nodes_explored = 0
        max_open_size = 1
        
        self.log_output("=" * 70, "header")
        self.log_output("A* SEARCH ALGORITHM", "header")
        self.log_output("=" * 70, "header")
        self.log_output(f"Start: {start} → Goal: {goal}\n", "info")
        self.log_output("Using f(n) = g(n) + h(n)", "info")
        self.log_output("  g(n) = actual cost from start", "info")
        self.log_output("  h(n) = heuristic (estimated cost to goal)\n", "info")
        
        while open_set:
            max_open_size = max(max_open_size, len(open_set))
            f_score, _, current, path, g_score = heapq.heappop(open_set)
            nodes_explored += 1
            
            h_score = self.heuristic_to_plock.get(current, 0)
            
            self.log_output(f"Step {nodes_explored}: Exploring '{current}'", "step")
            self.log_output(f"  g(n) = {g_score} km (actual cost)", "info")
            self.log_output(f"  h(n) = {h_score} km (heuristic)", "info")
            self.log_output(f"  f(n) = {f_score} km (total estimated cost)", "info")
            self.log_output(f"  Current Path: {' → '.join(path)}", "info")
            
            if current == goal:
                self.log_output(f"\n✓ Optimal path to '{goal}' found!", "success")
                self.log_output(f"  Final Path: {' → '.join(path)}", "path")
                self.log_output(f"  Total Distance: {g_score} km", "success")
                
                stats = {
                    "Algorithm": "A* Search",
                    "Path Found": " → ".join(path),
                    "Total Distance": f"{g_score} km",
                    "Nodes Explored": nodes_explored,
                    "Path Length": len(path),
                    "Max Open Set Size": max_open_size
                }
                return path, g_score, nodes_explored, stats
            
            if current in closed_set:
                self.log_output(f"  ✗ Already in closed set, skipping\n", "warning")
                continue
            
            closed_set.add(current)
            self.log_output(f"  ✓ Added to closed set", "info")
            
            neighbors = self.current_graph.get(current, [])
            
            if neighbors:
                self.log_output(f"  Evaluating neighbors:", "info")
                for neighbor, distance in neighbors:
                    if neighbor not in closed_set:
                        new_g_score = g_score + distance
                        new_h_score = self.heuristic_to_plock.get(neighbor, 0)
                        new_f_score = new_g_score + new_h_score
                        new_path = path + [neighbor]
                        
                        counter += 1
                        heapq.heappush(open_set, (new_f_score, counter, neighbor, 
                                                 new_path, new_g_score))
                        
                        self.log_output(f"    • {neighbor}: g={new_g_score}, h={new_h_score}, "
                                      f"f={new_f_score}", "info")
            
            self.log_output(f"  Open Set: {[n[2] for n in sorted(open_set)[:5]]}...\n", "info")
        
        self.log_output("\n✗ No path found!", "warning")
        return None, None, nodes_explored, {}
    
    def run_dfs(self):
        """Execute DFS algorithm"""
        start = self.start_var.get()
        goal = self.goal_var.get()
        
        if start not in self.current_graph or goal not in self.current_graph:
            messagebox.showerror("Error", "Invalid start or goal city!")
            return
        
        self.output_text.delete(1.0, tk.END)
        path, cost, nodes, stats = self.dfs_search(start, goal)
        
        if path:
            self.update_stats(stats)
            self.log_output("\n" + "=" * 70, "header")
            self.log_output("DFS ADVANTAGES:", "success")
            self.log_output("  ✓ Memory efficient (only stores path)", "info")
            self.log_output("  ✓ Can find solution quickly if on correct branch", "info")
            self.log_output("  ✓ Good for deep solution trees", "info")
            self.log_output("\nDFS DISADVANTAGES:", "warning")
            self.log_output("  ✗ May not find shortest path", "info")
            self.log_output("  ✗ Can get stuck in deep branches", "info")
            self.log_output("  ✗ Not optimal for finding minimum cost", "info")
    
    def run_bfs(self):
        """Execute BFS algorithm"""
        start = self.start_var.get()
        goal = self.goal_var.get()
        
        if start not in self.current_graph or goal not in self.current_graph:
            messagebox.showerror("Error", "Invalid start or goal city!")
            return
        
        self.output_text.delete(1.0, tk.END)
        path, cost, nodes, stats = self.bfs_search(start, goal)
        
        if path:
            self.update_stats(stats)
            self.log_output("\n" + "=" * 70, "header")
            self.log_output("BFS ADVANTAGES:", "success")
            self.log_output("  ✓ Guarantees shortest path (by number of edges)", "info")
            self.log_output("  ✓ Complete algorithm (will find solution if exists)", "info")
            self.log_output("  ✓ Good for shallow solutions", "info")
            self.log_output("\nBFS DISADVANTAGES:", "warning")
            self.log_output("  ✗ High memory consumption", "info")
            self.log_output("  ✗ Explores all nodes at each level", "info")
            self.log_output("  ✗ Not optimal for weighted graphs", "info")
    
    def run_astar(self):
        """Execute A* algorithm"""
        start = self.start_var.get()
        goal = self.goal_var.get()
        
        if start not in self.current_graph or goal not in self.current_graph:
            messagebox.showerror("Error", "Invalid start or goal city!")
            return
        
        self.output_text.delete(1.0, tk.END)
        path, cost, nodes, stats = self.astar_search(start, goal)
        
        if path:
            self.update_stats(stats)
            self.log_output("\n" + "=" * 70, "header")
            self.log_output("A* ADVANTAGES:", "success")
            self.log_output("  ✓ Finds optimal solution (shortest path)", "info")
            self.log_output("  ✓ More efficient than BFS/DFS with good heuristic", "info")
            self.log_output("  ✓ Guarantees optimality and completeness", "info")
            self.log_output("  ✓ Uses domain knowledge (heuristic)", "info")
            self.log_output("\nA* DISADVANTAGES:", "warning")
            self.log_output("  ✗ Requires good heuristic function", "info")
            self.log_output("  ✗ Memory intensive", "info")
            self.log_output("  ✗ Heuristic must be admissible", "info")
    
    def compare_algorithms(self):
        """Compare all three algorithms"""
        start = self.start_var.get()
        goal = self.goal_var.get()
        
        if start not in self.current_graph or goal not in self.current_graph:
            messagebox.showerror("Error", "Invalid start or goal city!")
            return
        
        self.output_text.delete(1.0, tk.END)
        
        self.log_output("=" * 70, "header")
        self.log_output("ALGORITHM COMPARISON", "header")
        self.log_output("=" * 70, "header")
        self.log_output(f"Route: {start} → {goal}\n", "info")
        
        # Run DFS
        self.log_output("\n1. RUNNING DFS...\n", "step")
        dfs_path, dfs_cost, dfs_nodes, _ = self.dfs_search(start, goal)
        
        # Run BFS
        self.log_output("\n\n2. RUNNING BFS...\n", "step")
        bfs_path, bfs_cost, bfs_nodes, _ = self.bfs_search(start, goal)
        
        # Run A*
        self.log_output("\n\n3. RUNNING A*...\n", "step")
        astar_path, astar_cost, astar_nodes, _ = self.astar_search(start, goal)
        
        # Comparison summary
        self.log_output("\n" + "=" * 70, "header")
        self.log_output("COMPARISON SUMMARY", "header")
        self.log_output("=" * 70, "header")
        
        results = []
        if dfs_path:
            results.append(("DFS", dfs_path, dfs_cost, dfs_nodes))
        if bfs_path:
            results.append(("BFS", bfs_path, bfs_cost, bfs_nodes))
        if astar_path:
            results.append(("A*", astar_path, astar_cost, astar_nodes))
        
        self.log_output(f"\n{'Algorithm':<10} {'Distance':<12} {'Nodes':<10} {'Path Length'}", "info")
        self.log_output("-" * 70, "info")
        
        for algo, path, cost, nodes in results:
            self.log_output(f"{algo:<10} {str(cost) + ' km':<12} {nodes:<10} {len(path)}", "info")
        
        # Find best
        best_cost = min((r[2] for r in results), default=None)
        best_nodes = min((r[3] for r in results), default=None)
        
        self.log_output("\n" + "-" * 70, "header")
        self.log_output("ANALYSIS:", "header")
        self.log_output("-" * 70, "info")
        
        for algo, path, cost, nodes in results:
            if cost == best_cost:
                self.log_output(f"✓ {algo} found the OPTIMAL path ({cost} km)", "success")
            if nodes == best_nodes:
                self.log_output(f"✓ {algo} explored the FEWEST nodes ({nodes})", "success")
        
        # Update stats with comparison
        stats = {
            "Comparison": f"{start} → {goal}",
            "DFS Distance": f"{dfs_cost} km" if dfs_cost else "N/A",
            "BFS Distance": f"{bfs_cost} km" if bfs_cost else "N/A",
            "A* Distance": f"{astar_cost} km" if astar_cost else "N/A",
            "DFS Nodes": dfs_nodes if dfs_nodes else "N/A",
            "BFS Nodes": bfs_nodes if bfs_nodes else "N/A",
            "A* Nodes": astar_nodes if astar_nodes else "N/A"
        }
        self.update_stats(stats)
        
        self.log_output("\n" + "=" * 70, "header")
        self.log_output("CONCLUSION:", "header")
        self.log_output("=" * 70, "info")
        self.log_output("• DFS: Fast but may not find optimal solution", "info")
        self.log_output("• BFS: Finds shortest path by edges, memory intensive", "info")
        self.log_output("• A*: Finds optimal solution efficiently with heuristic", "success")
    
    def clear_results(self):
        """Clear all results"""
        self.output_text.delete(1.0, tk.END)
        self.stats_text.config(state=tk.NORMAL)
        self.stats_text.delete(1.0, tk.END)
        self.stats_text.config(state=tk.DISABLED)


def main():
    root = tk.Tk()
    app = PolishCitiesPathfinder(root)
    root.mainloop()


if __name__ == "__main__":
    main()