"""
System Information Module for Anime AI Assistant

Provides system monitoring, hardware info, and performance data.
"""

import psutil
import platform
import subprocess
import json
import time
from datetime import datetime, timedelta
from typing import Dict, List, Optional
import socket
import requests
from pathlib import Path

class SystemInfo:
    """System information and monitoring"""
    
    def __init__(self):
        self.system = platform.system()
        self.start_time = time.time()
    
    def get_basic_info(self) -> str:
        """Get basic system information"""
        try:
            uname = platform.uname()
            
            result = "💻 System Information:\\n"
            result += f"  🖥️ System: {uname.system}\\n"
            result += f"  📋 Node: {uname.node}\\n"
            result += f"  🔢 Release: {uname.release}\\n"
            result += f"  📦 Version: {uname.version}\\n"
            result += f"  🏗️ Machine: {uname.machine}\\n"
            result += f"  ⚙️ Processor: {uname.processor or platform.processor()}\\n"
            result += f"  🐍 Python: {platform.python_version()}\\n"
            
            return result
        except Exception as e:
            return f"❌ Failed to get system info: {e}"
    
    def get_cpu_info(self) -> str:
        """Get detailed CPU information"""
        try:
            cpu_count = psutil.cpu_count()
            cpu_count_logical = psutil.cpu_count(logical=True)
            cpu_freq = psutil.cpu_freq()
            cpu_percent = psutil.cpu_percent(interval=1, percpu=True)
            cpu_avg = sum(cpu_percent) / len(cpu_percent)
            
            result = "🔧 CPU Information:\\n"
            result += f"  📊 Physical cores: {cpu_count}\\n"
            result += f"  🔀 Logical cores: {cpu_count_logical}\\n"
            
            if cpu_freq:
                result += f"  ⚡ Current frequency: {cpu_freq.current:.2f} MHz\\n"
                result += f"  📈 Max frequency: {cpu_freq.max:.2f} MHz\\n"
                result += f"  📉 Min frequency: {cpu_freq.min:.2f} MHz\\n"
            
            result += f"  📊 Overall usage: {cpu_avg:.1f}%\\n"
            result += f"  📊 Per-core usage: {', '.join(f'{p:.1f}%' for p in cpu_percent)}\\n"
            
            return result
        except Exception as e:
            return f"❌ Failed to get CPU info: {e}"
    
    def get_memory_info(self) -> str:
        """Get memory (RAM) information"""
        try:
            memory = psutil.virtual_memory()
            swap = psutil.swap_memory()
            
            result = "🧠 Memory Information:\\n"
            result += f"  📊 Total RAM: {self._bytes_to_human(memory.total)}\\n"
            result += f"  💚 Available: {self._bytes_to_human(memory.available)}\\n"
            result += f"  🔴 Used: {self._bytes_to_human(memory.used)} ({memory.percent:.1f}%)\\n"
            result += f"  💾 Free: {self._bytes_to_human(memory.free)}\\n"
            
            if swap.total > 0:
                result += f"  🔄 Swap Total: {self._bytes_to_human(swap.total)}\\n"
                result += f"  🔄 Swap Used: {self._bytes_to_human(swap.used)} ({swap.percent:.1f}%)\\n"
            
            return result
        except Exception as e:
            return f"❌ Failed to get memory info: {e}"
    
    def get_disk_info(self) -> str:
        """Get disk/storage information"""
        try:
            result = "💾 Disk Information:\\n"
            
            # Get all disk partitions
            partitions = psutil.disk_partitions()
            
            for partition in partitions:
                try:
                    usage = psutil.disk_usage(partition.mountpoint)
                    
                    result += f"  📂 {partition.device}\\n"
                    result += f"    🗂️ Mountpoint: {partition.mountpoint}\\n"
                    result += f"    📋 File system: {partition.fstype}\\n"
                    result += f"    📊 Total: {self._bytes_to_human(usage.total)}\\n"
                    result += f"    💚 Free: {self._bytes_to_human(usage.free)}\\n"
                    result += f"    🔴 Used: {self._bytes_to_human(usage.used)} ({usage.used/usage.total*100:.1f}%)\\n"
                    result += "\\n"
                except PermissionError:
                    result += f"  📂 {partition.device} - Permission denied\\n"
            
            return result
        except Exception as e:
            return f"❌ Failed to get disk info: {e}"
    
    def get_network_info(self) -> str:
        """Get network information"""
        try:
            result = "🌐 Network Information:\\n"
            
            # Get network interfaces
            if_addrs = psutil.net_if_addrs()
            if_stats = psutil.net_if_stats()
            
            for interface_name, interface_addresses in if_addrs.items():
                result += f"  🔌 {interface_name}:\\n"
                
                # Get interface statistics
                if interface_name in if_stats:
                    stats = if_stats[interface_name]
                    result += f"    📊 Status: {'Up' if stats.isup else 'Down'}\\n"
                    result += f"    ⚡ Speed: {stats.speed} Mbps\\n"
                
                # Get addresses
                for address in interface_addresses:
                    if str(address.family) == 'AddressFamily.AF_INET':
                        result += f"    📍 IPv4: {address.address}\\n"
                        result += f"    📍 Netmask: {address.netmask}\\n"
                    elif str(address.family) == 'AddressFamily.AF_INET6':
                        result += f"    📍 IPv6: {address.address}\\n"
                
                result += "\\n"
            
            # Get network I/O statistics
            net_io = psutil.net_io_counters()
            result += f"  📊 Network I/O:\\n"
            result += f"    📤 Bytes sent: {self._bytes_to_human(net_io.bytes_sent)}\\n"
            result += f"    📥 Bytes received: {self._bytes_to_human(net_io.bytes_recv)}\\n"
            result += f"    📤 Packets sent: {net_io.packets_sent:,}\\n"
            result += f"    📥 Packets received: {net_io.packets_recv:,}\\n"
            
            return result
        except Exception as e:
            return f"❌ Failed to get network info: {e}"
    
    def get_battery_info(self) -> str:
        """Get battery information (if available)"""
        try:
            battery = psutil.sensors_battery()
            
            if battery is None:
                return "🔋 No battery detected (desktop computer)"
            
            result = "🔋 Battery Information:\\n"
            result += f"  📊 Charge: {battery.percent:.1f}%\\n"
            result += f"  🔌 Power plugged: {'Yes' if battery.power_plugged else 'No'}\\n"
            
            if not battery.power_plugged and battery.secsleft != psutil.POWER_TIME_UNLIMITED:
                hours, remainder = divmod(battery.secsleft, 3600)
                minutes = remainder // 60
                result += f"  ⏰ Time left: {hours}h {minutes}m\\n"
            
            return result
        except Exception as e:
            return f"❌ Failed to get battery info: {e}"
    
    def get_temperature_info(self) -> str:
        """Get temperature information (if available)"""
        try:
            temps = psutil.sensors_temperatures()
            
            if not temps:
                return "🌡️ Temperature sensors not available"
            
            result = "🌡️ Temperature Information:\\n"
            
            for name, entries in temps.items():
                result += f"  🔥 {name}:\\n"
                for entry in entries:
                    temp_name = entry.label or "Temperature"
                    result += f"    📊 {temp_name}: {entry.current:.1f}°C"
                    if entry.high:
                        result += f" (High: {entry.high:.1f}°C)"
                    if entry.critical:
                        result += f" (Critical: {entry.critical:.1f}°C)"
                    result += "\\n"
            
            return result
        except Exception as e:
            return f"❌ Failed to get temperature info: {e}"
    
    def get_running_processes(self, limit: int = 10) -> str:
        """Get top running processes by CPU usage"""
        try:
            processes = []
            
            for proc in psutil.process_iter(['pid', 'name', 'cpu_percent', 'memory_percent']):
                try:
                    proc_info = proc.info
                    if proc_info['cpu_percent'] is not None:
                        processes.append(proc_info)
                except (psutil.NoSuchProcess, psutil.AccessDenied):
                    pass
            
            # Sort by CPU usage
            processes.sort(key=lambda x: x['cpu_percent'], reverse=True)
            
            result = f"⚙️ Top {limit} Processes (by CPU usage):\\n"
            
            for i, proc in enumerate(processes[:limit], 1):
                result += f"  {i}. {proc['name']} (PID: {proc['pid']})\\n"
                result += f"     💻 CPU: {proc['cpu_percent']:.1f}% | 🧠 Memory: {proc['memory_percent']:.1f}%\\n"
            
            return result
        except Exception as e:
            return f"❌ Failed to get process info: {e}"
    
    def get_uptime(self) -> str:
        """Get system uptime"""
        try:
            boot_time = psutil.boot_time()
            uptime_seconds = time.time() - boot_time
            
            uptime_str = str(timedelta(seconds=int(uptime_seconds)))
            boot_datetime = datetime.fromtimestamp(boot_time)
            
            result = "⏰ System Uptime:\\n"
            result += f"  🕐 Uptime: {uptime_str}\\n"
            result += f"  🚀 Boot time: {boot_datetime.strftime('%Y-%m-%d %H:%M:%S')}\\n"
            
            return result
        except Exception as e:
            return f"❌ Failed to get uptime: {e}"
    
    def get_internet_speed(self) -> str:
        """Test internet connection speed (basic ping test)"""
        try:
            start_time = time.time()
            
            # Test connectivity to multiple servers
            servers = [
                "8.8.8.8",      # Google DNS
                "1.1.1.1",      # Cloudflare DNS
                "208.67.222.222" # OpenDNS
            ]
            
            results = []
            
            for server in servers:
                try:
                    # Simple socket connection test
                    sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
                    sock.settimeout(3)
                    start = time.time()
                    result = sock.connect_ex((server, 53))  # DNS port
                    end = time.time()
                    sock.close()
                    
                    if result == 0:
                        ping_time = (end - start) * 1000
                        results.append(ping_time)
                except:
                    pass
            
            if results:
                avg_ping = sum(results) / len(results)
                result_text = "🌐 Internet Connection:\\n"
                result_text += f"  📶 Status: Connected\\n"
                result_text += f"  ⚡ Average ping: {avg_ping:.1f}ms\\n"
                
                if avg_ping < 50:
                    result_text += f"  📊 Connection quality: Excellent\\n"
                elif avg_ping < 100:
                    result_text += f"  📊 Connection quality: Good\\n"
                elif avg_ping < 200:
                    result_text += f"  📊 Connection quality: Fair\\n"
                else:
                    result_text += f"  📊 Connection quality: Poor\\n"
                
                return result_text
            else:
                return "🌐 Internet Connection: Offline or unreachable"
            
        except Exception as e:
            return f"❌ Failed to test internet: {e}"
    
    def get_system_performance(self) -> str:
        """Get overall system performance summary"""
        try:
            cpu_percent = psutil.cpu_percent(interval=1)
            memory = psutil.virtual_memory()
            disk = psutil.disk_usage('/')
            
            result = "📊 System Performance Summary:\\n"
            result += f"  💻 CPU Usage: {cpu_percent:.1f}%\\n"
            result += f"  🧠 Memory Usage: {memory.percent:.1f}%\\n"
            result += f"  💾 Disk Usage: {(disk.used/disk.total)*100:.1f}%\\n"
            
            # Performance rating
            issues = []
            if cpu_percent > 80:
                issues.append("High CPU usage")
            if memory.percent > 85:
                issues.append("High memory usage")
            if (disk.used/disk.total)*100 > 90:
                issues.append("Low disk space")
            
            if not issues:
                result += f"  ✅ Performance: Good\\n"
            else:
                result += f"  ⚠️ Issues: {', '.join(issues)}\\n"
            
            return result
        except Exception as e:
            return f"❌ Failed to get performance info: {e}"
    
    def _bytes_to_human(self, bytes_value: int) -> str:
        """Convert bytes to human readable format"""
        for unit in ['B', 'KB', 'MB', 'GB', 'TB']:
            if bytes_value < 1024.0:
                return f"{bytes_value:.1f} {unit}"
            bytes_value /= 1024.0
        return f"{bytes_value:.1f} PB"
    
    def get_installed_software(self) -> str:
        """Get list of installed software (Windows only)"""
        if self.system != "Windows":
            return "❌ Software list only available on Windows"
        
        try:
            import winreg
            
            result = "📦 Installed Software (sample):\\n"
            
            # Registry paths to check
            paths = [
                r"SOFTWARE\\Microsoft\\Windows\\CurrentVersion\\Uninstall",
                r"SOFTWARE\\WOW6432Node\\Microsoft\\Windows\\CurrentVersion\\Uninstall"
            ]
            
            software_list = []
            
            for path in paths:
                try:
                    with winreg.OpenKey(winreg.HKEY_LOCAL_MACHINE, path) as key:
                        for i in range(winreg.QueryInfoKey(key)[0]):
                            try:
                                subkey_name = winreg.EnumKey(key, i)
                                with winreg.OpenKey(key, subkey_name) as subkey:
                                    try:
                                        name = winreg.QueryValueEx(subkey, "DisplayName")[0]
                                        version = winreg.QueryValueEx(subkey, "DisplayVersion")[0]
                                        software_list.append(f"{name} (v{version})")
                                    except FileNotFoundError:
                                        pass
                            except OSError:
                                pass
                except FileNotFoundError:
                    pass
            
            # Show first 15 software items
            for i, software in enumerate(sorted(software_list)[:15], 1):
                result += f"  {i}. {software}\\n"
            
            if len(software_list) > 15:
                result += f"  ... and {len(software_list) - 15} more\\n"
            
            return result
        except Exception as e:
            return f"❌ Failed to get software list: {e}"

# Global system info instance
system_info = SystemInfo()

def handle_system_command(command: str, *args) -> str:
    """Handle system information commands"""
    command = command.lower().strip()
    
    if "basic info" in command or "system info" in command:
        return system_info.get_basic_info()
    
    elif "cpu" in command:
        return system_info.get_cpu_info()
    
    elif "memory" in command or "ram" in command:
        return system_info.get_memory_info()
    
    elif "disk" in command or "storage" in command:
        return system_info.get_disk_info()
    
    elif "network" in command:
        return system_info.get_network_info()
    
    elif "battery" in command:
        return system_info.get_battery_info()
    
    elif "temperature" in command:
        return system_info.get_temperature_info()
    
    elif "processes" in command:
        limit = int(args[0]) if len(args) > 0 else 10
        return system_info.get_running_processes(limit)
    
    elif "uptime" in command:
        return system_info.get_uptime()
    
    elif "internet" in command or "connection" in command:
        return system_info.get_internet_speed()
    
    elif "performance" in command:
        return system_info.get_system_performance()
    
    elif "software" in command or "programs" in command:
        return system_info.get_installed_software()
    
    else:
        return f"❌ Unknown system command: {command}"