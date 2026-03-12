import os
import json
import hashlib
import time
from collections import defaultdict

class MiniGit:
    def __init__(self, repo_path=".minigit"):
        self.repo_path = repo_path
        self.objects_path = os.path.join(repo_path, "objects")
        self.refs_path = os.path.join(repo_path, "refs")
        self.head_file = os.path.join(repo_path, "HEAD")
        self.index_file = os.path.join(repo_path, "index")
        self.staging = {}
        self.commits = {}
        self.branches = {}
        self.current_branch = "main"
    
    def init(self):
        """Initialize repository"""
        if os.path.exists(self.repo_path):
            return False
        
        os.makedirs(self.objects_path, exist_ok=True)
        os.makedirs(self.refs_path, exist_ok=True)
        
        self.branches["main"] = None
        self.current_branch = "main"
        self._save_state()
        return True
    
    def _hash_content(self, content):
        """Generate hash for content"""
        return hashlib.sha256(content.encode()).hexdigest()[:10]
    
    def _save_state(self):
        """Save repository state"""
        state = {
            "commits": self.commits,
            "branches": self.branches,
            "current_branch": self.current_branch,
            "staging": self.staging
        }
        
        with open(self.head_file, 'w') as f:
            json.dump(state, f, indent=2)
    
    def _load_state(self):
        """Load repository state"""
        if not os.path.exists(self.head_file):
            return False
        
        with open(self.head_file, 'r') as f:
            state = json.load(f)
        
        self.commits = state.get("commits", {})
        self.branches = state.get("branches", {})
        self.current_branch = state.get("current_branch", "main")
        self.staging = state.get("staging", {})
        return True
    
    def add(self, filename, content):
        """Stage file for commit"""
        file_hash = self._hash_content(content)
        self.staging[filename] = {
            "hash": file_hash,
            "content": content
        }
        self._save_state()
        return file_hash
    
    def commit(self, message, author="User"):
        """Create a commit"""
        if not self.staging:
            return None
        
        parent = self.branches.get(self.current_branch)
        commit_id = self._hash_content(
            message + str(time.time()) + str(self.staging)
        )
        
        commit_data = {
            "id": commit_id,
            "message": message,
            "author": author,
            "timestamp": time.time(),
            "parent": parent,
            "files": dict(self.staging),
            "branch": self.current_branch
        }
        
        self.commits[commit_id] = commit_data
        self.branches[self.current_branch] = commit_id
        self.staging = {}
        self._save_state()
        
        return commit_id
    
    def log(self, branch=None):
        """Show commit history"""
        branch = branch or self.current_branch
        commit_id = self.branches.get(branch)
        history = []
        
        while commit_id:
            commit = self.commits.get(commit_id)
            if not commit:
                break
            history.append(commit)
            commit_id = commit.get("parent")
        
        return history
    
    def branch(self, branch_name):
        """Create a new branch"""
        if branch_name in self.branches:
            return False
        
        current_commit = self.branches.get(self.current_branch)
        self.branches[branch_name] = current_commit
        self._save_state()
        return True
    
    def checkout(self, branch_name):
        """Switch to a branch"""
        if branch_name not in self.branches:
            return False
        
        if self.staging:
            return False
        
        self.current_branch = branch_name
        self._save_state()
        return True
    
    def status(self):
        """Show repository status"""
        return {
            "branch": self.current_branch,
            "staged_files": list(self.staging.keys()),
            "last_commit": self.branches.get(self.current_branch)
        }
    
    def diff(self, commit_id1, commit_id2):
        """Show differences between two commits"""
        commit1 = self.commits.get(commit_id1)
        commit2 = self.commits.get(commit_id2)
        
        if not commit1 or not commit2:
            return None
        
        files1 = commit1.get("files", {})
        files2 = commit2.get("files", {})
        
        all_files = set(files1.keys()) | set(files2.keys())
        differences = {}
        
        for filename in all_files:
            if filename not in files1:
                differences[filename] = {"status": "added"}
            elif filename not in files2:
                differences[filename] = {"status": "deleted"}
            elif files1[filename]["hash"] != files2[filename]["hash"]:
                differences[filename] = {
                    "status": "modified",
                    "old": files1[filename]["content"],
                    "new": files2[filename]["content"]
                }
        
        return differences
    
    def merge(self, branch_name):
        """Merge branch into current branch"""
        if branch_name not in self.branches:
            return {"success": False, "error": "Branch not found"}
        
        if self.staging:
            return {"success": False, "error": "Uncommitted changes"}
        
        target_commit_id = self.branches[branch_name]
        current_commit_id = self.branches[self.current_branch]
        
        if not target_commit_id:
            return {"success": False, "error": "Target branch has no commits"}
        
        target_commit = self.commits[target_commit_id]
        current_files = {}
        
        if current_commit_id:
            current_commit = self.commits[current_commit_id]
            current_files = current_commit.get("files", {})
        
        target_files = target_commit.get("files", {})
        
        # Simple merge: take all files from target
        merged_files = {}
        conflicts = []
        
        for filename in set(current_files.keys()) | set(target_files.keys()):
            if filename in target_files and filename in current_files:
                if current_files[filename]["hash"] != target_files[filename]["hash"]:
                    conflicts.append(filename)
                    merged_files[filename] = target_files[filename]
                else:
                    merged_files[filename] = current_files[filename]
            elif filename in target_files:
                merged_files[filename] = target_files[filename]
            else:
                merged_files[filename] = current_files[filename]
        
        # Create merge commit
        self.staging = merged_files
        commit_id = self.commit(
            f"Merge branch '{branch_name}' into {self.current_branch}",
            "System"
        )
        
        return {
            "success": True,
            "commit_id": commit_id,
            "conflicts": conflicts
        }
    
    def show_commit(self, commit_id):
        """Show commit details"""
        return self.commits.get(commit_id)
    
    def get_file(self, commit_id, filename):
        """Get file content from a commit"""
        commit = self.commits.get(commit_id)
        if not commit:
            return None
        
        files = commit.get("files", {})
        file_data = files.get(filename)
        return file_data.get("content") if file_data else None
    
    def list_branches(self):
        """List all branches"""
        return list(self.branches.keys())
    
    def delete_branch(self, branch_name):
        """Delete a branch"""
        if branch_name == self.current_branch:
            return False
        
        if branch_name not in self.branches:
            return False
        
        del self.branches[branch_name]
        self._save_state()
        return True

