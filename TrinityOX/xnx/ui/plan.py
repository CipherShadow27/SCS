"""XNX: plan."""
from .base import *


class XNXPlan:

    def _accion_plan_pnx_flotante(self, accion):
        # PLAN-FLOTANTE-PNX-V2 Confirmar hecho en XentinelX: PrimeNodeX
        # acusa recibo en su flotante, como en su pantalla. El
        # Deck fijo de XentinelX no se abre ni se mezcla.
        if accion != "paso_hecho":
            return
        panel = getattr(self, "panel_plan", None)
        chk = getattr(panel, "checklist", None)
        if chk is None or not getattr(chk, "pasos", None):
            return
        indice = getattr(chk, "indice", 0)
        if indice < 1:
            return
        hecho = chk.pasos[indice - 1]
        num = hecho.get("paso", indice) \
            if isinstance(hecho, dict) else indice
        siguiente = chk.actual()
        if siguiente is None:
            texto = ("Recibido. Paso %s confirmado. "
                     "Todo en orden: plan completado." % num)
            contexto = ("Plan Guiado PrimeNodeX completado: "
                        "todo en orden, no repitas ningun paso "
                        "ya hecho (desde la pantalla de XentinelX).")
        else:
            num_sig = siguiente.get("paso", indice + 1) \
                if isinstance(siguiente, dict) else indice + 1
            titulo = ""
            cuerpo = ""
            if isinstance(siguiente, dict):
                titulo = str(siguiente.get("titulo", "")).strip()
                cuerpo = str(siguiente.get("texto", "")).strip()
            texto = ("Recibido. Paso %s confirmado. "
                     "Seguimos con el paso %s%s." % (
                         num, num_sig,
                         (": " + titulo.rstrip(".")) if titulo else ""))
            contexto = ("Plan Guiado PrimeNodeX · Paso %s%s. %s "
                        "(desde la pantalla de XentinelX)" % (
                            num_sig,
                            (": " + titulo) if titulo else "",
                            cuerpo))
        contexto = contexto.strip()[:800]
        clave_acuse = (id(chk.pasos), indice, texto)
        if getattr(self, "_ultimo_acuse_flotante", None) == clave_acuse:
            return
        padre = getattr(self, "master", None)
        for _ in range(5):
            if padre is None:
                break
            acuse = getattr(padre, "acuse_chat_pnx_plan", None)
            if callable(acuse):
                try:
                    if acuse(texto, contexto, origen="xnx"):
                        self._ultimo_acuse_flotante = clave_acuse
                        return
                except Exception:
                    break
            padre = getattr(padre, "master", None)
        try:
            self.estado.configure(
                text="PrimeNodeX flotante no disponible; "
                     "tu Deck no se tocó",
                text_color="orange")
        except Exception:
            pass

    def _explicar_plan_pnx(self, paso=None):
        # PLAN-FLOTANTE-PNX-V1 Explicar en chat del Plan Guiado
        # abre el Deck flotante de PrimeNodeX con el contexto
        # del paso, como en Genesis. El Deck fijo de esta
        # pantalla es solo de XentinelX: no se abre ni se mezcla.
        if not isinstance(paso, dict):
            panel = getattr(self, "panel_plan", None)
            chk = getattr(panel, "checklist", None)
            paso = chk.actual() if chk is not None else None
        if isinstance(paso, dict) and paso:
            numero = paso.get("paso", "?")
            titulo = str(paso.get("titulo", "")).strip()
            texto = str(paso.get("texto", "")).strip()
            contexto = "Plan Guiado PrimeNodeX · Paso %s%s. %s" % (
                numero, (": " + titulo) if titulo else "", texto)
        else:
            contexto = ("Plan Guiado PrimeNodeX: explica el paso "
                        "actual del plan.")
        contexto = (contexto.strip() +
                    " (desde la pantalla de XentinelX)")[:800]
        # El flotante vive en el dashboard (main_area -> padre).
        padre = getattr(self, "master", None)
        for _ in range(5):
            if padre is None:
                break
            abrir = getattr(padre, "abrir_chat_pnx_plan", None)
            if callable(abrir):
                try:
                    if abrir(contexto, origen="xnx"):
                        return
                except Exception:
                    break
            padre = getattr(padre, "master", None)
        # Sin flotante no se abre el Deck fijo: mezclar el plan
        # de PNX en el historial de XentinelX es justo lo que se evita.
        try:
            self.estado.configure(
                text="PrimeNodeX flotante no disponible; "
                     "tu Deck no se tocó",
                text_color="orange")
        except Exception:
            pass

    def abrir_chat_deck(self, contexto=""):
        # XNX-CPX-4-SECCIONES-V1 chat Deck con expediente redactado por IA.
        exp = None
        try:
            from core import sesion as _s
            usuario = None
            for fn in ("usuario", "usuario_actual", "username"):
                f = getattr(_s, fn, None)
                if callable(f) and f():
                    usuario = str(f()); break
            if usuario:
                from core.registro.expediente import Expediente
                exp = Expediente(usuario, "xnx", "chat_libre", "general")
        except Exception:
            exp = None
        if getattr(self, "chat_deck", None) is not None:
            self.chat_deck.abrir(exp, contexto)
            if exp is None:
                self.estado.configure(text="Sin sesion: chat sin expediente", text_color="orange")

    def pedir_plan_pnx(self):
        # PLAN-POR-PANTALLA-V3 solo hallazgos de XentinelX en esta
        # pantalla, checklist estructurado y renumerado. La
        # herencia de otras IA llega en su fase, no ahora.
        # El Deck fijo sigue siendo solo de XentinelX.
        datos = None
        try:
            from TrinityOX.pnx.core import pnx_bridge as _bus
            datos = _bus.plan_datos(ia="xnx")
        except Exception:
            datos = None
        if getattr(self, "panel_plan", None) is not None:
            if datos is not None:
                pasos = datos.get("checklist") or []
                self.panel_plan.mostrar_plan(
                    pasos, _bus.ultimos("xnx"),
                    ("Plan listo: solo hallazgos de XentinelX, "
                     "paso a paso.") if pasos else
                    "Sin hallazgos de XentinelX en esta sesion.",
                    datos=datos)
            else:
                self.panel_plan.mostrar_plan(
                    [{"texto": "PrimeNodeX contigo. Repite la "
                               "revision para armar el plan."}],
                    [], "NO VALIDADO: plan no disponible.")
        self.estado.configure(text="Plan PNX listo",
                              text_color="green")
