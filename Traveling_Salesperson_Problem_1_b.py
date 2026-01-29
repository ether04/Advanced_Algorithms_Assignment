import tkinter as tk
from tkinter import ttk, scrolledtext, messagebox
import random
import math
import time
import matplotlib.pyplot as plt
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg
from matplotlib.animation import FuncAnimation
import json

class TSPSimulatedAnnealing:
    def __init__(self, cities):
        """
        Initialize TSP Simulated Annealing solver
        
        Parameters:
        cities: List of [x, y] coordinates for each city
        """
        self.cities = cities
        self.n_cities = len(cities)
        self.best_tour = None
        self.best_distance = float('inf')
        self.history = []
        
    def calculate_distance(self, city1, city2):
        """Calculate Euclidean distance between two cities"""
        return math.sqrt((city1[0] - city2[0])**2 + (city1[1] - city2[1])**2)
    
    def tour_distance(self, tour):
        """Calculate total distance of a tour"""
        distance = 0
        for i in range(len(tour)):
            distance += self.calculate_distance(
                self.cities[tour[i]], 
                self.cities[tour[(i + 1) % len(tour)]]
            )
        return distance
    
    def get_neighbor_2opt(self, tour):
        """Generate neighbor using 2-opt operation"""
        new_tour = tour[:]
        i, j = sorted(random.sample(range(len(tour)), 2))
        # Reverse the segment between i and j
        new_tour[i:j+1] = reversed(new_tour[i:j+1])
        return new_tour
    
    def get_neighbor_swap(self, tour):
        """Generate neighbor using swap operation"""
        new_tour = tour[:]
        i, j = random.sample(range(len(tour)), 2)
        new_tour[i], new_tour[j] = new_tour[j], new_tour[i]
        return new_tour
    
    def acceptance_probability(self, current_distance, new_distance, temperature):
        """Calculate acceptance probability for worse solutions"""
        if new_distance < current_distance:
            return 1.0
        return math.exp((current_distance - new_distance) / temperature)
    
    def solve(self, initial_temp=1000, cooling_rate=0.995, min_temp=1, 
              max_iterations=10000, neighbor_type='2-opt', callback=None):
        """
        Solve TSP using Simulated Annealing
        
        Parameters:
        - initial_temp: Starting temperature
        - cooling_rate: Temperature reduction factor (0 < cooling_rate < 1)
        - min_temp: Minimum temperature threshold
        - max_iterations: Maximum number of iterations
        - neighbor_type: '2-opt' or 'swap'
        - callback: Function to call after each iteration for visualization
        """
        # Initialize with random tour
        current_tour = list(range(self.n_cities))
        random.shuffle(current_tour)
        current_distance = self.tour_distance(current_tour)
        
        self.best_tour = current_tour[:]
        self.best_distance = current_distance
        self.history = []
        
        temperature = initial_temp
        iteration = 0
        
        while temperature > min_temp and iteration < max_iterations:
            # Generate neighbor
            if neighbor_type == '2-opt':
                new_tour = self.get_neighbor_2opt(current_tour)
            else:
                new_tour = self.get_neighbor_swap(current_tour)
            
            new_distance = self.tour_distance(new_tour)
            
            # Decide whether to accept new solution
            if self.acceptance_probability(current_distance, new_distance, temperature) > random.random():
                current_tour = new_tour
                current_distance = new_distance
                
                # Update best solution if improved
                if current_distance < self.best_distance:
                    self.best_tour = current_tour[:]
                    self.best_distance = current_distance
            
            # Store history for visualization
            self.history.append({
                'iteration': iteration,
                'temperature': temperature,
                'current_distance': current_distance,
                'best_distance': self.best_distance
            })
            
            # Cool down
            temperature *= cooling_rate
            iteration += 1
            
            # Callback for live updates
            if callback and iteration % 100 == 0:
                callback(iteration, self.best_distance, temperature)
        
        return self.best_tour, self.best_distance, iteration

