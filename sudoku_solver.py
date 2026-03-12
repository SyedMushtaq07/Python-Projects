import random
import copy

class SudokuSolver:
    def __init__(self):
        self.board = [[0]*9 for _ in range(9)]
        self.original = [[0]*9 for _ in range(9)]
    
    def load_board(self, board):
        """Load a Sudoku board"""
        self.board = [row[:] for row in board]
        self.original = [row[:] for row in board]
    
    def is_valid(self, row, col, num):
        """Check if placing num at (row, col) is valid"""
        # Check row
        if num in self.board[row]:
            return False
        
        # Check column
        if num in [self.board[i][col] for i in range(9)]:
            return False
        
        # Check 3x3 box
        box_row, box_col = 3 * (row // 3), 3 * (col // 3)
        for i in range(box_row, box_row + 3):
            for j in range(box_col, box_col + 3):
                if self.board[i][j] == num:
                    return False
        
        return True
    
    def find_empty(self):
        """Find next empty cell"""
        for i in range(9):
            for j in range(9):
                if self.board[i][j] == 0:
                    return (i, j)
        return None
    
    def solve_backtracking(self):
        """Solve using backtracking algorithm"""
        empty = self.find_empty()
        if not empty:
            return True
        
        row, col = empty
        for num in range(1, 10):
            if self.is_valid(row, col, num):
                self.board[row][col] = num
                
                if self.solve_backtracking():
                    return True
                
                self.board[row][col] = 0
        
        return False
    
    def get_candidates(self, row, col):
        """Get possible candidates for a cell"""
        if self.board[row][col] != 0:
            return set()
        
        candidates = set(range(1, 10))
        
        # Remove row values
        candidates -= set(self.board[row])
        
        # Remove column values
        candidates -= set(self.board[i][col] for i in range(9))
        
        # Remove box values
        box_row, box_col = 3 * (row // 3), 3 * (col // 3)
        for i in range(box_row, box_row + 3):
            for j in range(box_col, box_col + 3):
                candidates.discard(self.board[i][j])
        
        return candidates
    
    def solve_constraint(self):
        """Solve using constraint propagation"""
        changed = True
        while changed:
            changed = False
            for i in range(9):
                for j in range(9):
                    if self.board[i][j] == 0:
                        candidates = self.get_candidates(i, j)
                        if len(candidates) == 1:
                            self.board[i][j] = candidates.pop()
                            changed = True
                        elif len(candidates) == 0:
                            return False
        
        # If not fully solved, use backtracking
        if self.find_empty():
            return self.solve_backtracking()
        return True
    
    def is_solved(self):
        """Check if board is completely solved"""
        for i in range(9):
            for j in range(9):
                if self.board[i][j] == 0:
                    return False
        return self.is_valid_board()
    
    def is_valid_board(self):
        """Check if current board state is valid"""
        # Check rows
        for row in self.board:
            nums = [n for n in row if n != 0]
            if len(nums) != len(set(nums)):
                return False
        
        # Check columns
        for col in range(9):
            nums = [self.board[row][col] for row in range(9) if self.board[row][col] != 0]
            if len(nums) != len(set(nums)):
                return False
        
        # Check boxes
        for box_row in range(0, 9, 3):
            for box_col in range(0, 9, 3):
                nums = []
                for i in range(box_row, box_row + 3):
                    for j in range(box_col, box_col + 3):
                        if self.board[i][j] != 0:
                            nums.append(self.board[i][j])
                if len(nums) != len(set(nums)):
                    return False
        
        return True
    
    def count_solutions(self, limit=2):
        """Count number of solutions (up to limit)"""
        count = [0]
        
        def backtrack():
            if count[0] >= limit:
                return
            
            empty = self.find_empty()
            if not empty:
                count[0] += 1
                return
            
            row, col = empty
            for num in range(1, 10):
                if self.is_valid(row, col, num):
                    self.board[row][col] = num
                    backtrack()
                    self.board[row][col] = 0
        
        original = [row[:] for row in self.board]
        backtrack()
        self.board = original
        return count[0]
    
    def generate_puzzle(self, difficulty="medium"):
        """Generate a Sudoku puzzle"""
        # Start with empty board
        self.board = [[0]*9 for _ in range(9)]
        
        # Fill diagonal 3x3 boxes (independent)
        for box in range(0, 9, 3):
            nums = list(range(1, 10))
            random.shuffle(nums)
            idx = 0
            for i in range(box, box + 3):
                for j in range(box, box + 3):
                    self.board[i][j] = nums[idx]
                    idx += 1
        
        # Solve to get complete board
        self.solve_backtracking()
        
        # Remove numbers based on difficulty
        cells_to_remove = {"easy": 30, "medium": 40, "hard": 50, "expert": 55}
        remove_count = cells_to_remove.get(difficulty, 40)
        
        cells = [(i, j) for i in range(9) for j in range(9)]
        random.shuffle(cells)
        
        for row, col in cells:
            if remove_count <= 0:
                break
            
            backup = self.board[row][col]
            self.board[row][col] = 0
            
            # Check if puzzle still has unique solution
            if self.count_solutions(limit=2) == 1:
                remove_count -= 1
            else:
                self.board[row][col] = backup
        
        self.original = [row[:] for row in self.board]
    
    def get_hint(self):
        """Get a hint for next move"""
        for i in range(9):
            for j in range(9):
                if self.board[i][j] == 0:
                    candidates = self.get_candidates(i, j)
                    if len(candidates) == 1:
                        return (i, j, candidates.pop())
        
        # If no obvious move, find cell with fewest candidates
        min_candidates = 10
        best_cell = None
        
        for i in range(9):
            for j in range(9):
                if self.board[i][j] == 0:
                    candidates = self.get_candidates(i, j)
                    if len(candidates) < min_candidates:
                        min_candidates = len(candidates)
                        best_cell = (i, j, candidates)
        
        if best_cell:
            return (best_cell[0], best_cell[1], list(best_cell[2]))
        return None
    
    def display(self, show_original=False):
        """Display the board"""
        board_to_show = self.original if show_original else self.board
        lines = []
        lines.append("┌───────┬───────┬───────┐")
        
        for i in range(9):
            row_str = "│ "
            for j in range(9):
                num = board_to_show[i][j]
                if num == 0:
                    row_str += ". "
                else:
                    row_str += str(num) + " "
                
                if (j + 1) % 3 == 0:
                    row_str += "│ "
            
            lines.append(row_str.rstrip())
            
            if (i + 1) % 3 == 0 and i < 8:
                lines.append("├───────┼───────┼───────┤")
        
        lines.append("└───────┴───────┴───────┘")
        return "\n".join(lines)
    
    def reset(self):
        """Reset to original puzzle"""
        self.board = [row[:] for row in self.original]

def get_sample_puzzles():
    """Get sample Sudoku puzzles"""
    easy = [
        [5,3,0,0,7,0,0,0,0],
        [6,0,0,1,9,5,0,0,0],
        [0,9,8,0,0,0,0,6,0],
        [8,0,0,0,6,0,0,0,3],
        [4,0,0,8,0,3,0,0,1],
        [7,0,0,0,2,0,0,0,6],
        [0,6,0,0,0,0,2,8,0],
        [0,0,0,4,1,9,0,0,5],
        [0,0,0,0,8,0,0,7,9]
    ]
    
    medium = [
        [0,0,0,6,0,0,4,0,0],
        [7,0,0,0,0,3,6,0,0],
        [0,0,0,0,9,1,0,8,0],
        [0,0,0,0,0,0,0,0,0],
        [0,5,0,1,8,0,0,0,3],
        [0,0,0,3,0,6,0,4,5],
        [0,4,0,2,0,0,0,6,0],
        [9,0,3,0,0,0,0,0,0],
        [0,2,0,0,0,0,1,0,0]
    ]
    
    hard = [
        [0,0,0,0,0,0,0,0,0],
        [0,0,0,0,0,3,0,8,5],
        [0,0,1,0,2,0,0,0,0],
        [0,0,0,5,0,7,0,0,0],
        [0,0,4,0,0,0,1,0,0],
        [0,9,0,0,0,0,0,0,0],
        [5,0,0,0,0,0,0,7,3],
        [0,0,2,0,1,0,0,0,0],
        [0,0,0,0,4,0,0,0,9]
    ]
    
    return {"easy": easy, "medium": medium, "hard": hard}

def demo():
    print("="*60)
    print("SUDOKU SOLVER DEMO")
    print("="*60 + "\n")
    
    puzzles = get_sample_puzzles()
    
    for difficulty, board in puzzles.items():
        print(f"{difficulty.upper()} Puzzle:")
        print("-" * 60)
        
        solver = SudokuSolver()
        solver.load_board(board)
        
        print("Original:")
        print(solver.display())
        print()
        
        # Solve
        solver.solve_constraint()
        
        print("Solved:")
        print(solver.display())
        print()
        
        if solver.is_solved():
            print("✓ Puzzle solved successfully!\n")
        else:
            print("✗ Could not solve puzzle\n")
    
    print("="*60)

def interactive():
    print("\n" + "="*60)
    print("INTERACTIVE SUDOKU SOLVER")
    print("="*60)
    print("\nCommands:")
    print("  load <difficulty>     - Load sample (easy/medium/hard)")
    print("  generate <difficulty> - Generate puzzle")
    print("  set <row> <col> <num> - Set cell value (1-9)")
    print("  solve                 - Solve puzzle")
    print("  hint                  - Get hint")
    print("  check                 - Check if valid")
    print("  show                  - Display board")
    print("  reset                 - Reset to original")
    print("  demo                  - Run demo")
    print("  exit                  - Quit")
    print("\n" + "="*60 + "\n")
    
    solver = SudokuSolver()
    
    while True:
        try:
            user_input = input(">>> ").strip()
            if not user_input:
                continue
            
            parts = user_input.split()
            cmd = parts[0]
            
            if cmd == "exit":
                break
            
            elif cmd == "load" and len(parts) == 2:
                puzzles = get_sample_puzzles()
                difficulty = parts[1].lower()
                if difficulty in puzzles:
                    solver.load_board(puzzles[difficulty])
                    print(f"✓ Loaded {difficulty} puzzle")
                    print(solver.display())
                else:
                    print("Use: easy, medium, or hard")
            
            elif cmd == "generate" and len(parts) == 2:
                difficulty = parts[1].lower()
                print(f"Generating {difficulty} puzzle...")
                solver.generate_puzzle(difficulty)
                print("✓ Generated puzzle")
                print(solver.display())
            
            elif cmd == "set" and len(parts) == 4:
                row, col, num = int(parts[1])-1, int(parts[2])-1, int(parts[3])
                if 0 <= row < 9 and 0 <= col < 9 and 1 <= num <= 9:
                    if solver.original[row][col] == 0:
                        solver.board[row][col] = num
                        print("✓ Cell updated")
                        print(solver.display())
                    else:
                        print("Cannot modify original cell")
                else:
                    print("Invalid input (row/col: 1-9, num: 1-9)")
            
            elif cmd == "solve":
                print("Solving...")
                board_copy = [row[:] for row in solver.board]
                if solver.solve_constraint():
                    print("✓ Solved!")
                    print(solver.display())
                else:
                    print("✗ No solution found")
                    solver.board = board_copy
            
            elif cmd == "hint":
                hint = solver.get_hint()
                if hint:
                    if isinstance(hint[2], list):
                        print(f"Hint: Cell ({hint[0]+1}, {hint[1]+1}) can be: {hint[2]}")
                    else:
                        print(f"Hint: Cell ({hint[0]+1}, {hint[1]+1}) = {hint[2]}")
                else:
                    print("No hints available")
            
            elif cmd == "check":
                if solver.is_valid_board():
                    if solver.is_solved():
                        print("✓ Puzzle is solved correctly!")
                    else:
                        print("✓ Board is valid but not complete")
                else:
                    print("✗ Board has errors")
            
            elif cmd == "show":
                print(solver.display())
            
            elif cmd == "reset":
                solver.reset()
                print("✓ Reset to original")
                print(solver.display())
            
            elif cmd == "demo":
                demo()
            
            else:
                print("Invalid command")
        
        except (KeyboardInterrupt, EOFError):
            break
        except Exception as e:
            print(f"Error: {e}")
    
    print("\nGoodbye!")

if __name__ == "__main__":
    print("\nSudoku Solver")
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
