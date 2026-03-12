import random
from collections import deque

class Maze:
    def __init__(self, width, height):
        self.width = width
        self.height = height
        self.grid = [[1 for _ in range(width)] for _ in range(height)]
        self.start = (1, 1)
        self.end = (height - 2, width - 2)
    
    def generate(self, algorithm="dfs"):
        self.grid = [[1 for _ in range(self.width)] for _ in range(self.height)]
        
        if algorithm == "dfs":
            stack = [(1, 1)]
            self.grid[1][1] = 0
            
            while stack:
                row, col = stack[-1]
                neighbors = []
                
                for dr, dc in [(-2, 0), (2, 0), (0, -2), (0, 2)]:
                    nr, nc = row + dr, col + dc
                    if 1 <= nr < self.height - 1 and 1 <= nc < self.width - 1:
                        if self.grid[nr][nc] == 1:
                            neighbors.append((nr, nc, row + dr // 2, col + dc // 2))
                
                if neighbors:
                    nr, nc, mr, mc = random.choice(neighbors)
                    self.grid[nr][nc] = 0
                    self.grid[mr][mc] = 0
                    stack.append((nr, nc))
                else:
                    stack.pop()
        
        elif algorithm == "prim":
            self.grid[1][1] = 0
            walls = [(1, 2), (2, 1)]
            
            while walls:
                wall = random.choice(walls)
                walls.remove(wall)
                row, col = wall
                
                if not (1 <= row < self.height - 1 and 1 <= col < self.width - 1):
                    continue
                
                neighbors = []
                for dr, dc in [(-1, 0), (1, 0), (0, -1), (0, 1)]:
                    nr, nc = row + dr, col + dc
                    if 1 <= nr < self.height - 1 and 1 <= nc < self.width - 1:
                        if self.grid[nr][nc] == 0:
                            neighbors.append((nr, nc))
                
                if len(neighbors) == 1:
                    self.grid[row][col] = 0
                    for dr, dc in [(-1, 0), (1, 0), (0, -1), (0, 1)]:
                        nr, nc = row + dr, col + dc
                        if 1 <= nr < self.height - 1 and 1 <= nc < self.width - 1:
                            if self.grid[nr][nc] == 1 and (nr, nc) not in walls:
                                walls.append((nr, nc))
        
        self.grid[self.start[0]][self.start[1]] = 0
        self.grid[self.end[0]][self.end[1]] = 0
    
    def solve(self, algorithm="bfs"):
        if algorithm == "bfs":
            queue = deque([(self.start, [self.start])])
            visited = {self.start}
            
            while queue:
                (row, col), path = queue.popleft()
                if (row, col) == self.end:
                    return path
                
                for dr, dc in [(-1, 0), (1, 0), (0, -1), (0, 1)]:
                    nr, nc = row + dr, col + dc
                    if 0 <= nr < self.height and 0 <= nc < self.width:
                        if self.grid[nr][nc] == 0 and (nr, nc) not in visited:
                            visited.add((nr, nc))
                            queue.append(((nr, nc), path + [(nr, nc)]))
        
        elif algorithm == "dfs":
            stack = [(self.start, [self.start])]
            visited = {self.start}
            
            while stack:
                (row, col), path = stack.pop()
                if (row, col) == self.end:
                    return path
                
                for dr, dc in [(-1, 0), (1, 0), (0, -1), (0, 1)]:
                    nr, nc = row + dr, col + dc
                    if 0 <= nr < self.height and 0 <= nc < self.width:
                        if self.grid[nr][nc] == 0 and (nr, nc) not in visited:
                            visited.add((nr, nc))
                            stack.append(((nr, nc), path + [(nr, nc)]))
        
        elif algorithm == "astar":
            def heuristic(pos):
                return abs(pos[0] - self.end[0]) + abs(pos[1] - self.end[1])
            
            open_set = [(heuristic(self.start), 0, self.start, [self.start])]
            visited = {self.start}
            
            while open_set:
                open_set.sort()
                _, cost, (row, col), path = open_set.pop(0)
                if (row, col) == self.end:
                    return path
                
                for dr, dc in [(-1, 0), (1, 0), (0, -1), (0, 1)]:
                    nr, nc = row + dr, col + dc
                    if 0 <= nr < self.height and 0 <= nc < self.width:
                        if self.grid[nr][nc] == 0 and (nr, nc) not in visited:
                            visited.add((nr, nc))
                            new_cost = cost + 1
                            f_score = new_cost + heuristic((nr, nc))
                            open_set.append((f_score, new_cost, (nr, nc), path + [(nr, nc)]))
        
        return []
    
    def display(self, path=None):
        path_set = set(path) if path else set()
        for row in range(self.height):
            line = ""
            for col in range(self.width):
                if (row, col) == self.start:
                    line += "S "
                elif (row, col) == self.end:
                    line += "E "
                elif (row, col) in path_set:
                    line += "· "
                elif self.grid[row][col] == 1:
                    line += "█ "
                else:
                    line += "  "
            print(line)

def demo():
    print("="*50)
    print("MAZE GENERATOR & SOLVER")
    print("="*50 + "\n")
    
    width, height = 21, 13
    
    print("1. DFS Generation + BFS Solving:")
    print("-" * 50)
    maze = Maze(width, height)
    maze.generate("dfs")
    path = maze.solve("bfs")
    maze.display(path)
    print(f"Path length: {len(path)}\n")
    
    print("2. Prim's Generation + A* Solving:")
    print("-" * 50)
    maze = Maze(width, height)
    maze.generate("prim")
    path = maze.solve("astar")
    maze.display(path)
    print(f"Path length: {len(path)}\n")
    
    print("3. Algorithm Comparison:")
    print("-" * 50)
    maze = Maze(width, height)
    maze.generate("dfs")
    
    for algo in ["bfs", "dfs", "astar"]:
        path = maze.solve(algo)
        print(f"{algo.upper()}: {len(path)} steps")
    print("\n" + "="*50)

def interactive():
    print("\n" + "="*50)
    print("INTERACTIVE MAZE SOLVER")
    print("="*50)
    print("\nCommands:")
    print("  gen <dfs|prim> [w] [h]  - Generate maze")
    print("  solve <bfs|dfs|astar>   - Solve maze")
    print("  show                    - Display maze")
    print("  demo                    - Run demo")
    print("  exit                    - Quit")
    print("\n" + "="*50 + "\n")
    
    maze = None
    path = None
    
    while True:
        try:
            cmd = input(">>> ").strip().split()
            if not cmd:
                continue
            
            if cmd[0] == "exit":
                break
            
            elif cmd[0] == "gen" and len(cmd) >= 2:
                w = int(cmd[2]) if len(cmd) > 2 else 21
                h = int(cmd[3]) if len(cmd) > 3 else 13
                w = w + 1 if w % 2 == 0 else w
                h = h + 1 if h % 2 == 0 else h
                
                maze = Maze(w, h)
                if cmd[1] in ["dfs", "prim"]:
                    maze.generate(cmd[1])
                    print(f"✓ Generated {w}x{h} maze using {cmd[1].upper()}")
                    path = None
                else:
                    print("Use 'dfs' or 'prim'")
                    maze = None
            
            elif cmd[0] == "solve" and len(cmd) == 2:
                if not maze:
                    print("Generate a maze first!")
                elif cmd[1] in ["bfs", "dfs", "astar"]:
                    path = maze.solve(cmd[1])
                    print(f"✓ Solved using {cmd[1].upper()} - {len(path)} steps")
                else:
                    print("Use 'bfs', 'dfs', or 'astar'")
            
            elif cmd[0] == "show":
                if maze:
                    maze.display(path)
                else:
                    print("Generate a maze first!")
            
            elif cmd[0] == "demo":
                demo()
            
            else:
                print("Invalid command")
        
        except (KeyboardInterrupt, EOFError):
            break
        except Exception as e:
            print(f"Error: {e}")
    
    print("\nGoodbye!")

if __name__ == "__main__":
    print("\nMaze Solver & Generator")
    print("1. Demo")
    print("2. Interactive")
    print("3. Exit")
    
    while True:
        try:
            choice = input("\nChoice (1-3): ").strip()
            
            if choice == "1":
                demo()
            elif choice == "2":
                interactive()
            elif choice == "3":
                print("\nGoodbye!")
                break
            else:
                print("Invalid choice")
        
        except (KeyboardInterrupt, EOFError):
            print("\nGoodbye!")
            break
