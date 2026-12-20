"""
============================================================
BIGSHADOW LABS | Shadow Core Security
------------------------------------------------------------
Module:  CypherX Engine
Version: 0.1.0-beta "Genesis"
------------------------------------------------------------
@Author:     CypherWolf
@Module:     script_executor.py
@Description: Script Executor Module.
============================================================
"""
import subprocess
from pathlib import Path
import threading

class ScriptExecutor:
    @staticmethod
    def run_script(script_path, output_callback):
        # ROLES-BD-V1: ejecutar módulos exige modules.run (VIGÍA no).
        try:
            from core import sesion as _sesion_roles
            if not _sesion_roles.tiene_permiso("modules.run"):
                output_callback(
                    "Requiere RUNNER: tu rol no ejecuta scripts.")
                return
        except Exception:
            output_callback("NO VALIDADO: permisos no disponibles.")
            return
        def execute():
            try:
                try:
                    from core import registro_eventos as _reg
                    _partes = Path(str(script_path)).parts
                    _ia = next((x for x in _partes if x in
                                ('pnx', 'xnx', 'cpx')), None)
                    _reg.script(script_path, 'inicio', ia=_ia)
                except Exception:
                    _reg = None
                # Usamos bufsize=1 y universal_newlines=False para controlar la salida mejor
                process = subprocess.Popen(
                    ['bash', str(script_path)],
                    stdout=subprocess.PIPE,
                    stderr=subprocess.STDOUT, # Unimos el error a la salida estándar
                    bufsize=1, start_new_session=True
                )
                
                try:
                    from core import procesos_scs as _proc
                    _proc.registrar(process, script_path,
                                    'modulo')
                except Exception:
                    pass
                # Leemos byte a byte y decodificamos con 'replace' para evitar fallos
                for line in iter(process.stdout.readline, b''):
                    try:
                        decoded_line = line.decode('utf-8', errors='replace')
                        output_callback(decoded_line.strip())
                    except Exception:
                        output_callback("... [Data Stream Error] ...")
                
                process.wait()
                if _reg:
                    _reg.script(
                        script_path,
                        'fin' if process.returncode == 0
                        else 'error',
                        f'codigo={process.returncode}', ia=_ia)
            except Exception as e:
                output_callback(f"CRITICAL ERROR: {str(e)}")

        thread = threading.Thread(target=execute, daemon=True)
        thread.start()