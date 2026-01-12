from abc import ABC, abstractmethod

class FileSystemNode(ABC):
    
    Abstract base class representing any item in the file system.
    This ensures code extensibility.
    """
    def __init__(self, name):
        self.name = name

# --- 2. The Leaf (File Class) ---
class File(FileSystemNode):
    """
    Represents a file. It holds content.
    """
    def __init__(self, name):
        super().__init__(name)
        self.content = ""

    def write(self, text):
        self.content += text

    def read(self):
        return self.content

# --- 3. The Composite (Directory Class) ---
class Directory(FileSystemNode):
    """
    Represents a directory. It holds children nodes.
    """
    def __init__(self, name):
        super().__init__(name)
        # Using a dictionary for O(1) access and ensuring unique names
        self.children = {} 

    def add_child(self, node):
        self.children[node.name] = node

    def remove_child(self, name):
        if name in self.children:
            del self.children[name]

    def get_child(self, name):
        return self.children.get(name)

    def has_child(self, name):
        return name in self.children

    def list_children(self):
        return sorted(self.children.keys())

# --- 4. The System (Controller) ---
class InMemoryFileSystem:
    def __init__(self):
        self.root = Directory("/")

    def _traverse(self, path):
        """
        Helper method to navigate the tree.
        Returns the directory object corresponding to the parent of the target,
        and the name of the target itself.
        Example: path="/a/b/c" -> returns (Directory object 'b', "c")
        """
        parts = [p for p in path.split('/') if p] # Split and remove empty strings
        
        if not parts:
            return self.root, "" # Special case for root itself

        current = self.root
        # Navigate up to the second to last part (the parent)
        for i in range(len(parts) - 1):
            part = parts[i]
            if not isinstance(current, Directory) or not current.has_child(part):
                raise FileNotFoundError(f"Path not found: {part}")
            current = current.get_child(part)
        
        return current, parts[-1]

    def mkdir(self, path):
        parent, name = self._traverse(path)
        if parent.has_child(name):
             raise ValueError(f"Directory {name} already exists")
        
        new_dir = Directory(name)
        parent.add_child(new_dir)
        print(f"Created directory: {path}")

    def touch(self, path):
        parent, name = self._traverse(path)
        if parent.has_child(name):
            # If file exists, usually touch updates timestamp, here we do nothing or overwrite
            print(f"File {name} already exists.")
            return
        
        new_file = File(name)
        parent.add_child(new_file)
        print(f"Created file: {path}")

    def ls(self, path):
        # Special case: ls root
        if path == "/":
            print(f"ls {path}: {self.root.list_children()}")
            return

        parent, name = self._traverse(path)
        target = parent.get_child(name)

        if not target:
             raise FileNotFoundError(f"Path not found: {path}")

        if isinstance(target, Directory):
            print(f"ls {path}: {target.list_children()}")
        else:
            # If ls is called on a file, just show the file name
            print(f"ls {path}: {[target.name]}")

    def rm(self, path):
        parent, name = self._traverse(path)
        if not parent.has_child(name):
            raise FileNotFoundError(f"Cannot remove. Path not found: {path}")
        
        parent.remove_child(name)
        print(f"Removed: {path}")

    def cat(self, path):
        parent, name = self._traverse(path)
        target = parent.get_child(name)
        
        if not target:
            raise FileNotFoundError(f"Path not found: {path}")
        
        if not isinstance(target, File):
            raise TypeError(f"{path} is a directory, not a file.")
            
        print(f"Content of {path}: '{target.read()}'")
        return target.read()
        
    def write_to_file(self, path, content):
        # Bonus helper to add content for testing
        parent, name = self._traverse(path)
        target = parent.get_child(name)
        if isinstance(target, File):
            target.write(content)
        else:
            raise FileNotFoundError("File does not exist")


# --- 5. Driver Code (Testing) ---
if __name__ == "__main__":
    fs = InMemoryFileSystem()

    try:
        # Create structure: /users/dev
        fs.mkdir("/users")
        fs.mkdir("/users/dev")
        
        # Create file: /users/dev/notes.txt
        fs.touch("/users/dev/notes.txt")
        
        # Write to file
        fs.write_to_file("/users/dev/notes.txt", "Hello System!")
        
        # Operations
        fs.ls("/users")              # Should show ['dev']
        fs.ls("/users/dev")          # Should show ['notes.txt']
        fs.cat("/users/dev/notes.txt") # Should show "Hello System!"
        
        # Recursive delete
        fs.rm("/users/dev")
        fs.ls("/users")              # Should be empty list or remaining items
        
    except Exception as e:
        print(f"Error: {e}")