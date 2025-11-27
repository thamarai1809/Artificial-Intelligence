import tkinter as tk
from tkinter import ttk, messagebox, simpledialog, filedialog
import networkx as nx
import matplotlib.pyplot as plt
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg
import random
import threading
import time

# ----------------------
# Graph algorithms
# ----------------------

def greedy_coloring(graph):
    """Return coloring dict node->color_index using greedy heuristic (largest-degree ordering)."""
    coloring = {}
    # Order nodes by degree descending (common heuristic)
    order = sorted(graph.nodes(), key=lambda n: graph.degree(n), reverse=True)
    for node in order:
        neighbor_colors = {coloring[nbr] for nbr in graph.neighbors(node) if nbr in coloring}
        c = 0
        while c in neighbor_colors:
            c += 1
        coloring[node] = c
    return coloring

def is_valid_coloring(graph, coloring):
    for u, v in graph.edges():
        if coloring.get(u) == coloring.get(v):
            return False
    return True

def backtracking_min_coloring(graph, time_limit=None, animate=False, canvas_update_fn=None, pause=0.05):
    """
    Try to find minimum coloring using iterative deepening on number of colors.
    Returns (best_coloring, best_k). This is exponential for large graphs; use on small-medium graphs.
    animate: if True, calls canvas_update_fn(coloring) during search (for visualization).
    """
    nodes = list(graph.nodes())
    n = len(nodes)
    best = None
    best_k = n
    start_time = time.time()

    def dfs(idx, max_colors, coloring):
        nonlocal best, best_k
        if time_limit and (time.time() - start_time) > time_limit:
            return False  # abort due to time limit
        if idx >= n:
            # found full assignment
            if is_valid_coloring(graph, coloring):
                best = coloring.copy()
                best_k = max(coloring.values()) + 1 if coloring else 0
                return True
            return False
        node = nodes[idx]
        # try existing colors first (small to large)
        for c in range(max_colors):
            conflict = False
            for nbr in graph.neighbors(node):
                if coloring.get(nbr) == c:
                    conflict = True
                    break
            if conflict: 
                continue
            coloring[node] = c
            if animate and canvas_update_fn:
                canvas_update_fn(coloring)
                time.sleep(pause)
            # prune: if we've already used >= best_k colors, stop exploring
            current_used = (max(coloring.values()) + 1) if coloring else 0
            if current_used >= best_k:
                # undo and continue
                del coloring[node]
                continue
            found = dfs(idx + 1, max_colors, coloring)
            if found:
                return True
            del coloring[node]
        return False

    # iterative deepening on number of colors k
    for k in range(1, n + 1):
        if time_limit and (time.time() - start_time) > time_limit:
            break
        coloring = {}
        # try to assign using colors 0..k-1
        success = dfs(0, k, coloring)
        if success:
            return best, best_k
    return best, best_k

# ----------------------
# UI & Visualization
# ----------------------

COLOR_PALETTE = [
    "#1f77b4", "#ff7f0e", "#2ca02c", "#d62728", "#9467bd", "#8c564b",
    "#e377c2", "#7f7f7f", "#bcbd22", "#17becf", "#aec7e8", "#ffbb78"
]