def demo():
    print("="*60)
    print("MINI GIT DEMO")
    print("="*60 + "\n")
    
    git = MiniGit()
    git.init()
    
    print("1. Initial Commits on Main Branch:")
    print("-" * 60)
    git.add("README.md", "# My Project\nInitial readme")
    commit1 = git.commit("Initial commit", "Alice")
    print(f"  Commit: {commit1[:7]} - Initial commit")
    
    git.add("main.py", "print('Hello World')")
    commit2 = git.commit("Add main.py", "Alice")
    print(f"  Commit: {commit2[:7]} - Add main.py\n")
    
    print("2. Create and Switch to Feature Branch:")
    print("-" * 60)
    git.branch("feature")
    git.checkout("feature")
    print(f"  Switched to branch: {git.current_branch}")
    
    git.add("feature.py", "def new_feature():\n    pass")
    commit3 = git.commit("Add feature", "Bob")
    print(f"  Commit: {commit3[:7]} - Add feature\n")
    
    print("3. Commit History (Feature Branch):")
    print("-" * 60)
    for commit in git.log("feature"):
        print(f"  {commit['id'][:7]} - {commit['message']} by {commit['author']}")
    print()
    
    print("4. Switch Back and Merge:")
    print("-" * 60)
    git.checkout("main")
    result = git.merge("feature")
    print(f"  Merge result: {result['success']}")
    print(f"  Merge commit: {result['commit_id'][:7]}\n")
    
    print("5. Diff Between Commits:")
    print("-" * 60)
    diff = git.diff(commit1, commit2)
    for filename, change in diff.items():
        print(f"  {filename}: {change['status']}")
    print()
    
    print("6. Final Status:")
    print("-" * 60)
    status = git.status()
    print(f"  Current branch: {status['branch']}")
    print(f"  Staged files: {len(status['staged_files'])}")
    print(f"  Branches: {', '.join(git.list_branches())}")
    
    print("\n" + "="*60)

