import sys
from pathlib import Path

SUBSYSTEM_ROOT = Path(__file__).resolve().parent
if str(SUBSYSTEM_ROOT) not in sys.path:
    sys.path.insert(0, str(SUBSYSTEM_ROOT))

def launch_cerberox():
    try:
        from blood_stream import k3rbeye
        app = k3rbeye()
        app.mainloop()
    except Exception as e:
        print(f"[CERBEROX // FALLBACK] Subsistema visual aislado por error: {e}")
        print("[CERBEROX // AUTOMATA] Ejecutando motor de arbitraje en modo headless...")

if __name__ == "__main__":
    launch_cerberox()
