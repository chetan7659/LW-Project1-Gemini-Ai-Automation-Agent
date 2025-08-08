"""
ops_executor.py
- small helper operations (system info, mock scheduling, etc.)
"""

import platform
import os

def run_ops_task(details: str) -> str:
    t = details.lower()
    if "system info" in t or "system" in t or "status" in t:
        return get_system_info()
    if "backup" in t:
        return f"⚙️ (Mock) Scheduled backup: {details}"
    return f"⚙️ (Mock) Performed ops task: {details}"

def get_system_info() -> str:
    return (
        f"System: {platform.system()}\n"
        f"Node: {platform.node()}\n"
        f"Release: {platform.release()}\n"
        f"Version: {platform.version()}\n"
        f"Machine: {platform.machine()}\n"
        f"Processor: {platform.processor()}\n"
        f"CPU count: {os.cpu_count()}"
    )
