"""Standalone updater script executed outside main application to safely replace binaries, perform backups, verify installations, and handle rollbacks."""

import os
import sys
import time
import shutil
import zipfile
import argparse
import subprocess
from pathlib import Path

# Add project root to sys.path if needed
project_root = Path(__file__).resolve().parent.parent.parent
if str(project_root) not in sys.path:
    sys.path.insert(0, str(project_root))

from all_downloader.services.update_service import log_updater_event


def wait_for_parent_process(pid: int, timeout_sec: int = 15):
    """Wait for parent AS Downloader process to terminate cleanly."""
    if pid <= 0:
        return

    log_updater_event(f"Waiting for parent process (PID: {pid}) to close...")
    start_t = time.time()

    import psutil
    while time.time() - start_t < timeout_sec:
        if not psutil.pid_exists(pid):
            log_updater_event(f"Parent process {pid} has terminated.")
            return
        time.sleep(0.5)

    # Force terminate if still running after timeout
    try:
        if psutil.pid_exists(pid):
            log_updater_event(f"Parent process {pid} timed out; attempting graceful terminate...", level="WARNING")
            p = psutil.Process(pid)
            p.terminate()
            p.wait(timeout=3)
    except Exception as e:
        log_updater_event(f"Error terminating parent process: {e}", level="WARNING")


def create_backup(app_dir: Path) -> Path:
    """Create backup directory of current application binaries."""
    backup_dir = app_dir.parent / f"{app_dir.name}_backup_temp"
    if backup_dir.exists():
        shutil.rmtree(backup_dir, ignore_errors=True)

    log_updater_event(f"Creating application backup at {backup_dir}")
    shutil.copytree(app_dir, backup_dir, dirs_exist_ok=True)
    return backup_dir


def restore_backup(backup_dir: Path, app_dir: Path):
    """Restore application files from backup directory if installation fails."""
    log_updater_event(f"Restoring backup from {backup_dir} to {app_dir}", level="WARNING")
    if app_dir.exists():
        for item in app_dir.iterdir():
            try:
                if item.is_dir():
                    shutil.rmtree(item)
                else:
                    item.unlink()
            except Exception:
                pass
    
    for item in backup_dir.iterdir():
        if item.is_dir():
            shutil.copytree(item, app_dir / item.name, dirs_exist_ok=True)
        else:
            shutil.copy2(item, app_dir / item.name)


def main():
    parser = argparse.ArgumentParser(description="AS Downloader Standalone Updater")
    parser.add_argument("--pid", type=int, default=0, help="Parent process ID to wait for")
    parser.add_argument("--update-file", type=str, required=True, help="Downloaded update package path")
    parser.add_argument("--app-dir", type=str, required=True, help="Target application directory")
    parser.add_argument("--target-exe", type=str, required=True, help="Main application executable/script to restart")
    parser.add_argument("--version", type=str, default="", help="Target version string")

    args = parser.parse_args()

    log_updater_event(f"=== Standalone Updater Launched for Version {args.version} ===")
    
    # Step 1: Wait for parent app to exit
    wait_for_parent_process(args.pid)

    app_dir = Path(args.app_dir).resolve()
    update_file = Path(args.update_file).resolve()
    target_exe = Path(args.target_exe).resolve()

    if not update_file.exists():
        log_updater_event(f"Update package missing: {update_file}", level="ERROR")
        sys.exit(1)

    backup_dir = None
    success = False

    try:
        # Step 2: Create backup
        if app_dir.exists():
            backup_dir = create_backup(app_dir)

        # Step 3: Install update payload
        log_updater_event(f"Installing update package: {update_file.name}")

        if update_file.suffix.lower() == ".zip":
            with zipfile.ZipFile(update_file, "r") as zip_ref:
                zip_ref.extractall(app_dir)
            log_updater_event("Zip package extracted successfully.")

        elif update_file.suffix.lower() == ".exe":
            # Run installer quietly if it's an installer executable
            log_updater_event("Executing installer binary...")
            proc = subprocess.run([str(update_file), "/S", "/VERYSILENT", "/quiet"], capture_output=True, text=True)
            if proc.returncode != 0:
                log_updater_event(f"Installer exit code {proc.returncode}: {proc.stderr}", level="WARNING")

        # Step 4: Verify post-installation integrity
        if target_exe.exists() or (app_dir / "main.py").exists():
            success = True
            log_updater_event("Post-installation verification PASSED.")
        else:
            log_updater_event("Post-installation verification FAILED: Target executable missing.", level="ERROR")

    except Exception as e:
        log_updater_event(f"Update execution failed: {str(e)}", level="ERROR")

    # Step 5: Rollback if installation failed
    if not success and backup_dir and backup_dir.exists():
        try:
            restore_backup(backup_dir, app_dir)
            log_updater_event("Rollback completed. Restored previous version.")
        except Exception as r_err:
            log_updater_event(f"Rollback error: {r_err}", level="ERROR")

    # Cleanup backup directory if successful
    if success and backup_dir and backup_dir.exists():
        try:
            shutil.rmtree(backup_dir, ignore_errors=True)
        except Exception:
            pass

    # Step 6: Restart AS Downloader
    log_updater_event(f"Restarting AS Downloader via {target_exe}")
    try:
        if str(target_exe).endswith(".py"):
            subprocess.Popen([sys.executable, str(target_exe)])
        else:
            subprocess.Popen([str(target_exe)])
    except Exception as launch_err:
        log_updater_event(f"Failed to restart application: {launch_err}", level="ERROR")

    sys.exit(0 if success else 1)


if __name__ == "__main__":
    main()
