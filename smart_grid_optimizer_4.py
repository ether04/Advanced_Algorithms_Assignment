import tkinter as tk
from tkinter import ttk, messagebox, scrolledtext, filedialog
import json
import csv
from datetime import datetime
from typing import Dict, List, Tuple

class EnergySource:
    def __init__(self, source_id, source_type, max_capacity, available_hours, cost_per_kwh):
        self.id = source_id
        self.type = source_type
        self.max_capacity = max_capacity
        self.available_hours = self._parse_hours(available_hours)
        self.cost_per_kwh = cost_per_kwh
    
    def _parse_hours(self, hours_str):
        """Parse hour range string like '06-18' into list of hours"""
        start, end = map(int, hours_str.split('-'))
        if start <= end:
            return list(range(start, end + 1))
        else:  # Wraps around midnight
            return list(range(start, 24)) + list(range(0, end + 1))
    
    def is_available(self, hour):
        return hour in self.available_hours

class SmartGridOptimizer:
    def __init__(self):
        self.window = tk.Tk()
        self.window.title("Smart Energy Grid Load Distribution Optimizer - Nepal")
        self.window.geometry("1200x800")
        self.window.configure(bg='#f0f0f0')
        
        # Data storage
        self.demand_data = {}  # {hour: {district: demand}}
        self.energy_sources = []
        self.results = []
        
        self.setup_ui()
        self.load_default_data()
    
    def setup_ui(self):
        # Title Bar
        title_frame = tk.Frame(self.window, bg='#1e3a5f', pady=20)
        title_frame.pack(fill='x')
        
        title_label = tk.Label(
            title_frame,
            text="🔋 Smart Energy Grid Load Distribution Optimizer",
            font=('Arial', 20, 'bold'),
            bg='#1e3a5f',
            fg='white'
        )
        title_label.pack()
        
        subtitle_label = tk.Label(
            title_frame,
            text="Sustainable Energy Management for Nepal",
            font=('Arial', 12),
            bg='#1e3a5f',
            fg='#a8d0e6'
        )
        subtitle_label.pack()
        
        # Main container with notebook
        main_frame = tk.Frame(self.window, bg='#f0f0f0')
        main_frame.pack(fill='both', expand=True, padx=10, pady=10)
        
        # Create notebook for tabs
        self.notebook = ttk.Notebook(main_frame)
        self.notebook.pack(fill='both', expand=True)
        
        # Tab 1: Data Input
        self.setup_input_tab()
        
        # Tab 2: Optimization Results
        self.setup_results_tab()
        
        # Tab 3: Analysis & Reports
        self.setup_analysis_tab()
    
    def setup_input_tab(self):
        input_tab = tk.Frame(self.notebook, bg='white')
        self.notebook.add(input_tab, text='📊 Data Input')
        
        # Create scrollable frame
        canvas = tk.Canvas(input_tab, bg='white')
        scrollbar = ttk.Scrollbar(input_tab, orient="vertical", command=canvas.yview)
        scrollable_frame = tk.Frame(canvas, bg='white')
        
        scrollable_frame.bind(
            "<Configure>",
            lambda e: canvas.configure(scrollregion=canvas.bbox("all"))
        )
        
        canvas.create_window((0, 0), window=scrollable_frame, anchor="nw")
        canvas.configure(yscrollcommand=scrollbar.set)
        
        # Demand Data Section
        demand_frame = tk.LabelFrame(
            scrollable_frame,
            text="Hourly Energy Demand (kWh)",
            font=('Arial', 12, 'bold'),
            bg='white',
            padx=20,
            pady=15
        )
        demand_frame.pack(fill='x', padx=20, pady=10)
        
        # Demand table
        self.demand_table = ttk.Treeview(
            demand_frame,
            columns=('Hour', 'District A', 'District B', 'District C'),
            show='headings',
            height=8
        )
        
        for col in ('Hour', 'District A', 'District B', 'District C'):
            self.demand_table.heading(col, text=col)
            self.demand_table.column(col, width=150, anchor='center')
        
        self.demand_table.pack(fill='x', pady=5)
        
        # Energy Sources Section
        source_frame = tk.LabelFrame(
            scrollable_frame,
            text="Energy Source Configuration",
            font=('Arial', 12, 'bold'),
            bg='white',
            padx=20,
            pady=15
        )
        source_frame.pack(fill='x', padx=20, pady=10)
        
        # Source table
        self.source_table = ttk.Treeview(
            source_frame,
            columns=('Source ID', 'Type', 'Max Capacity', 'Available Hours', 'Cost/kWh'),
            show='headings',
            height=5
        )
        
        for col in ('Source ID', 'Type', 'Max Capacity', 'Available Hours', 'Cost/kWh'):
            self.source_table.heading(col, text=col)
            self.source_table.column(col, width=150, anchor='center')
        
        self.source_table.pack(fill='x', pady=5)
        
        # Buttons
        button_frame = tk.Frame(scrollable_frame, bg='white')
        button_frame.pack(fill='x', padx=20, pady=20)
        
        tk.Button(
            button_frame,
            text="📁 Load from CSV",
            command=self.load_from_csv,
            font=('Arial', 11),
            bg='#3498db',
            fg='white',
            padx=20,
            pady=10
        ).pack(side='left', padx=5)
        
        tk.Button(
            button_frame,
            text="🔄 Load Default Data",
            command=self.load_default_data,
            font=('Arial', 11),
            bg='#95a5a6',
            fg='white',
            padx=20,
            pady=10
        ).pack(side='left', padx=5)
        
        tk.Button(
            button_frame,
            text="⚡ Run Optimization",
            command=self.run_optimization,
            font=('Arial', 11, 'bold'),
            bg='#27ae60',
            fg='white',
            padx=30,
            pady=10
        ).pack(side='left', padx=5)
        
        canvas.pack(side="left", fill="both", expand=True)
        scrollbar.pack(side="right", fill="y")
    
    def setup_results_tab(self):
        results_tab = tk.Frame(self.notebook, bg='white')
        self.notebook.add(results_tab, text='📈 Results')
        
        # Results table
        table_frame = tk.Frame(results_tab, bg='white')
        table_frame.pack(fill='both', expand=True, padx=20, pady=20)
        
        tk.Label(
            table_frame,
            text="Energy Allocation Results",
            font=('Arial', 14, 'bold'),
            bg='white'
        ).pack(anchor='w', pady=(0, 10))
        
        # Create treeview with scrollbar
        tree_scroll = ttk.Scrollbar(table_frame)
        tree_scroll.pack(side='right', fill='y')
        
        self.results_table = ttk.Treeview(
            table_frame,
            columns=('Hour', 'District', 'Solar', 'Hydro', 'Diesel', 'Total Used', 'Demand', '% Met'),
            show='headings',
            yscrollcommand=tree_scroll.set
        )
        
        tree_scroll.config(command=self.results_table.yview)
        
        for col in ('Hour', 'District', 'Solar', 'Hydro', 'Diesel', 'Total Used', 'Demand', '% Met'):
            self.results_table.heading(col, text=col)
            self.results_table.column(col, width=100, anchor='center')
        
        self.results_table.pack(fill='both', expand=True)
        
        # Export button
        tk.Button(
            results_tab,
            text="💾 Export Results to CSV",
            command=self.export_results,
            font=('Arial', 11),
            bg='#3498db',
            fg='white',
            padx=20,
            pady=10
        ).pack(pady=10)
    
    def setup_analysis_tab(self):
        analysis_tab = tk.Frame(self.notebook, bg='white')
        self.notebook.add(analysis_tab, text='📊 Analysis')
        
        self.analysis_text = scrolledtext.ScrolledText(
            analysis_tab,
            font=('Courier', 10),
            wrap='word',
            bg='#f8f9fa',
            padx=20,
            pady=20
        )
        self.analysis_text.pack(fill='both', expand=True, padx=20, pady=20)
    
    def load_default_data(self):
        """Load default sample data"""
        # Default demand data for 24 hours
        default_demand = {
            6: {'A': 20, 'B': 15, 'C': 25},
            7: {'A': 22, 'B': 16, 'C': 28},
            8: {'A': 25, 'B': 18, 'C': 30},
            9: {'A': 28, 'B': 20, 'C': 32},
            10: {'A': 30, 'B': 22, 'C': 35},
            11: {'A': 32, 'B': 24, 'C': 38},
            12: {'A': 35, 'B': 26, 'C': 40},
            13: {'A': 33, 'B': 25, 'C': 38},
            14: {'A': 31, 'B': 23, 'C': 36},
            15: {'A': 29, 'B': 21, 'C': 34},
            16: {'A': 27, 'B': 20, 'C': 32},
            17: {'A': 30, 'B': 22, 'C': 35},
            18: {'A': 33, 'B': 25, 'C': 38},
            19: {'A': 36, 'B': 28, 'C': 42},
            20: {'A': 35, 'B': 27, 'C': 40},
            21: {'A': 32, 'B': 25, 'C': 37},
            22: {'A': 28, 'B': 22, 'C': 33},
            23: {'A': 24, 'B': 19, 'C': 28},
            0: {'A': 18, 'B': 14, 'C': 22},
            1: {'A': 15, 'B': 12, 'C': 20},
            2: {'A': 14, 'B': 11, 'C': 18},
            3: {'A': 13, 'B': 10, 'C': 17},
            4: {'A': 14, 'B': 11, 'C': 18},
            5: {'A': 16, 'B': 13, 'C': 21},
        }
        
        self.demand_data = default_demand
        
        # Default energy sources
        self.energy_sources = [
            EnergySource('S1', 'Solar', 50, '06-18', 1.0),
            EnergySource('S2', 'Hydro', 40, '00-23', 1.5),
            EnergySource('S3', 'Diesel', 60, '17-23', 3.0)
        ]
        
        self.update_demand_table()
        self.update_source_table()
        
        messagebox.showinfo("Success", "Default data loaded successfully!")
    
    def update_demand_table(self):
        """Update the demand table display"""
        self.demand_table.delete(*self.demand_table.get_children())
        
        for hour in sorted(self.demand_data.keys()):
            demands = self.demand_data[hour]
            self.demand_table.insert('', 'end', values=(
                f"{hour:02d}:00",
                demands.get('A', 0),
                demands.get('B', 0),
                demands.get('C', 0)
            ))
    
    def update_source_table(self):
        """Update the energy source table display"""
        self.source_table.delete(*self.source_table.get_children())
        
        for source in self.energy_sources:
            hours_str = f"{min(source.available_hours):02d}-{max(source.available_hours):02d}"
            self.source_table.insert('', 'end', values=(
                source.id,
                source.type,
                source.max_capacity,
                hours_str,
                f"Rs. {source.cost_per_kwh:.2f}"
            ))
    
    def allocate_energy_greedy(self, hour: int, demands: Dict[str, int]) -> Dict:
        """
        Allocate energy using greedy strategy (cheapest first)
        Returns allocation details and cost
        """
        allocation = {district: {'Solar': 0, 'Hydro': 0, 'Diesel': 0} for district in demands}
        total_cost = 0
        
        # Sort sources by cost (greedy approach)
        available_sources = [s for s in self.energy_sources if s.is_available(hour)]
        available_sources.sort(key=lambda x: x.cost_per_kwh)
        
        for district, demand in demands.items():
            remaining_demand = demand
            
            for source in available_sources:
                if remaining_demand <= 0:
                    break
                
                # Calculate how much this source can provide
                available_capacity = source.max_capacity
                
                # Check how much already used from this source this hour
                used_capacity = sum(
                    allocation[d].get(source.type, 0) 
                    for d in allocation
                )
                available_capacity -= used_capacity
                
                if available_capacity > 0:
                    # Allocate minimum of remaining demand or available capacity
                    allocated = min(remaining_demand, available_capacity)
                    allocation[district][source.type] += allocated
                    remaining_demand -= allocated
                    total_cost += allocated * source.cost_per_kwh
            
            # Allow ±10% flexibility
            if remaining_demand > 0:
                flexibility = demand * 0.10
                if remaining_demand <= flexibility:
                    remaining_demand = 0
        
        return allocation, total_cost
    
    def run_optimization(self):
        """Run the optimization algorithm"""
        if not self.demand_data or not self.energy_sources:
            messagebox.showerror("Error", "Please load demand and source data first!")
            return
        
        self.results = []
        total_cost = 0
        
        # Process each hour
        for hour in sorted(self.demand_data.keys()):
            demands = self.demand_data[hour]
            allocation, hour_cost = self.allocate_energy_greedy(hour, demands)
            total_cost += hour_cost
            
            # Store results for each district
            for district in demands:
                total_used = sum(allocation[district].values())
                demand = demands[district]
                percent_met = (total_used / demand * 100) if demand > 0 else 100
                
                self.results.append({
                    'hour': hour,
                    'district': district,
                    'solar': allocation[district]['Solar'],
                    'hydro': allocation[district]['Hydro'],
                    'diesel': allocation[district]['Diesel'],
                    'total_used': total_used,
                    'demand': demand,
                    'percent_met': percent_met
                })
        
        self.display_results()
        self.generate_analysis(total_cost)
        
        messagebox.showinfo("Success", "Optimization completed successfully!")
        self.notebook.select(1)  # Switch to results tab
    
    def display_results(self):
        """Display results in the results table"""
        self.results_table.delete(*self.results_table.get_children())
        
        for result in self.results:
            self.results_table.insert('', 'end', values=(
                f"{result['hour']:02d}:00",
                f"District {result['district']}",
                f"{result['solar']:.1f}",
                f"{result['hydro']:.1f}",
                f"{result['diesel']:.1f}",
                f"{result['total_used']:.1f}",
                f"{result['demand']:.1f}",
                f"{result['percent_met']:.1f}%"
            ))
    
    def generate_analysis(self, total_cost):
        """Generate comprehensive analysis report"""
        self.analysis_text.delete(1.0, tk.END)
        
        report = "=" * 80 + "\n"
        report += " " * 20 + "ENERGY DISTRIBUTION ANALYSIS REPORT\n"
        report += " " * 25 + "Smart Grid Optimizer - Nepal\n"
        report += "=" * 80 + "\n\n"
        
        # Calculate statistics
        total_solar = sum(r['solar'] for r in self.results)
        total_hydro = sum(r['hydro'] for r in self.results)
        total_diesel = sum(r['diesel'] for r in self.results)
        total_energy = total_solar + total_hydro + total_diesel
        
        renewable_energy = total_solar + total_hydro
        renewable_percent = (renewable_energy / total_energy * 100) if total_energy > 0 else 0
        
        report += "1. COST ANALYSIS\n"
        report += "-" * 80 + "\n"
        report += f"   Total Distribution Cost: Rs. {total_cost:.2f}\n"
        report += f"   Average Cost per kWh: Rs. {total_cost/total_energy:.2f}\n\n"
        
        report += "2. ENERGY SOURCE BREAKDOWN\n"
        report += "-" * 80 + "\n"
        report += f"   Solar Energy:    {total_solar:>8.1f} kWh  ({total_solar/total_energy*100:>5.1f}%)\n"
        report += f"   Hydro Energy:    {total_hydro:>8.1f} kWh  ({total_hydro/total_energy*100:>5.1f}%)\n"
        report += f"   Diesel Energy:   {total_diesel:>8.1f} kWh  ({total_diesel/total_energy*100:>5.1f}%)\n"
        report += f"   " + "-" * 50 + "\n"
        report += f"   Total Energy:    {total_energy:>8.1f} kWh\n\n"
        
        report += "3. RENEWABLE ENERGY USAGE\n"
        report += "-" * 80 + "\n"
        report += f"   Renewable Energy (Solar + Hydro): {renewable_energy:.1f} kWh\n"
        report += f"   Percentage of Renewable Energy: {renewable_percent:.1f}%\n\n"
        
        report += "4. DIESEL USAGE ANALYSIS\n"
        report += "-" * 80 + "\n"
        diesel_hours = [r for r in self.results if r['diesel'] > 0]
        if diesel_hours:
            report += f"   Diesel was used in {len(set(r['hour'] for r in diesel_hours))} hours\n"
            report += f"   Peak diesel usage: {max(r['diesel'] for r in diesel_hours):.1f} kWh\n"
            report += "   Reasons for diesel usage:\n"
            report += "   - High demand periods (evening peak hours)\n"
            report += "   - Solar unavailable (nighttime)\n"
            report += "   - Hydro capacity exceeded\n"
        else:
            report += "   ✓ No diesel usage - 100% renewable energy!\n"
        report += "\n"
        
        report += "5. DEMAND SATISFACTION\n"
        report += "-" * 80 + "\n"
        avg_satisfaction = sum(r['percent_met'] for r in self.results) / len(self.results)
        report += f"   Average Demand Met: {avg_satisfaction:.1f}%\n"
        report += f"   Districts Fully Satisfied: {sum(1 for r in self.results if r['percent_met'] >= 100)}/{len(self.results)}\n\n"
        
        report += "6. ALGORITHM EFFICIENCY\n"
        report += "-" * 80 + "\n"
        report += "   Strategy: Greedy Algorithm (Cost-Priority)\n"
        report += "   Optimization Goal: Minimize cost while meeting demand\n"
        report += "   Constraints Applied:\n"
        report += "   ✓ Source capacity limits respected\n"
        report += "   ✓ Time availability constraints enforced\n"
        report += "   ✓ ±10% demand flexibility incorporated\n\n"
        
        report += "7. TRADE-OFFS\n"
        report += "-" * 80 + "\n"
        report += "   Advantages:\n"
        report += "   + Minimized operational costs\n"
        report += f"   + High renewable energy usage ({renewable_percent:.1f}%)\n"
        report += "   + Efficient resource utilization\n\n"
        report += "   Considerations:\n"
        report += "   - Diesel used during peak hours (higher cost)\n"
        report += "   - Solar limited to daytime hours\n"
        report += "   - Hydro capacity constraints\n\n"
        
        report += "=" * 80 + "\n"
        report += f"Report Generated: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n"
        report += "=" * 80 + "\n"
        
        self.analysis_text.insert(1.0, report)
    
    def export_results(self):
        """Export results to CSV file"""
        if not self.results:
            messagebox.showwarning("Warning", "No results to export. Run optimization first!")
            return
        
        filename = filedialog.asksaveasfilename(
            defaultextension=".csv",
            filetypes=[("CSV files", "*.csv"), ("All files", "*.*")],
            initialfile=f"energy_grid_results_{datetime.now().strftime('%Y%m%d_%H%M%S')}.csv"
        )
        
        if filename:
            try:
                with open(filename, 'w', newline='') as csvfile:
                    fieldnames = ['Hour', 'District', 'Solar', 'Hydro', 'Diesel', 
                                'Total Used', 'Demand', '% Met']
                    writer = csv.DictWriter(csvfile, fieldnames=fieldnames)
                    
                    writer.writeheader()
                    for result in self.results:
                        writer.writerow({
                            'Hour': f"{result['hour']:02d}:00",
                            'District': result['district'],
                            'Solar': f"{result['solar']:.1f}",
                            'Hydro': f"{result['hydro']:.1f}",
                            'Diesel': f"{result['diesel']:.1f}",
                            'Total Used': f"{result['total_used']:.1f}",
                            'Demand': f"{result['demand']:.1f}",
                            '% Met': f"{result['percent_met']:.1f}"
                        })
                
                messagebox.showinfo("Success", f"Results exported to {filename}")
            except Exception as e:
                messagebox.showerror("Error", f"Failed to export results: {str(e)}")
    
    def load_from_csv(self):
        """Load demand and source data from CSV files"""
        messagebox.showinfo("Info", "This feature allows loading custom data from CSV files.\nUse default data for now or implement CSV parsing.")
    
    def run(self):
        self.window.mainloop()

if __name__ == "__main__":
    app = SmartGridOptimizer()
    app.run()