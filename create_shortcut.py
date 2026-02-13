# -*- coding: utf-8 -*-
import os
import sys
import win32com.client

def create_shortcut():
    try:
        shell = win32com.client.Dispatch("WScript.Shell")
        desktop = shell.SpecialFolders("Desktop")
        path = os.path.join(desktop, "Banka Hesabi.lnk")
        
        # Determine pythonw executable
        python_exe = sys.executable
        pythonw_exe = python_exe.replace("python.exe", "pythonw.exe")
        
        if not os.path.exists(pythonw_exe):
            print(f"Warning: pythonw.exe not found at {pythonw_exe}, using python.exe")
            target = python_exe
        else:
            target = pythonw_exe

        wDir = os.path.dirname(os.path.abspath(__file__))
        script_path = os.path.join(wDir, "main_gui.py")
        
        # Verify paths
        print(f"Desktop: {desktop}")
        print(f"Shortcut Path: {path}")
        print(f"Target: {target}")
        print(f"Working Dir: {wDir}")
        print(f"Script Path: {script_path}")

        if not os.path.exists(wDir):
             raise FileNotFoundError(f"Working directory does not exist: {wDir}")
        if not os.path.exists(script_path):
             raise FileNotFoundError(f"Script file does not exist: {script_path}")

        icon = os.path.join(wDir, "src", "gui", "assets", "icon.ico") 
        
        # shell = win32com.client.Dispatch("WScript.Shell") # Already dispatched
        # Use pythonw.exe directly to avoid console window
        pythonw_path = os.path.join(wDir, ".venv", "Scripts", "pythonw.exe")
        if not os.path.exists(pythonw_path):
            pythonw_path = os.path.join(wDir, ".venv", "Scripts", "python.exe")
        
        print(f"Creating shortcut with:")
        print(f"  TargetPath: {pythonw_path}")
        print(f"  Arguments: {script_path}")
        print(f"  WorkingDirectory: {wDir}")
        
        shortcut = shell.CreateShortCut(path)
        shortcut.TargetPath = pythonw_path
        shortcut.Arguments = f'"{script_path}"'
        shortcut.WorkingDirectory = wDir
        if os.path.exists(icon):
            shortcut.IconLocation = icon
        shortcut.Save()
        print(f"Shortcut created to run Python GUI directly at: {path}")

        # Create Debug Shortcut (Direct python access)
        debug_path = os.path.join(desktop, "Banka Hesabi (Debug).lnk")
        debug_shortcut = shell.CreateShortCut(debug_path)
        debug_shortcut.TargetPath = sys.executable # python.exe
        debug_shortcut.Arguments = f'"{script_path}"'
        debug_shortcut.WorkingDirectory = wDir
        if os.path.exists(icon):
            debug_shortcut.IconLocation = icon
        debug_shortcut.Save()
        print(f"Debug Shortcut created successfully at: {debug_path}")
        
    except Exception as e:
        print(f"Error creating shortcut: {e}")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    create_shortcut()
