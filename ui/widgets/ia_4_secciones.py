# XNX-CPX-4-SECCIONES-V1
"""Widgets 4 secciones IA: plan, chat Deck y pulso de recursos.

Mismo esqueleto validado en PrimeNodeX, parametrizado por IA.
Sin scripts: solo presentacion, expediente redactado y chat
existente (comandos delegantes + ChatTrinity por IA).
"""
import os, threading, time
from pathlib import Path
try:
    import customtkinter as ctk
except Exception:
    ctk = None

_PREV = {}

def _hijos():
    hijos = {}
    try:
        for d in Path('/proc').iterdir():
            if not d.name.isdigit():
                continue
            try:
                for linea in (d / 'status').read_text(errors='ignore').splitlines():
                    if linea.startswith('PPid:'):
                        hijos.setdefault(int(linea.split()[1]), []).append(int(d.name))
                        break
            except Exception:
                continue
    except Exception:
        return []
    salida, pila = [], list(hijos.get(os.getpid(), []))
    while pila:
        pid = pila.pop(); salida.append(pid)
        pila.extend(hijos.get(pid, []))
    return salida

def recursos():
    """(cpu_hijos_%, ram_hijos_mib, cpu_sistema_%, ram_sistema_%) reales."""
    ahora = time.monotonic(); ticks = 0; rss_kb = 0
    for pid in _hijos():
        try:
            stat = Path('/proc/%d/stat' % pid).read_text(errors='ignore')
            campos = stat.rsplit(')', 1)[1].split()
            ticks += int(campos[11]) + int(campos[12])
        except Exception:
            pass
        try:
            for linea in Path('/proc/%d/status' % pid).read_text(errors='ignore').splitlines():
                if linea.startswith('VmRSS:'):
                    rss_kb += int(linea.split()[1]); break
        except Exception:
            pass
    cpu_total = cpu_idle = 0
    try:
        vals = [int(x) for x in Path('/proc/stat').read_text().splitlines()[0].split()[1:]]
        cpu_total, cpu_idle = sum(vals), vals[3] + (vals[4] if len(vals) > 4 else 0)
    except Exception:
        pass
    ram_pct = 0.0
    try:
        info = {}
        for linea in Path('/proc/meminfo').read_text().splitlines():
            k, _, v = linea.partition(':')
            info[k] = int(v.split()[0]) if v.split() else 0
        if info.get('MemTotal'):
            ram_pct = 100.0 * (1 - info.get('MemAvailable', 0) / info['MemTotal'])
    except Exception:
        pass
    cpu_hijos = cpu_sistema = 0.0
    if _PREV:
        dt = max(ahora - _PREV['t'], 0.01)
        hz = os.sysconf('SC_CLK_TCK') if hasattr(os, 'sysconf') else 100
        cpu_hijos = max(0.0, (ticks - _PREV['ticks']) / hz / dt * 100.0)
        dtot = cpu_total - _PREV['total']
        if dtot > 0:
            cpu_sistema = max(0.0, 100.0 * (1 - (cpu_idle - _PREV['idle']) / dtot))
    _PREV.update(t=ahora, ticks=ticks, total=cpu_total, idle=cpu_idle)
    return (min(cpu_hijos, 100.0), rss_kb / 1024.0,
            min(cpu_sistema, 100.0), ram_pct)

