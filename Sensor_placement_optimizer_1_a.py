import tkinter as tk
from tkinter import ttk, scrolledtext, messagebox
import numpy as np
from scipy.optimize import minimize
import matplotlib.pyplot as plt
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg
import json

class SensorPlacementGUI:
    def __init__(self, root):
        self.root = root
        self.root.title("Optimal Sensor Placement - Data Aggregation Hub")
        self.root.geometry("1200x800")
        
        # Configure style
        style = ttk.Style()
        style.configure('Title.TLabel', font=('Arial', 14, 'bold'))
        style.configure('Header.TLabel', font=('Arial', 10, 'bold'))
        
        # Main container
        main_frame = ttk.Frame(root, padding="10")
        main_frame.grid(row=0, column=0, sticky=(tk.W, tk.E, tk.N, tk.S))
        
        # Configure grid weights
        root.columnconfigure(0, weight=1)
        root.rowconfigure(0, weight=1)
        main_frame.columnconfigure(1, weight=1)
        main_frame.rowconfigure(2, weight=1)
        
        # Title
        title_label = ttk.Label(main_frame, text="Optimal Sensor Placement for Data Collection", 
                               style='Title.TLabel')
        title_label.grid(row=0, column=0, columnspan=2, pady=10)
        
        # Left panel - Input
        input_frame = ttk.LabelFrame(main_frame, text="Input", padding="10")
        input_frame.grid(row=1, column=0, sticky=(tk.W, tk.E, tk.N, tk.S), padx=5, pady=5)
        
        # Sensor locations input
        ttk.Label(input_frame, text="Sensor Locations:", style='Header.TLabel').grid(row=0, column=0, sticky=tk.W, pady=5)
        ttk.Label(input_frame, text="Enter coordinates as [[x1,y1],[x2,y2],...]").grid(row=1, column=0, sticky=tk.W)
        
        self.sensor_input = scrolledtext.ScrolledText(input_frame, width=40, height=10, wrap=tk.WORD)
        self.sensor_input.grid(row=2, column=0, pady=5, sticky=(tk.W, tk.E))
        self.sensor_input.insert('1.0', '[[0,1],[1,0],[1,2],[2,1]]')
        
        # Initial guess input
        ttk.Label(input_frame, text="Initial Hub Position (optional):", style='Header.TLabel').grid(row=3, column=0, sticky=tk.W, pady=(10,5))
        ttk.Label(input_frame, text="Enter as [x, y] or leave blank for auto").grid(row=4, column=0, sticky=tk.W)
        
        self.initial_guess_input = ttk.Entry(input_frame, width=40)
        self.initial_guess_input.grid(row=5, column=0, pady=5, sticky=(tk.W, tk.E))
        
        # Buttons
        button_frame = ttk.Frame(input_frame)
        button_frame.grid(row=6, column=0, pady=10)
        
        ttk.Button(button_frame, text="Calculate Optimal Hub", command=self.calculate_optimal_hub).grid(row=0, column=0, padx=5)
        ttk.Button(button_frame, text="Load Example 1", command=self.load_example1).grid(row=0, column=1, padx=5)
        ttk.Button(button_frame, text="Load Example 2", command=self.load_example2).grid(row=0, column=2, padx=5)
        ttk.Button(button_frame, text="Clear", command=self.clear_all).grid(row=0, column=3, padx=5)
        
        # Right panel - Output and Visualization
        output_frame = ttk.Frame(main_frame)
        output_frame.grid(row=1, column=1, rowspan=2, sticky=(tk.W, tk.E, tk.N, tk.S), padx=5, pady=5)
        output_frame.columnconfigure(0, weight=1)
        output_frame.rowconfigure(1, weight=1)
        
        # Results text
        result_frame = ttk.LabelFrame(output_frame, text="Results", padding="10")
        result_frame.grid(row=0, column=0, sticky=(tk.W, tk.E), pady=5)
        result_frame.columnconfigure(0, weight=1)
        
        self.result_text = scrolledtext.ScrolledText(result_frame, width=60, height=8, wrap=tk.WORD)
        self.result_text.grid(row=0, column=0, sticky=(tk.W, tk.E))
        
        # Visualization
        viz_frame = ttk.LabelFrame(output_frame, text="Visualization", padding="10")
        viz_frame.grid(row=1, column=0, sticky=(tk.W, tk.E, tk.N, tk.S), pady=5)
        viz_frame.columnconfigure(0, weight=1)
        viz_frame.rowconfigure(0, weight=1)
        
        # Matplotlib figure
        self.fig, self.ax = plt.subplots(figsize=(8, 6))
        self.canvas = FigureCanvasTkAgg(self.fig, master=viz_frame)
        self.canvas.get_tk_widget().grid(row=0, column=0, sticky=(tk.W, tk.E, tk.N, tk.S))
        
        # Bottom panel - Mathematical explanation
        math_frame = ttk.LabelFrame(main_frame, text="Problem Description", padding="10")
        math_frame.grid(row=2, column=0, sticky=(tk.W, tk.E, tk.N, tk.S), padx=5, pady=5)
        
        math_text = """Objective: Minimize the sum of Euclidean distances from the hub to all sensors.

Formula: Σ√[(sensor_x - hub_x)² + (sensor_y - hub_y)²] for all sensors

The algorithm uses numerical optimization to find the optimal hub position [hub_x, hub_y] 
that minimizes this total distance."""
        
        math_label = ttk.Label(math_frame, text=math_text, justify=tk.LEFT, wraplength=400)
        math_label.grid(row=0, column=0, sticky=tk.W)
    
    def load_example1(self):
        self.sensor_input.delete('1.0', tk.END)
        self.sensor_input.insert('1.0', '[[0,1],[1,0],[1,2],[2,1]]')
        self.initial_guess_input.delete(0, tk.END)
        
    def load_example2(self):
        self.sensor_input.delete('1.0', tk.END)
        self.sensor_input.insert('1.0', '[[1,1],[3,3]]')
        self.initial_guess_input.delete(0, tk.END)
    
    def clear_all(self):
        self.sensor_input.delete('1.0', tk.END)
        self.initial_guess_input.delete(0, tk.END)
        self.result_text.delete('1.0', tk.END)
        self.ax.clear()
        self.canvas.draw()
    
    def objective_function(self, hub_position, sensor_locations):
        """Calculate the sum of Euclidean distances from hub to all sensors"""
        hub_x, hub_y = hub_position
        total_distance = 0
        
        for sensor in sensor_locations:
            sensor_x, sensor_y = sensor
            distance = np.sqrt((sensor_x - hub_x)**2 + (sensor_y - hub_y)**2)
            total_distance += distance
        
        return total_distance
    
    def calculate_optimal_hub(self):
        try:
            # Parse sensor locations
            sensor_text = self.sensor_input.get('1.0', tk.END).strip()
            sensor_locations = json.loads(sensor_text)
            sensor_locations = np.array(sensor_locations)
            
            if len(sensor_locations) == 0:
                messagebox.showerror("Error", "Please enter at least one sensor location")
                return
            
            # Parse initial guess or use centroid
            initial_text = self.initial_guess_input.get().strip()
            if initial_text:
                initial_guess = json.loads(initial_text)
            else:
                # Use centroid as initial guess
                initial_guess = np.mean(sensor_locations, axis=0).tolist()
            
            # Optimize
            result = minimize(
                self.objective_function,
                initial_guess,
                args=(sensor_locations,),
                method='BFGS'
            )
            
            optimal_hub = result.x
            min_distance = result.fun
            
            # Display results
            self.result_text.delete('1.0', tk.END)
            result_message = f"""Optimization Results:
{'='*50}
Optimal Hub Position: [{optimal_hub[0]:.5f}, {optimal_hub[1]:.5f}]
Minimum Total Distance: {min_distance:.5f}

Individual Distances:
"""
            self.result_text.insert(tk.END, result_message)
            
            # Calculate and display individual distances
            for i, sensor in enumerate(sensor_locations):
                dist = np.sqrt((sensor[0] - optimal_hub[0])**2 + (sensor[1] - optimal_hub[1])**2)
                self.result_text.insert(tk.END, f"  Sensor {i+1} at {sensor.tolist()}: {dist:.5f}\n")
            
            self.result_text.insert(tk.END, f"\nOptimization successful: {result.success}\n")
            self.result_text.insert(tk.END, f"Number of iterations: {result.nit if hasattr(result, 'nit') else 'N/A'}\n")
            
            # Visualize
            self.visualize_result(sensor_locations, optimal_hub, min_distance)
            
        except json.JSONDecodeError:
            messagebox.showerror("Error", "Invalid input format. Please use valid JSON array format like [[x1,y1],[x2,y2],...]")
        except Exception as e:
            messagebox.showerror("Error", f"An error occurred: {str(e)}")
    
    def visualize_result(self, sensor_locations, optimal_hub, min_distance):
        """Visualize sensors and optimal hub position"""
        self.ax.clear()
        
        # Plot sensors
        sensor_x = sensor_locations[:, 0]
        sensor_y = sensor_locations[:, 1]
        self.ax.scatter(sensor_x, sensor_y, c='blue', s=100, marker='o', label='Sensors', zorder=3)
        
        # Plot optimal hub
        self.ax.scatter(optimal_hub[0], optimal_hub[1], c='red', s=200, marker='*', 
                       label='Optimal Hub', zorder=4)
        
        # Draw lines from hub to sensors
        for sensor in sensor_locations:
            self.ax.plot([optimal_hub[0], sensor[0]], [optimal_hub[1], sensor[1]], 
                        'g--', alpha=0.5, linewidth=1)
        
        # Add labels for sensors
        for i, sensor in enumerate(sensor_locations):
            self.ax.annotate(f'S{i+1}', (sensor[0], sensor[1]), 
                           xytext=(5, 5), textcoords='offset points', fontsize=9)
        
        # Add label for hub
        self.ax.annotate(f'Hub\n({optimal_hub[0]:.2f}, {optimal_hub[1]:.2f})', 
                        (optimal_hub[0], optimal_hub[1]), 
                        xytext=(10, -20), textcoords='offset points', 
                        fontsize=9, color='red',
                        bbox=dict(boxstyle='round,pad=0.5', facecolor='yellow', alpha=0.7))
        
        self.ax.set_xlabel('X Coordinate')
        self.ax.set_ylabel('Y Coordinate')
        self.ax.set_title(f'Optimal Sensor Hub Placement\nMinimum Total Distance: {min_distance:.5f}')
        self.ax.legend()
        self.ax.grid(True, alpha=0.3)
        self.ax.set_aspect('equal', adjustable='box')
        
        # Set axis limits with some padding
        all_x = np.append(sensor_x, optimal_hub[0])
        all_y = np.append(sensor_y, optimal_hub[1])
        x_margin = (all_x.max() - all_x.min()) * 0.2 or 1
        y_margin = (all_y.max() - all_y.min()) * 0.2 or 1
        self.ax.set_xlim(all_x.min() - x_margin, all_x.max() + x_margin)
        self.ax.set_ylim(all_y.min() - y_margin, all_y.max() + y_margin)
        
        self.canvas.draw()

def main():
    root = tk.Tk()
    app = SensorPlacementGUI(root)
    root.mainloop()

if __name__ == "__main__":
    main()