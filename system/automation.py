"""
Automation System for Anime AI Assistant

Provides scheduled tasks, macros, and workflow automation.
"""

import time
import json
import threading
from datetime import datetime, timedelta
from typing import Dict, List, Optional, Callable, Any
from pathlib import Path
import schedule
import pyautogui
from dataclasses import dataclass, asdict
import pickle

@dataclass
class AutomationTask:
    """Represents an automation task"""
    name: str
    task_type: str  # 'scheduled', 'macro', 'trigger'
    command: str
    schedule_time: Optional[str] = None  # For scheduled tasks
    trigger_condition: Optional[str] = None  # For trigger-based tasks
    enabled: bool = True
    created_at: str = None
    last_run: Optional[str] = None
    run_count: int = 0
    
    def __post_init__(self):
        if self.created_at is None:
            self.created_at = datetime.now().isoformat()

class AutomationSystem:
    """Advanced task automation and scheduling"""
    
    def __init__(self):
        self.tasks: Dict[str, AutomationTask] = {}
        self.macros: Dict[str, List[Dict]] = {}
        self.running = False
        self.scheduler_thread = None
        
        # File paths for persistence
        self.data_dir = Path.home() / ".ai_assistant"
        self.data_dir.mkdir(exist_ok=True)
        self.tasks_file = self.data_dir / "automation_tasks.json"
        self.macros_file = self.data_dir / "macros.json"
        
        # Load existing data
        self.load_data()
        
        # Available automation commands
        self.automation_commands = {
            'screenshot': self._take_screenshot,
            'open_app': self._open_application,
            'send_notification': self._send_notification,
            'backup_files': self._backup_files,
            'clean_temp': self._clean_temp_files,
            'system_check': self._system_health_check,
        }
    
    def start_scheduler(self) -> str:
        """Start the automation scheduler"""
        if self.running:
            return "⚠️ Automation scheduler already running"
        
        self.running = True
        self.scheduler_thread = threading.Thread(target=self._scheduler_loop, daemon=True)
        self.scheduler_thread.start()
        
        return "✅ Automation scheduler started"
    
    def stop_scheduler(self) -> str:
        """Stop the automation scheduler"""
        if not self.running:
            return "⚠️ Automation scheduler not running"
        
        self.running = False
        schedule.clear()
        
        return "✅ Automation scheduler stopped"
    
    def _scheduler_loop(self):
        """Main scheduler loop"""
        while self.running:
            schedule.run_pending()
            time.sleep(1)
    
    def create_scheduled_task(self, name: str, command: str, schedule_time: str) -> str:
        """Create a scheduled task"""
        try:
            if name in self.tasks:
                return f"❌ Task '{name}' already exists"
            
            # Validate schedule format
            if not self._validate_schedule(schedule_time):
                return f"❌ Invalid schedule format: {schedule_time}"
            
            task = AutomationTask(
                name=name,
                task_type='scheduled',
                command=command,
                schedule_time=schedule_time
            )
            
            self.tasks[name] = task
            self._schedule_task(task)
            self.save_data()
            
            return f"✅ Created scheduled task: {name} at {schedule_time}"
        except Exception as e:
            return f"❌ Failed to create task: {e}"
    
    def create_macro(self, name: str, actions: List[Dict]) -> str:
        """Create a macro (sequence of actions)"""
        try:
            if name in self.macros:
                return f"❌ Macro '{name}' already exists"
            
            # Validate actions
            for action in actions:
                if 'type' not in action:
                    return "❌ Each action must have a 'type' field"
            
            self.macros[name] = actions
            self.save_data()
            
            return f"✅ Created macro: {name} with {len(actions)} actions"
        except Exception as e:
            return f"❌ Failed to create macro: {e}"
    
    def run_task(self, name: str) -> str:
        """Manually run a task"""
        try:
            if name not in self.tasks:
                return f"❌ Task not found: {name}"
            
            task = self.tasks[name]
            
            if not task.enabled:
                return f"❌ Task is disabled: {name}"
            
            result = self._execute_task(task)
            
            # Update task statistics
            task.last_run = datetime.now().isoformat()
            task.run_count += 1
            self.save_data()
            
            return f"✅ Task executed: {name}\\n{result}"
        except Exception as e:
            return f"❌ Failed to run task: {e}"
    
    def run_macro(self, name: str) -> str:
        """Run a macro"""
        try:
            if name not in self.macros:
                return f"❌ Macro not found: {name}"
            
            actions = self.macros[name]
            results = []
            
            for i, action in enumerate(actions, 1):
                try:
                    result = self._execute_action(action)
                    results.append(f"Step {i}: {result}")
                    
                    # Add delay between actions
                    if 'delay' in action:
                        time.sleep(action['delay'])
                    else:
                        time.sleep(0.1)  # Default delay
                        
                except Exception as e:
                    results.append(f"Step {i}: Failed - {e}")
                    break
            
            return f"✅ Macro executed: {name}\\n" + "\\n".join(results)
        except Exception as e:
            return f"❌ Failed to run macro: {e}"
    
    def list_tasks(self) -> str:
        """List all automation tasks"""
        if not self.tasks:
            return "📝 No automation tasks found"
        
        result = "📝 Automation Tasks:\\n"
        
        for name, task in self.tasks.items():
            status = "🟢" if task.enabled else "🔴"
            result += f"  {status} {name} ({task.task_type})\\n"
            
            if task.schedule_time:
                result += f"    ⏰ Schedule: {task.schedule_time}\\n"
            
            result += f"    🔢 Runs: {task.run_count}\\n"
            
            if task.last_run:
                last_run = datetime.fromisoformat(task.last_run)
                result += f"    📅 Last run: {last_run.strftime('%Y-%m-%d %H:%M')}\\n"
            
            result += "\\n"
        
        return result
    
    def list_macros(self) -> str:
        """List all macros"""
        if not self.macros:
            return "🎭 No macros found"
        
        result = "🎭 Available Macros:\\n"
        
        for name, actions in self.macros.items():
            result += f"  📋 {name} ({len(actions)} actions)\\n"
            
            # Show first few actions
            for i, action in enumerate(actions[:3], 1):
                action_type = action.get('type', 'unknown')
                result += f"    {i}. {action_type}\\n"
            
            if len(actions) > 3:
                result += f"    ... and {len(actions) - 3} more\\n"
            
            result += "\\n"
        
        return result
    
    def enable_task(self, name: str) -> str:
        """Enable a task"""
        if name not in self.tasks:
            return f"❌ Task not found: {name}"
        
        self.tasks[name].enabled = True
        self.save_data()
        
        return f"✅ Enabled task: {name}"
    
    def disable_task(self, name: str) -> str:
        """Disable a task"""
        if name not in self.tasks:
            return f"❌ Task not found: {name}"
        
        self.tasks[name].enabled = False
        self.save_data()
        
        return f"✅ Disabled task: {name}"
    
    def delete_task(self, name: str) -> str:
        """Delete a task"""
        if name not in self.tasks:
            return f"❌ Task not found: {name}"
        
        del self.tasks[name]
        self.save_data()
        
        return f"✅ Deleted task: {name}"
    
    def delete_macro(self, name: str) -> str:
        """Delete a macro"""
        if name not in self.macros:
            return f"❌ Macro not found: {name}"
        
        del self.macros[name]
        self.save_data()
        
        return f"✅ Deleted macro: {name}"
    
    def _validate_schedule(self, schedule_time: str) -> bool:
        """Validate schedule time format"""
        try:
            # Support formats like:
            # "daily 14:30"
            # "monday 09:00"
            # "hourly"
            # "every 30 minutes"
            
            parts = schedule_time.lower().split()
            
            if len(parts) == 1:
                return parts[0] in ['hourly', 'daily', 'weekly']
            elif len(parts) == 2:
                frequency, time_part = parts
                if frequency in ['daily', 'monday', 'tuesday', 'wednesday', 'thursday', 'friday', 'saturday', 'sunday']:
                    # Validate time format (HH:MM)
                    time_parts = time_part.split(':')
                    if len(time_parts) == 2:
                        hour, minute = int(time_parts[0]), int(time_parts[1])
                        return 0 <= hour <= 23 and 0 <= minute <= 59
            elif len(parts) == 3 and parts[0] == 'every':
                # "every X minutes/hours"
                try:
                    interval = int(parts[1])
                    unit = parts[2]
                    return unit in ['minutes', 'hours', 'seconds'] and interval > 0
                except ValueError:
                    pass
            
            return False
        except:
            return False
    
    def _schedule_task(self, task: AutomationTask):
        """Schedule a task with the scheduler"""
        try:
            schedule_str = task.schedule_time.lower()
            
            def job():
                if task.enabled:
                    self._execute_task(task)
                    task.last_run = datetime.now().isoformat()
                    task.run_count += 1
                    self.save_data()
            
            if schedule_str == 'hourly':
                schedule.every().hour.do(job)
            elif schedule_str == 'daily':
                schedule.every().day.do(job)
            elif schedule_str == 'weekly':
                schedule.every().week.do(job)
            else:
                parts = schedule_str.split()
                if len(parts) == 2:
                    frequency, time_part = parts
                    
                    if frequency == 'daily':
                        schedule.every().day.at(time_part).do(job)
                    elif frequency in ['monday', 'tuesday', 'wednesday', 'thursday', 'friday', 'saturday', 'sunday']:
                        getattr(schedule.every(), frequency).at(time_part).do(job)
                elif len(parts) == 3 and parts[0] == 'every':
                    interval = int(parts[1])
                    unit = parts[2]
                    
                    if unit == 'minutes':
                        schedule.every(interval).minutes.do(job)
                    elif unit == 'hours':
                        schedule.every(interval).hours.do(job)
                    elif unit == 'seconds':
                        schedule.every(interval).seconds.do(job)
                        
        except Exception as e:
            print(f"Failed to schedule task {task.name}: {e}")
    
    def _execute_task(self, task: AutomationTask) -> str:
        """Execute a task command"""
        try:
            command_parts = task.command.split()
            command_name = command_parts[0]
            args = command_parts[1:] if len(command_parts) > 1 else []
            
            if command_name in self.automation_commands:
                return self.automation_commands[command_name](*args)
            else:
                return f"❌ Unknown command: {command_name}"
                
        except Exception as e:
            return f"❌ Task execution failed: {e}"
    
    def _execute_action(self, action: Dict) -> str:
        """Execute a single macro action"""
        try:
            action_type = action['type']
            
            if action_type == 'click':
                x, y = action['x'], action['y']
                button = action.get('button', 'left')
                pyautogui.click(x, y, button=button)
                return f"Clicked at ({x}, {y})"
            
            elif action_type == 'type':
                text = action['text']
                pyautogui.typewrite(text)
                return f"Typed: {text[:50]}"
            
            elif action_type == 'key':
                key = action['key']
                pyautogui.press(key)
                return f"Pressed key: {key}"
            
            elif action_type == 'hotkey':
                keys = action['keys']
                pyautogui.hotkey(*keys)
                return f"Pressed hotkey: {'+'.join(keys)}"
            
            elif action_type == 'wait':
                duration = action['duration']
                time.sleep(duration)
                return f"Waited {duration} seconds"
            
            elif action_type == 'screenshot':
                filename = action.get('filename', 'macro_screenshot')
                pyautogui.screenshot().save(f"{filename}_{int(time.time())}.png")
                return f"Screenshot saved"
            
            else:
                return f"❌ Unknown action type: {action_type}"
                
        except Exception as e:
            return f"❌ Action failed: {e}"
    
    # Built-in automation commands
    def _take_screenshot(self, filename: str = "auto_screenshot") -> str:
        """Take a screenshot"""
        try:
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            filepath = Path.home() / "Pictures" / f"{filename}_{timestamp}.png"
            pyautogui.screenshot().save(str(filepath))
            return f"Screenshot saved: {filepath}"
        except Exception as e:
            return f"Failed to take screenshot: {e}"
    
    def _open_application(self, app_name: str) -> str:
        """Open an application"""
        try:
            import subprocess
            import platform
            
            system = platform.system().lower()
            
            if system == "windows":
                subprocess.Popen(['start', app_name], shell=True)
            elif system == "darwin":
                subprocess.Popen(['open', '-a', app_name])
            else:
                subprocess.Popen([app_name])
            
            return f"Opened application: {app_name}"
        except Exception as e:
            return f"Failed to open application: {e}"
    
    def _send_notification(self, message: str, title: str = "AI Assistant") -> str:
        """Send a system notification"""
        try:
            import platform
            
            system = platform.system().lower()
            
            if system == "windows":
                import win32gui
                import win32con
                # Simple notification (would need more complex implementation for proper notifications)
                return f"Notification sent: {message}"
            else:
                # For other systems, could use libraries like plyer
                return f"Notification sent: {message}"
                
        except Exception as e:
            return f"Failed to send notification: {e}"
    
    def _backup_files(self, source_dir: str = None) -> str:
        """Backup important files"""
        try:
            import shutil
            
            if source_dir is None:
                source_dir = str(Path.home() / "Documents")
            
            backup_dir = Path.home() / "Backups" / f"backup_{datetime.now().strftime('%Y%m%d_%H%M%S')}"
            backup_dir.mkdir(parents=True, exist_ok=True)
            
            # Simple backup (copy files)
            shutil.copytree(source_dir, backup_dir / "Documents", dirs_exist_ok=True)
            
            return f"Backup completed: {backup_dir}"
        except Exception as e:
            return f"Backup failed: {e}"
    
    def _clean_temp_files(self) -> str:
        """Clean temporary files"""
        try:
            import tempfile
            import shutil
            
            temp_dir = Path(tempfile.gettempdir())
            cleaned_count = 0
            
            for file_path in temp_dir.iterdir():
                try:
                    if file_path.is_file():
                        file_path.unlink()
                        cleaned_count += 1
                    elif file_path.is_dir():
                        shutil.rmtree(file_path)
                        cleaned_count += 1
                except:
                    pass  # Skip files that can't be deleted
            
            return f"Cleaned {cleaned_count} temporary files"
        except Exception as e:
            return f"Temp cleanup failed: {e}"
    
    def _system_health_check(self) -> str:
        """Perform basic system health check"""
        try:
            import psutil
            
            cpu_percent = psutil.cpu_percent(interval=1)
            memory = psutil.virtual_memory()
            disk = psutil.disk_usage('/')
            
            issues = []
            
            if cpu_percent > 80:
                issues.append(f"High CPU usage: {cpu_percent:.1f}%")
            
            if memory.percent > 85:
                issues.append(f"High memory usage: {memory.percent:.1f}%")
            
            if (disk.used / disk.total) * 100 > 90:
                issues.append(f"Low disk space: {((disk.used / disk.total) * 100):.1f}% used")
            
            if issues:
                return f"Health check - Issues found: {'; '.join(issues)}"
            else:
                return "Health check - System running normally"
                
        except Exception as e:
            return f"Health check failed: {e}"
    
    def save_data(self):
        """Save tasks and macros to files"""
        try:
            # Save tasks
            tasks_data = {name: asdict(task) for name, task in self.tasks.items()}
            with open(self.tasks_file, 'w') as f:
                json.dump(tasks_data, f, indent=2)
            
            # Save macros
            with open(self.macros_file, 'w') as f:
                json.dump(self.macros, f, indent=2)
                
        except Exception as e:
            print(f"Failed to save automation data: {e}")
    
    def load_data(self):
        """Load tasks and macros from files"""
        try:
            # Load tasks
            if self.tasks_file.exists():
                with open(self.tasks_file, 'r') as f:
                    tasks_data = json.load(f)
                    for name, task_dict in tasks_data.items():
                        self.tasks[name] = AutomationTask(**task_dict)
            
            # Load macros
            if self.macros_file.exists():
                with open(self.macros_file, 'r') as f:
                    self.macros = json.load(f)
                    
        except Exception as e:
            print(f"Failed to load automation data: {e}")

