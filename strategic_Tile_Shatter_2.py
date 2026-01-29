import tkinter as tk
from tkinter import ttk, scrolledtext, messagebox
import json

class TileShatterDP:
    def __init__(self, tiles):
        """
        Initialize the Tile Shatter Dynamic Programming solver
        
        Parameters:
        tiles: List of score multipliers for each tile
        """
        self.tiles = tiles
        self.n = len(tiles)
        self.memo = {}
        self.order = []
        
    def get_points(self, i, remaining_tiles):
        """
        Calculate points gained when shattering tile at index i
        
        Parameters:
        i: Index of tile to shatter (in original array)
        remaining_tiles: List of remaining tile indices
        
        Returns:
        Points gained from shattering this tile
        """
        # Find position of i in remaining_tiles
        pos = remaining_tiles.index(i)
        
        # Get left multiplier
        if pos == 0:
            left_mult = 1  # Out of bounds
        else:
            left_mult = self.tiles[remaining_tiles[pos - 1]]
        
        # Get right multiplier
        if pos == len(remaining_tiles) - 1:
            right_mult = 1  # Out of bounds
        else:
            right_mult = self.tiles[remaining_tiles[pos + 1]]
        
        # Current tile multiplier
        current_mult = self.tiles[i]
        
        return left_mult * current_mult * right_mult
    
    def solve_recursive(self, remaining):
        """
        Recursive DP solution with memoization
        
        Parameters:
        remaining: Tuple of remaining tile indices
        
        Returns:
        (max_points, order_to_shatter)
        """
        # Base case: no tiles left
        if len(remaining) == 0:
            return 0, []
        
        # Check memo
        if remaining in self.memo:
            return self.memo[remaining]
        
        max_points = 0
        best_order = []
        
        # Try shattering each remaining tile
        for tile_idx in remaining:
            # Calculate points for shattering this tile
            points = self.get_points(tile_idx, list(remaining))
            
            # Create new remaining list without this tile
            new_remaining = tuple(t for t in remaining if t != tile_idx)
            
            # Recursively solve for remaining tiles
            future_points, future_order = self.solve_recursive(new_remaining)
            
            total_points = points + future_points
            
            if total_points > max_points:
                max_points = total_points
                best_order = [tile_idx] + future_order
        
        self.memo[remaining] = (max_points, best_order)
        return max_points, best_order
    
    def solve(self):
        """
        Solve the tile shatter problem
        
        Returns:
        (max_points, shatter_order, step_details)
        """
        remaining = tuple(range(self.n))
        max_points, order = self.solve_recursive(remaining)
        
        # Generate step-by-step details
        step_details = self.generate_steps(order)
        
        return max_points, order, step_details
    
    def generate_steps(self, order):
        """
        Generate detailed step-by-step explanation
        
        Parameters:
        order: Order in which tiles were shattered
        
        Returns:
        List of step details
        """
        steps = []
        remaining = list(range(self.n))
        total_points = 0
        
        for step_num, tile_idx in enumerate(order, 1):
            pos = remaining.index(tile_idx)
            
            # Get multipliers
            if pos == 0:
                left_mult = 1
                left_note = " (out-of-bounds)"
            else:
                left_mult = self.tiles[remaining[pos - 1]]
                left_note = f" (tile {remaining[pos - 1]})"
            
            if pos == len(remaining) - 1:
                right_mult = 1
                right_note = " (out-of-bounds)"
            else:
                right_mult = self.tiles[remaining[pos + 1]]
                right_note = f" (tile {remaining[pos + 1]})"
            
            current_mult = self.tiles[tile_idx]
            points = left_mult * current_mult * right_mult
            total_points += points
            
            steps.append({
                'step': step_num,
                'tile_idx': tile_idx,
                'tile_value': current_mult,
                'left_mult': left_mult,
                'left_note': left_note,
                'right_mult': right_mult,
                'right_note': right_note,
                'points': points,
                'total_so_far': total_points,
                'remaining_before': remaining.copy(),
                'remaining_after': [t for t in remaining if t != tile_idx]
            })
            
            remaining.remove(tile_idx)
        
        return steps

