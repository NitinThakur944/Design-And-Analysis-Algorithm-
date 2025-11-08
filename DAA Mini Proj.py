import tkinter as tk
from tkinter import ttk, messagebox
import random, time, heapq
from concurrent.futures import ThreadPoolExecutor
import matplotlib.pyplot as plt

# ---------------- Utility Functions ----------------
def generate_random_list(n, lower=1, upper=1000):
    return [random.randint(lower, upper) for _ in range(n)]

# ---------------- Algorithms ----------------
def quick_sort(arr):
    if len(arr) <= 1:
        return arr
    pivot = arr[0]
    lesser = [x for x in arr[1:] if x <= pivot]
    greater = [x for x in arr[1:] if x > pivot]
    return quick_sort(lesser) + [pivot] + quick_sort(greater)

def merge(left, right):
    result = []
    i = j = 0
    while i < len(left) and j < len(right):
        if left[i] <= right[j]:
            result.append(left[i])
            i += 1
        else:
            result.append(right[j])
            j += 1
    result += left[i:]
    result += right[j:]
    return result

def merge_sort(arr):
    if len(arr) <= 1:
        return arr
    mid = len(arr)//2
    left = merge_sort(arr[:mid])
    right = merge_sort(arr[mid:])
    return merge(left, right)

def parallel_merge_sort(arr):
    if len(arr) <= 1000:
        return merge_sort(arr)
    mid = len(arr)//2
    with ThreadPoolExecutor() as executor:
        left_future = executor.submit(parallel_merge_sort, arr[:mid])
        right_future = executor.submit(parallel_merge_sort, arr[mid:])
        left = left_future.result()
        right = right_future.result()
    return merge(left, right)

class DisjointSet:
    def __init__(self, n):
        self.parent = [i for i in range(n)]
    def find(self, u):
        if self.parent[u] != u:
            self.parent[u] = self.find(self.parent[u])
        return self.parent[u]
    def union(self, u, v):
        self.parent[self.find(u)] = self.find(v)

def kruskal(n, edges):
    ds = DisjointSet(n)
    edges.sort(key=lambda x: x[2])
    mst = []
    cost = 0
    for u, v, w in edges:
        if ds.find(u) != ds.find(v):
            ds.union(u, v)
            mst.append((u, v, w))
            cost += w
    return mst, cost

def dijkstra(graph, start):
    pq = [(0, start)]
    dist = {v: float('inf') for v in graph}
    dist[start] = 0
    while pq:
        d, u = heapq.heappop(pq)
        if d > dist[u]:
            continue
        for v, w in graph[u]:
            if dist[v] > d + w:
                dist[v] = d + w
                heapq.heappush(pq, (dist[v], v))
    return dist

def knapsack(weights, values, capacity):
    n = len(weights)
    dp = [[0]*(capacity+1) for _ in range(n+1)]
    for i in range(1, n+1):
        for w in range(capacity+1):
            if weights[i-1] <= w:
                dp[i][w] = max(values[i-1] + dp[i-1][w-weights[i-1]], dp[i-1][w])
            else:
                dp[i][w] = dp[i-1][w]
    return dp[n][capacity]

def warshall(adj_matrix):
    n = len(adj_matrix)
    reach = [row[:] for row in adj_matrix]
    for k in range(n):
        for i in range(n):
            for j in range(n):
                reach[i][j] = reach[i][j] or (reach[i][k] and reach[k][j])
    return reach

def subset_sum(arr, target):
    n = len(arr)
    result = []
    def backtrack(i, current, total):
        if total == target:
            result.append(current[:])
            return
        if i >= n or total > target:
            return
        current.append(arr[i])
        backtrack(i+1, current, total+arr[i])
        current.pop()
        backtrack(i+1, current, total)
    backtrack(0, [], 0)
    return result

