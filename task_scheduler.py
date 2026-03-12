import heapq
from datetime import datetime, timedelta
from collections import defaultdict, deque

class Task:
    def __init__(self, task_id, name, priority=5, duration=1, deadline=None, dependencies=None):
        self.task_id = task_id
        self.name = name
        self.priority = priority  # 1 (highest) to 10 (lowest)
        self.duration = duration  # in time units
        self.deadline = deadline
        self.dependencies = dependencies or []
        self.status = "pending"  # pending, running, completed
        self.start_time = None
        self.end_time = None
    
    def __lt__(self, other):
        # For priority queue (lower priority number = higher priority)
        return self.priority < other.priority
    
    def __repr__(self):
        return f"Task({self.task_id}, {self.name}, P{self.priority})"

class TaskScheduler:
    def __init__(self):
        self.tasks = {}
        self.completed = []
        self.current_time = 0
    
    def add_task(self, task_id, name, priority=5, duration=1, deadline=None, dependencies=None):
        """Add a task to the scheduler"""
        if task_id in self.tasks:
            return False
        
        task = Task(task_id, name, priority, duration, deadline, dependencies)
        self.tasks[task_id] = task
        return True
    
    def remove_task(self, task_id):
        """Remove a task"""
        if task_id in self.tasks:
            del self.tasks[task_id]
            return True
        return False
    
    def get_task(self, task_id):
        """Get task by ID"""
        return self.tasks.get(task_id)
    
    def update_priority(self, task_id, new_priority):
        """Update task priority"""
        if task_id in self.tasks:
            self.tasks[task_id].priority = new_priority
            return True
        return False
    
    def get_ready_tasks(self):
        """Get tasks that are ready to execute (dependencies met)"""
        ready = []
        for task in self.tasks.values():
            if task.status == "pending":
                deps_met = all(
                    dep_id in self.tasks and self.tasks[dep_id].status == "completed"
                    or dep_id not in self.tasks
                    for dep_id in task.dependencies
                )
                if deps_met:
                    ready.append(task)
        return ready
    
    def schedule_fifo(self):
        """First In First Out scheduling"""
        schedule = []
        time = 0
        
        pending = list(self.tasks.values())
        
        while pending:
            ready = [t for t in pending if all(
                dep not in [p.task_id for p in pending] for dep in t.dependencies
            )]
            
            if not ready:
                break
            
            task = ready[0]
            schedule.append({
                "task_id": task.task_id,
                "name": task.name,
                "start": time,
                "end": time + task.duration,
                "priority": task.priority
            })
            
            time += task.duration
            pending.remove(task)
        
        return schedule
    
    def schedule_priority(self):
        """Priority-based scheduling"""
        schedule = []
        time = 0
        
        pending = list(self.tasks.values())
        
        while pending:
            ready = [t for t in pending if all(
                dep not in [p.task_id for p in pending] for dep in t.dependencies
            )]
            
            if not ready:
                break
            
            # Sort by priority (lower number = higher priority)
            ready.sort(key=lambda t: t.priority)
            task = ready[0]
            
            schedule.append({
                "task_id": task.task_id,
                "name": task.name,
                "start": time,
                "end": time + task.duration,
                "priority": task.priority
            })
            
            time += task.duration
            pending.remove(task)
        
        return schedule
    
    def schedule_shortest_job_first(self):
        """Shortest Job First scheduling"""
        schedule = []
        time = 0
        
        pending = list(self.tasks.values())
        
        while pending:
            ready = [t for t in pending if all(
                dep not in [p.task_id for p in pending] for dep in t.dependencies
            )]
            
            if not ready:
                break
            
            # Sort by duration
            ready.sort(key=lambda t: t.duration)
            task = ready[0]
            
            schedule.append({
                "task_id": task.task_id,
                "name": task.name,
                "start": time,
                "end": time + task.duration,
                "priority": task.priority
            })
            
            time += task.duration
            pending.remove(task)
        
        return schedule
    
    def schedule_deadline(self):
        """Earliest Deadline First scheduling"""
        schedule = []
        time = 0
        
        pending = list(self.tasks.values())
        
        while pending:
            ready = [t for t in pending if all(
                dep not in [p.task_id for p in pending] for dep in t.dependencies
            )]
            
            if not ready:
                break
            
            # Sort by deadline (None deadlines go last)
            ready.sort(key=lambda t: (t.deadline is None, t.deadline))
            task = ready[0]
            
            schedule.append({
                "task_id": task.task_id,
                "name": task.name,
                "start": time,
                "end": time + task.duration,
                "priority": task.priority,
                "deadline": task.deadline,
                "missed": task.deadline and time + task.duration > task.deadline
            })
            
            time += task.duration
            pending.remove(task)
        
        return schedule
    
    def topological_sort(self):
        """Topological sort for dependency resolution"""
        in_degree = defaultdict(int)
        graph = defaultdict(list)
        
        # Build graph
        for task in self.tasks.values():
            for dep in task.dependencies:
                graph[dep].append(task.task_id)
                in_degree[task.task_id] += 1
        
        # Find tasks with no dependencies
        queue = deque([tid for tid in self.tasks.keys() if in_degree[tid] == 0])
        result = []
        
        while queue:
            task_id = queue.popleft()
            result.append(task_id)
            
            for neighbor in graph[task_id]:
                in_degree[neighbor] -= 1
                if in_degree[neighbor] == 0:
                    queue.append(neighbor)
        
        if len(result) != len(self.tasks):
            return None  # Cycle detected
        
        return result
    
    def detect_cycles(self):
        """Detect circular dependencies"""
        visited = set()
        rec_stack = set()
        
        def has_cycle(task_id):
            visited.add(task_id)
            rec_stack.add(task_id)
            
            if task_id in self.tasks:
                for dep in self.tasks[task_id].dependencies:
                    if dep not in visited:
                        if has_cycle(dep):
                            return True
                    elif dep in rec_stack:
                        return True
            
            rec_stack.remove(task_id)
            return False
        
        for task_id in self.tasks:
            if task_id not in visited:
                if has_cycle(task_id):
                    return True
        
        return False
    
    def get_statistics(self, schedule):
        """Get scheduling statistics"""
        if not schedule:
            return {}
        
        total_time = schedule[-1]["end"]
        avg_wait = sum(s["start"] for s in schedule) / len(schedule)
        
        stats = {
            "total_tasks": len(schedule),
            "total_time": total_time,
            "avg_wait_time": avg_wait,
            "avg_duration": sum(s["end"] - s["start"] for s in schedule) / len(schedule)
        }
        
        # Check for missed deadlines
        if any("deadline" in s for s in schedule):
            missed = sum(1 for s in schedule if s.get("missed", False))
            stats["missed_deadlines"] = missed
        
        return stats
    
    def visualize_schedule(self, schedule):
        """Create a text-based Gantt chart"""
        if not schedule:
            return []
        
        lines = []
        max_time = schedule[-1]["end"]
        scale = min(50 / max_time, 2) if max_time > 0 else 1
        
        lines.append("Gantt Chart:")
        lines.append("-" * 60)
        
        for item in schedule:
            task_id = item["task_id"]
            start = int(item["start"] * scale)
            duration = int((item["end"] - item["start"]) * scale)
            
            bar = " " * start + "█" * max(duration, 1)
            label = f"{task_id} ({item['name'][:15]})"
            lines.append(f"{label:20} |{bar}")
        
        # Time scale
        time_scale = "Time:               |"
        for i in range(0, int(max_time) + 1, max(1, int(max_time / 10))):
            pos = int(i * scale)
            time_scale += " " * (pos - len(time_scale) + 21) + str(i)
        lines.append(time_scale)
        
        return lines