class TileShatterGUI:
    def __init__(self, root):
        self.root = root
        self.root.title("Strategic Tile Shatter - Dynamic Programming Solver")
        self.root.geometry("1200x800")
        
        # State variables
        self.tiles = []
        self.solver = None
        self.current_step = 0
        self.steps = []
        
        # Configure style
        style = ttk.Style()
        style.configure('Title.TLabel', font=('Arial', 14, 'bold'))
        style.configure('Header.TLabel', font=('Arial', 10, 'bold'))
        style.configure('Tile.TLabel', font=('Arial', 12, 'bold'), padding=10)
        
        self.setup_ui()
        
    def setup_ui(self):
        """Setup the user interface"""
        # Main container
        main_frame = ttk.Frame(self.root, padding="10")
        main_frame.grid(row=0, column=0, sticky=(tk.W, tk.E, tk.N, tk.S))
        
        # Configure grid weights
        self.root.columnconfigure(0, weight=1)
        self.root.rowconfigure(0, weight=1)
        main_frame.columnconfigure(1, weight=2)
        main_frame.rowconfigure(1, weight=1)
        
        # Title
        title_label = ttk.Label(main_frame, text="Strategic Tile Shatter Game - DP Solver", 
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
        control_frame.columnconfigure(0, weight=1)
        
        # Input Section
        input_frame = ttk.LabelFrame(control_frame, text="1. Input Tiles", padding="10")
        input_frame.grid(row=0, column=0, sticky=(tk.W, tk.E), pady=5)
        input_frame.columnconfigure(0, weight=1)
        
        ttk.Label(input_frame, text="Tile Multipliers:", style='Header.TLabel').grid(row=0, column=0, sticky=tk.W, pady=5)
        ttk.Label(input_frame, text="Enter as array [3, 1, 5, 8]").grid(row=1, column=0, sticky=tk.W)
        
        self.tiles_input = ttk.Entry(input_frame, width=30)
        self.tiles_input.grid(row=2, column=0, pady=5, sticky=(tk.W, tk.E))
        self.tiles_input.insert(0, '[3, 1, 5, 8]')
        
        # Example buttons
        example_frame = ttk.Frame(input_frame)
        example_frame.grid(row=3, column=0, pady=5)
        
        ttk.Button(example_frame, text="Example 1", command=self.load_example1).grid(row=0, column=0, padx=2)
        ttk.Button(example_frame, text="Example 2", command=self.load_example2).grid(row=0, column=1, padx=2)
        
        # Solve Button
        solve_frame = ttk.LabelFrame(control_frame, text="2. Solve", padding="10")
        solve_frame.grid(row=1, column=0, sticky=(tk.W, tk.E), pady=5)
        
        ttk.Button(solve_frame, text="🎯 Solve with DP", command=self.solve_problem).grid(row=0, column=0, pady=5, sticky=(tk.W, tk.E))
        ttk.Button(solve_frame, text="Clear All", command=self.clear_all).grid(row=1, column=0, pady=2, sticky=(tk.W, tk.E))
        
        # Step Control
        step_frame = ttk.LabelFrame(control_frame, text="3. Step Through Solution", padding="10")
        step_frame.grid(row=2, column=0, sticky=(tk.W, tk.E), pady=5)
        
        step_button_frame = ttk.Frame(step_frame)
        step_button_frame.grid(row=0, column=0, pady=5)
        
        self.prev_btn = ttk.Button(step_button_frame, text="◀ Previous", command=self.prev_step, state='disabled')
        self.prev_btn.grid(row=0, column=0, padx=5)
        
        self.next_btn = ttk.Button(step_button_frame, text="Next ▶", command=self.next_step, state='disabled')
        self.next_btn.grid(row=0, column=1, padx=5)
        
        self.step_label = ttk.Label(step_frame, text="Step: 0 / 0")
        self.step_label.grid(row=1, column=0, pady=5)
        
        # Results Section
        results_frame = ttk.LabelFrame(control_frame, text="Results", padding="10")
        results_frame.grid(row=3, column=0, sticky=(tk.W, tk.E, tk.N, tk.S), pady=5)
        results_frame.columnconfigure(0, weight=1)
        results_frame.rowconfigure(0, weight=1)
        
        self.results_text = scrolledtext.ScrolledText(results_frame, width=40, height=15, wrap=tk.WORD)
        self.results_text.grid(row=0, column=0, sticky=(tk.W, tk.E, tk.N, tk.S))
        
        control_frame.rowconfigure(3, weight=1)
        
    def setup_visualization_panel(self, parent):
        """Setup the visualization panel"""
        viz_frame = ttk.Frame(parent, padding="5")
        viz_frame.grid(row=1, column=1, sticky=(tk.W, tk.E, tk.N, tk.S), padx=5)
        viz_frame.columnconfigure(0, weight=1)
        viz_frame.rowconfigure(1, weight=1)
        
        # Tiles visualization
        tiles_frame = ttk.LabelFrame(viz_frame, text="Tiles Visualization", padding="10")
        tiles_frame.grid(row=0, column=0, sticky=(tk.W, tk.E, tk.N), pady=5)
        tiles_frame.columnconfigure(0, weight=1)
        
        # Canvas for tiles
        self.tiles_canvas = tk.Canvas(tiles_frame, height=120, bg='white')
        self.tiles_canvas.grid(row=0, column=0, sticky=(tk.W, tk.E), pady=10)
        
        # Step details
        details_frame = ttk.LabelFrame(viz_frame, text="Step Details", padding="10")
        details_frame.grid(row=1, column=0, sticky=(tk.W, tk.E, tk.N, tk.S), pady=5)
        details_frame.columnconfigure(0, weight=1)
        details_frame.rowconfigure(0, weight=1)
        
        self.details_text = scrolledtext.ScrolledText(details_frame, width=60, height=20, wrap=tk.WORD, font=('Courier', 10))
        self.details_text.grid(row=0, column=0, sticky=(tk.W, tk.E, tk.N, tk.S))
        
    def load_example1(self):
        """Load Example 1"""
        self.tiles_input.delete(0, tk.END)
        self.tiles_input.insert(0, '[3, 1, 5, 8]')
        
    def load_example2(self):
        """Load Example 2"""
        self.tiles_input.delete(0, tk.END)
        self.tiles_input.insert(0, '[1, 5]')
        
    def solve_problem(self):
        """Solve the tile shatter problem"""
        try:
            # Parse input
            tiles_text = self.tiles_input.get().strip()
            self.tiles = json.loads(tiles_text)
            
            if not self.tiles or not all(isinstance(x, int) for x in self.tiles):
                messagebox.showerror("Error", "Please enter a valid array of integers")
                return
            
            # Log start
            self.log_message("="*60)
            self.log_message("SOLVING STRATEGIC TILE SHATTER")
            self.log_message("="*60)
            self.log_message(f"Input tiles: {self.tiles}")
            self.log_message(f"Number of tiles: {len(self.tiles)}")
            self.log_message("\nUsing Dynamic Programming with Memoization...")
            
            # Create solver and solve
            self.solver = TileShatterDP(self.tiles)
            max_points, order, steps = self.solver.solve()
            
            self.steps = steps
            self.current_step = 0
            
            # Display results
            self.log_message(f"\n{'='*60}")
            self.log_message("SOLUTION FOUND")
            self.log_message(f"{'='*60}")
            self.log_message(f"Maximum Points: {max_points}")
            self.log_message(f"Shatter Order: {order}")
            self.log_message(f"\nStep-by-step breakdown:")
            
            for step in steps:
                self.log_message(f"\nStep {step['step']}: Shatter tile {step['tile_idx']} (value={step['tile_value']})")
                self.log_message(f"  Calculation: {step['left_mult']}{step['left_note']} × {step['tile_value']} × {step['right_mult']}{step['right_note']}")
                self.log_message(f"  Points gained: {step['points']}")
                self.log_message(f"  Remaining tiles: {step['remaining_after']}")
                self.log_message(f"  Total points so far: {step['total_so_far']}")
            
            self.log_message(f"\n{'='*60}")
            self.log_message(f"TOTAL POINTS: {max_points}")
            self.log_message(f"{'='*60}")
            
            # Enable step controls
            self.prev_btn.config(state='normal')
            self.next_btn.config(state='normal')
            self.update_step_display()
            
        except json.JSONDecodeError:
            messagebox.showerror("Error", "Invalid input format. Use [1, 2, 3] format")
        except Exception as e:
            messagebox.showerror("Error", f"An error occurred: {str(e)}")
    
    def update_step_display(self):
        """Update the visualization for current step"""
        if not self.steps:
            return
        
        # Update step label
        self.step_label.config(text=f"Step: {self.current_step} / {len(self.steps)}")
        
        # Draw tiles
        self.draw_tiles()
        
        # Show step details
        self.show_step_details()
        
        # Update button states
        self.prev_btn.config(state='normal' if self.current_step > 0 else 'disabled')
        self.next_btn.config(state='normal' if self.current_step < len(self.steps) else 'disabled')
    
    def draw_tiles(self):
        """Draw the tiles on canvas"""
        self.tiles_canvas.delete('all')
        
        if not self.tiles:
            return
        
        # Determine which tiles to show
        if self.current_step == 0:
            remaining = list(range(len(self.tiles)))
            shattered = None
        else:
            step = self.steps[self.current_step - 1]
            remaining = step['remaining_after']
            shattered = step['tile_idx']
        
        canvas_width = self.tiles_canvas.winfo_width()
        if canvas_width <= 1:
            canvas_width = 800
        
        n_tiles = len(self.tiles)
        tile_width = min(80, (canvas_width - 40) // n_tiles)
        tile_height = 80
        y_pos = 20
        
        for i in range(n_tiles):
            x_pos = 20 + i * (tile_width + 10)
            
            # Determine tile color
            if i == shattered:
                color = '#FF6B6B'  # Red for just shattered
                text_color = 'white'
            elif i not in remaining:
                color = '#E0E0E0'  # Gray for already shattered
                text_color = '#999999'
            else:
                color = '#4ECDC4'  # Teal for remaining
                text_color = 'white'
            
            # Draw tile
            self.tiles_canvas.create_rectangle(
                x_pos, y_pos, x_pos + tile_width, y_pos + tile_height,
                fill=color, outline='black', width=2
            )
            
            # Draw tile number (index)
            self.tiles_canvas.create_text(
                x_pos + tile_width // 2, y_pos + 20,
                text=f"Tile {i}", font=('Arial', 9, 'bold'), fill=text_color
            )
            
            # Draw tile value
            self.tiles_canvas.create_text(
                x_pos + tile_width // 2, y_pos + tile_height // 2 + 5,
                text=str(self.tiles[i]), font=('Arial', 18, 'bold'), fill=text_color
            )
    
    def show_step_details(self):
        """Show details of current step"""
        self.details_text.delete('1.0', tk.END)
        
        if self.current_step == 0:
            self.details_text.insert('1.0', "Initial State\n\n")
            self.details_text.insert(tk.END, f"Tiles: {self.tiles}\n")
            self.details_text.insert(tk.END, f"All tiles are intact.\n\n")
            self.details_text.insert(tk.END, "Click 'Next' to start shattering tiles in optimal order.")
        else:
            step = self.steps[self.current_step - 1]
            
            details = f"Step {step['step']}: Shatter Tile {step['tile_idx']}\n"
            details += "=" * 60 + "\n\n"
            
            details += f"Tile Value: {step['tile_value']}\n\n"
            
            details += "Calculation:\n"
            details += f"  Left multiplier:  {step['left_mult']} {step['left_note']}\n"
            details += f"  Current tile:     {step['tile_value']}\n"
            details += f"  Right multiplier: {step['right_mult']} {step['right_note']}\n\n"
            
            details += f"  Points = {step['left_mult']} × {step['tile_value']} × {step['right_mult']} = {step['points']}\n\n"
            
            details += f"Remaining tiles before: {[self.tiles[i] for i in step['remaining_before']]}\n"
            details += f"                        {step['remaining_before']}\n\n"
            
            if step['remaining_after']:
                details += f"Remaining tiles after:  {[self.tiles[i] for i in step['remaining_after']]}\n"
                details += f"                        {step['remaining_after']}\n\n"
            else:
                details += "Remaining tiles after:  []\n"
                details += "All tiles shattered!\n\n"
            
            details += f"Points this step: {step['points']}\n"
            details += f"Total points so far: {step['total_so_far']}\n"
            
            self.details_text.insert('1.0', details)
    
    def prev_step(self):
        """Go to previous step"""
        if self.current_step > 0:
            self.current_step -= 1
            self.update_step_display()
    
    def next_step(self):
        """Go to next step"""
        if self.current_step < len(self.steps):
            self.current_step += 1
            self.update_step_display()
    
    def clear_all(self):
        """Clear all data"""
        self.tiles = []
        self.solver = None
        self.steps = []
        self.current_step = 0
        self.results_text.delete('1.0', tk.END)
        self.details_text.delete('1.0', tk.END)
        self.tiles_canvas.delete('all')
        self.prev_btn.config(state='disabled')
        self.next_btn.config(state='disabled')
        self.step_label.config(text="Step: 0 / 0")
    
    def log_message(self, message):
        """Log message to results text"""
        self.results_text.insert(tk.END, message + "\n")
        self.results_text.see(tk.END)
        self.root.update()

def main():
    root = tk.Tk()
    app = TileShatterGUI(root)
    root.mainloop()

if __name__ == "__main__":
    main()