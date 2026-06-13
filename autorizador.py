import os
import time
import subprocess
import re
import threading

WATCH_DIR = "/tmp/autorizaciones/"
BLACKLIST_FILE = "/tmp/blacklist.txt"
ips_bloqueadas = set()

def inicializar_firewall():
    print("[INIT] Comprobando integridad del  firewall...")
    print("  -> Ejecutando limpieza ...")
    
    if os.path.exists(WATCH_DIR):
        for f in os.listdir(WATCH_DIR):
            try:
                ruta_archivo = os.path.join(WATCH_DIR, f)
                if os.path.isfile(ruta_archivo):
                    os.remove(ruta_archivo)
            except OSError:
                pass
                
    if os.path.exists(BLACKLIST_FILE):
        try:
            os.remove(BLACKLIST_FILE)
        except OSError:
            subprocess.run(f"sudo rm -f {BLACKLIST_FILE}", shell=True) 
    ips_bloqueadas.clear()

    subprocess.run("sudo iptables -F BLACKLIST", shell=True, stderr=subprocess.DEVNULL)

    reglas_forward = subprocess.run("sudo iptables -S FORWARD", shell=True, capture_output=True, text=True).stdout
    for linea in reglas_forward.split('\n'):
        if "-j PERFIL_WEB" in linea and "-A FORWARD" in linea:
            cmd_borrar = linea.replace("-A FORWARD", "sudo iptables -D FORWARD")
            subprocess.run(cmd_borrar, shell=True)
        if "-i wlan0 -o ppp0 -j ACCEPT" in linea and "-A FORWARD" in linea:
            cmd_borrar_global = linea.replace("-A FORWARD", "sudo iptables -D FORWARD")
            subprocess.run(cmd_borrar_global, shell=True)
            print("  -> [!] Regla permisiva antigua detectada y eliminada.")

    if subprocess.run("sudo iptables -L BLACKLIST -n", shell=True, capture_output=True).returncode != 0:
        print("  -> Creando cadena BLACKLIST...")
        subprocess.run("sudo iptables -N BLACKLIST", shell=True)
        subprocess.run("sudo iptables -I INPUT 1 -j BLACKLIST", shell=True)
        subprocess.run("sudo iptables -I FORWARD 1 -j BLACKLIST", shell=True)

    if subprocess.run("sudo iptables -L PERFIL_WEB -n", shell=True, capture_output=True).returncode != 0:
        print("  -> Creando cadena PERFIL_WEB (DNS, HTTP/S, ICMP)...")
        subprocess.run("sudo iptables -N PERFIL_WEB", shell=True)
        subprocess.run("sudo iptables -A PERFIL_WEB -p udp --dport 53 -j ACCEPT", shell=True)
        subprocess.run("sudo iptables -A PERFIL_WEB -p tcp --dport 53 -j ACCEPT", shell=True)
        subprocess.run("sudo iptables -A PERFIL_WEB -p tcp -m multiport --dports 80,443 -j ACCEPT", shell=True)
        subprocess.run("sudo iptables -A PERFIL_WEB -p icmp -j ACCEPT", shell=True)
        subprocess.run("sudo iptables -A PERFIL_WEB -j DROP", shell=True)

    subprocess.run("sudo iptables -D FORWARD -i wlan0 -o ppp0 -j DROP", shell=True, stderr=subprocess.DEVNULL)
    subprocess.run("sudo iptables -A FORWARD -i wlan0 -o ppp0 -j DROP", shell=True)

    print("  -> Activando sensores de intrusión en wlan0...")
    subprocess.run("sudo iptables -D INPUT -i wlan0 -p tcp --dport 22 -j LOG --log-prefix '[ALERTA_SEGURIDAD] SSH '", shell=True, stderr=subprocess.DEVNULL)
    subprocess.run("sudo iptables -D INPUT -i wlan0 -p udp -m multiport --dports 11811,7400:7500 -j LOG --log-prefix '[ALERTA_SEGURIDAD] ROS2 '", shell=True, stderr=subprocess.DEVNULL)

    subprocess.run("sudo iptables -I INPUT 2 -i wlan0 -p tcp --dport 22 -j LOG --log-prefix '[ALERTA_SEGURIDAD] SSH '", shell=True)
    subprocess.run("sudo iptables -I INPUT 3 -i wlan0 -p udp -m multiport --dports 11811,7400:7500 -j LOG --log-prefix '[ALERTA_SEGURIDAD] ROS2 '", shell=True)

    if not os.path.exists(WATCH_DIR):
        os.makedirs(WATCH_DIR)
    os.chmod(WATCH_DIR, 0o777) 
    if not os.path.exists(BLACKLIST_FILE):
        with open(BLACKLIST_FILE, 'w') as f:
            pass
    os.chmod(BLACKLIST_FILE, 0o666) 

    print("[INIT] Entorno de red preparado.\n")

