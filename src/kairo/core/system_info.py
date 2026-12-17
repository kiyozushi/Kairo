import getpass
import platform
import os

def get_username():
    """Get the current user's username"""
    return getpass.getuser()

def get_hostname():
    """Get the current user's hostname"""
    return platform.node()

def get_kernel_version():
    """Get the current user's kernel version"""
    return platform.release()

def get_architecture():
    """Gets the user's current CPU architecture"""
    return platform.machine()

def get_os_name():
    """Get the Linux distro's display name"""
    os_info = platform.freedesktop_os_release()
    return os_info.get("PRETTY_NAME", "Unknown")

def get_wm():
    """Gets the current user's window manager"""
    if os.getenv("NIRI_SOCKET"):
        return "Niri"
    return os.getenv("XDG_CURRENT_DESKTOP") or "Unknown"

def get_session_type():
    """Gets the current session type"""
    session_type = os.getenv("XDG_SESSION_TYPE") or "Unknown"
    return session_type.capitalize()

def get_python_version():
    """Gets the user's current python version"""
    return platform.python_version()

if __name__ == "__main__":
    print(f"Username: {get_username()}")
    print(f"Hostname: {get_hostname()}")
    print(f"Kernel: {get_kernel_version()}")
    print(f"CPU: {get_architecture()}")
    print(f"OS: {get_os_name()}")
    print(f"Window Manager: {get_wm()} ({get_session_type()})")
    print(f"Python: {get_python_version()}")