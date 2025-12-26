from fastapi import FastAPI, Header, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import FileResponse
from pydantic import BaseModel
import subprocess, os, pyautogui, time, uuid

app = FastAPI()

# ---------------- CORS ----------------
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)

# ---------------- SECURITY ----------------
SECRET_TOKEN = "JARVIS_SECRET_123"

class CommandRequest(BaseModel):
    command: str

# ---------------- CMD STYLE OPEN ----------------
def open_anything_windows(target: str):
    subprocess.Popen(f'start "" "{target}"', shell=True)

# ---------------- SEARCH LOCATIONS ----------------
SEARCH_LOCATIONS = [
    os.path.join(os.path.expanduser("~"), "Desktop"),
    os.path.join(os.path.expanduser("~"), "Documents"),
    os.path.join(os.path.expanduser("~"), "Downloads"),
    r"C:\Program Files",
    r"C:\Program Files (x86)",
]

def find_file_or_folder(name: str):
    name = name.lower()
    for base in SEARCH_LOCATIONS:
        if not os.path.exists(base):
            continue
        for root, dirs, files in os.walk(base):
            for d in dirs:
                if name in d.lower():
                    return os.path.join(root, d)
            for f in files:
                if name in f.lower():
                    return os.path.join(root, f)
    return None

# ---------------- VOICE SEQUENCE ENGINE ----------------
def execute_sequence(command: str):
    steps = command.lower().split(" and ")

    for step in steps:
        step = step.strip()

        if step.startswith("open "):
            target = step.replace("open", "").strip()
            open_anything_windows(target)
            time.sleep(3)

        elif step.startswith("type "):
            text = step.replace("type", "").strip()
            pyautogui.typewrite(text)
            time.sleep(0.5)
            pyautogui.press("enter")

# ---------------- COMMAND ENDPOINT ----------------
@app.post("/command")
def handle_command(
    data: CommandRequest,
    authorization: str = Header(None)
):
    if authorization != f"Bearer {SECRET_TOKEN}":
        raise HTTPException(status_code=401, detail="Unauthorized")

    cmd = data.command.strip()

    try:
        # ---- MULTI STEP VOICE ----
        if " and " in cmd.lower():
            execute_sequence(cmd)
            return {"response": f"Executed: {cmd}"}

        # ---- OPEN ----
        if cmd.lower().startswith("open "):
            target = cmd[5:].strip()
            try:
                open_anything_windows(target)
                return {"response": f"Opening: {target}"}
            except Exception:
                path = find_file_or_folder(target)
                if path:
                    subprocess.Popen(f'explorer "{path}"', shell=True)
                    return {"response": f"Opened: {path}"}
                return {"response": f"Not found: {target}"}

        # ---- TYPE ----
        if cmd.lower().startswith("type "):
            text = cmd[5:]
            time.sleep(1)
            pyautogui.typewrite(text)
            return {"response": f"Typed: {text}"}

        # ---- ENTER ----
        if cmd.lower() == "enter":
            pyautogui.press("enter")
            return {"response": "Pressed Enter"}

        return {"response": "Command not understood"}

    except Exception as e:
        return {"response": f"Error: {str(e)}"}

# ---------------- SCREEN CAPTURE ENDPOINT ----------------
@app.get("/screen")
def get_screen(authorization: str = Header(None)):
    if authorization != f"Bearer {SECRET_TOKEN}":
        raise HTTPException(status_code=401, detail="Unauthorized")

    filename = f"screen_{uuid.uuid4().hex}.png"
    screenshot = pyautogui.screenshot()
    screenshot.save(filename)

    return FileResponse(
        path=filename,
        media_type="image/png",
        filename="screen.png"
    )