# ---------------- Modern GUI Class ----------------
class DAAGUI:
    def __init__(self, root):
        self.root = root
        self.root.title("🌈 DAA Mini Project - Algorithm Visualizer")
        self.root.geometry("950x700")
        self.root.configure(bg="#e9f0f7")

        # Gradient Header
        header = tk.Canvas(root, height=70, bg="#4a7abc", highlightthickness=0)
        header.pack(fill=tk.X)
        header.create_text(475, 35, text="Design & Analysis of Algorithms", font=("Helvetica", 22, "bold"), fill="white")

        # Frame for Inputs
        frame = tk.Frame(root, bg="#e9f0f7")
        frame.pack(pady=20)

        ttk.Label(frame, text="Select Algorithm:", font=("Arial", 12, "bold"), background="#e9f0f7").grid(row=0, column=0, padx=10, pady=8)
        self.algo_var = tk.StringVar()
        algo_list = [
            "Quick Sort", "Parallel Merge Sort", "Kruskal’s MST", "Dijkstra’s Shortest Path",
            "0/1 Knapsack", "Warshall’s Transitive Closure", "Subset Sum Problem"
        ]
        self.algo_menu = ttk.Combobox(frame, textvariable=self.algo_var, values=algo_list, width=40, font=("Arial", 11))
        self.algo_menu.grid(row=0, column=1, padx=10, pady=8)

        ttk.Label(frame, text="Input Data (comma-separated):", font=("Arial", 12, "bold"), background="#e9f0f7").grid(row=1, column=0, padx=10, pady=8)
        self.input_entry = ttk.Entry(frame, width=45, font=("Arial", 11))
        self.input_entry.grid(row=1, column=1, padx=10, pady=8)

        ttk.Label(frame, text="Extra Parameter (capacity/target):", font=("Arial", 12, "bold"), background="#e9f0f7").grid(row=2, column=0, padx=10, pady=8)
        self.extra_entry = ttk.Entry(frame, width=45, font=("Arial", 11))
        self.extra_entry.grid(row=2, column=1, padx=10, pady=8)

        # Button Frame
        btn_frame = tk.Frame(root, bg="#e9f0f7")
        btn_frame.pack(pady=15)

        style = ttk.Style()
        style.configure("TButton", font=("Arial", 11, "bold"), padding=6)
        style.map("TButton",
                  background=[('active', '#4a7abc')],
                  foreground=[('active', 'white')])

        ttk.Button(btn_frame, text="▶ Run Algorithm", command=self.run_algorithm).grid(row=0, column=0, padx=15)
        ttk.Button(btn_frame, text="🎲 Generate Random Data", command=self.generate_data).grid(row=0, column=1, padx=15)
        ttk.Button(btn_frame, text="🧹 Clear Output", command=lambda: self.output_box.delete(1.0, tk.END)).grid(row=0, column=2, padx=15)

        # Output Box with Scrollbar
        output_frame = tk.Frame(root, bg="#e9f0f7")
        output_frame.pack(pady=10)
        scrollbar = tk.Scrollbar(output_frame)
        scrollbar.pack(side=tk.RIGHT, fill=tk.Y)

        self.output_box = tk.Text(output_frame, height=22, width=110, font=("Consolas", 10), bg="#fdfdfd", fg="#333", relief=tk.RIDGE, yscrollcommand=scrollbar.set, wrap="word")
        self.output_box.pack(padx=10, pady=10)
        scrollbar.config(command=self.output_box.yview)

        # Footer
        footer = tk.Label(root, text="Developed for DAA Mini Project | © 2025", bg="#4a7abc", fg="white", font=("Arial", 10))
        footer.pack(fill=tk.X, side=tk.BOTTOM)

    # ---------------- Functionalities ----------------
    def generate_data(self):
        n = 10
        data = generate_random_list(n)
        self.input_entry.delete(0, tk.END)
        self.input_entry.insert(0, ",".join(map(str, data)))

    def run_algorithm(self):
        algo = self.algo_var.get()
        raw_data = self.input_entry.get().strip()
        extra = self.extra_entry.get().strip()
        self.output_box.delete(1.0, tk.END)

        if not algo:
            messagebox.showwarning("Warning", "Please select an algorithm!")
            return

        try:
            if raw_data:
                data = list(map(int, raw_data.split(',')))
            else:
                data = generate_random_list(10)

            start_time = time.time()

            if algo == "Quick Sort":
                sorted_data = quick_sort(data)
                end_time = time.time()
                self.show_output(f"Quick Sorted Data:\n{sorted_data}", start_time, end_time)

            elif algo == "Parallel Merge Sort":
                sorted_data = parallel_merge_sort(data)
                end_time = time.time()
                self.show_output(f"Parallel Merge Sorted Data:\n{sorted_data}", start_time, end_time)

            elif algo == "Kruskal’s MST":
                edges = [(0,1,10),(0,2,6),(0,3,5),(1,3,15),(2,3,4)]
                mst, cost = kruskal(5, edges)
                end_time = time.time()
                self.show_output(f"MST Edges: {mst}\nTotal Cost: {cost}", start_time, end_time)

            elif algo == "Dijkstra’s Shortest Path":
                graph = {0:[(1,4),(2,1)],1:[(3,1)],2:[(1,2),(3,5)],3:[]}
                dist = dijkstra(graph, 0)
                end_time = time.time()
                self.show_output(f"Shortest distances from Node 0:\n{dist}", start_time, end_time)

            elif algo == "0/1 Knapsack":
                weights = data
                values = [random.randint(10, 50) for _ in weights]
                cap = int(extra) if extra else 10
                result = knapsack(weights, values, cap)
                end_time = time.time()
                self.show_output(f"Weights: {weights}\nValues: {values}\nCapacity: {cap}\nMaximum Value: {result}", start_time, end_time)

            elif algo == "Warshall’s Transitive Closure":
                adj = [[1 if i==j else random.choice([0,1]) for j in range(3)] for i in range(3)]
                reach = warshall(adj)
                end_time = time.time()
                self.show_output(f"Adjacency Matrix: {adj}\nTransitive Closure:\n{reach}", start_time, end_time)

            elif algo == "Subset Sum Problem":
                target = int(extra) if extra else 10
                subsets = subset_sum(data, target)
                end_time = time.time()
                if subsets:
                    self.show_output(f"Subsets that sum to {target}:\n{subsets}", start_time, end_time)
                else:
                    self.show_output("No subset found!", start_time, end_time)

        except Exception as e:
            messagebox.showerror("Error", str(e))

    def show_output(self, text, start, end):
        self.output_box.insert(tk.END, f"{text}\n\nExecution Time: {end - start:.6f} seconds\n")
        self.output_box.see(tk.END)

# ---------------- Run App ----------------
if __name__ == "__main__":
    root = tk.Tk()
    app = DAAGUI(root)
    root.mainloop()

