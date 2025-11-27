import tkinter as tk
from tkinter import ttk, messagebox
from queue import PriorityQueue, deque

# --- Romania Map Graph ---
romania_map = {
    'Arad': {'Zerind': 75, 'Sibiu': 140, 'Timisoara': 118},
    'Zerind': {'Arad': 75, 'Oradea': 71},
    'Oradea': {'Zerind': 71, 'Sibiu': 151},
    'Sibiu': {'Arad': 140, 'Oradea': 151, 'Fagaras': 99, 'Rimnicu Vilcea': 80},
    'Timisoara': {'Arad': 118, 'Lugoj': 111},
    'Lugoj': {'Timisoara': 111, 'Mehadia': 70},
    'Mehadia': {'Lugoj': 70, 'Drobeta': 75},
    'Drobeta': {'Mehadia': 75, 'Craiova': 120},
    'Craiova': {'Drobeta': 120, 'Rimnicu Vilcea': 146, 'Pitesti': 138},
    'Rimnicu Vilcea': {'Sibiu': 80, 'Craiova': 146, 'Pitesti': 97},
    'Fagaras': {'Sibiu': 99, 'Bucharest': 211},
    'Pitesti': {'Rimnicu Vilcea': 97, 'Craiova': 138, 'Bucharest': 101},
    'Bucharest': {'Fagaras': 211, 'Pitesti': 101, 'Giurgiu': 90, 'Urziceni': 85},
    'Giurgiu': {'Bucharest': 90},
    'Urziceni': {'Bucharest': 85, 'Hirsova': 98, 'Vaslui': 142},
    'Hirsova': {'Urziceni': 98, 'Eforie': 86},
    'Eforie': {'Hirsova': 86},
    'Vaslui': {'Urziceni': 142, 'Iasi': 92},
    'Iasi': {'Vaslui': 92, 'Neamt': 87},
    'Neamt': {'Iasi': 87}
}

heuristics = {
    'Arad': 366, 'Bucharest': 0, 'Craiova': 160, 'Drobeta': 242, 'Eforie': 161, 'Fagaras': 176,
    'Giurgiu': 77, 'Hirsova': 151, 'Iasi': 226, 'Lugoj': 244, 'Mehadia': 241, 'Neamt': 234,
    'Oradea': 380, 'Pitesti': 100, 'Rimnicu Vilcea': 193, 'Sibiu': 253, 'Timisoara': 329,
    'Urziceni': 80, 'Vaslui': 199, 'Zerind': 374
}


def path_cost(path):
    return sum(romania_map[path[i]][path[i + 1]] for i in range(len(path) - 1))


# --- Search Algorithms ---
def bfs(start, goal):
    queue = deque([[start]])
    visited, expanded = set(), 0
    while queue:
        path = queue.popleft()
        node = path[-1]
        if node not in visited:
            expanded += 1
            if node == goal:
                return path, path_cost(path), expanded
            for neighbor in romania_map.get(node, {}):
                queue.append(path + [neighbor])
            visited.add(node)
    return None, None, expanded


def dfs(start, goal):
    stack = [[start]]
    visited, expanded = set(), 0
    while stack:
        path = stack.pop()
        node = path[-1]
        if node not in visited:
            expanded += 1
            if node == goal:
                return path, path_cost(path), expanded
            for neighbor in romania_map.get(node, {}):
                stack.append(path + [neighbor])
            visited.add(node)
    return None, None, expanded


def ucs(start, goal):
    pq = PriorityQueue()
    pq.put((0, [start]))
    visited, expanded = set(), 0
    while not pq.empty():
        cost, path = pq.get()
        node = path[-1]
        if node not in visited:
            expanded += 1
            if node == goal:
                return path, cost, expanded
            visited.add(node)
            for neighbor, c in romania_map[node].items():
                pq.put((cost + c, path + [neighbor]))
    return None, None, expanded


def a_star(start, goal):
    pq = PriorityQueue()
    pq.put((heuristics[start], 0, [start]))
    visited, expanded = set(), 0
    while not pq.empty():
        est_total, cost, path = pq.get()
        node = path[-1]
        if node not in visited:
            expanded += 1
            if node == goal:
                return path, cost, expanded
            visited.add(node)
            for neighbor, c in romania_map[node].items():
                total_cost = cost + c
                est = total_cost + heuristics[neighbor]
                pq.put((est, total_cost, path + [neighbor]))
    return None, None, expanded


