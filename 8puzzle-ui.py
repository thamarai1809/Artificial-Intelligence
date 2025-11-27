import tkinter as tk
import random
from tkinter import messagebox

root = tk.Tk()
root.title("8 Puzzle Game - Controlled Moves")
root.resizable(False, False)

# --- GLOBAL VARIABLES ---
tiles = list(range(1, 9)) + [0]
buttons = []
moves = 0

colors = {
    0: "lightgray", 1: "#FFADAD", 2: "#FFD6A5", 3: "#FDFFB6",
    4: "#CAFFBF", 5: "#9BF6FF", 6: "#A0C4FF", 7: "#BDB2FF", 8: "#FFC6FF"
}

def draw_board():
    """Draws 3x3 grid of tiles"""
    for i in range(3):
        for j in range(3):
            num = tiles[i*3 + j]
            text = str(num) if num != 0 else ""
            b = tk.Label(root, text=text, width=6, height=3,
                         font=("Arial", 20, "bold"),
                         bg=colors[num], relief="raised", borderwidth=3)
            b.grid(row=i+1, column=j, padx=3, pady=3)
            buttons.append(b)

def update_board():
    """Update display"""
    for i in range(9):
        num = tiles[i]
        text = str(num) if num != 0 else ""
        buttons[i].config(text=text, bg=colors[num])

def find_blank():
    return tiles.index(0)

def move(direction):
    """Moves blank tile in given direction (if possible)"""
    global moves
    blank = find_blank()
    row, col = divmod(blank, 3)

    target = None
    if direction == "up" and row < 2:
        target = blank + 3
    elif direction == "down" and row > 0:
        target = blank - 3
    elif direction == "left" and col < 2:
        target = blank + 1
    elif direction == "right" and col > 0:
        target = blank - 1

    if target is not None:
        tiles[blank], tiles[target] = tiles[target], tiles[blank]
        moves += 1
        move_label.config(text=f"Moves: {moves}")
        update_board()
        if check_win():
            messagebox.showinfo("Congrats!", f"You solved it in {moves} moves!")

def check_win():
    return tiles == [1,2,3,4,5,6,7,8,0]

def is_solvable(puzzle):
    inv = 0
    arr = [x for x in puzzle if x != 0]
    for i in range(len(arr)):
        for j in range(i+1, len(arr)):
            if arr[i] > arr[j]:
                inv += 1
    return inv % 2 == 0

def shuffle():
    global moves
    moves = 0
    move_label.config(text=f"Moves: {moves}")
    while True:
        random.shuffle(tiles)
        if is_solvable(tiles) and not check_win():
            break
    update_board()

def restart():
    global tiles, moves
    tiles = [1,2,3,4,5,6,7,8,0]
    moves = 0
    move_label.config(text=f"Moves: {moves}")
    update_board()

# --- UI ELEMENTS ---
title = tk.Label(root, text="🎮 8 Puzzle - Arrow Control", font=("Arial", 22, "bold"))
title.grid(row=0, column=0, columnspan=3, pady=10)

draw_board()

# Control buttons
frame = tk.Frame(root)
frame.grid(row=5, column=0, columnspan=3, pady=10)

tk.Button(frame, text="⬆️", width=5, font=("Arial", 14), command=lambda: move("up")).grid(row=0, column=1)
tk.Button(frame, text="⬅️", width=5, font=("Arial", 14), command=lambda: move("left")).grid(row=1, column=0)
tk.Button(frame, text="➡️", width=5, font=("Arial", 14), command=lambda: move("right")).grid(row=1, column=2)
tk.Button(frame, text="⬇️", width=5, font=("Arial", 14), command=lambda: move("down")).grid(row=2, column=1)

# Other controls
shuffle_btn = tk.Button(root, text="🔀 Shuffle", width=10, height=2, font=("Arial", 12), command=shuffle)
shuffle_btn.grid(row=6, column=0, pady=10)

restart_btn = tk.Button(root, text="♻️ Restart", width=10, height=2, font=("Arial", 12), command=restart)
restart_btn.grid(row=6, column=1, pady=10)

exit_btn = tk.Button(root, text="❌ Exit", width=10, height=2, font=("Arial", 12), command=root.destroy)
exit_btn.grid(row=6, column=2, pady=10)

move_label = tk.Label(root, text=f"Moves: {moves}", font=("Arial", 14))
move_label.grid(row=7, column=1, pady=5)

# --- Keyboard Support ---
def key_press(event):
    key = event.keysym.lower()
    if key in ["up", "down", "left", "right"]:
        move(key)

root.bind("<KeyPress>", key_press)

root.mainloop()