def demo():
    print("="*60)
    print("TASK SCHEDULER DEMO")
    print("="*60 + "\n")
    
    scheduler = TaskScheduler()
    
    # Add sample tasks
    scheduler.add_task("T1", "Initialize System", priority=1, duration=2)
    scheduler.add_task("T2", "Load Data", priority=3, duration=3, dependencies=["T1"])
    scheduler.add_task("T3", "Process Data", priority=2, duration=4, dependencies=["T2"])
    scheduler.add_task("T4", "Generate Report", priority=4, duration=2, dependencies=["T3"])
    scheduler.add_task("T5", "Send Email", priority=5, duration=1, dependencies=["T4"])
    scheduler.add_task("T6", "Backup", priority=6, duration=2, dependencies=["T1"])
    
    print(f"Added {len(scheduler.tasks)} tasks\n")
    
    # Check for cycles
    if scheduler.detect_cycles():
        print("⚠ Circular dependencies detected!\n")
    else:
        print("✓ No circular dependencies\n")
    
    algorithms = [
        ("FIFO", scheduler.schedule_fifo),
        ("Priority", scheduler.schedule_priority),
        ("Shortest Job First", scheduler.schedule_shortest_job_first)
    ]
    
    for name, algo in algorithms:
        print(f"{name} Scheduling:")
        print("-" * 60)
        schedule = algo()
        
        for item in schedule:
            print(f"  {item['task_id']}: {item['name']:20} "
                  f"[{item['start']}-{item['end']}] P{item['priority']}")
        
        stats = scheduler.get_statistics(schedule)
        print(f"\nStats: Total Time={stats['total_time']}, "
              f"Avg Wait={stats['avg_wait_time']:.2f}\n")
    
    # Visualize priority schedule
    print("Gantt Chart (Priority Scheduling):")
    print("-" * 60)
    schedule = scheduler.schedule_priority()
    for line in scheduler.visualize_schedule(schedule):
        print(line)
    
    print("\n" + "="*60)

