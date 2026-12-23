#!/usr/bin/env python3
# Codename: DEEPWATCH (función documentada en docs/scripts_trinityox.md)
"""Sensor .onion XentinelX v3.1: solo lectura, con progreso y limites para no colgarse en SCS.

Senales: Tor Browser residual tras cerrar, puerto Tor expuesto, proceso
desconocido hablando al SOCKS de Tor, HiddenService en torrc, servicio
oculto no autorizado y direcciones .onion v3 en archivos (riesgo segun
contexto: nota=BAJO, script/config=MEDIO, persistencia=ALTO).
Sin sudo la vista de procesos es parcial: solo procesos propios.
"""
import os, re, subprocess, sys, time

ONION = re.compile(rb'\b[a-z2-7]{56}\.onion\b')
ALLOW = {b'apow7mjfryruh65chtdydfmqfpj5btws7nbocgtaovhvezgccyjazpqd.onion',
         b'duckduckgogg42xjoc72x3sjasowoarfbcmvfimaftt6twagswzczad.onion',
         b'juhanurmihxlp77nkq76byazcldy2hlmovfu2epvl5ankdibsot4csyd.onion'}
SKIP = {'.cache', 'node_modules', '.venv', 'Tor-Browser', '.tor-browser',
        'tor-browser', 'snap', '.local', '.mozilla', '.config', '__pycache__'}
EXT = {'.txt', '.md', '.py', '.sh', '.json', '.log', '.conf', '.cfg', '.ini',
       '.yaml', '.yml', '.toml', '.html', '.js', '.desktop', '.service', '.timer'}
NOTAS = {'.txt', '.md'}
# Procesos conocidos que pueden hablar con Tor sin ser alerta.
# Ojo: python3 a secas NO esta permitido; un script desconocido en Python
# hablando al SOCKS es justo lo que hay que ver.
CONOCIDOS = re.compile(r'\b(tor|firefox|privoxy|apt|apt-get|http|torbrowser)\b|scs_xnx_onion_sensor|scs_pnx_analyze_system', re.I)
LIMITE_S = 60


def run(c):
    try:
        return subprocess.run(c, capture_output=True, text=True, timeout=10).stdout
    except Exception:
        return ""


def puerto_en(linea, puerto):
    return re.search(r':%d(?!\d)' % puerto, linea) is not None


