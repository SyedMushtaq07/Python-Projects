from datetime import datetime
import os

class Node:
    def __init__(self, name, is_dir=False, parent=None):
        self.name = name
        self.is_dir = is_dir
        self.parent = parent
        self.children = {} if is_dir else None
        self.content = "" if not is_dir else None
        self.created = datetime.now()
        self.modified = datetime.now()
    
    def size(self):
        if not self.is_dir:
            return len(self.content)
        return sum(child.size() for child in self.children.values())

class FileSystem:
    def __init__(self):
        self.root = Node("/", True)
        self.cwd = self.root
        self.path_stack = []
    
    def _get_node(self, path):
        if path == "/":
            return self.root
        if path == "..":
            return self.cwd.parent if self.cwd.parent else self.root
        if path == ".":
            return self.cwd
        
        node = self.root if path.startswith("/") else self.cwd
        parts = [p for p in path.strip("/").split("/") if p and p != "."]
        
        for part in parts:
            if part == "..":
                node = node.parent if node.parent else self.root
            elif not node.is_dir or part not in node.children:
                return None
            else:
                node = node.children[part]
        return node
    
    def _get_path(self, node):
        path = []
        while node and node.parent:
            path.append(node.name)
            node = node.parent
        return "/" + "/".join(reversed(path)) if path else "/"
    
    def pwd(self):
        return self._get_path(self.cwd)
    
    def mkdir(self, path):
        parts = [p for p in path.strip("/").split("/") if p]
        node = self.root if path.startswith("/") else self.cwd
        
        for part in parts:
            if part not in node.children:
                node.children[part] = Node(part, True, node)
            elif not node.children[part].is_dir:
                return False
            node = node.children[part]
        return True
    
    def touch(self, path):
        parts = [p for p in path.strip("/").split("/") if p]
        if not parts:
            return False
        
        node = self.root if path.startswith("/") else self.cwd
        for part in parts[:-1]:
            if part not in node.children or not node.children[part].is_dir:
                return False
            node = node.children[part]
        
        if parts[-1] in node.children:
            node.children[parts[-1]].modified = datetime.now()
        else:
            node.children[parts[-1]] = Node(parts[-1], False, node)
        return True
    
    def ls(self, path=".", detailed=False):
        node = self._get_node(path)
        if not node or not node.is_dir:
            return []
        
        if not detailed:
            return sorted(node.children.keys())
        
        result = []
        for name in sorted(node.children.keys()):
            child = node.children[name]
            type_char = "d" if child.is_dir else "f"
            size = child.size()
            time = child.modified.strftime("%Y-%m-%d %H:%M")
            result.append(f"{type_char} {size:>8} {time} {name}")
        return result
    
    def cd(self, path):
        node = self._get_node(path)
        if node and node.is_dir:
            self.cwd = node
            return True
        return False
    
    def write(self, path, content):
        node = self._get_node(path)
        if node and not node.is_dir:
            node.content = content
            node.modified = datetime.now()
            return True
        return False
    
    def read(self, path):
        node = self._get_node(path)
        return node.content if node and not node.is_dir else None
    
    def rm(self, path):
        node = self._get_node(path)
        if not node or node == self.root:
            return False
        del node.parent.children[node.name]
        return True
    
    def mv(self, src, dst):
        src_node = self._get_node(src)
        if not src_node:
            return False
        
        dst_node = self._get_node(dst)
        if dst_node and dst_node.is_dir:
            del src_node.parent.children[src_node.name]
            dst_node.children[src_node.name] = src_node
            src_node.parent = dst_node
            return True
        return False
    
    def cp(self, src, dst):
        src_node = self._get_node(src)
        if not src_node or src_node.is_dir:
            return False
        
        parts = [p for p in dst.strip("/").split("/") if p]
        node = self.root if dst.startswith("/") else self.cwd
        
        for part in parts[:-1]:
            if part not in node.children or not node.children[part].is_dir:
                return False
            node = node.children[part]
        
        new_node = Node(parts[-1], False, node)
        new_node.content = src_node.content
        node.children[parts[-1]] = new_node
        return True
    
    def find(self, name, path="."):
        node = self._get_node(path)
        if not node or not node.is_dir:
            return []
        
        results = []
        self._find_recursive(node, name, results)
        return results
    
    def _find_recursive(self, node, name, results):
        if node.name == name:
            results.append(self._get_path(node))
        if node.is_dir:
            for child in node.children.values():
                self._find_recursive(child, name, results)
    
    def tree(self, path=".", prefix=""):
        node = self._get_node(path)
        if not node:
            return []
        
        lines = []
        if not prefix:
            lines.append(node.name if node != self.root else "/")
        
        if node.is_dir:
            items = sorted(node.children.items())
            for i, (name, child) in enumerate(items):
                is_last = i == len(items) - 1
                lines.append(f"{prefix}{'└── ' if is_last else '├── '}{name}")
                if child.is_dir:
                    ext = prefix + ("    " if is_last else "│   ")
                    lines.extend(self.tree(self._get_path(child), ext)[1:])
        return lines

