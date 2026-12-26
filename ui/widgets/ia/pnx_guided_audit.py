# CORRECCIONES-PERSONALIDAD-IA-V4
# PNX-AJUSTE-FINAL-VISUAL-V3 plan mas ancho/alto, texto sin cortar
# PNX-4-SECCIONES-AJUSTE-V2 plan parejo, sin anotaciones
# PNX-4-SECCIONES-VISUAL-V1 anchos zona plan, sin Ver detalle duplicado
# PNX-LAYOUT-PERSISTENCIA-V1
"""Plan guiado PNX zona grande: pasos, automatizar seguro, chat amplio.

Cada paso trae sus botones: Automatizar solucion (solo accion
registrada segura), Explicar en chat (chat amplio con contexto y
expediente del paso), Hecho siguiente paso, Ver detalle terminal.
Sin indice falso.
"""
try:
    import customtkinter as ctk
except Exception:
    ctk=None
COLOR="#4dff88"; AMBAR="#ffb020"

class ChecklistGuiado:
    def __init__(self,pasos=None):
        self.pasos=list(pasos or []); self.indice=0; self.resultados=[]
    def cargar(self,pasos,indice=0):
        self.pasos=list(pasos or []); self.indice=max(0,min(int(indice),len(self.pasos)))
        self.resultados=[]
    def actual(self):
        return self.pasos[self.indice] if self.indice<len(self.pasos) else None
    def avanzar(self,resultado=""):
        paso=self.actual()
        if paso is None: return None
        self.resultados.append({"paso":paso.get("paso",self.indice+1),
                                "resultado":str(resultado or "")[:500]})
        self.indice+=1; return self.actual()
    def terminado(self): return self.indice>=len(self.pasos)
    @staticmethod
    def texto_indice(datos):
        if not datos: return "Sin indice: aun no hay plan"
        if datos.get("indice") is not None:
            return "Indice de salud validado: %d/100"%datos["indice"]
        return "Sin indice: %s"%(datos.get("indice_motivo") or "falta validar")

if ctk is not None:
    # CORRECCIONES-PERSONALIDAD-IA-V4 Plan Guiado PrimeNodeX carpeta.
    from ui.widgets.ia.ia_personalidad import (
        PlanGuiadoPNX as PNXGuidedAuditFrame)
else:
    PNXGuidedAuditFrame=None
