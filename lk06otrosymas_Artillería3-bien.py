from vpython import *
#Web VPython 3.2
from vpython import *

# ================= CONFIGURACIÓN DE CÁMARA =================
scene = canvas(width=1200, height=800, title="Simulación de Proyectil - Efecto Coriolis")
scene.background = color.black
scene.range = 80000  # Campo de visión de 80 km
scene.lights = []  # Quitar luces por defecto
scene.ambient = color.gray(0.3)

# Añadir luz direccional
distant_light(direction=vector(1,1,1), color=color.white)

# ================= PARÁMETROS FÍSICOS =================
m = 1000.0  # kg (proyectil más pesado para trayectoria realista)
b = 0.3
v0 = 700.0  # m/s (velocidad inicial realista)
rho0 = 1.225
lam = 0.00012
w = 7.27e-5
R = 6371000

# ================= SOLICITAR DATOS =================
NSrs = float(input("Latitud (grados, +N/-S): "))
EWrs = float(input("Longitud (grados, +E/-O): "))
angulo_elevacion = float(input("Ángulo de elevación (grados): "))
angulo_azimut = float(input("Ángulo de azimut (grados desde el norte): "))

# Convertir ángulos a radianes (usando VPython)
elev_rad = angulo_elevacion * pi / 180
azim_rad = angulo_azimut * pi / 180

# ================= CONVERSIÓN COORDENADAS =================
NSr = -NSrs + 90
NS = NSr * pi / 180
EW = EWrs * pi / 180
phi = NS

# Posición inicial geocéntrica
xb = R * sin(NS) * cos(EW)
yb = R * sin(NS) * sin(EW)
zb = R * cos(NS)
org = vector(xb, yb, zb)

# Sistema local
pos_local = vector(0, 0, 0)

# Velocidad inicial en sistema local (Este, Norte, Arriba)
vel_inicial_x = v0 * cos(elev_rad) * sin(azim_rad)  # Este
vel_inicial_y = v0 * cos(elev_rad) * cos(azim_rad)  # Norte
vel_inicial_z = v0 * sin(elev_rad)  # Arriba

vel = vector(vel_inicial_x, vel_inicial_y, vel_inicial_z)

print(f"Velocidad inicial: Este={vel_inicial_x:.1f}, Norte={vel_inicial_y:.1f}, Arriba={vel_inicial_z:.1f} m/s")

# ================= CONFIGURACIÓN VISUAL CON ESCALA =================
# --- Factores de escala MODERADOS ---
ESCALA_VERTICAL = 50    # Exagera altura 50 veces (suficiente para ver)
ESCALA_HORIZONTAL = 1   # Distancias reales
R_VISUAL = R / 20       # Tierra 20 veces más pequeña

def posicion_visual(pos_local):
    """Convierte coordenadas reales a visuales con escala moderada"""
    # Escalar coordenadas
    x_vis = pos_local.x * ESCALA_HORIZONTAL
    y_vis = pos_local.y * ESCALA_HORIZONTAL
    z_vis = pos_local.z * ESCALA_VERTICAL
    
    # Posición relativa a la superficie terrestre escalada
    return vector(x_vis, y_vis, R_VISUAL + z_vis)

# --- Crear Tierra escalada ---
tierra = sphere(pos=vector(0,0,0), radius=R_VISUAL,
                texture={'file': textures.earth},
                opacity=0.4, shininess=0.1)

# --- Crear proyectil (tamaño proporcional a escala) ---
objeto = sphere(pos=posicion_visual(pos_local), 
                radius=800,  # Grande para verlo
                color=color.red, 
                make_trail=True,
                trail_radius=80,
                emissive=True)

# --- Sistema de coordenadas local ---
# Punto de lanzamiento (marcador)
lanzamiento = sphere(pos=posicion_visual(vector(0,0,0)), 
                     radius=500, color=color.green, opacity=0.7)

# --- Texto informativo ---
info_text = label(pos=vector(-80000, -50000, R_VISUAL + 5000),
                  text="", color=color.white, height=15,
                  background=color.black, opacity=0.7)

# ================= FUNCIÓN TRANSFORMACIÓN =================
def local_a_geocentrico(x_local, y_local, z_local, lat, lon, origen):
    X = (-sin(lon)*x_local - sin(lat)*cos(lon)*y_local + cos(lat)*cos(lon)*z_local)
    Y = (cos(lon)*x_local - sin(lat)*sin(lon)*y_local + cos(lat)*sin(lon)*z_local)
    Z = (cos(lat)*y_local + sin(lat)*z_local)
    return vector(X, Y, Z) + origen

# ================= BUCLE PRINCIPAL =================
dt = 0.05
t = 0
z = 0

# Configurar cámara para que SIGA al proyectil pero NO se aleje
scene.camera.follow(objeto)  # Sigue al objeto
scene.camera.range = 120000   # Mantiene distancia de 120 km

while t < 300 and z >= 0:
    rate(60)  # 60 fps
    
    x, y, z = pos_local.x, pos_local.y, pos_local.z
    xd, yd, zd = vel.x, vel.y, vel.z
    
    # Resistencia del aire
    v_mod = sqrt(xd**2 + yd**2 + zd**2)
    drag = (b * v_mod / m) * rho0 * exp(-lam * max(z, 0))
    
    # Aceleraciones
    ax = (-drag * xd + 2*w*(yd*sin(phi)-zd*cos(phi)) + x*w**2)
    ay = (-drag * yd - 2*w*xd*sin(phi) + w**2*y*sin(phi)**2 - (w**2/2)*z*sin(2*phi))
    az = (-9.8 - drag * zd + 2*w*xd*cos(phi) - (w**2/2)*y*sin(2*phi) + w**2*z*cos(phi)**2)
    
    # Integración (Euler-Cromer)
    vel.x += ax * dt
    vel.y += ay * dt
    vel.z += az * dt
    
    pos_local.x += vel.x * dt
    pos_local.y += vel.y * dt
    pos_local.z += vel.z * dt
    
    # Actualizar posición visual
    objeto.pos = posicion_visual(pos_local)
    
    # Actualizar información en pantalla
    distancia_total = sqrt(pos_local.x**2 + pos_local.y**2)
    info_text.text = f"Tiempo: {t:.1f}s\nAltura: {z:.0f}m\nDistancia: {distancia_total:.0f}m\nVelocidad: {v_mod:.0f} m/s"
    
    # Pequeña vibración de cámara para efecto dinámico (opcional)
    if t < 5:  # Solo al inicio
        scene.camera.range = 120000 + sin(t*50) * 5000
    
    t += dt

print(f"Simulación terminada. Impacto a {distancia_total:.0f} metros")