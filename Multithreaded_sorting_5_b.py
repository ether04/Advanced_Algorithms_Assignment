import tkinter as tk
from tkinter import ttk, messagebox
import threading
import time
import random


class MultithreadedSortingApp:
    def __init__(self, root):
        self.root = root
        self.root.title("Multithreaded Sorting Application")
        self.root.geometry("800x700")
        self.root.resizable(False, False)
        
        # Variables
        self.original_list = []
        self.sorted_sublist1 = []
        self.sorted_sublist2 = []
        self.final_sorted_list = []
        self.sorting_complete = threading.Event()
        
        # Configure style
        style = ttk.Style()
        style.configure("Title.TLabel", font=("Arial", 16, "bold"))
        style.configure("Header.TLabel", font=("Arial", 12, "bold"))
        style.configure("Data.TLabel", font=("Arial", 11))
        
        self.setup_ui()
        
    def setup_ui(self):
        # Title
        title_frame = ttk.Frame(self.root, padding="10")
        title_frame.pack(fill=tk.X)
        ttk.Label(title_frame, text="Multithreaded Sorting Application", 
                 style="Title.TLabel").pack()
        
        # Input Frame
        input_frame = ttk.LabelFrame(self.root, text="Input", padding="10")
        input_frame.pack(fill=tk.X, padx=10, pady=5)
        
        ttk.Label(input_frame, text="Enter integers (comma-separated):").grid(
            row=0, column=0, sticky=tk.W, pady=5)
        
        self.input_entry = ttk.Entry(input_frame, width=60)
        self.input_entry.grid(row=0, column=1, padx=10, pady=5)
        self.input_entry.insert(0, "7, 12, 19, 3, 18, 4, 2, 6, 15, 8")
        
        button_frame = ttk.Frame(input_frame)
        button_frame.grid(row=1, column=0, columnspan=2, pady=5)
        
        ttk.Button(button_frame, text="Generate Random List", 
                  command=self.generate_random).pack(side=tk.LEFT, padx=5)
        ttk.Button(button_frame, text="Sort", 
                  command=self.start_sorting).pack(side=tk.LEFT, padx=5)
        ttk.Button(button_frame, text="Clear", 
                  command=self.clear_all).pack(side=tk.LEFT, padx=5)
        
        # Visualization Frame
        viz_frame = ttk.LabelFrame(self.root, text="Sorting Process Visualization", 
                                   padding="10")
        viz_frame.pack(fill=tk.BOTH, expand=True, padx=10, pady=5)
        
        # Original List
        ttk.Label(viz_frame, text="Original List:", 
                 style="Header.TLabel").pack(anchor=tk.W, pady=(5, 2))
        self.original_label = ttk.Label(viz_frame, text="", 
                                       style="Data.TLabel", 
                                       background="#e8f4f8", 
                                       relief=tk.RIDGE, padding=10)
        self.original_label.pack(fill=tk.X, pady=5)
        
        # Thread visualization frame
        threads_frame = ttk.Frame(viz_frame)
        threads_frame.pack(fill=tk.BOTH, expand=True, pady=10)
        
        # Thread 0 (left)
        thread0_frame = ttk.Frame(threads_frame)
        thread0_frame.pack(side=tk.LEFT, fill=tk.BOTH, expand=True, padx=5)
        
        ttk.Label(thread0_frame, text="Sorting Thread 0", 
                 style="Header.TLabel", foreground="#0066cc").pack(pady=5)
        
        self.thread0_status = ttk.Label(thread0_frame, text="Status: Idle", 
                                       foreground="#666666")
        self.thread0_status.pack()
        
        self.thread0_label = ttk.Label(thread0_frame, text="", 
                                      style="Data.TLabel", 
                                      background="#fff4e6", 
                                      relief=tk.RIDGE, padding=10)
        self.thread0_label.pack(fill=tk.BOTH, expand=True, pady=5)
        
        # Thread 1 (right)
        thread1_frame = ttk.Frame(threads_frame)
        thread1_frame.pack(side=tk.LEFT, fill=tk.BOTH, expand=True, padx=5)
        
        ttk.Label(thread1_frame, text="Sorting Thread 1", 
                 style="Header.TLabel", foreground="#0066cc").pack(pady=5)
        
        self.thread1_status = ttk.Label(thread1_frame, text="Status: Idle", 
                                       foreground="#666666")
        self.thread1_status.pack()
        
        self.thread1_label = ttk.Label(thread1_frame, text="", 
                                      style="Data.TLabel", 
                                      background="#ffe6f0", 
                                      relief=tk.RIDGE, padding=10)
        self.thread1_label.pack(fill=tk.BOTH, expand=True, pady=5)
        
        # Merge Thread
        ttk.Label(viz_frame, text="Merge Thread", 
                 style="Header.TLabel", foreground="#009900").pack(pady=5)
        
        self.merge_status = ttk.Label(viz_frame, text="Status: Idle", 
                                     foreground="#666666")
        self.merge_status.pack()
        
        # Final Sorted List
        ttk.Label(viz_frame, text="Sorted List:", 
                 style="Header.TLabel").pack(anchor=tk.W, pady=(10, 2))
        self.sorted_label = ttk.Label(viz_frame, text="", 
                                     style="Data.TLabel", 
                                     background="#e6ffe6", 
                                     relief=tk.RIDGE, padding=10)
        self.sorted_label.pack(fill=tk.X, pady=5)
        
        # Log Frame
        log_frame = ttk.LabelFrame(self.root, text="Activity Log", padding="10")
        log_frame.pack(fill=tk.BOTH, expand=True, padx=10, pady=5)
        
        self.log_text = tk.Text(log_frame, height=8, wrap=tk.WORD, 
                               font=("Courier", 9))
        self.log_text.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        
        scrollbar = ttk.Scrollbar(log_frame, command=self.log_text.yview)
        scrollbar.pack(side=tk.RIGHT, fill=tk.Y)
        self.log_text.config(yscrollcommand=scrollbar.set)
        
    def log(self, message):
        """Add message to log with timestamp"""
        self.log_text.insert(tk.END, f"{message}\n")
        self.log_text.see(tk.END)
        self.root.update()
        
    def generate_random(self):
        """Generate a random list of integers"""
        size = random.randint(8, 16)
        random_list = [random.randint(1, 100) for _ in range(size)]
        self.input_entry.delete(0, tk.END)
        self.input_entry.insert(0, ", ".join(map(str, random_list)))
        
    def clear_all(self):
        """Clear all displays and reset"""
        self.original_label.config(text="")
        self.thread0_label.config(text="")
        self.thread1_label.config(text="")
        self.sorted_label.config(text="")
        self.thread0_status.config(text="Status: Idle")
        self.thread1_status.config(text="Status: Idle")
        self.merge_status.config(text="Status: Idle")
        self.log_text.delete(1.0, tk.END)
        self.original_list = []
        self.sorted_sublist1 = []
        self.sorted_sublist2 = []
        self.final_sorted_list = []
        
    def sorting_thread(self, data, start_index, thread_id):
        """Sorting thread function"""
        self.log(f"Thread {thread_id}: Starting to sort {len(data)} elements "
                f"(index {start_index} to {start_index + len(data) - 1})")
        
        # Update status
        if thread_id == 0:
            self.thread0_status.config(text="Status: Sorting...", 
                                      foreground="#ff6600")
        else:
            self.thread1_status.config(text="Status: Sorting...", 
                                      foreground="#ff6600")
        
        # Simulate sorting process (using merge sort for demonstration)
        sorted_data = self.merge_sort(data.copy())
        
        # Simulate some processing time
        time.sleep(1)
        
        if thread_id == 0:
            self.sorted_sublist1 = sorted_data
            self.thread0_label.config(text=", ".join(map(str, sorted_data)))
            self.thread0_status.config(text="Status: Complete", 
                                      foreground="#009900")
        else:
            self.sorted_sublist2 = sorted_data
            self.thread1_label.config(text=", ".join(map(str, sorted_data)))
            self.thread1_status.config(text="Status: Complete", 
                                      foreground="#009900")
        
        self.log(f"Thread {thread_id}: Sorting complete - {sorted_data}")
        
    def merge_sort(self, arr):
        """Merge sort implementation"""
        if len(arr) <= 1:
            return arr
        
        mid = len(arr) // 2
        left = self.merge_sort(arr[:mid])
        right = self.merge_sort(arr[mid:])
        
        return self.merge(left, right)
    
    def merge(self, left, right):
        """Merge two sorted arrays"""
        result = []
        i = j = 0
        
        while i < len(left) and j < len(right):
            if left[i] <= right[j]:
                result.append(left[i])
                i += 1
            else:
                result.append(right[j])
                j += 1
        
        result.extend(left[i:])
        result.extend(right[j:])
        return result
    
    def merging_thread(self):
        """Merging thread function"""
        self.log("Merge Thread: Waiting for sorting threads to complete...")
        self.merge_status.config(text="Status: Waiting...", 
                               foreground="#ff6600")
        
        # Wait for both sorting threads to complete
        # In a real scenario, we'd use thread.join(), but for demonstration
        # we'll check if both sublists are populated
        while not self.sorted_sublist1 or not self.sorted_sublist2:
            time.sleep(0.1)
        
        time.sleep(0.5)  # Small delay for visualization
        
        self.log("Merge Thread: Both sorting threads complete. Starting merge...")
        self.merge_status.config(text="Status: Merging...", 
                               foreground="#ff6600")
        
        # Merge the two sorted sublists
        self.final_sorted_list = self.merge(self.sorted_sublist1, 
                                           self.sorted_sublist2)
        
        time.sleep(0.5)  # Simulate merge time
        
        self.sorted_label.config(text=", ".join(map(str, self.final_sorted_list)))
        self.merge_status.config(text="Status: Complete", 
                               foreground="#009900")
        
        self.log(f"Merge Thread: Merge complete - {self.final_sorted_list}")
        self.log("=" * 60)
        self.log("SORTING COMPLETE!")
        
        self.sorting_complete.set()
        
    def start_sorting(self):
        """Start the multithreaded sorting process"""
        # Parse input
        try:
            input_text = self.input_entry.get().strip()
            self.original_list = [int(x.strip()) for x in input_text.split(",")]
            
            if len(self.original_list) < 2:
                messagebox.showerror("Error", "Please enter at least 2 integers")
                return
                
        except ValueError:
            messagebox.showerror("Error", "Invalid input. Please enter comma-separated integers")
            return
        
        # Clear previous results
        self.sorted_sublist1 = []
        self.sorted_sublist2 = []
        self.final_sorted_list = []
        self.sorting_complete.clear()
        self.log_text.delete(1.0, tk.END)
        
        # Display original list
        self.original_label.config(text=", ".join(map(str, self.original_list)))
        self.log(f"Original List: {self.original_list}")
        self.log(f"List size: {len(self.original_list)} elements")
        
        # Divide the list into two parts
        mid = len(self.original_list) // 2
        first_half = self.original_list[:mid]
        second_half = self.original_list[mid:]
        
        self.log(f"Dividing list at index {mid}")
        self.log(f"First half (indices 0-{mid-1}): {first_half}")
        self.log(f"Second half (indices {mid}-{len(self.original_list)-1}): {second_half}")
        self.log("-" * 60)
        
        # Display unsorted sublists
        self.thread0_label.config(text=", ".join(map(str, first_half)))
        self.thread1_label.config(text=", ".join(map(str, second_half)))
        
        # Create and start sorting threads
        thread0 = threading.Thread(target=self.sorting_thread, 
                                   args=(first_half, 0, 0))
        thread1 = threading.Thread(target=self.sorting_thread, 
                                   args=(second_half, mid, 1))
        
        # Create and start merging thread
        merge_thread = threading.Thread(target=self.merging_thread)
        
        thread0.start()
        thread1.start()
        merge_thread.start()


def main():
    root = tk.Tk()
    app = MultithreadedSortingApp(root)
    root.mainloop()


if __name__ == "__main__":
    main()