class GraphColoringApp:
    def __init__(self, root):
        self.root = root
        root.title("Graph Colouring Studio")
        root.geometry("1000x700")
        root.configure(bg="#f7f7f8")

        # graph data
        self.G = nx.Graph()
        self.pos = {}  # positions for drawing
        self.coloring = {}
        self.animation_on = tk.BooleanVar(value=False)
        self.search_thread = None

        # ----- top frame: controls -----
        top = tk.Frame(root, bg="#f7f7f8")
        top.pack(side="top", fill="x", padx=10, pady=8)

        # Node / edge edit
        edit_frame = tk.LabelFrame(top, text="Edit Graph", bg="#f7f7f8")
        edit_frame.pack(side="left", padx=6)

        ttk.Button(edit_frame, text="Add Node", command=self.add_node_dialog).grid(row=0, column=0, padx=4, pady=4)
        ttk.Button(edit_frame, text="Add Edge", command=self.add_edge_dialog).grid(row=0, column=1, padx=4, pady=4)
        ttk.Button(edit_frame, text="Remove Node", command=self.remove_node_dialog).grid(row=0, column=2, padx=4, pady=4)
        ttk.Button(edit_frame, text="Remove Edge", command=self.remove_edge_dialog).grid(row=0, column=3, padx=4, pady=4)

        ttk.Button(edit_frame, text="Paste Edges", command=self.paste_edges_dialog).grid(row=1, column=0, padx=4, pady=4)
        ttk.Button(edit_frame, text="Random Graph", command=self.random_graph_dialog).grid(row=1, column=1, padx=4, pady=4)
        ttk.Button(edit_frame, text="Clear Graph", command=self.clear_graph).grid(row=1, column=2, padx=4, pady=4)

        # Algorithm controls
        algo_frame = tk.LabelFrame(top, text="Colouring Algorithms", bg="#f7f7f8")
        algo_frame.pack(side="left", padx=8)

        ttk.Button(algo_frame, text="Greedy Colouring", command=self.run_greedy).grid(row=0, column=0, padx=4, pady=4)
        ttk.Button(algo_frame, text="Backtracking (optimal)", command=self.run_backtracking_dialog).grid(row=0, column=1, padx=4, pady=4)

        ttk.Checkbutton(algo_frame, text="Animate (visual)", variable=self.animation_on).grid(row=0, column=2, padx=6)

        # Save / load / export
        io_frame = tk.LabelFrame(top, text="Save / Load", bg="#f7f7f8")
        io_frame.pack(side="left", padx=8)
        ttk.Button(io_frame, text="Save Image", command=self.save_image).grid(row=0, column=0, padx=4)
        ttk.Button(io_frame, text="Export Edges", command=self.export_edges).grid(row=0, column=1, padx=4)

        # Info / status
        self.status = tk.StringVar(value="Ready — create a graph or paste edges (format: A B, A C, ...)")
        status_label = tk.Label(root, textvariable=self.status, bg="#f7f7f8", fg="#333")
        status_label.pack(side="top", fill="x", padx=10)

        # ----- main frame: matplotlib canvas + side info -----
        main = tk.Frame(root, bg="#f7f7f8")
        main.pack(fill="both", expand=True, padx=10, pady=8)

        # left: canvas
        self.fig, self.ax = plt.subplots(figsize=(6,6))
        plt.tight_layout()
        self.canvas = FigureCanvasTkAgg(self.fig, master=main)
        self.canvas_widget = self.canvas.get_tk_widget()
        self.canvas_widget.pack(side="left", fill="both", expand=True)

        # right: info panel
        side = tk.Frame(main, width=280, bg="#f7f7f8")
        side.pack(side="right", fill="y", padx=8)

        ttk.Label(side, text="Colour Assignment", font=("Segoe UI", 11, "bold")).pack(pady=(6,2))
        self.assignment_text = tk.Text(side, height=18, width=34, font=("Consolas", 10))
        self.assignment_text.pack(padx=6, pady=4)

        ttk.Label(side, text="Controls", font=("Segoe UI", 11, "bold")).pack(pady=(6,2))
        ctrl = tk.Frame(side, bg="#f7f2f1")
        ctrl.pack(pady=4)
        ttk.Button(ctrl, text="Center Layout", command=self.center_layout).grid(row=0, column=0, padx=6, pady=6)
        ttk.Button(ctrl, text="Auto Layout", command=self.auto_layout).grid(row=0, column=1, padx=6, pady=6)
        ttk.Button(ctrl, text="Show Uncolored", command=self.show_uncolored).grid(row=1, column=0, padx=6)
        ttk.Button(ctrl, text="Show Degrees", command=self.show_degrees).grid(row=1, column=1, padx=6)

        # initial empty draw
        self.draw_graph()

    # ---------------- UI actions ----------------

    def add_node_dialog(self):
        name = simpledialog.askstring("Add Node", "Enter node label (string):", parent=self.root)
        if not name: return
        if name in self.G:
            messagebox.showwarning("Exists", f"Node '{name}' already in graph.")
            return
        self.G.add_node(name)
        # assign a position near center
        self.pos[name] = (random.uniform(-1,1), random.uniform(-1,1))
        self.status.set(f"Added node '{name}'")
        self.draw_graph()

    def add_edge_dialog(self):
        txt = simpledialog.askstring("Add Edge", "Enter edge as 'u v' (space separated):", parent=self.root)
        if not txt: return
        parts = txt.strip().split()
        if len(parts) != 2:
            messagebox.showerror("Invalid", "Please enter exactly two node labels.")
            return
        u, v = parts
        if u == v:
            messagebox.showerror("Invalid", "No loops allowed (u != v).")
            return
        if u not in self.G:
            self.G.add_node(u); self.pos[u] = (random.uniform(-1,1), random.uniform(-1,1))
        if v not in self.G:
            self.G.add_node(v); self.pos[v] = (random.uniform(-1,1), random.uniform(-1,1))
        self.G.add_edge(u, v)
        self.status.set(f"Added edge {u} - {v}")
        self.draw_graph()

    def remove_node_dialog(self):
        name = simpledialog.askstring("Remove Node", "Enter node label to remove:", parent=self.root)
        if not name: return
        if name not in self.G:
            messagebox.showwarning("Not Found", f"Node '{name}' not in graph.")
            return
        self.G.remove_node(name)
        if name in self.pos: del self.pos[name]
        self.status.set(f"Removed node '{name}'")
        self.draw_graph()

    def remove_edge_dialog(self):
        txt = simpledialog.askstring("Remove Edge", "Enter edge as 'u v':", parent=self.root)
        if not txt: return
        u, v = txt.strip().split()
        if not self.G.has_edge(u, v):
            messagebox.showwarning("No edge", f"No edge {u} - {v} found.")
            return
        self.G.remove_edge(u, v)
        self.status.set(f"Removed edge {u} - {v}")
        self.draw_graph()

    def paste_edges_dialog(self):
        txt = simpledialog.askstring("Paste edges", "Paste edges (each line 'u v'):", parent=self.root)
        if not txt: return
        lines = [line.strip() for line in txt.splitlines() if line.strip()]
        for line in lines:
            parts = line.split()
            if len(parts) >= 2:
                u, v = parts[0], parts[1]
                if u not in self.G:
                    self.G.add_node(u); self.pos[u] = (random.uniform(-1,1), random.uniform(-1,1))
                if v not in self.G:
                    self.G.add_node(v); self.pos[v] = (random.uniform(-1,1), random.uniform(-1,1))
                self.G.add_edge(u, v)
        self.status.set(f"Pasted {len(lines)} edges")
        self.draw_graph()

    def random_graph_dialog(self):
        try:
            n = int(simpledialog.askstring("Random Graph", "Number of nodes:", parent=self.root) or "6")
            p = float(simpledialog.askstring("Random Graph", "Edge probability (0-1):", parent=self.root) or "0.3")
        except Exception:
            messagebox.showerror("Invalid", "Please enter numeric values.")
            return
        self.G = nx.erdos_renyi_graph(n, p)
        # relabel nodes to strings "0","1",...
        mapping = {i: str(i) for i in self.G.nodes()}
        self.G = nx.relabel_nodes(self.G, mapping)
        self.pos = {n: (random.uniform(-1,1), random.uniform(-1,1)) for n in self.G.nodes()}
        self.status.set(f"Random graph with {n} nodes, p={p}")
        self.draw_graph()

    def clear_graph(self):
        self.G.clear()
        self.pos.clear()
        self.coloring = {}
        self.assignment_text.delete("1.0", "end")
        self.status.set("Cleared graph")
        self.draw_graph()

    # ---------------- Layout helpers ----------------
    def auto_layout(self):
        if len(self.G) == 0:
            return
        self.pos = nx.spring_layout(self.G, seed=42)
        self.status.set("Applied auto spring layout")
        self.draw_graph()

    def center_layout(self):
        # keep positions but recenter around origin
        if not self.pos:
            self.auto_layout()
            return
        xs = [p[0] for p in self.pos.values()]
        ys = [p[1] for p in self.pos.values()]
        if not xs: return
        cx, cy = sum(xs)/len(xs), sum(ys)/len(ys)
        self.pos = {n: (p[0]-cx, p[1]-cy) for n, p in self.pos.items()}
        self.status.set("Centered layout")
        self.draw_graph()

    # ---------------- Run algorithms ----------------
    def run_greedy(self):
        if len(self.G) == 0:
            messagebox.showwarning("Empty", "Graph is empty — add nodes/edges first.")
            return
        self.coloring = greedy_coloring(self.G)
        self.status.set(f"Greedy used {max(self.coloring.values())+1 if self.coloring else 0} colours")
        self.update_assignment_text()
        self.draw_graph(self.coloring)

    def run_backtracking_dialog(self):
        if len(self.G) == 0:
            messagebox.showwarning("Empty", "Graph is empty — add nodes/edges first.")
            return
        # ask optional time limit
        try:
            tstr = simpledialog.askstring("Backtracking", "Time limit in seconds (empty = 10):", parent=self.root)
            time_limit = float(tstr) if (tstr and tstr.strip()) else 10.0
        except Exception:
            messagebox.showerror("Invalid", "Enter a numeric time limit.")
            return

        animate = self.animation_on.get()
        self.status.set("Starting backtracking search (this may take time)...")
        # run in separate thread to avoid freezing UI
        def worker():
            best_col, best_k = backtracking_min_coloring(self.G, time_limit=time_limit, animate=animate,
                                                        canvas_update_fn=self.draw_graph, pause=0.05)
            if best_col:
                self.coloring = best_col
                self.status.set(f"Backtracking found solution with {best_k} colours")
            else:
                self.status.set("Backtracking did not find improved solution within time limit")
            self.update_assignment_text()
            self.draw_graph(self.coloring)
        thread = threading.Thread(target=worker, daemon=True)
        thread.start()
        self.search_thread = thread

    # ---------------- Drawing & UI update ----------------
    def draw_graph(self, coloring=None):
        self.ax.clear()
        # setup positions
        if not self.pos and len(self.G)>0:
            self.pos = nx.spring_layout(self.G, seed=42)
        # draw edges
        nx.draw_networkx_edges(self.G, pos=self.pos, ax=self.ax, edge_color="#999999", width=1.2)
        # node colors
        if coloring is None:
            coloring = getattr(self, "coloring", {})
        node_colors = []
        for n in self.G.nodes():
            if n in coloring:
                color_idx = coloring[n] % len(COLOR_PALETTE)
                node_colors.append(COLOR_PALETTE[color_idx])
            else:
                node_colors.append("#dddddd")
        nx.draw_networkx_nodes(self.G, pos=self.pos, ax=self.ax, node_color=node_colors, node_size=600, linewidths=0.8, edgecolors="#333333")
        # labels
        labels = {n: str(n) for n in self.G.nodes()}
        nx.draw_networkx_labels(self.G, pos=self.pos, labels=labels, ax=self.ax, font_size=9, font_color="white")
        self.ax.set_axis_off()
        self.canvas.draw_idle()

    def update_assignment_text(self):
        self.assignment_text.delete("1.0", "end")
        if not self.coloring:
            self.assignment_text.insert("end", "No colouring applied yet.\n")
            return
        # show mapping sorted by color then node
        inv = {}
        for n, c in self.coloring.items():
            inv.setdefault(c, []).append(n)
        for c in sorted(inv.keys()):
            self.assignment_text.insert("end", f"Color {c} ({COLOR_PALETTE[c%len(COLOR_PALETTE)]}):\n")
            for n in sorted(inv[c], key=lambda x: str(x)):
                self.assignment_text.insert("end", f"  • {n}\n")
            self.assignment_text.insert("end", "\n")

    def show_uncolored(self):
        self.coloring = {}
        self.update_assignment_text()
        self.draw_graph()

    def show_degrees(self):
        self.assignment_text.delete("1.0", "end")
        for n in sorted(self.G.nodes(), key=lambda x: str(x)):
            self.assignment_text.insert("end", f"{n}: degree {self.G.degree(n)}\n")

    # ---------------- IO ----------------
    def save_image(self):
        fname = filedialog.asksaveasfilename(defaultextension=".png", filetypes=[("PNG image","*.png"),("All files","*.*")])
        if not fname: return
        self.fig.savefig(fname, dpi=150, bbox_inches="tight")
        messagebox.showinfo("Saved", f"Image saved to {fname}")

    def export_edges(self):
        if len(self.G) == 0:
            messagebox.showwarning("Empty", "Graph is empty.")
            return
        fname = filedialog.asksaveasfilename(defaultextension=".txt", filetypes=[("Text file","*.txt"),("All files","*.*")])
        if not fname: return
        with open(fname, "w") as f:
            for u, v in self.G.edges():
                f.write(f"{u} {v}\n")
        messagebox.showinfo("Exported", f"Edges exported to {fname}")

# ----------------------
# Run
# ----------------------
if __name__ == "__main__":
    root = tk.Tk()
    app = GraphColoringApp(root)
    root.mainloop()