if ctk is not None:
    class IAPlanPanel(ctk.CTkFrame):
        """Zona 2: plan de accion + puente a PrimeNodeX."""
        def __init__(self, master, nombre, color, on_plan=None,
                     on_explicar=None, **kw):
            super().__init__(master, fg_color='transparent', **kw)
            self.nombre = nombre; self.color = color
            self.grid_columnconfigure(0, weight=1)
            self.grid_rowconfigure(2, weight=1)
            ctk.CTkLabel(self, text='Plan de accion ' + nombre,
                font=ctk.CTkFont(size=13, weight='bold'),
                text_color=color).grid(row=0, column=0, sticky='w')
            self.lbl_estado = ctk.CTkLabel(self,
                text='En espera: ejecuta una revision y aqui aparece el plan.',
                font=ctk.CTkFont(size=11), text_color='gray',
                wraplength=460, justify='left')
            self.lbl_estado.grid(row=1, column=0, sticky='w', pady=(2, 4))
            self.salida = ctk.CTkTextbox(self, height=120, fg_color='#0d0d14',
                text_color='white', font=ctk.CTkFont(size=12), wrap='word',
                border_width=1, border_color=color)
            self.salida.grid(row=2, column=0, sticky='nsew')
            self.salida.insert('0.0', 'Sin hallazgos todavia. Si algo requiere '
                'atencion, PrimeNodeX arma el plan paso a paso aqui.')
            self.salida.configure(state='disabled')
            fila = ctk.CTkFrame(self, fg_color='transparent')
            fila.grid(row=3, column=0, sticky='ew', pady=(6, 0))
            self.boton_plan = ctk.CTkButton(fila,
                text='Pedir Plan a PrimeNodeX', fg_color='#4dff88',
                text_color='black', font=ctk.CTkFont(size=12, weight='bold'),
                state='disabled', command=on_plan)
            self.boton_plan.pack(side='left', fill='x', expand=True, padx=(0, 4))
            ctk.CTkButton(fila, text='Explicar en chat', fg_color='transparent',
                border_width=1, border_color=color,
                command=on_explicar).pack(side='left', fill='x', expand=True)

        def _poner(self, texto):
            self.salida.configure(state='normal')
            self.salida.delete('0.0', 'end')
            self.salida.insert('0.0', str(texto))
            self.salida.configure(state='disabled')

        def actualizar_estado(self, tipo, texto):
            if tipo == 'plan_pnx':
                self.lbl_estado.configure(
                    text='Atencion: hallazgo listo para plan de PrimeNodeX.',
                    text_color='#ffb020')
                self._poner('Hallazgo registrado en el bus de evidencia '
                    'redactada. Pulsa Pedir Plan a PrimeNodeX y el plan '
                    'guiado aparece aqui, sin salida cruda.')
            elif tipo == 'fin':
                self.lbl_estado.configure(text='En orden.', text_color='#4dff88')
                self._poner('En orden: sin hallazgos que requieran plan. '
                    'PrimeNodeX contigo.')
            elif tipo == 'error':
                self.lbl_estado.configure(
                    text='Atencion: la revision no se pudo validar.',
                    text_color='#ffb020')
                self._poner('NO VALIDADO: revisa el detalle en la terminal '
                    'y pide el plan a PrimeNodeX.')

        def mostrar_plan(self, lineas):
            self.lbl_estado.configure(text='Plan de PrimeNodeX listo.',
                                      text_color='#4dff88')
            self._poner('\n'.join(str(x) for x in (lineas or [])))

    class IADeckChat(ctk.CTkFrame):
        """Zona 3: chat amplio Deck por IA, expediente redactado."""
        def __init__(self, master, ia, nombre, deck, color, **kw):
            super().__init__(master, fg_color='transparent', **kw)
            self.ia = ia; self.nombre = nombre; self.deck = deck
            self.color = color; self.expediente = None
            self.contexto = ''; self._ocupado = False
            self.grid_columnconfigure(0, weight=1)
            self.grid_rowconfigure(1, weight=1)
            cab = ctk.CTkFrame(self, fg_color='transparent')
            cab.grid(row=0, column=0, sticky='ew')
            self.lbl = ctk.CTkLabel(cab, text=deck,
                font=ctk.CTkFont(size=13, weight='bold'), text_color=color)
            self.lbl.pack(side='left')
            self.salida = ctk.CTkTextbox(self, height=120, fg_color='#0d0d14',
                text_color='white', font=ctk.CTkFont(size=12), wrap='word',
                border_width=1, border_color=color)
            self.salida.grid(row=1, column=0, sticky='nsew', pady=(6, 6))
            self.salida.configure(state='disabled')
            fila = ctk.CTkFrame(self, fg_color='transparent')
            fila.grid(row=2, column=0, sticky='ew')
            self.entrada = ctk.CTkTextbox(fila, height=64, fg_color='#111111',
                text_color='white', font=ctk.CTkFont(size=12), wrap='word')
            self.entrada.pack(side='left', fill='both', expand=True, padx=(0, 6))
            self.btn = ctk.CTkButton(fila, text='Enviar', width=90,
                fg_color=color, text_color='black',
                font=ctk.CTkFont(size=12, weight='bold'), command=self._enviar)
            self.btn.pack(side='right', fill='y')
            self.entrada.configure(state='normal')
            self.entrada.bind('<Button-1>', lambda e: self.entrada.focus_set())
            self.entrada.bind('<Return>', self._enter)
            self.entrada.bind('<Shift-Return>', lambda e: None)

        def abrir(self, expediente, contexto=''):
            self.expediente = expediente
            if contexto:
                self.contexto = contexto
            self.lbl.configure(text=self.deck)
            self._pintar_historial()
            if contexto:
                self._escribir(self.nombre, contexto, guardar=False)
            self.entrada.configure(state='normal')
            self.btn.configure(state='normal', text='Enviar')
            self.entrada.focus_set()

        def _enter(self, _evento=None):
            self._enviar(); return 'break'

        def _pintar_historial(self):
            self.salida.configure(state='normal')
            self.salida.delete('0.0', 'end')
            hist = self.expediente.historial() if self.expediente else []
            for m in hist:
                quien = {'usuario': 'Tu', 'sistema': 'Sistema'}.get(
                    m.get('autor'), self.nombre)
                self.salida.insert('end', '%s: %s\n\n' % (quien, m.get('texto', '')))
            if hist:
                self.salida.insert('end', '- reanudado -\n\n')
            self.salida.see('end'); self.salida.configure(state='disabled')

        def _escribir(self, quien, texto, guardar=True, autor=None):
            texto = str(texto).replace('**', '')
            if guardar and self.expediente:
                try:
                    self.expediente.guardar_mensaje(autor or self.ia, texto)
                except Exception:
                    pass
            self.salida.configure(state='normal')
            self.salida.insert('end', '%s: %s\n\n' % (quien, texto))
            self.salida.see('end'); self.salida.configure(state='disabled')

        def _enviar(self):
            if self._ocupado:
                return
            mensaje = self.entrada.get('0.0', 'end-1c').strip()
            if not mensaje:
                return
            self.entrada.delete('0.0', 'end')
            self._escribir('Tu', mensaje, autor='usuario')
            if mensaje.startswith('/'):
                try:
                    from core import pnx_bridge as _bus
                    from core import sesion as _ses
                    r = _bus.responder_comando(self.ia, mensaje,
                        puede_ejecutar=_ses.tiene_permiso('modules.run'))
                except Exception:
                    r = None
                if r:
                    self._escribir(self.nombre, r['respuesta'])
                    return
            self._ocupado = True
            self.btn.configure(state='disabled', text='...')
            contexto = self.contexto
            def trabajar():
                try:
                    from brain.chat_brain import ChatTrinity
                    resp = ChatTrinity().responder(self.ia, mensaje, contexto)
                except Exception:
                    resp = ('NO VALIDADO: no pude consultar el cerebro %s; '
                            'tu mensaje quedo guardado.' % self.nombre)
                try:
                    self.after(0, lambda: self._recibir(resp))
                except Exception:
                    pass
            threading.Thread(target=trabajar, daemon=True).start()

        def _recibir(self, resp):
            self._ocupado = False
            self.btn.configure(state='normal', text='Enviar')
            self.entrada.configure(state='normal')
            self.entrada.focus_set()
            self._escribir(self.nombre, resp)
else:
    IAPlanPanel = None
    IADeckChat = None
