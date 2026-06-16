import tkinter as tk
import networkx as nx
from tkinter import messagebox
from collections import deque
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg
import matplotlib.pyplot as plt

root = tk.Tk()
root.title("Distribusi Air PDAM")
root.geometry("1300x750")
root.configure(bg="#EAF6FF")

edges = []
flow_labels = {}

header = tk.Frame(root, bg="#1976D2", height=70)
header.pack(fill="x")

tk.Label(
    header,
    text="SISTEM DISTRIBUSI AIR PDAM",
    bg="#1976D2",
    fg="white",
    font=("Segoe UI", 20, "bold")
).pack(pady=15)

main = tk.Frame(root, bg="#EAF6FF")
main.pack(fill="both", expand=True)

left = tk.Frame(main, bg="white", width=350)
left.pack(side="left", fill="y", padx=10, pady=10)

tk.Label(
    left,
    text="Input Jaringan Pipa",
    bg="white",
    font=("Segoe UI", 14, "bold")
).pack(pady=10)

tk.Label(left, text="Format:\nS A 5", bg="white").pack()

input_text = tk.Text(left, height=20, width=30)
input_text.pack(padx=10, pady=10)

input_text.insert(
    tk.END,
    """S A 5
S B 4
A C 3
A D 4
B D 6
C T 2
D T 6"""
)

right = tk.Frame(main, bg="white")
right.pack(side="right", fill="both", expand=True, padx=10, pady=10)

fig = plt.Figure(figsize=(8, 6))
ax = fig.add_subplot(111)

canvas = FigureCanvasTkAgg(fig, master=right)
canvas.get_tk_widget().pack(fill="both", expand=True)

positions = {
    "S": (0, 0),
    "A": (2, 1),
    "B": (2, -1),
    "C": (4, 1),
    "D": (4, -1),
    "T": (6, 0)
}


#Algoritma Ferdfulkerson
def bfs(residual, source, sink, parent):
    visited = {source}
    queue = deque([source])

    while queue:
        u = queue.popleft()

        for v in residual[u]:
            if v not in visited and residual[u][v] > 0:
                visited.add(v)
                parent[v] = u
                queue.append(v)

    return sink in visited

def ford_fulkerson(edge_list, source="S", sink="T"):
    residual = {}

    for u, v, cap in edge_list:
        residual.setdefault(u, {})
        residual.setdefault(v, {})

        residual[u][v] = cap
        residual[v].setdefault(u, 0)

    original = {(u, v): cap for u, v, cap in edge_list}

    parent = {}
    max_flow = 0

    while bfs(residual, source, sink, parent):

        path_flow = float("inf")
        s = sink

        while s != source:
            path_flow = min(path_flow, residual[parent[s]][s])
            s = parent[s]

        max_flow += path_flow

        v = sink
        while v != source:
            u = parent[v]
            residual[u][v] -= path_flow
            residual[v][u] += path_flow
            v = parent[v]

    flows = {}

    for (u, v), cap in original.items():
        flows[(u, v)] = cap - residual[u][v]

    return max_flow, flows
    #ampe sini

def draw_graph():
    ax.clear()

    G = nx.DiGraph()

    for u, v, c in edges:
        G.add_edge(u, v, capacity=c)

    nx.draw_networkx_nodes(
        G, positions,
        node_color="#64B5F6",
        node_size=3000,
        ax=ax
    )

    nx.draw_networkx_labels(
        G, positions,
        font_size=12,
        font_weight="bold",
        ax=ax
    )

    nx.draw_networkx_edges(
        G, positions,
        edge_color="#1976D2",
        width=2.5,
        arrows=True,
        arrowsize=25,
        ax=ax
    )

    labels = {}

    for u, v, c in edges:
        flow = flow_labels.get((u, v), 0)
        labels[(u, v)] = f"{flow}/{c}"

    nx.draw_networkx_edge_labels(
        G,
        positions,
        edge_labels=labels,
        font_color="red",
        ax=ax
    )

    ax.set_title("Visualisasi Pendistribusian Air", fontsize=15, fontweight="bold")
    ax.axis("off")
    canvas.draw()

def generate_graph():
    global edges, flow_labels

    edges = []
    flow_labels = {}

    data = input_text.get("1.0", tk.END).strip().split("\n")

    try:
        for line in data:
            u, v, c = line.split()
            edges.append((u, v, int(c)))

        result_label.config(text="Maximum Flow : 0")
        draw_graph()

    except Exception:
        messagebox.showerror(
            "Error",
            "Format salah!\nContoh:\nS A 5"
        )

def calculate_maxflow():
    global flow_labels

    if not edges:
        return

    max_flow, flow_labels = ford_fulkerson(edges)

    result_label.config(
        text=f"Maximum Flow : {max_flow}"
    )

    draw_graph()

btn_frame = tk.Frame(left, bg="white")
btn_frame.pack(fill="x")

tk.Button(
    btn_frame,
    text="Buat Graph Pipa Air",
    bg="#4CAF50",
    fg="white",
    font=("Segoe UI", 11, "bold"),
    command=generate_graph
).pack(fill="x", padx=10, pady=5)

tk.Button(
    btn_frame,
    text="Hitung Maximum Flow",
    bg="#1976D2",
    fg="white",
    font=("Segoe UI", 11, "bold"),
    command=calculate_maxflow
).pack(fill="x", padx=10, pady=5)

result_label = tk.Label(
    left,
    text="Maximum Flow : 0",
    bg="white",
    fg="blue",
    font=("Segoe UI", 12, "bold")
)
result_label.pack(pady=10)

generate_graph()
root.mainloop()