def interactive():
    print("\n" + "="*60)
    print("INTERACTIVE TASK SCHEDULER")
    print("="*60)
    print("\nCommands:")
    print("  add <id> <name> [priority] [duration] [deps]")
    print("  remove <id>")
    print("  update <id> <priority>")
    print("  list")
    print("  schedule <fifo|priority|sjf|deadline>")
    print("  visualize <algorithm>")
    print("  topo")
    print("  cycles")
    print("  demo")
    print("  exit")
    print("\n" + "="*60 + "\n")
    
    scheduler = TaskScheduler()
    
    while True:
        try:
            user_input = input(">>> ").strip()
            if not user_input:
                continue
            
            parts = user_input.split()
            cmd = parts[0]
            
            if cmd == "exit":
                break
            
            elif cmd == "add" and len(parts) >= 3:
                task_id = parts[1]
                name = parts[2]
                priority = int(parts[3]) if len(parts) > 3 else 5
                duration = int(parts[4]) if len(parts) > 4 else 1
                deps = parts[5].split(",") if len(parts) > 5 else []
                
                if scheduler.add_task(task_id, name, priority, duration, None, deps):
                    print(f"✓ Added task {task_id}")
                else:
                    print(f"Task {task_id} already exists")
            
            elif cmd == "remove" and len(parts) == 2:
                if scheduler.remove_task(parts[1]):
                    print(f"✓ Removed task {parts[1]}")
                else:
                    print(f"Task {parts[1]} not found")
            
            elif cmd == "update" and len(parts) == 3:
                if scheduler.update_priority(parts[1], int(parts[2])):
                    print(f"✓ Updated priority for {parts[1]}")
                else:
                    print(f"Task {parts[1]} not found")
            
            elif cmd == "list":
                if scheduler.tasks:
                    print("\nTasks:")
                    for task in scheduler.tasks.values():
                        deps = f" (deps: {','.join(task.dependencies)})" if task.dependencies else ""
                        print(f"  {task.task_id}: {task.name} - P{task.priority}, "
                              f"D{task.duration}{deps}")
                else:
                    print("No tasks")
            
            elif cmd == "schedule" and len(parts) == 2:
                algo = parts[1].lower()
                
                if algo == "fifo":
                    schedule = scheduler.schedule_fifo()
                elif algo == "priority":
                    schedule = scheduler.schedule_priority()
                elif algo == "sjf":
                    schedule = scheduler.schedule_shortest_job_first()
                elif algo == "deadline":
                    schedule = scheduler.schedule_deadline()
                else:
                    print("Unknown algorithm")
                    continue
                
                print(f"\n{algo.upper()} Schedule:")
                for item in schedule:
                    print(f"  {item['task_id']}: {item['name']:20} "
                          f"[{item['start']}-{item['end']}]")
                
                stats = scheduler.get_statistics(schedule)
                print(f"\nTotal Time: {stats['total_time']}, "
                      f"Avg Wait: {stats['avg_wait_time']:.2f}")
            
            elif cmd == "visualize" and len(parts) == 2:
                algo = parts[1].lower()
                
                if algo == "fifo":
                    schedule = scheduler.schedule_fifo()
                elif algo == "priority":
                    schedule = scheduler.schedule_priority()
                elif algo == "sjf":
                    schedule = scheduler.schedule_shortest_job_first()
                else:
                    print("Unknown algorithm")
                    continue
                
                for line in scheduler.visualize_schedule(schedule):
                    print(line)
            
            elif cmd == "topo":
                result = scheduler.topological_sort()
                if result:
                    print(f"Topological Order: {' -> '.join(result)}")
                else:
                    print("Cycle detected - cannot create topological order")
            
            elif cmd == "cycles":
                if scheduler.detect_cycles():
                    print("⚠ Circular dependencies detected")
                else:
                    print("✓ No circular dependencies")
            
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
    print("\nTask Scheduler")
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
