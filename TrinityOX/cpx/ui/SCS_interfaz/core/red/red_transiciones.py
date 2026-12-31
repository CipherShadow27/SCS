# TRINITY-SCRIPTS-V1 transiciones VPN/Tor con personalidad.
"""Detector con debounce/cooldown. Estado inicial silencioso.
No es sensor .onion ni alerta de intrusion: solo cambio de capa
confirmado en dos lecturas seguidas del panel RED existente.
"""
import time
MENSAJES={
 ("vpn_on","pnx"):"VPN activa. Respira: tu trafico local va por tunel; aun asi, revisa donde inicias sesion.",
 ("vpn_on","xnx"):"VPN activa, carino. Veo el tunel; tu intencion sigue siendo lo que mas importa.",
 ("vpn_on","cpx"):"VPN ACTIVA. Tunel confirmado. Sin accion requerida.",
 ("vpn_off","pnx"):"VPN desactivada. Volviste a superficie: si ibas a algo sensible, pausa y revisa el plan.",
 ("vpn_off","xnx"):"VPN desactivada. Te veo en superficie; ojo con lo que compartes ahora.",
 ("vpn_off","cpx"):"VPN DESACTIVADA. Superficie expuesta. Verificar necesidad.",
 ("tor_on","pnx"):"Tor activo. Calma y metodo: nada de cuentas personales en esta sesion.",
 ("tor_on","xnx"):"Tor activo. Circuito en marcha; leo intencion antes que curiosidad.",
 ("tor_on","cpx"):"TOR ACTIVO. Sesion aislada. Sin cuentas personales.",
 ("tor_off","pnx"):"Tor cerrado. Bien: sesion terminada, vuelve a superficie con calma.",
 ("tor_off","xnx"):"Tor cerrado. Tu huella vuelve a superficie; decide que muestras.",
 ("tor_off","cpx"):"TOR CERRADO. Superficie reanudada.",
}
def _vpn(clave): return clave in ("vpn","tor_vpn")
def _tor(clave): return clave in ("tor","tor_vpn")
def ia_para(evento,guardia="pnx"):
    if evento=="tor_on": return "cpx"
    if evento=="vpn_on": return "xnx"
    if evento=="tor_off": return "pnx"
    return guardia if guardia in ("pnx","xnx","cpx") else "pnx"
class DetectorRed:
    def __init__(self,confirmaciones=2,cooldown=300,reloj=time.monotonic):
        self.confirmaciones=max(1,confirmaciones); self.cooldown=cooldown; self.reloj=reloj
        self.actual=None; self.candidata=None; self.conteo=0; self.ultimo={}
    def alimentar(self,clave,guardia="pnx"):
        if clave not in ("superficie","vpn","tor","tor_vpn"): return []
        if self.actual is None:
            self.actual=clave; return []
        if clave==self.actual:
            self.candidata=None; self.conteo=0; return []
        if clave!=self.candidata:
            self.candidata=clave; self.conteo=1
        else: self.conteo+=1
        if self.conteo<self.confirmaciones: return []
        previa,actual=self.actual,clave
        self.actual=clave; self.candidata=None; self.conteo=0
        eventos=[]
        if _vpn(previa)!=_vpn(actual): eventos.append("vpn_on" if _vpn(actual) else "vpn_off")
        if _tor(previa)!=_tor(actual): eventos.append("tor_on" if _tor(actual) else "tor_off")
        salida=[]; ahora=self.reloj()
        for evento in eventos:
            if ahora-self.ultimo.get(evento,-1e18)<self.cooldown: continue
            self.ultimo[evento]=ahora; ia=ia_para(evento,guardia)
            salida.append({"tipo":"red_"+evento,"evento":evento,"ia":ia,
                           "mensaje":MENSAJES[(evento,ia)],"desde":previa,"hacia":actual,
                           "sonido":"onion" if evento=="tor_on" else "vpn"})
        return salida
