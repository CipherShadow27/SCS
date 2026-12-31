# PNX-LAYOUT-PERSISTENCIA-V1
"""Automatizar solucion: solo acciones registradas y seguras.

Nunca texto libre del chat ni comandos del modelo. Lectura corre
directo; sin root confirmacion simple; root solo FIXER con tarjeta
que dice que hara, que no y como revertir, una elevacion pkexec
existente (SMART). Tras automatizar se verifica re-corriendo el
chequeo origen. Sin accion segura, el boton no aparece.
"""
ACCIONES={
 "smart_full":{"tipo":"root","permiso":"scripts.root",
   "titulo":"SMART completo (una clave)",
   "hara":"Leer atributos SMART de todos los discos con una sola elevacion pkexec.",
   "no_hara":"No escribe en discos ni cambia configuracion.",
   "revertir":"Nada que revertir: solo lectura.",
   "verifica":"pnx_discos"},
 "recheck_salud":{"tipo":"lectura","permiso":"modules.run",
   "titulo":"Revisar de nuevo",
   "hara":"Re-correr discos+arranque+higiene en el bus, secuencial.",
   "no_hara":"No cambia nada del sistema.",
   "revertir":"Nada que revertir: solo lectura.",
   "verifica":"pnx_salud"},
}
# Paso -> accion registrada (solo si segura). Arranque lento NO se
# automatiza: no se desactivan servicios a ciegas, guia en chat.
POR_CLAVE={"pnx_discos":"smart_full"}

def accion_para_paso(paso):
    if not paso: return None
    clave=paso.get("accion_ui") or POR_CLAVE.get(paso.get("clave"))
    if clave in ACCIONES:
        a=dict(ACCIONES[clave]); a["clave"]=clave; return a
    return None

def puede_automatizar(accion, permisos):
    if not accion: return False
    return accion["permiso"] in set(permisos or ())

def texto_confirmacion(accion):
    return ("%s\n\nQue hara: %s\nQue NO hara: %s\nComo revertir: %s\n"
            "Despues verifico solo re-corriendo el chequeo."
            %(accion["titulo"],accion["hara"],accion["no_hara"],accion["revertir"]))
