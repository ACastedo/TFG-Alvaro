# Arquitectura de Red y Teleoperación 5G para Vehículo Robótico (ROS 2)

Este repositorio contiene el código fuente, los scripts de lanzamiento y las configuraciones de red desarrolladas para el Trabajo de Fin de Grado: **"Desarrollo de un sistema para proporcionar cobertura de red desde coches robot"**.

El objetivo de estos archivos es capacitar a un vehículo Yahboom Rosmaster R2 (basado en Raspberry Pi 5 y ROS 2 Foxy) para operar con un rol dual: ser teleoperado a través de una VPN y actuar como pasarela Wi-Fi pública (Portal Cautivo) mediante un enlace 5G.

## Descripción de los Archivos

A continuación, se detalla la función de cada uno de los archivos incluidos en este repositorio, estructurados por su ámbito de aplicación en el proyecto:

### 1. Nodos de ROS 2 y Scripts de Lanzamiento (Teleoperación)
* **`alvaro_bringup.launch.py`**: Script de lanzamiento principal de la base motriz. Inicializa la tracción, la dirección, los sensores inerciales (IMU) y la odometría del vehículo, integrándolos en el ecosistema ROS 2.
* **`alvaro_lidar.launch.py`**: Script para la inicialización y configuración de los parámetros del escáner espacial RPLIDAR, asignando la velocidad y el puerto serie correctos.
* **`camara_5g.py`**: Nodo nativo de visión artificial programado en Python (usando OpenCV). Realiza compresión espacial JPEG en el origen (Edge Computing) para reducir el consumo de ancho de banda de vídeo en un 98%, permitiendo su transmisión por redes 5G.
* **`alvaro_vision.launch.py`**: Archivo Launch optimizado que aísla la ejecución del script `camara_5g.py` prescindiendo de los pesados drivers de vídeo estándar.

### 2. Infraestructura de Red y Middleware
* **`tailscale_profile.xml`**: Perfil de configuración en formato XML para modificar el comportamiento estándar del middleware Fast DDS. Fuerza el descubrimiento de nodos robóticos mediante enrutamiento Unicast hacia la IP virtual de la estación remota, evadiendo así los bloqueos de tráfico Multicast y el CGNAT de las operadoras móviles.
* **`yahboom_final`**: Registro en formato JSON de la configuración de inspección del contenedor Docker base. Documenta la instanciación del entorno virtualizado operando con privilegios de hardware (`--privileged`) y compartiendo la pila de red del sistema anfitrión (`--network host`).

### 3. Ciberseguridad y Portal Cautivo (Zero Trust)
* **`index.html`**: Interfaz gráfica (Frontend) del portal cautivo. Informa a los usuarios de la pasarela Wi-Fi sobre las políticas de uso, normativas vigentes (NIS2, RGPD) y requiere consentimiento explícito para habilitar el tránsito hacia Internet.
* **`autorizar.php`**: Procesador asíncrono (Backend) que valida las peticiones del portal cautivo. Verifica si el usuario está en la lista negra (*blacklist*) y, si es legítimo, genera un identificador temporal para solicitar el acceso.
* **`autorizador.py`**: Demonio central de seguridad ejecutado en segundo plano con privilegios de administrador. Opera con dos hilos:
    1.  **Watchdog:** Lee las peticiones de `autorizar.php` y orquesta dinámicamente el firewall de Linux (Netfilter/iptables) para conceder tránsito web de forma individualizada.
    2.  **IPS (Sistema de Prevención de Intrusiones):** Analiza el registro del sistema (`/var/log/syslog`) en tiempo real. Si detecta intentos de acceso al puerto de administración (SSH) o al middleware robótico, neutraliza la amenaza aislando la IP infractora y actualizando la lista negra.