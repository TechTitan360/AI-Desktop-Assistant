"""
File Management System for Anime AI Assistant

Provides file operations like create, delete, move, search, and organize files.
"""

import os
import shutil
import glob
import time
from pathlib import Path
from typing import List, Dict, Optional, Tuple
import json

class FileManager:
    """Advanced file management operations"""
    
    def __init__(self):
        self.common_locations = {
            "desktop": str(Path.home() / "Desktop"),
            "documents": str(Path.home() / "Documents"),
            "downloads": str(Path.home() / "Downloads"),
            "pictures": str(Path.home() / "Pictures"),
            "music": str(Path.home() / "Music"),
            "videos": str(Path.home() / "Videos"),
            "home": str(Path.home()),
        }
    
    def create_file(self, file_path: str, content: str = "") -> str:
        """Create a new file with optional content"""
        try:
            full_path = Path(file_path)
            
            # Create directories if they don't exist
            full_path.parent.mkdir(parents=True, exist_ok=True)
            
            # Create the file
            with open(full_path, 'w', encoding='utf-8') as f:
                f.write(content)
            
            return f"✅ Created file: {full_path}"
        except Exception as e:
            return f"❌ Failed to create file: {e}"
    
    def create_folder(self, folder_path: str) -> str:
        """Create a new folder/directory"""
        try:
            Path(folder_path).mkdir(parents=True, exist_ok=True)
            return f"✅ Created folder: {folder_path}"
        except Exception as e:
            return f"❌ Failed to create folder: {e}"
    
    def delete_file(self, file_path: str, confirm: bool = False) -> str:
        """Delete a file (with safety confirmation)"""
        try:
            if not confirm:
                return f"⚠️ Please confirm deletion of: {file_path}"
            
            file_path = Path(file_path)
            if file_path.exists():
                if file_path.is_file():
                    file_path.unlink()
                    return f"✅ Deleted file: {file_path}"
                elif file_path.is_dir():
                    shutil.rmtree(file_path)
                    return f"✅ Deleted folder: {file_path}"
            else:
                return f"❌ File not found: {file_path}"
        except Exception as e:
            return f"❌ Failed to delete: {e}"
    
    def move_file(self, source: str, destination: str) -> str:
        """Move or rename a file/folder"""
        try:
            source_path = Path(source)
            dest_path = Path(destination)
            
            if not source_path.exists():
                return f"❌ Source not found: {source}"
            
            # Create destination directory if needed
            dest_path.parent.mkdir(parents=True, exist_ok=True)
            
            shutil.move(str(source_path), str(dest_path))
            return f"✅ Moved {source} → {destination}"
        except Exception as e:
            return f"❌ Failed to move file: {e}"
    
    def copy_file(self, source: str, destination: str) -> str:
        """Copy a file or folder"""
        try:
            source_path = Path(source)
            dest_path = Path(destination)
            
            if not source_path.exists():
                return f"❌ Source not found: {source}"
            
            # Create destination directory if needed
            dest_path.parent.mkdir(parents=True, exist_ok=True)
            
            if source_path.is_file():
                shutil.copy2(str(source_path), str(dest_path))
            else:
                shutil.copytree(str(source_path), str(dest_path))
            
            return f"✅ Copied {source} → {destination}"
        except Exception as e:
            return f"❌ Failed to copy file: {e}"
    
    def search_files(self, pattern: str, location: str = None, max_results: int = 20) -> str:
        """Search for files matching a pattern"""
        try:
            if location and location.lower() in self.common_locations:
                search_path = self.common_locations[location.lower()]
            else:
                search_path = location or str(Path.home())
            
            # Use glob for pattern matching
            search_pattern = os.path.join(search_path, "**", f"*{pattern}*")
            matches = glob.glob(search_pattern, recursive=True)
            
            # Limit results
            matches = matches[:max_results]
            
            if not matches:
                return f"❌ No files found matching '{pattern}' in {search_path}"
            
            result = f"🔍 Found {len(matches)} files matching '{pattern}':\\n"
            for match in matches:
                file_path = Path(match)
                size = self._get_file_size(file_path)
                modified = self._get_modified_time(file_path)
                result += f"  📄 {file_path.name} ({size}) - {modified}\\n"
                result += f"     {match}\\n"
            
            return result
        except Exception as e:
            return f"❌ Search failed: {e}"
    
    def list_directory(self, path: str = None) -> str:
        """List contents of a directory"""
        try:
            if path and path.lower() in self.common_locations:
                dir_path = Path(self.common_locations[path.lower()])
            else:
                dir_path = Path(path) if path else Path.cwd()
            
            if not dir_path.exists():
                return f"❌ Directory not found: {dir_path}"
            
            items = list(dir_path.iterdir())
            
            if not items:
                return f"📁 Empty directory: {dir_path}"
            
            result = f"📁 Contents of {dir_path}:\\n"
            
            # Separate folders and files
            folders = [item for item in items if item.is_dir()]
            files = [item for item in items if item.is_file()]
            
            # List folders first
            for folder in sorted(folders):
                result += f"  📂 {folder.name}/\\n"
            
            # Then list files
            for file in sorted(files):
                size = self._get_file_size(file)
                result += f"  📄 {file.name} ({size})\\n"
            
            return result
        except Exception as e:
            return f"❌ Failed to list directory: {e}"
    
    def get_file_info(self, file_path: str) -> str:
        """Get detailed information about a file"""
        try:
            path = Path(file_path)
            
            if not path.exists():
                return f"❌ File not found: {file_path}"
            
            stat = path.stat()
            
            result = f"📋 File Information: {path.name}\\n"
            result += f"  📍 Path: {path.absolute()}\\n"
            result += f"  📏 Size: {self._get_file_size(path)}\\n"
            result += f"  📅 Created: {time.ctime(stat.st_ctime)}\\n"
            result += f"  ✏️ Modified: {time.ctime(stat.st_mtime)}\\n"
            result += f"  👁️ Accessed: {time.ctime(stat.st_atime)}\\n"
            result += f"  🔧 Type: {'Directory' if path.is_dir() else 'File'}\\n"
            
            if path.is_file():
                result += f"  📝 Extension: {path.suffix or 'None'}\\n"
            
            return result
        except Exception as e:
            return f"❌ Failed to get file info: {e}"
    
    def organize_downloads(self) -> str:
        """Organize files in Downloads folder by type"""
        try:
            downloads_path = Path(self.common_locations["downloads"])
            
            if not downloads_path.exists():
                return "❌ Downloads folder not found"
            
            # Define organization categories
            categories = {
                "Images": [".jpg", ".jpeg", ".png", ".gif", ".bmp", ".webp", ".svg"],
                "Documents": [".pdf", ".doc", ".docx", ".txt", ".rtf", ".odt"],
                "Videos": [".mp4", ".avi", ".mkv", ".mov", ".wmv", ".flv", ".webm"],
                "Music": [".mp3", ".wav", ".flac", ".aac", ".ogg", ".wma"],
                "Archives": [".zip", ".rar", ".7z", ".tar", ".gz"],
                "Executables": [".exe", ".msi", ".dmg", ".deb", ".rpm"],
            }
            
            moved_count = 0
            
            for file_path in downloads_path.iterdir():
                if file_path.is_file():
                    file_ext = file_path.suffix.lower()
                    
                    # Find appropriate category
                    for category, extensions in categories.items():
                        if file_ext in extensions:
                            category_folder = downloads_path / category
                            category_folder.mkdir(exist_ok=True)
                            
                            dest_path = category_folder / file_path.name
                            if not dest_path.exists():
                                shutil.move(str(file_path), str(dest_path))
                                moved_count += 1
                            break
            
            return f"✅ Organized {moved_count} files in Downloads folder"
        except Exception as e:
            return f"❌ Failed to organize downloads: {e}"
    
    def _get_file_size(self, path: Path) -> str:
        """Get human-readable file size"""
        try:
            if path.is_file():
                size = path.stat().st_size
                for unit in ['B', 'KB', 'MB', 'GB']:
                    if size < 1024:
                        return f"{size:.1f} {unit}"
                    size /= 1024
                return f"{size:.1f} TB"
            else:
                return "Directory"
        except:
            return "Unknown"
    
    def _get_modified_time(self, path: Path) -> str:
        """Get human-readable modified time"""
        try:
            mtime = path.stat().st_mtime
            return time.strftime("%Y-%m-%d %H:%M", time.localtime(mtime))
        except:
            return "Unknown"
    
    def create_project_structure(self, project_name: str, project_type: str = "general") -> str:
        """Create a standard project structure"""
        try:
            base_path = Path(self.common_locations["documents"]) / "Projects" / project_name
            
            if base_path.exists():
                return f"❌ Project already exists: {project_name}"
            
            # Define project templates
            templates = {
                "python": ["src", "tests", "docs", "requirements.txt", "README.md", ".gitignore"],
                "web": ["src", "public", "assets", "docs", "package.json", "README.md"],
                "general": ["docs", "assets", "README.md"],
                "ai": ["data", "models", "notebooks", "src", "requirements.txt", "README.md"]
            }
            
            structure = templates.get(project_type.lower(), templates["general"])
            
            # Create base directory
            base_path.mkdir(parents=True, exist_ok=True)
            
            # Create structure
            for item in structure:
                if "." in item:  # It's a file
                    (base_path / item).touch()
                else:  # It's a directory
                    (base_path / item).mkdir(exist_ok=True)
            
            return f"✅ Created {project_type} project: {base_path}"
        except Exception as e:
            return f"❌ Failed to create project: {e}"

