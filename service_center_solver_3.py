import tkinter as tk
from tkinter import ttk, messagebox, scrolledtext
from collections import deque
import json

class TreeNode:
    def __init__(self, val=0, left=None, right=None):
        self.val = val
        self.left = left
        self.right = right

class ServiceCenterSolver:
    def __init__(self):
        self.window = tk.Tk()
        self.window.title("Binary Tree Service Center Solver")
        self.window.geometry("800x600")
        self.window.configure(bg='#f0f0f0')
        
        self.setup_ui()
        
    def setup_ui(self):
        # Title
        title_frame = tk.Frame(self.window, bg='#2c3e50', pady=15)
        title_frame.pack(fill='x')
        
        title_label = tk.Label(
            title_frame,
            text="Binary Tree Service Center Calculator",
            font=('Arial', 18, 'bold'),
            bg='#2c3e50',
            fg='white'
        )
        title_label.pack()
        
        # Main content frame
        main_frame = tk.Frame(self.window, bg='#f0f0f0', padx=20, pady=20)
        main_frame.pack(fill='both', expand=True)
        
        # Instructions
        instructions = tk.Label(
            main_frame,
            text="Enter the binary tree in level-order format (e.g., [0,0,null,0,null,0,null,null,0])",
            font=('Arial', 10),
            bg='#f0f0f0',
            wraplength=700,
            justify='left'
        )
        instructions.pack(anchor='w', pady=(0, 10))
        
        # Input frame
        input_frame = tk.Frame(main_frame, bg='#f0f0f0')
        input_frame.pack(fill='x', pady=10)
        
        input_label = tk.Label(
            input_frame,
            text="Tree Input:",
            font=('Arial', 11, 'bold'),
            bg='#f0f0f0'
        )
        input_label.pack(anchor='w')
        
        self.input_text = tk.Entry(
            input_frame,
            font=('Arial', 11),
            width=60
        )
        self.input_text.pack(fill='x', pady=5)
        self.input_text.insert(0, "[0,0,null,0,null,0,null,null,0]")
        
        # Buttons frame
        button_frame = tk.Frame(main_frame, bg='#f0f0f0')
        button_frame.pack(pady=15)
        
        solve_button = tk.Button(
            button_frame,
            text="Solve",
            command=self.solve,
            font=('Arial', 12, 'bold'),
            bg='#3498db',
            fg='white',
            padx=30,
            pady=10,
            cursor='hand2'
        )
        solve_button.pack(side='left', padx=5)
        
        clear_button = tk.Button(
            button_frame,
            text="Clear",
            command=self.clear,
            font=('Arial', 12),
            bg='#95a5a6',
            fg='white',
            padx=30,
            pady=10,
            cursor='hand2'
        )
        clear_button.pack(side='left', padx=5)
        
        # Result frame
        result_frame = tk.Frame(main_frame, bg='#f0f0f0')
        result_frame.pack(fill='both', expand=True, pady=10)
        
        result_label = tk.Label(
            result_frame,
            text="Results:",
            font=('Arial', 11, 'bold'),
            bg='#f0f0f0'
        )
        result_label.pack(anchor='w')
        
        self.result_text = scrolledtext.ScrolledText(
            result_frame,
            font=('Courier', 10),
            height=15,
            wrap='word',
            bg='#ecf0f1',
            relief='solid',
            borderwidth=1
        )
        self.result_text.pack(fill='both', expand=True, pady=5)
        
    def build_tree_from_list(self, nodes):
        """Build binary tree from level-order list representation"""
        if not nodes or nodes[0] is None:
            return None
        
        root = TreeNode(nodes[0])
        queue = deque([root])
        i = 1
        
        while queue and i < len(nodes):
            node = queue.popleft()
            
            # Left child
            if i < len(nodes) and nodes[i] is not None:
                node.left = TreeNode(nodes[i])
                queue.append(node.left)
            i += 1
            
            # Right child
            if i < len(nodes) and nodes[i] is not None:
                node.right = TreeNode(nodes[i])
                queue.append(node.right)
            i += 1
        
        return root
    
    def min_service_centers(self, root):
        """
        Calculate minimum number of service centers needed.
        Uses dynamic programming on the tree.
        
        For each node, we track:
        - covered: node is covered (either has center or parent/child has center)
        - has_center: node has a service center
        - no_center: node doesn't have center but is covered by child
        """
        if not root:
            return 0
        
        def dfs(node):
            if not node:
                # Returns (no_center, has_center, covered_by_child)
                return (0, 0, 0)
            
            left = dfs(node.left)
            right = dfs(node.right)
            
            # If we place a center at this node
            # All children are automatically covered
            has_center = 1 + left[0] + right[0]
            
            # If we don't place center at this node but it's covered by a child
            # At least one child must have a center
            covered_by_child = float('inf')
            if node.left or node.right:
                # Option 1: left child has center
                if node.left:
                    covered_by_child = min(covered_by_child, left[1] + right[0])
                # Option 2: right child has center
                if node.right:
                    covered_by_child = min(covered_by_child, left[0] + right[1])
                # Option 3: both children have centers
                if node.left and node.right:
                    covered_by_child = min(covered_by_child, left[1] + right[1])
            
            # If we don't place center and not covered by child
            # (This node must be covered by parent)
            no_center = left[0] + right[0]
            
            return (no_center, has_center, covered_by_child)
        
        result = dfs(root)
        # Root must be covered, so we take min of has_center or covered_by_child
        return min(result[1], result[2])
    
    def visualize_tree(self, root):
        """Create a text visualization of the tree"""
        if not root:
            return "Empty tree"
        
        lines = []
        level = [root]
        level_num = 0
        
        while level:
            level_values = []
            next_level = []
            has_nodes = False
            
            for node in level:
                if node:
                    level_values.append(str(node.val))
                    next_level.append(node.left)
                    next_level.append(node.right)
                    if node.left or node.right:
                        has_nodes = True
                else:
                    level_values.append("null")
                    next_level.append(None)
                    next_level.append(None)
            
            lines.append(f"Level {level_num}: {' '.join(level_values)}")
            level_num += 1
            
            if not has_nodes:
                break
            level = next_level
        
        return '\n'.join(lines)
    
    def solve(self):
        try:
            # Parse input
            input_str = self.input_text.get().strip()
            
            # Convert string representation to list
            input_str = input_str.replace('null', 'None')
            nodes = eval(input_str)
            
            # Build tree
            root = self.build_tree_from_list(nodes)
            
            # Calculate minimum service centers
            result = self.min_service_centers(root)
            
            # Display results
            output = "=" * 60 + "\n"
            output += "SOLUTION\n"
            output += "=" * 60 + "\n\n"
            output += f"Input: tree = {input_str.replace('None', 'null')}\n\n"
            output += "Tree Visualization:\n"
            output += "-" * 60 + "\n"
            output += self.visualize_tree(root) + "\n"
            output += "-" * 60 + "\n\n"
            output += f"Minimum Service Centers Required: {result}\n\n"
            output += "Explanation:\n"
            output += "A service center at a node can provide service to:\n"
            output += "  - The node itself\n"
            output += "  - Its immediate parent\n"
            output += "  - Its immediate children\n\n"
            output += "The algorithm finds the optimal placement to cover all nodes.\n"
            output += "=" * 60 + "\n"
            
            self.result_text.delete(1.0, tk.END)
            self.result_text.insert(1.0, output)
            
        except Exception as e:
            messagebox.showerror("Error", f"Invalid input: {str(e)}\n\nPlease use format like:\n[0,0,null,0,null,0,null,null,0]")
    
    def clear(self):
        self.input_text.delete(0, tk.END)
        self.result_text.delete(1.0, tk.END)
    
    def run(self):
        self.window.mainloop()

# Run the application
if __name__ == "__main__":
    app = ServiceCenterSolver()
    app.run()