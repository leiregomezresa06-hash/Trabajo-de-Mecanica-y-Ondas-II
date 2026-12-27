from vpython import *
#Web VPython 3.2
#Puntos a seguir: 
#   Integrar numéricamente las ecuaciones de la aceleración 
#   Para ejecución graficar según el inercial pero usando el no inercial


# ================= IMPORTACIÓN DE LIBRERÍAS =================
from vpython import *


# ================= CONFIGURACIÓN DE GRÁFICAS =================
g1 = graph(width=400, height=200, xtitle='time', ytitle='position x(este)')
g2 = graph(width=400, height=200, xtitle='time', ytitle='position y(norte)')
g3 = graph(width=400, height=200, xtitle='time', ytitle='position z(altura en sistema local)')

xDots = gdots(color=color.green, graph=g1)
yDots = gdots(color=color.yellow, graph=g2)
zDots = gdots(color=color.red, graph=g3)


# ================= PARÁMETROS FÍSICOS =================
m     = 1.0        # masa del objeto en kilogramos (kg)
b     = 0.1        # coeficiente de rozamiento con el aire
v0    = 1.2        # velocidad de referencia para el cálculo de arrastre
Cd = 0.3           # Coeficiente de arrastre (esfera)
A = 0.05           # Área transversal (m²) ~25cm de diámetro
rho0  = 1.225      # densidad del aire a nivel del mar (kg/m³)
lam   = 0.0001     # escala de altura (1/m)
w     = 7.27e-5    # velocidad angular de rotación de la Tierra en rad/s


# ================= PARÁMETROS DE SIMULACIÓN =================
dt    = 0.1        # paso de tiempo para la integración numérica (segundos)
t     = 0          # tiempo inicial de la simulación


# ================= CONDICIONES INICIALES Y POSICIÓN GEOGRÁFICA =================
R = 6370           # Radio reducido para visualización (coherente con la cámara)

NSrs = float(input("Angulo norte-sur respecto el ecuador: "))     # Latitud en grados
EWrs = float(input("Posición respecto al meridiano de greenwich: ")) # Longitud en grados

NSr = -NSrs + 90     # Convertir latitud a ángulo polar
NS = NSr * pi/180    # Convertir a radianes
EW = EWrs * pi/180   # Convertir longitud a radianes
phi = NS             # Ángulo de latitud para cálculos posteriores

print(NS)

# Conversión a coordenadas cartesianas (sistema geocéntrico)
xb = R*sin(NS)*cos(EW)
yb = R*sin(NS)*sin(EW)
zb = R*cos(NS)

pos = vector(xb, yb, zb)
org = vector(xb, yb, zb)
pos_local = vector(0, 0, 0)

# Velocidad inicial fija (como en el original)
vel = vector(0, 0, 500)


# ================= CREACIÓN DE OBJETOS VISUALES =================
scene.title = "Lanzamiento con rotación terrestre\n<span style='color:red;'>Rojo: Proyectil</span> | <span style='color:green;'>Verde: Eje Este</span> | <span style='color:blue;'>Azul: Eje Norte</span>"

objeto = sphere(pos=pos, radius=R/80, color=color.red, make_trail=True)
tierra = sphere(pos=vector(0,0,0), radius=R, texture={'file': textures.earth})

# Ejes locales (como en el segundo código)
escala = R/3
norte_v = vector(-sin(NS)*cos(EW), -sin(NS)*sin(EW), cos(NS))
este_v = vector(-sin(EW), cos(EW), 0)
arriba_v = vector(cos(NS)*cos(EW), cos(NS)*sin(EW), sin(NS))

arrow(pos=org, axis=este_v*escala, color=color.green, shaftwidth=R/50)
arrow(pos=org, axis=norte_v*escala, color=color.blue, shaftwidth=R/50)
arrow(pos=org, axis=arriba_v*escala, color=color.white, shaftwidth=R/50)

# Panel de información en pantalla (como en el segundo código)
info_panel = label(pos=vector(R*1.2, R*0.8, 0), 
                   text='Iniciando...', 
                   box=True, color=color.white, height=15)


# ================= FUNCIÓN DE TRANSFORMACIÓN DE COORDENADAS =================
def local_a_geocentrico(x_local, y_local, z_local, lat, lon, origen):
    X = (-sin(lon)*x_local - sin(lat)*cos(lon)*y_local + cos(lat)*cos(lon)*z_local)
    Y = (cos(lon)*x_local - sin(lat)*sin(lon)*y_local + cos(lat)*sin(lon)*z_local)
    Z = (cos(lat)*y_local + sin(lat)*z_local)
    return (vector(X, Y, Z) + origen)


# ================= BUCLE PRINCIPAL DE SIMULACIÓN =================
z = 0
scene.camera.follow(objeto)   # La cámara sigue al proyectil (como en el segundo)

while t < 200 and z >= 0:
    rate(70)
    
    x, y, z = pos_local.x, pos_local.y, pos_local.z
    xd, yd, zd = vel.x, vel.y, vel.z
    
    drag = (b * v0 / m) * rho0 * exp(-lam * z)
    
    # Ecuaciones de movimiento
    ax = (-drag * xd + 2*w*(yd*sin(phi) - zd*cos(phi)) + x*w**2)
    ay = (-drag * yd - 2*w*xd*sin(phi) + w**2*y*sin(phi)**2 - (w**2/2)*z*sin(2*phi))
    az = (-9.8 - drag*zd + 2*w*xd*cos(phi) - (w**2/2)*y*sin(2*phi) + w**2*z*cos(phi)**2)
    
    a = vector(ax, ay, az)
    
    # Integración numérica (Euler-Cromer)
    vel = vel + a * dt
    pos_local = pos_local + vel * dt
    
    # Convertir posición local a geocéntrica para visualización
    objeto.pos = local_a_geocentrico(pos_local.x, pos_local.y, pos_local.z, NS, EW, org)
    
    # Actualizar panel de información
    distancia_horizontal = sqrt(pos_local.x**2 + pos_local.y**2)
    info_panel.text = f'Tiempo: {t:.1f}s\nAltura: {pos_local.z:.1f}m\nDist.horiz: {distancia_horizontal:.1f}m\nVelocidad: {mag(vel):.1f}m/s'
    
    # Graficar
    xDots.plot(t, pos_local.x)
    yDots.plot(t, pos_local.y)
    zDots.plot(t, pos_local.z)
    
    print(pos_local)
    
    t += dt