def hilo_autorizador():
    print("[INIT] Watchdog de Autorizaciones INICIADO.")
    while True:
        try:
            archivos = os.listdir(WATCH_DIR)
            for filename in archivos:
                ip_cliente = filename
                print(f"\n[+] PORTAL: Autorizando tránsito web para IP: {ip_cliente}")

                cmd = f"sudo iptables -I FORWARD 1 -s {ip_cliente} -i wlan0 -o ppp0 -j PERFIL_WEB"
                resultado = subprocess.run(cmd, shell=True, capture_output=True, text=True)

                if resultado.returncode == 0:
                    print(f"    [OK] Regla aplicada. Tránsito WAN concedido.")
                else:
                    print(f"    [ERROR] Falló la autorización: {resultado.stderr.strip()}")

                try:
                    ruta_archivo = os.path.join(WATCH_DIR, filename)
                    if os.path.isfile(ruta_archivo):
                        os.remove(ruta_archivo)
                except OSError as e:
                    print(f"    [ERROR CRÍTICO] No pude borrar el archivo {filename}: {e}")

        except Exception as e:
            print(f"[ERROR PORTAL] Falla en hilo autorizador: {e}")

        time.sleep(1)

def bloqueo(ip, motivo):
    if ip in ips_bloqueadas:
        return

    print(f"\n[!!!] IPS DETECTA AMENAZA ORIGEN: {ip}")
    print(f"    [*] Infracción: Intento de acceso a {motivo}")

    cmd = f"sudo iptables -I BLACKLIST 1 -s {ip} -j DROP"
    if subprocess.run(cmd, shell=True).returncode == 0:
        print(f"    [OK] IP {ip} neutralizada y aislada en el cortafuegos.")
        ips_bloqueadas.add(ip)

        try:
            with open(BLACKLIST_FILE, "a") as f:
                f.write(ip + "\n")
            print(f"    [OK] IP añadida a {BLACKLIST_FILE} para bloqueo frontend.")
        except Exception as e:
            print(f"    [ERROR] No se pudo escribir en la blacklist: {e}")

def hilo_ips():
    print(f"[INIT] Sistema de Prevención de Intrusiones (IPS) INICIADO.")

    while True: 
        try:
            proceso_log = subprocess.Popen(['journalctl', '-k', '-f', '-n', '0'], stdout=subprocess.PIPE, stderr=subprocess.PIPE)

            while True:
                linea = proceso_log.stdout.readline().decode('utf-8', errors='ignore')

                if not linea:
                    break 

                if "[ALERTA_SEGURIDAD]" in linea:
                    match_ip = re.search(r'SRC=([0-9\.]+)', linea)
                    if match_ip:
                        ip_atacante = match_ip.group(1)

                        motivo = "Desconocido"
                        if "SSH" in linea:
                            motivo = "Puerto de Administración (22)"
                        elif "ROS2" in linea:
                            motivo = "Middleware Robótico FastDDS"

                        bloqueo(ip_atacante, motivo)

        except Exception as e:
            print(f"    [ERROR IPS] Se perdió la conexión con el journal del sistema: {e}")
            
        time.sleep(2)

if __name__ == "__main__":
    print("GESTOR CENTRAL DE RED Y CIBERSEGURIDAD")

    inicializar_firewall()

    t_autorizador = threading.Thread(target=hilo_autorizador, daemon=True)
    t_ips = threading.Thread(target=hilo_ips, daemon=True)

    t_autorizador.start()
    t_ips.start()

    try:
        while True:
            time.sleep(1)
    except KeyboardInterrupt:
        print("\n[INFO] Señal de apagado manual (Ctrl+C). Finalizando Gestor de Red...")