def interactive():
    print("\n" + "="*60)
    print("INTERACTIVE MINI GIT")
    print("="*60)
    print("\nCommands:")
    print("  init                        - Initialize repository")
    print("  add <file> <content>        - Stage file")
    print("  commit <message>            - Create commit")
    print("  log [branch]                - Show commit history")
    print("  branch <name>               - Create branch")
    print("  checkout <branch>           - Switch branch")
    print("  branches                    - List branches")
    print("  delete <branch>             - Delete branch")
    print("  status                      - Show status")
    print("  diff <commit1> <commit2>    - Show differences")
    print("  merge <branch>              - Merge branch")
    print("  show <commit>               - Show commit details")
    print("  demo                        - Run demo")
    print("  exit                        - Quit")
    print("\n" + "="*60 + "\n")
    
    git = MiniGit()
    
    while True:
        try:
            user_input = input("git> ").strip()
            if not user_input:
                continue
            
            parts = user_input.split(None, 2)
            cmd = parts[0]
            
            if cmd == "exit":
                break
            
            elif cmd == "init":
                if git.init():
                    print("✓ Initialized empty repository")
                else:
                    print("Repository already exists")
            
            elif cmd == "add" and len(parts) >= 3:
                filename = parts[1]
                content = parts[2]
                file_hash = git.add(filename, content)
                print(f"✓ Staged {filename} ({file_hash[:7]})")
            
            elif cmd == "commit" and len(parts) >= 2:
                message = parts[1]
                commit_id = git.commit(message)
                if commit_id:
                    print(f"✓ Created commit {commit_id[:7]}")
                else:
                    print("Nothing to commit")
            
            elif cmd == "log":
                branch = parts[1] if len(parts) > 1 else None
                history = git.log(branch)
                print(f"\nCommit History ({branch or git.current_branch}):")
                for commit in history:
                    timestamp = time.strftime("%Y-%m-%d %H:%M", time.localtime(commit['timestamp']))
                    print(f"  {commit['id'][:7]} - {commit['message']}")
                    print(f"    Author: {commit['author']} | {timestamp}")
            
            elif cmd == "branch" and len(parts) == 2:
                if git.branch(parts[1]):
                    print(f"✓ Created branch {parts[1]}")
                else:
                    print(f"Branch {parts[1]} already exists")
            
            elif cmd == "checkout" and len(parts) == 2:
                if git.checkout(parts[1]):
                    print(f"✓ Switched to branch {parts[1]}")
                else:
                    print(f"Cannot checkout {parts[1]}")
            
            elif cmd == "branches":
                branches = git.list_branches()
                print("\nBranches:")
                for branch in branches:
                    marker = "*" if branch == git.current_branch else " "
                    print(f"  {marker} {branch}")
            
            elif cmd == "delete" and len(parts) == 2:
                if git.delete_branch(parts[1]):
                    print(f"✓ Deleted branch {parts[1]}")
                else:
                    print(f"Cannot delete branch {parts[1]}")
            
            elif cmd == "status":
                status = git.status()
                print(f"\nOn branch {status['branch']}")
                if status['staged_files']:
                    print("Staged files:")
                    for f in status['staged_files']:
                        print(f"  {f}")
                else:
                    print("Nothing staged")
            
            elif cmd == "diff" and len(parts) == 3:
                diff = git.diff(parts[1], parts[2])
                if diff:
                    print("\nDifferences:")
                    for filename, change in diff.items():
                        print(f"  {filename}: {change['status']}")
                        if change['status'] == 'modified':
                            print(f"    Old: {change['old'][:50]}...")
                            print(f"    New: {change['new'][:50]}...")
                else:
                    print("Invalid commits")
            
            elif cmd == "merge" and len(parts) == 2:
                result = git.merge(parts[1])
                if result['success']:
                    print(f"✓ Merged {parts[1]} into {git.current_branch}")
                    if result['conflicts']:
                        print(f"  Conflicts in: {', '.join(result['conflicts'])}")
                else:
                    print(f"Merge failed: {result['error']}")
            
            elif cmd == "show" and len(parts) == 2:
                commit = git.show_commit(parts[1])
                if commit:
                    print(f"\nCommit: {commit['id'][:7]}")
                    print(f"Author: {commit['author']}")
                    print(f"Message: {commit['message']}")
                    print(f"Files: {', '.join(commit['files'].keys())}")
                else:
                    print("Commit not found")
            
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
    print("\nMini Git Version Control")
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