def interactive():
    fs = FileSystem()
    print("File System Simulator")
    print("Commands: mkdir, touch, ls, cd, pwd, cat, write, rm, mv, cp, find, tree, exit\n")
    
    while True:
        try:
            cmd = input(f"{fs.pwd()}$ ").strip().split()
            if not cmd:
                continue
            
            if cmd[0] == "exit":
                break
            elif cmd[0] == "pwd":
                print(fs.pwd())
            elif cmd[0] == "mkdir" and len(cmd) == 2:
                print("Created" if fs.mkdir(cmd[1]) else "Failed")
            elif cmd[0] == "touch" and len(cmd) == 2:
                print("Created" if fs.touch(cmd[1]) else "Failed")
            elif cmd[0] == "ls":
                path = cmd[1] if len(cmd) > 1 else "."
                detailed = "-l" in cmd
                for item in fs.ls(path, detailed):
                    print(item)
            elif cmd[0] == "cd" and len(cmd) == 2:
                if not fs.cd(cmd[1]):
                    print("No such directory")
            elif cmd[0] == "cat" and len(cmd) == 2:
                content = fs.read(cmd[1])
                print(content if content is not None else "No such file")
            elif cmd[0] == "write" and len(cmd) >= 3:
                content = " ".join(cmd[2:])
                print("Written" if fs.write(cmd[1], content) else "Failed")
            elif cmd[0] == "rm" and len(cmd) == 2:
                print("Removed" if fs.rm(cmd[1]) else "Failed")
            elif cmd[0] == "mv" and len(cmd) == 3:
                print("Moved" if fs.mv(cmd[1], cmd[2]) else "Failed")
            elif cmd[0] == "cp" and len(cmd) == 3:
                print("Copied" if fs.cp(cmd[1], cmd[2]) else "Failed")
            elif cmd[0] == "find" and len(cmd) == 2:
                for path in fs.find(cmd[1]):
                    print(path)
            elif cmd[0] == "tree":
                path = cmd[1] if len(cmd) > 1 else "."
                for line in fs.tree(path):
                    print(line)
            else:
                print("Invalid command")
        except (KeyboardInterrupt, EOFError):
            break
        except Exception as e:
            print(f"Error: {e}")
    print("\nGoodbye!")

if __name__ == "__main__":
    fs = FileSystem()
    fs.mkdir("/home/user/docs")
    fs.touch("/home/user/file.txt")
    fs.write("/home/user/file.txt", "Hello World")
    print("Tree structure:")
    for line in fs.tree("/"):
        print(line)
    print(f"\nDetailed listing:")
    for item in fs.ls("/home/user", detailed=True):
        print(item)
    print(f"\nFind 'file.txt': {fs.find('file.txt')}")
    print("\n" + "="*50)
    interactive()