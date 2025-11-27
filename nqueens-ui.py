import tkinter as tk
from tkinter import messagebox, ttk

# ---------------- N-Queens Logic ---------------- #
def is_safe(board, row, col, n):
    for i in range(col):
        if board[row][i] == 1:
            return False
    for i, j in zip(range(row, -1, -1), range(col, -1, -1)):
        if board[i][j] == 1:
            return False
    for i, j in zip(range(row, n), range(col, -1, -1)):
        if board[i][j] == 1:
            return False
    return True


def solve_nqueens_util(board, col, n, solutions):
    if col >= n:
        solutions.append([row[:] for row in board])
        return
    for i in range(n):
        if is_safe(board, i, col, n):
            board[i][col] = 1
            solve_nqueens_util(board, col + 1, n, solutions)
            board[i][col] = 0


def solve_nqueens(n):
    board = [[0] * n for _ in range(n)]
    solutions = []
    solve_nqueens_util(board, 0, n, solutions)
    return solutions


# ---------------- Tkinter UI ---------------- #
class NQueensApp:
    def __init__(self, root):
        self.root = root
        self.root.title("♛ N Queens Visualizer ♛")
        self.root.configure(bg="#f3f2f1")

        self.solutions = []
        self.current_index = 0

        # Title
        tk.Label(
            root, text="N Queens Visualizer",
            font=("Segoe UI", 20, "bold"), bg="#f3f2f1", fg="#333"
        ).pack(pady=(10, 5))

        # Input section
        input_frame = tk.Frame(root, bg="#f3f2f1")
        input_frame.pack(pady=5)

        tk.Label(input_frame, text="Enter N:", font=("Segoe UI", 12), bg="#f3f2f1")\
            .grid(row=0, column=0, padx=5)
        self.entry = ttk.Entry(input_frame, width=8)
        self.entry.grid(row=0, column=1, padx=5)

        ttk.Button(input_frame, text="Solve ♟️", command=self.on_solve)\
            .grid(row=0, column=2, padx=5)
        ttk.Button(input_frame, text="Reset 🔄", command=self.reset_board)\
            .grid(row=0, column=3, padx=5)

        # Board and navigation
        self.board_frame = tk.Frame(root, bg="#f3f2f1")
        self.board_frame.pack(pady=10)

        nav_frame = tk.Frame(root, bg="#f3f2f1")
        nav_frame.pack(pady=5)

        self.prev_btn = ttk.Button(nav_frame, text="⬅️ Previous", command=self.prev_solution)
        self.prev_btn.grid(row=0, column=0, padx=5)
        self.next_btn = ttk.Button(nav_frame, text="Next ➡️", command=self.next_solution)
        self.next_btn.grid(row=0, column=1, padx=5)

        self.status_label = tk.Label(root, text="", font=("Segoe UI", 11),
                                     bg="#f3f2f1", fg="#444")
        self.status_label.pack(pady=5)

    # ---------------- Draw the Board ---------------- #
    def draw_board(self, solution):
        for widget in self.board_frame.winfo_children():
            widget.destroy()

        n = len(solution)
        if n == 0:
            return

        cell_size = min(500 // n, 70)
        for i in range(n):
            for j in range(n):
                color = "#eeeed2" if (i + j) % 2 == 0 else "#769656"
                cell = tk.Frame(self.board_frame, width=cell_size, height=cell_size, bg=color)
                cell.grid(row=i, column=j)
                if solution[i][j] == 1:
                    queen = tk.Label(
                        cell, text="👑", bg=color,
                        font=("Segoe UI Emoji", int(cell_size / 1.8))
                    )
                    queen.pack(expand=True)

        self.status_label.config(
            text=f"Showing Solution {self.current_index + 1} of {len(self.solutions)}"
        )

    # ---------------- Button Actions ---------------- #
    def on_solve(self):
        try:
            n = int(self.entry.get())
            if n <= 0:
                messagebox.showerror("Invalid Input", "Please enter a positive number.")
                return
        except ValueError:
            messagebox.showerror("Invalid Input", "Please enter a valid number.")
            return

        self.solutions = solve_nqueens(n)
        self.current_index = 0

        if not self.solutions:
            messagebox.showinfo("Result", f"No valid queen placement possible for N = {n}.")
            self.status_label.config(text=f"No solutions found for N = {n}")
            for widget in self.board_frame.winfo_children():
                widget.destroy()
            return

        self.draw_board(self.solutions[self.current_index])

    def reset_board(self):
        for widget in self.board_frame.winfo_children():
            widget.destroy()
        self.status_label.config(text="")
        self.entry.delete(0, tk.END)
        self.solutions = []
        self.current_index = 0

    def next_solution(self):
        if self.solutions:
            self.current_index = (self.current_index + 1) % len(self.solutions)
            self.draw_board(self.solutions[self.current_index])

    def prev_solution(self):
        if self.solutions:
            self.current_index = (self.current_index - 1) % len(self.solutions)
            self.draw_board(self.solutions[self.current_index])


# ---------------- Run App ---------------- #
if __name__ == "__main__":
    root = tk.Tk()
    app = NQueensApp(root)
    root.mainloop()