class TSPGUI:
    def __init__(self, root):
        self.root = root
        self.root.title("TSP Solver - Simulated Annealing")
        self.root.geometry("1400x900")
        
        # State variables
        self.cities = []
        self.solver = None
        self.is_running = False
        
        # Configure style
        style = ttk.Style()
        style.configure('Title.TLabel', font=('Arial', 14, 'bold'))
        style.configure('Header.TLabel', font=('Arial', 10, 'bold'))
        
        self.setup_ui()
        
    def setup_ui(self):
        """Setup the user interface"""
        # Main container
        main_frame = ttk.Frame(self.root, padding="10")
        main_frame.grid(row=0, column=0, sticky=(tk.W, tk.E, tk.N, tk.S))
        
        # Configure grid weights
        self.root.columnconfigure(0, weight=1)
        self.root.rowconfigure(0, weight=1)
        main_frame.columnconfigure(1, weight=3)
        main_frame.rowconfigure(1, weight=1)
        
        # Title
        title_label = ttk.Label(main_frame, text="Traveling Salesperson Problem - Simulated Annealing", 
                               style='Title.TLabel')
        title_label.grid(row=0, column=0, columnspan=2, pady=10)
        
        # Left panel - Controls
        self.setup_control_panel(main_frame)
        
        # Right panel - Visualization
        self.setup_visualization_panel(main_frame)
        
    def setup_control_panel(self, parent):
        """Setup the control panel"""
        control_frame = ttk.Frame(parent, padding="5")
        control_frame.grid(row=1, column=0, sticky=(tk.W, tk.E, tk.N, tk.S), padx=5)
        
        # City Generation Section
        gen_frame = ttk.LabelFrame(control_frame, text="1. Generate Cities", padding="10")
        gen_frame.grid(row=0, column=0, sticky=(tk.W, tk.E), pady=5)
        
        ttk.Label(gen_frame, text="Number of Cities:").grid(row=0, column=0, sticky=tk.W, pady=2)
        self.n_cities_var = tk.IntVar(value=20)
        ttk.Spinbox(gen_frame, from_=5, to=100, textvariable=self.n_cities_var, width=10).grid(row=0, column=1, pady=2)
        
        ttk.Label(gen_frame, text="Coordinate Range:").grid(row=1, column=0, sticky=tk.W, pady=2)
        self.coord_range_var = tk.IntVar(value=1000)
        ttk.Spinbox(gen_frame, from_=100, to=5000, textvariable=self.coord_range_var, width=10).grid(row=1, column=1, pady=2)
        
        ttk.Button(gen_frame, text="Generate Random Cities", command=self.generate_cities).grid(row=2, column=0, columnspan=2, pady=5)
        ttk.Button(gen_frame, text="Load Custom Cities", command=self.load_custom_cities).grid(row=3, column=0, columnspan=2, pady=2)
        
        # Algorithm Parameters Section
        param_frame = ttk.LabelFrame(control_frame, text="2. Algorithm Parameters", padding="10")
        param_frame.grid(row=1, column=0, sticky=(tk.W, tk.E), pady=5)
        
        ttk.Label(param_frame, text="Initial Temperature:").grid(row=0, column=0, sticky=tk.W, pady=2)
        self.init_temp_var = tk.DoubleVar(value=1000)
        ttk.Entry(param_frame, textvariable=self.init_temp_var, width=12).grid(row=0, column=1, pady=2)
        
        ttk.Label(param_frame, text="Cooling Rate (α):").grid(row=1, column=0, sticky=tk.W, pady=2)
        self.cooling_rate_var = tk.DoubleVar(value=0.995)
        ttk.Entry(param_frame, textvariable=self.cooling_rate_var, width=12).grid(row=1, column=1, pady=2)
        
        ttk.Label(param_frame, text="Min Temperature:").grid(row=2, column=0, sticky=tk.W, pady=2)
        self.min_temp_var = tk.DoubleVar(value=1)
        ttk.Entry(param_frame, textvariable=self.min_temp_var, width=12).grid(row=2, column=1, pady=2)
        
        ttk.Label(param_frame, text="Max Iterations:").grid(row=3, column=0, sticky=tk.W, pady=2)
        self.max_iter_var = tk.IntVar(value=10000)
        ttk.Entry(param_frame, textvariable=self.max_iter_var, width=12).grid(row=3, column=1, pady=2)
        
        ttk.Label(param_frame, text="Neighborhood:").grid(row=4, column=0, sticky=tk.W, pady=2)
        self.neighbor_var = tk.StringVar(value='2-opt')
        neighbor_combo = ttk.Combobox(param_frame, textvariable=self.neighbor_var, 
                                     values=['2-opt', 'swap'], width=10, state='readonly')
        neighbor_combo.grid(row=4, column=1, pady=2)
        
        # Control Buttons
        button_frame = ttk.LabelFrame(control_frame, text="3. Controls", padding="10")
        button_frame.grid(row=2, column=0, sticky=(tk.W, tk.E), pady=5)
        
        self.solve_btn = ttk.Button(button_frame, text="▶ Solve TSP", command=self.solve_tsp)
        self.solve_btn.grid(row=0, column=0, columnspan=2, pady=5, sticky=(tk.W, tk.E))
        
        self.stop_btn = ttk.Button(button_frame, text="⬛ Stop", command=self.stop_solving, state='disabled')
        self.stop_btn.grid(row=1, column=0, columnspan=2, pady=2, sticky=(tk.W, tk.E))
        
        ttk.Button(button_frame, text="Compare Schedules", command=self.compare_schedules).grid(row=2, column=0, columnspan=2, pady=2, sticky=(tk.W, tk.E))
        
        ttk.Button(button_frame, text="Clear All", command=self.clear_all).grid(row=3, column=0, columnspan=2, pady=2, sticky=(tk.W, tk.E))
        
        # Results Section
        results_frame = ttk.LabelFrame(control_frame, text="Results", padding="10")
        results_frame.grid(row=3, column=0, sticky=(tk.W, tk.E, tk.N, tk.S), pady=5)
        
        self.results_text = scrolledtext.ScrolledText(results_frame, width=40, height=15, wrap=tk.WORD)
        self.results_text.grid(row=0, column=0, sticky=(tk.W, tk.E, tk.N, tk.S))
        
        control_frame.rowconfigure(3, weight=1)
        results_frame.columnconfigure(0, weight=1)
        results_frame.rowconfigure(0, weight=1)
        
    def setup_visualization_panel(self, parent):
        """Setup the visualization panel"""
        viz_frame = ttk.Frame(parent, padding="5")
        viz_frame.grid(row=1, column=1, sticky=(tk.W, tk.E, tk.N, tk.S), padx=5)
        viz_frame.columnconfigure(0, weight=1)
        viz_frame.rowconfigure(0, weight=1)
        viz_frame.rowconfigure(1, weight=1)
        
        # Tour visualization
        tour_frame = ttk.LabelFrame(viz_frame, text="Tour Visualization", padding="10")
        tour_frame.grid(row=0, column=0, sticky=(tk.W, tk.E, tk.N, tk.S), pady=5)
        
        self.fig_tour, self.ax_tour = plt.subplots(figsize=(8, 6))
        self.canvas_tour = FigureCanvasTkAgg(self.fig_tour, master=tour_frame)
        self.canvas_tour.get_tk_widget().pack(fill=tk.BOTH, expand=True)
        
        # Convergence plot
        conv_frame = ttk.LabelFrame(viz_frame, text="Convergence History", padding="10")
        conv_frame.grid(row=1, column=0, sticky=(tk.W, tk.E, tk.N, tk.S), pady=5)
        
        self.fig_conv, self.ax_conv = plt.subplots(figsize=(8, 4))
        self.canvas_conv = FigureCanvasTkAgg(self.fig_conv, master=conv_frame)
        self.canvas_conv.get_tk_widget().pack(fill=tk.BOTH, expand=True)
        
    def generate_cities(self):
        """Generate random cities"""
        n = self.n_cities_var.get()
        coord_range = self.coord_range_var.get()
        
        self.cities = [[random.randint(0, coord_range), random.randint(0, coord_range)] 
                       for _ in range(n)]
        
        self.log_message(f"Generated {n} random cities in range [0, {coord_range}]")
        self.visualize_cities()
        
    def load_custom_cities(self):
        """Load custom cities from user input"""
        dialog = tk.Toplevel(self.root)
        dialog.title("Load Custom Cities")
        dialog.geometry("400x300")
        
        ttk.Label(dialog, text="Enter cities as JSON array [[x1,y1],[x2,y2],...]:", 
                 font=('Arial', 10, 'bold')).pack(pady=10)
        
        text_input = scrolledtext.ScrolledText(dialog, width=45, height=12)
        text_input.pack(pady=5, padx=10)
        text_input.insert('1.0', '[[100,200],[300,150],[450,400],[200,500],[600,300]]')
        
        def load():
            try:
                cities_text = text_input.get('1.0', tk.END).strip()
                self.cities = json.loads(cities_text)
                if not self.cities or not all(len(c) == 2 for c in self.cities):
                    raise ValueError("Invalid format")
                self.log_message(f"Loaded {len(self.cities)} custom cities")
                self.visualize_cities()
                dialog.destroy()
            except Exception as e:
                messagebox.showerror("Error", f"Invalid format: {str(e)}")
        
        ttk.Button(dialog, text="Load", command=load).pack(pady=10)
        
    def visualize_cities(self):
        """Visualize cities without tour"""
        self.ax_tour.clear()
        if self.cities:
            x_coords = [c[0] for c in self.cities]
            y_coords = [c[1] for c in self.cities]
            self.ax_tour.scatter(x_coords, y_coords, c='red', s=100, zorder=5)
            
            for i, (x, y) in enumerate(self.cities):
                self.ax_tour.annotate(str(i), (x, y), xytext=(5, 5), 
                                    textcoords='offset points', fontsize=8)
            
            self.ax_tour.set_xlabel('X Coordinate')
            self.ax_tour.set_ylabel('Y Coordinate')
            self.ax_tour.set_title(f'Cities ({len(self.cities)} cities)')
            self.ax_tour.grid(True, alpha=0.3)
        
        self.canvas_tour.draw()
        
    def visualize_tour(self, tour, distance):
        """Visualize the tour"""
        self.ax_tour.clear()
        
        if self.cities and tour:
            x_coords = [self.cities[i][0] for i in tour]
            y_coords = [self.cities[i][1] for i in tour]
            
            # Close the tour
            x_coords.append(x_coords[0])
            y_coords.append(y_coords[0])
            
            # Plot tour
            self.ax_tour.plot(x_coords, y_coords, 'b-', linewidth=1.5, alpha=0.6)
            self.ax_tour.scatter([c[0] for c in self.cities], [c[1] for c in self.cities], 
                               c='red', s=100, zorder=5)
            
            # Annotate cities
            for i, (x, y) in enumerate(self.cities):
                self.ax_tour.annotate(str(i), (x, y), xytext=(5, 5), 
                                    textcoords='offset points', fontsize=8,
                                    bbox=dict(boxstyle='round,pad=0.3', facecolor='yellow', alpha=0.7))
            
            self.ax_tour.set_xlabel('X Coordinate')
            self.ax_tour.set_ylabel('Y Coordinate')
            self.ax_tour.set_title(f'Best Tour (Distance: {distance:.2f})')
            self.ax_tour.grid(True, alpha=0.3)
        
        self.canvas_tour.draw()
        
    def visualize_convergence(self):
        """Visualize convergence history"""
        self.ax_conv.clear()
        
        if self.solver and self.solver.history:
            iterations = [h['iteration'] for h in self.solver.history]
            best_distances = [h['best_distance'] for h in self.solver.history]
            
            self.ax_conv.plot(iterations, best_distances, 'b-', linewidth=2)
            self.ax_conv.set_xlabel('Iteration')
            self.ax_conv.set_ylabel('Best Distance')
            self.ax_conv.set_title('Convergence History')
            self.ax_conv.grid(True, alpha=0.3)
        
        self.canvas_conv.draw()
        
    def solve_tsp(self):
        """Solve TSP using Simulated Annealing"""
        if not self.cities:
            messagebox.showwarning("Warning", "Please generate or load cities first!")
            return
        
        self.is_running = True
        self.solve_btn.config(state='disabled')
        self.stop_btn.config(state='normal')
        
        # Get parameters
        init_temp = self.init_temp_var.get()
        cooling_rate = self.cooling_rate_var.get()
        min_temp = self.min_temp_var.get()
        max_iter = self.max_iter_var.get()
        neighbor_type = self.neighbor_var.get()
        
        self.log_message("\n" + "="*50)
        self.log_message("Starting Simulated Annealing...")
        self.log_message(f"Cities: {len(self.cities)}")
        self.log_message(f"Initial Temperature: {init_temp}")
        self.log_message(f"Cooling Rate: {cooling_rate}")
        self.log_message(f"Neighborhood: {neighbor_type}")
        
        # Create solver
        self.solver = TSPSimulatedAnnealing(self.cities)
        
        start_time = time.time()
        
        # Solve
        best_tour, best_distance, iterations = self.solver.solve(
            initial_temp=init_temp,
            cooling_rate=cooling_rate,
            min_temp=min_temp,
            max_iterations=max_iter,
            neighbor_type=neighbor_type
        )
        
        elapsed_time = time.time() - start_time
        
        # Display results
        self.log_message(f"\nOptimization Complete!")
        self.log_message(f"Iterations: {iterations}")
        self.log_message(f"Best Distance: {best_distance:.2f}")
        self.log_message(f"Time Elapsed: {elapsed_time:.2f} seconds")
        self.log_message(f"Best Tour: {best_tour}")
        
        # Visualize
        self.visualize_tour(best_tour, best_distance)
        self.visualize_convergence()
        
        self.is_running = False
        self.solve_btn.config(state='normal')
        self.stop_btn.config(state='disabled')
        
    def stop_solving(self):
        """Stop the solving process"""
        self.is_running = False
        self.log_message("\nStopped by user")
        
    def compare_schedules(self):
        """Compare different cooling schedules"""
        if not self.cities:
            messagebox.showwarning("Warning", "Please generate or load cities first!")
            return
        
        self.log_message("\n" + "="*50)
        self.log_message("Comparing Cooling Schedules...")
        
        schedules = [
            {'name': 'Exponential (α=0.99)', 'rate': 0.99},
            {'name': 'Exponential (α=0.995)', 'rate': 0.995},
            {'name': 'Linear (β=0.001)', 'rate': 0.999}
        ]
        
        results = []
        
        for schedule in schedules:
            solver = TSPSimulatedAnnealing(self.cities)
            start_time = time.time()
            best_tour, best_distance, iterations = solver.solve(
                initial_temp=self.init_temp_var.get(),
                cooling_rate=schedule['rate'],
                min_temp=self.min_temp_var.get(),
                max_iterations=self.max_iter_var.get(),
                neighbor_type=self.neighbor_var.get()
            )
            elapsed_time = time.time() - start_time
            
            results.append({
                'name': schedule['name'],
                'distance': best_distance,
                'time': elapsed_time,
                'iterations': iterations
            })
            
            self.log_message(f"\n{schedule['name']}:")
            self.log_message(f"  Distance: {best_distance:.2f}")
            self.log_message(f"  Time: {elapsed_time:.2f}s")
            self.log_message(f"  Iterations: {iterations}")
        
        # Find best
        best_result = min(results, key=lambda x: x['distance'])
        self.log_message(f"\nBest Schedule: {best_result['name']}")
        
    def clear_all(self):
        """Clear all data"""
        self.cities = []
        self.solver = None
        self.results_text.delete('1.0', tk.END)
        self.ax_tour.clear()
        self.ax_conv.clear()
        self.canvas_tour.draw()
        self.canvas_conv.draw()
        
    def log_message(self, message):
        """Log message to results text"""
        self.results_text.insert(tk.END, message + "\n")
        self.results_text.see(tk.END)
        self.root.update()

def main():
    root = tk.Tk()
    app = TSPGUI(root)
    root.mainloop()

if __name__ == "__main__":
    main()