# Global file manager instance
file_manager = FileManager()

def handle_file_command(command: str, *args) -> str:
    """Handle file-related commands"""
    command = command.lower().strip()
    
    if "create file" in command or "new file" in command:
        if len(args) >= 1:
            content = args[1] if len(args) > 1 else ""
            return file_manager.create_file(args[0], content)
        return "❌ Please specify file path"
    
    elif "create folder" in command or "new folder" in command:
        if len(args) >= 1:
            return file_manager.create_folder(args[0])
        return "❌ Please specify folder path"
    
    elif "delete" in command:
        if len(args) >= 1:
            confirm = len(args) > 1 and args[1].lower() in ['yes', 'confirm', 'true']
            return file_manager.delete_file(args[0], confirm)
        return "❌ Please specify file to delete"
    
    elif "move" in command:
        if len(args) >= 2:
            return file_manager.move_file(args[0], args[1])
        return "❌ Please specify source and destination"
    
    elif "copy" in command:
        if len(args) >= 2:
            return file_manager.copy_file(args[0], args[1])
        return "❌ Please specify source and destination"
    
    elif "search" in command or "find" in command:
        if len(args) >= 1:
            location = args[1] if len(args) > 1 else None
            return file_manager.search_files(args[0], location)
        return "❌ Please specify search pattern"
    
    elif "list" in command or "show" in command:
        location = args[0] if len(args) > 0 else None
        return file_manager.list_directory(location)
    
    elif "info" in command or "details" in command:
        if len(args) >= 1:
            return file_manager.get_file_info(args[0])
        return "❌ Please specify file path"
    
    elif "organize downloads" in command:
        return file_manager.organize_downloads()
    
    elif "create project" in command:
        if len(args) >= 1:
            project_type = args[1] if len(args) > 1 else "general"
            return file_manager.create_project_structure(args[0], project_type)
        return "❌ Please specify project name"
    
    else:
        return f"❌ Unknown file command: {command}"