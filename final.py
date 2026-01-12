from datetime import datetime
from pywinauto import Application
import pyautogui
import time
import os
from g_sheet_updater import update_client_statuses_from_csv
# ---------- CONFIG ----------
APP_PATH = r"C:\ProWin24\32bit\ProSeriesLauncher.exe"  # Update this to match actual path
NAME_TO_ENTER = "John Doe"
DELAY = 0.5
RIGHT_PRESS_COUNT = 9
UP_PRESS_COUNT = 1
EXPORT_DIR = r"C:\ProWin24\common\Exports"
APP_WINDOW_TITLE_HINT = "ProSeries"
PROSERIES_PATH = r"C:\ProWin24\32bit\ProSeriesLauncher.exe"

#-------------Pywinauto code (opens app and focus to the homebase window)----------------#

# Connect to running ProSeries
def open_and_focus_app():
    app = Application(backend="uia").start(f'"{PROSERIES_PATH}"')
    # Step 1: Welcome window
    print("waiting for 45 seconds")
    time.sleep(40)

    app = Application(backend="uia").connect(title_re=".*ProSeries.*")

    welcome_window = app.window(title="Welcome to ProSeries ")  # exact title
    welcome_window.wait("visible ready", timeout=20)
    print("[STEP 1] Welcome window detected")
    # Bring the window into focus
    welcome_window.set_focus()
    print("[STEP 1] Welcome window focused")
    # Click the Evaluate button
    welcome_window.child_window(title="Evaluate", control_type="Button").click_input()
    print("[STEP 2] Evaluate button clicked")
    print("waiting for 40 seconds")
    time.sleep(40)
    #Click HombeBase and then Export-View
    main_window = app.window(title_re=".*ProSeries Professional - Evaluation.*")
    main_window.wait("visible ready", timeout=10)
    main_window.set_focus()
    # print("[INFO] Main window focused and ready.")
    # homebase_ctrl = None
    # for ctrl in main_window.descendants():
    #     text = ctrl.window_text().strip()
    #     if text.lower() == "homebase":
    #         homebase_ctrl = ctrl
    #         break
    # if not homebase_ctrl:
    #     raise Exception("[ERROR] Could not find 'HomeBase' navigation control")
    # print("[ACTION] Clicking 'HomeBase'...")
    # homebase_ctrl.set_focus()
    # homebase_ctrl.click_input()
    # time.sleep(1.2) 

#-------------PyWinGui code (manually right clicks then down then save file with unique name and load the csv to code)----------------#

def perform_sequence(name_to_enter, right_count, up_count):
    print("[INFO] Performing key sequence...")
    print("pressring alt")
    pyautogui.keyDown("alt")   # alt = option on Mac, use alt in Windows
    pyautogui.press("f")
    pyautogui.keyUp("alt")
    time.sleep(DELAY)

    for _ in range(right_count):
        pyautogui.press("right")
        time.sleep(DELAY)

    for _ in range(up_count):
        pyautogui.press("up")
        time.sleep(DELAY)

    pyautogui.press("enter")
    time.sleep(4)

    pyautogui.write(name_to_enter)
    time.sleep(DELAY)

    pyautogui.press("enter")
    time.sleep(DELAY)
    pyautogui.press("enter")
    print("[INFO] Sequence completed ✅")

def generate_export_filename():
    """Generate a unique filename like proseries-YYYYMMDD-HHMM.csv"""
    timestamp = datetime.now().strftime("%Y%m%d-%H%M")
    return f"proseries-{timestamp}.csv"

def load_and_print_csv(file_path):
    """Load a CSV and print its name and contents to console."""
    print(f"[INFO] Loaded: {os.path.basename(file_path)}")
    try:
        with open(file_path, mode="r", newline="", encoding="utf-8", errors="replace") as f:
            reader = csv.reader(f)
            for row in reader:
                print(",".join(row))
    except (OSError, UnicodeDecodeError, csv.Error) as e:
        print(f"[ERROR] Failed to read CSV: {e}")

if __name__ == "__main__":
    unique_filename = generate_export_filename()
    open_and_focus_app()
    perform_sequence(unique_filename, RIGHT_PRESS_COUNT, UP_PRESS_COUNT)
    export_path = os.path.join(EXPORT_DIR, unique_filename)
    print(f"[INFO] Waiting for file at: {export_path}")
    time.sleep(2)
     
    SHEET_ID = "1AJCFFYmbEMhWPw1mpWhhO_pFpvVdoLCD54qyfGAnEI8"
    CREDENTIALS = "service_account.json"
    SHEET_NAME = "Clients"

    update_client_statuses_from_csv(csv_path=export_path, credentials_path=CREDENTIALS, sheet_id=SHEET_ID, sheet_name=SHEET_NAME)

    print("Google sheet Update complete!")
    if wait_for_file(export_path):
        load_and_print_csv(export_path)
    else:
        print("[ERROR] Timed out waiting for exported CSV file.")