def greedy(start, goal):
    pq = PriorityQueue()
    pq.put((heuristics[start], [start]))
    visited, expanded = set(), 0
    while not pq.empty():
        _, path = pq.get()
        node = path[-1]
        if node not in visited:
            expanded += 1
            if node == goal:
                return path, path_cost(path), expanded
            visited.add(node)
            for neighbor in romania_map[node]:
                pq.put((heuristics[neighbor], path + [neighbor]))
    return None, None, expanded


# ---------------- Tkinter UI ---------------- #
class RomaniaPlanner:
    def __init__(self, root):
        self.root = root
        self.root.title("🗺️ Romania Route Planner")
        self.root.configure(bg="#f3f2f1")

        # --- Title ---
        tk.Label(root, text="Romania Route Planner", font=("Segoe UI", 20, "bold"),
                 bg="#f3f2f1", fg="#333").pack(pady=10)

        # --- Inputs ---
        frame = tk.Frame(root, bg="#f3f2f1")
        frame.pack(pady=5)

        cities = sorted(romania_map.keys())
        self.start_city = ttk.Combobox(frame, values=cities, state="readonly", width=15)
        self.goal_city = ttk.Combobox(frame, values=cities, state="readonly", width=15)
        self.algo_choice = ttk.Combobox(frame, values=["BFS", "DFS", "UCS", "A*", "Greedy"],
                                        state="readonly", width=15)

        tk.Label(frame, text="Start:", bg="#f3f2f1").grid(row=0, column=0, padx=5)
        self.start_city.grid(row=0, column=1, padx=5)
        tk.Label(frame, text="Goal:", bg="#f3f2f1").grid(row=0, column=2, padx=5)
        self.goal_city.grid(row=0, column=3, padx=5)
        tk.Label(frame, text="Algorithm:", bg="#f3f2f1").grid(row=0, column=4, padx=5)
        self.algo_choice.grid(row=0, column=5, padx=5)

        ttk.Button(frame, text="Find Path 🧭", command=self.run_search).grid(row=0, column=6, padx=10)
        ttk.Button(frame, text="Reset 🔄", command=self.reset).grid(row=0, column=7, padx=5)
        ttk.Button(frame, text="Exit ❌", command=root.destroy).grid(row=0, column=8, padx=5)

        # --- Output ---
        self.output = tk.Text(root, height=10, width=90, wrap="word", font=("Consolas", 11),
                              bg="#ffffff", relief="flat", padx=10, pady=10)
        self.output.pack(pady=10)
        self.output.insert("end", "💡 Select start, goal, and algorithm, then click 'Find Path 🧭'.")

    # --- Core Functionality ---
    def run_search(self):
        start = self.start_city.get()
        goal = self.goal_city.get()
        algo = self.algo_choice.get()

        if not start or not goal or not algo:
            messagebox.showwarning("Missing Data", "Please select start, goal, and algorithm.")
            return

        self.output.delete(1.0, "end")
        self.output.insert("end", f"🔍 Running {algo} from {start} → {goal}\n\n")

        func_map = {
            "BFS": bfs,
            "DFS": dfs,
            "UCS": ucs,
            "A*": a_star,
            "Greedy": greedy
        }

        path, cost, expanded = func_map[algo](start, goal)

        if path:
            self.output.insert("end", f"✅ Path Found:\n{' → '.join(path)}\n\n")
            self.output.insert("end", f"💰 Total Cost: {cost}\n")
            self.output.insert("end", f"📈 Nodes Expanded: {expanded}\n")
        else:
            self.output.insert("end", "❌ No Path Found!\n")
            self.output.insert("end", f"📈 Nodes Expanded: {expanded}\n")

    def reset(self):
        self.start_city.set("")
        self.goal_city.set("")
        self.algo_choice.set("")
        self.output.delete(1.0, "end")
        self.output.insert("end", "💡 Select start, goal, and algorithm, then click 'Find Path 🧭'.")


# ---------------- Main ---------------- #
if __name__ == "__main__":
    root = tk.Tk()
    app = RomaniaPlanner(root)
    root.mainloop()