def main():
    print('=== XentinelX | Sensor .onion ===', flush=True)
    alertas, ok, inicio = [], [], time.time()
    tras_cerrar = '--tras-cerrar' in sys.argv
    ligero = '--ligero' in sys.argv
    home = os.path.expanduser('~')

    rutas, enlaces = run(['ip', 'route']), run(['ip', '-o', 'link'])
    vpn = bool(re.search(r'(tun|wg|proton|pvpn|wireguard)', rutas + enlaces, re.I))
    print('VPN: ' + ('activa o probable' if vpn else 'no detectada'), flush=True)
    print('Modo: ' + ('tras cerrar Tor Browser' if tras_cerrar else 'ligero (sin barrer archivos)' if ligero else 'estado actual'), flush=True)
    if os.geteuid() != 0:
        print('[..] vista sin sudo: solo procesos propios, lo demas no validado', flush=True)

    ps = run(["ps", "-eo", "pid,comm,args"])
    vivos = [l for l in ps.splitlines()
             if re.search(r'Tor-Browser|tor-browser|\.tor-browser|Browser/firefox', l)
             and 'scs_sensor' not in l]
    if vivos:
        msg = f'Tor Browser abierto: {len(vivos)} procesos desde ~/.tor-browser'
        alertas.append(('MEDIO ' + msg + ' (deberia estar cerrado)') if tras_cerrar else 'INFO ' + msg)

    ss = run(["ss", "-tulnp"])
    for puerto in (9150, 9151):
        if any(puerto_en(l, puerto) for l in ss.splitlines()):
            alertas.append(f'MEDIO puerto Tor Browser {puerto} sigue escuchando tras cerrar'
                           if tras_cerrar else
                           f'INFO puerto Tor Browser {puerto} abierto, navegador en uso')
        else:
            ok.append(f'puerto {puerto} cerrado')
    for l in ss.splitlines():
        if any(puerto_en(l, p) for p in (9050, 9150, 9151)) \
                and '127.0.0.1' not in l and '[::1]' not in l:
            alertas.append('ALTO puerto Tor expuesto fuera de localhost: ' + l.strip()[:160])

    # Proceso desconocido hablando AL SOCKS de Tor (destino local 9050/9150),
    # no cualquier linea que contenga ese numero.
    for l in run(["ss", "-tnp", "state", "established"]).splitlines():
        if re.search(r'(127\.0\.0\.1|\[::1\]):(9050|9150)(?!\d)', l) and not CONOCIDOS.search(l):
            alertas.append('MEDIO proceso desconocido hablando a Tor: ' + l.strip()[:160])

    for cfg in ['/etc/tor/torrc', os.path.join(home, '.torrc')]:
        try:
            for l in open(cfg, errors='ignore'):
                s = l.strip()
                if s.lower().startswith('hiddenservice'):
                    alertas.append('ALTO HiddenService activo en ' + cfg + ': ' + s[:120])
        except Exception:
            pass
    print('[..] procesos y puertos revisados', flush=True)

    # Persistencia: donde una .onion se ejecutaria sola = riesgo ALTO.
    persistencia = [os.path.join(home, '.config', 'autostart'),
                    os.path.join(home, '.config', 'systemd', 'user'),
                    os.path.join(home, '.local', 'share', 'systemd', 'user')]
    hallazgos, revisados, cortado = 0, 0, False

    def revisar_archivo(p, nivel):
        nonlocal hallazgos, revisados
        revisados += 1
        try:
            if os.path.getsize(p) > 1_000_000:
                return
            data = open(p, 'rb').read()
        except Exception:
            return
        for m in ONION.findall(data):
            if m not in ALLOW:
                hallazgos += 1
                if hallazgos <= 20:
                    alertas.append(f'{nivel} direccion .onion v3 en {p}: {m[:16].decode()}...')

    for raiz in persistencia:
        for dp, dn, fn in os.walk(raiz, followlinks=False):
            for f in fn:
                revisar_archivo(os.path.join(dp, f), 'ALTO')
    cron = run(['crontab', '-l'])
    for m in ONION.findall(cron.encode()):
        if m not in ALLOW:
            hallazgos += 1
            alertas.append(f'ALTO direccion .onion v3 en crontab del usuario: {m[:16].decode()}...')

    # Servicio oculto: solo nombres de archivo, profundidad acotada, sin leer llaves.
    for raiz in (() if ligero else (home, '/etc/tor', '/var/lib/tor')):
        for dp, dn, fn in os.walk(raiz, followlinks=False):
            dn[:] = [d for d in dn if d not in SKIP]
            if 'hs_ed25519_secret_key' in fn and 'hostname' in fn:
                alertas.append('ALTO posible servicio oculto en ' + dp)
            if dp[len(raiz):].count(os.sep) >= 4:
                dn[:] = []
            if time.time() - inicio > LIMITE_S:
                cortado = True
                dn[:] = []
                break

    # Direcciones .onion v3 en el home: nota=BAJO, script/config=MEDIO.
    for dp, dn, fn in (os.walk(home, followlinks=False) if not ligero else []):
        dn[:] = [d for d in dn if d not in SKIP and not d.startswith('.')]
        if 'hs_ed25519_secret_key' in fn:
            alertas.append('ALTO posible servicio oculto en ' + dp)
        for f in fn:
            ext = os.path.splitext(f)[1].lower()
            if ext in EXT:
                revisar_archivo(os.path.join(dp, f), 'BAJO' if ext in NOTAS else 'MEDIO')
        if time.time() - inicio > LIMITE_S:
            cortado = True
            break
    if cortado:
        alertas.append(f'MEDIO revision de archivos detenida a los {LIMITE_S}s por limite de seguridad')

    print(f'[..] archivos de texto revisados: {revisados}', flush=True)
    if not hallazgos:
        ok.append('sin direcciones .onion v3 desconocidas en archivos revisados')
    for x in dict.fromkeys(ok):
        print('[OK]', x)
    for x in dict.fromkeys(alertas):
        print('[!!]', x)
    graves = [a for a in alertas if not a.startswith('INFO')]
    print('FIN: ' + ('ALERTA' if graves else 'OK'))
    return 1 if graves else 0


if __name__ == '__main__':
    sys.exit(main())