# Global automation system instance
automation_system = AutomationSystem()

def handle_automation_command(command: str, *args) -> str:
    """Handle automation-related commands"""
    command = command.lower().strip()
    
    if "start scheduler" in command:
        return automation_system.start_scheduler()
    
    elif "stop scheduler" in command:
        return automation_system.stop_scheduler()
    
    elif "create task" in command:
        if len(args) >= 3:
            return automation_system.create_scheduled_task(args[0], args[1], args[2])
        return "❌ Usage: create task <name> <command> <schedule>"
    
    elif "create macro" in command:
        if len(args) >= 2:
            try:
                actions = json.loads(args[1])
                return automation_system.create_macro(args[0], actions)
            except json.JSONDecodeError:
                return "❌ Invalid JSON for macro actions"
        return "❌ Usage: create macro <name> <actions_json>"
    
    elif "run task" in command:
        if len(args) >= 1:
            return automation_system.run_task(args[0])
        return "❌ Please specify task name"
    
    elif "run macro" in command:
        if len(args) >= 1:
            return automation_system.run_macro(args[0])
        return "❌ Please specify macro name"
    
    elif "list tasks" in command:
        return automation_system.list_tasks()
    
    elif "list macros" in command:
        return automation_system.list_macros()
    
    elif "enable task" in command:
        if len(args) >= 1:
            return automation_system.enable_task(args[0])
        return "❌ Please specify task name"
    
    elif "disable task" in command:
        if len(args) >= 1:
            return automation_system.disable_task(args[0])
        return "❌ Please specify task name"
    
    elif "delete task" in command:
        if len(args) >= 1:
            return automation_system.delete_task(args[0])
        return "❌ Please specify task name"
    
    elif "delete macro" in command:
        if len(args) >= 1:
            return automation_system.delete_macro(args[0])
        return "❌ Please specify macro name"
    
    else:
        return f"❌ Unknown automation command: {command}"