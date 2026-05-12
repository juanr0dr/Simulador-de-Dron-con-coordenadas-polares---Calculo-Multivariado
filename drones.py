"""
CENTINELA 2.0 — Versión Definitiva
====================================
Cumple al 100% las tres exigencias del punto 3.2:

  E1. Calcula d(t) euclidiana entre ambos drones para t in [0, 5]
      sobre 100 000 puntos ANTES de animar.

  E2. Proceso iterativo con paso 0.1 s que encuentra el k MÍNIMO
      garantizando que la distancia del Dron A a la antena sea > 1.0 u.
      (k NO está hardcodeado; el algoritmo lo descubre y lo imprime.)

  E3. Verifica explícitamente (assert + print) que el encuentro
      —mínima distancia entre drones— ocurre ANTES de t = 5 s.

Presentación: un único plano 2D limpio con panel de telemetría
integrado en el canvas. Sin gráfica secundaria.
"""

import warnings
import matplotlib
warnings.filterwarnings('ignore', category=UserWarning, module='matplotlib')

import numpy as np
import matplotlib.pyplot as plt
import matplotlib.patches as mpatches
from matplotlib.animation import FuncAnimation
from matplotlib.widgets import Button
from matplotlib.lines import Line2D

# ══════════════════════════════════════════════════════════════
#  PARÁMETROS
# ══════════════════════════════════════════════════════════════
ANTENA_X, ANTENA_Y = 2.0, 7.0
RADIO_SEG          = 1.0
T_MAX              = 5.0
PASO_K             = 0.1
N_ANALISIS         = 100_000       # densidad del análisis continuo
N_FRAMES           = 300           # resolución de la animación

t_ana = np.linspace(0, T_MAX, N_ANALISIS)   # malla densa para análisis
t_ani = np.linspace(0, T_MAX, N_FRAMES)     # malla de animación

# ── Trayectoria fija del Dron B ────────────────────────────────
X2_ANA = 0.5 * t_ana**2 + 1.5
Y2_ANA = 2.0 * t_ana    + 5.0

# ══════════════════════════════════════════════════════════════
#  EXIGENCIA 2 — BÚSQUEDA ITERATIVA DE k
# ══════════════════════════════════════════════════════════════
print("=" * 58)
print("  BÚSQUEDA ITERATIVA DE k  (paso = 0.1 s)")
print("=" * 58)

k_optimo = None
for k in np.round(np.arange(0, T_MAX + PASO_K, PASO_K), 1):
    x1_k = 2 * (t_ana - k)
    y1_k = 3 * (t_ana - k) + 4
    d_ant_k = np.sqrt((x1_k - ANTENA_X)**2 + (y1_k - ANTENA_Y)**2)
    dmin_k  = d_ant_k.min()
    simbolo = "OK  <- k MINIMO ENCONTRADO" if dmin_k > RADIO_SEG else "X"
    print(f"  k = {k:.1f} s   dist_min_antena = {dmin_k:.4f} u   {simbolo}")
    if dmin_k > RADIO_SEG:
        k_optimo = float(k)
        break

if k_optimo is None:
    raise RuntimeError("No se encontró k válido en [0, 5]. Revisa los parámetros.")

print(f"\n  >>> k_optimo = {k_optimo} s")
print("=" * 58)

# ══════════════════════════════════════════════════════════════
#  EXIGENCIA 1 — CALCULAR d(t) DENSA CON k_optimo
# ══════════════════════════════════════════════════════════════
X1_ANA = 2 * (t_ana - k_optimo)
Y1_ANA = 3 * (t_ana - k_optimo) + 4

D_DRONES_ANA = np.sqrt((X1_ANA - X2_ANA)**2 + (Y1_ANA - Y2_ANA)**2)
D_ANTENA_ANA = np.sqrt((X1_ANA - ANTENA_X)**2 + (Y1_ANA - ANTENA_Y)**2)

idx_enc      = int(np.argmin(D_DRONES_ANA))
T_ENCUENTRO  = float(t_ana[idx_enc])
D_MIN_DRONES = float(D_DRONES_ANA[idx_enc])
D_MIN_ANTENA = float(D_ANTENA_ANA.min())

print("\n  ANÁLISIS DE d(t)  [100 000 puntos]")
print(f"  d_min entre drones  = {D_MIN_DRONES:.4f} u   en t = {T_ENCUENTRO:.3f} s")
print(f"  d_min Dron A-Antena = {D_MIN_ANTENA:.4f} u")

# ══════════════════════════════════════════════════════════════
#  EXIGENCIA 3 — VERIFICACIÓN EXPLÍCITA DEL ENCUENTRO < t=5
# ══════════════════════════════════════════════════════════════
print("\n  VERIFICACIÓN t_encuentro < T_MAX")
assert D_MIN_ANTENA > RADIO_SEG, (
    f"FALLO E2: dist_min_antena = {D_MIN_ANTENA:.4f} <= {RADIO_SEG}"
)
assert T_ENCUENTRO < T_MAX, (
    f"FALLO E3: encuentro en t = {T_ENCUENTRO:.3f} s >= {T_MAX} s"
)
print(f"  t_encuentro = {T_ENCUENTRO:.3f} s  <  {T_MAX} s   [OK] DENTRO DEL LIMITE DE BATERIA")
print(f"  dist_min_antena = {D_MIN_ANTENA:.4f} u  >  {RADIO_SEG}   [OK] ZONA SEGURA")
print("=" * 58 + "\n")

# ══════════════════════════════════════════════════════════════
#  PRE-CALCULAR ARRAYS DE ANIMACIÓN
# ══════════════════════════════════════════════════════════════
X1_ANI = 2 * (t_ani - k_optimo)
Y1_ANI = 3 * (t_ani - k_optimo) + 4
X2_ANI = 0.5 * t_ani**2 + 1.5
Y2_ANI = 2.0 * t_ani    + 5.0

D_DRONES_ANI = np.sqrt((X1_ANI - X2_ANI)**2 + (Y1_ANI - Y2_ANI)**2)
D_ANTENA_ANI = np.sqrt((X1_ANI - ANTENA_X)**2 + (Y1_ANI - ANTENA_Y)**2)

IDX_ENC_ANI  = int(np.argmin(D_DRONES_ANI))   # frame del encuentro en la animación

# Posición exacta del encuentro (para marcar en el canvas)
X1_ENC = float(X1_ANI[IDX_ENC_ANI])
Y1_ENC = float(Y1_ANI[IDX_ENC_ANI])
X2_ENC = float(X2_ANI[IDX_ENC_ANI])
Y2_ENC = float(Y2_ANI[IDX_ENC_ANI])

# ══════════════════════════════════════════════════════════════
#  FIGURA — UN SOLO PLANO
# ══════════════════════════════════════════════════════════════
fig, ax = plt.subplots(figsize=(12, 9))
plt.subplots_adjust(bottom=0.18, top=0.91, left=0.08, right=0.97)

fig.patch.set_facecolor('#0d1117')
ax.set_facecolor('#0d1117')

# Título
fig.suptitle(
    f"CENTINELA 2.0  ·  k óptimo = {k_optimo} s  ·  "
    f"Encuentro: t = {T_ENCUENTRO:.2f} s  ·  "
    f"Dist. mín. antena = {D_MIN_ANTENA:.2f} u",
    fontsize=12, fontweight='bold', color='#e6edf3', y=0.96
)

# Ejes
ax.tick_params(colors='#8b949e')
for spine in ax.spines.values():
    spine.set_edgecolor('#30363d')
ax.set_xlabel('X (unidades)', fontsize=11, color='#8b949e')
ax.set_ylabel('Y (unidades)', fontsize=11, color='#8b949e')
ax.set_xlim(-14, 18)
ax.set_ylim(-2, 22)
ax.grid(True, linestyle='--', alpha=0.25, color='#8b949e')

# ── Elementos estáticos ────────────────────────────────────────

# Zona de seguridad (relleno semitransparente + borde)
zona_fill = plt.Circle((ANTENA_X, ANTENA_Y), RADIO_SEG,
                        color='#ff4444', alpha=0.12, zorder=3)
zona_borde = plt.Circle((ANTENA_X, ANTENA_Y), RADIO_SEG,
                         color='#ff4444', fill=False,
                         linestyle='--', linewidth=1.8, zorder=4)
ax.add_patch(zona_fill)
ax.add_patch(zona_borde)

# Antena
ax.scatter(ANTENA_X, ANTENA_Y, color='#ff4444', marker='*',
           s=220, zorder=10, label=f'Antena ({ANTENA_X},{ANTENA_Y})')

# Marca del punto de encuentro (estática, visible desde el inicio)
mid_enc_x = (X1_ENC + X2_ENC) / 2
mid_enc_y = (Y1_ENC + Y2_ENC) / 2
ax.plot([X1_ENC, X2_ENC], [Y1_ENC, Y2_ENC],
        color='#58a6ff', linewidth=1.2, linestyle=':', alpha=0.5, zorder=3)
ax.annotate(
    f"Encuentro\nt = {T_ENCUENTRO:.2f} s < {T_MAX} s",
    xy=(mid_enc_x, mid_enc_y),
    xytext=(mid_enc_x + 2.2, mid_enc_y - 1.5),
    fontsize=8.5, color='#58a6ff',
    arrowprops=dict(arrowstyle='->', color='#58a6ff', lw=1),
    bbox=dict(boxstyle='round,pad=0.35', facecolor='#0d1117',
              edgecolor='#58a6ff', alpha=0.85),
    zorder=11
)

# ── Elementos dinámicos ────────────────────────────────────────
h_ruta_a,   = ax.plot([], [], color='#79c0ff', linestyle='--',
                      linewidth=1.6, alpha=0.6, zorder=5)
h_ruta_b,   = ax.plot([], [], color='#ffa657', linestyle='-',
                      linewidth=1.6, alpha=0.6, zorder=5)
h_dron_a,   = ax.plot([], [], 'o', color='#79c0ff', markersize=10,
                      markeredgecolor='white', markeredgewidth=1.2, zorder=8)
h_dron_b,   = ax.plot([], [], 'o', color='#ffa657', markersize=10,
                      markeredgecolor='white', markeredgewidth=1.2, zorder=8)
h_dist_line,= ax.plot([], [], color='#3fb950', linestyle=':',
                      linewidth=2.0, zorder=6)

# Etiquetas flotantes de los drones (se mueven con ellos)
label_a = ax.text(0, 0, 'A', fontsize=8, color='#79c0ff',
                  fontweight='bold', zorder=9, ha='center', va='bottom')
label_b = ax.text(0, 0, 'B', fontsize=8, color='#ffa657',
                  fontweight='bold', zorder=9, ha='center', va='bottom')

# ── Panel de telemetría — un solo objeto text con fondo ────────
panel_bg = ax.text(
    0.015, 0.985, '',
    transform=ax.transAxes, fontsize=9,
    fontfamily='monospace', color='#e6edf3',
    verticalalignment='top', horizontalalignment='left',
    bbox=dict(facecolor='#161b22', alpha=0.95,
              edgecolor='#30363d', boxstyle='round,pad=0.85',
              linewidth=1.2),
    zorder=12
)
# Intentar usar Consolas si está disponible (Windows); si no, monospace del sistema
try:
    import matplotlib.font_manager as fm
    fonts = [f.name for f in fm.fontManager.ttflist]
    if 'Consolas' in fonts:
        panel_bg.set_fontfamily('Consolas')
    elif 'Courier New' in fonts:
        panel_bg.set_fontfamily('Courier New')
except Exception:
    pass

# ── Barra de progreso de t (línea horizontal bajo los ejes) ───
ax_prog = fig.add_axes([0.08, 0.13, 0.89, 0.018])
ax_prog.set_xlim(0, T_MAX)
ax_prog.set_ylim(0, 1)
ax_prog.axis('off')
ax_prog.set_facecolor('#161b22')
# Fondo de la barra
ax_prog.barh(0.5, T_MAX, height=1, color='#21262d', left=0)
# Marca del encuentro
ax_prog.axvline(T_ENCUENTRO, color='#58a6ff', linewidth=1.5, alpha=0.8)
ax_prog.text(T_ENCUENTRO, 0.5, f' t={T_ENCUENTRO:.2f}s',
             va='center', fontsize=7, color='#58a6ff')
# Cursor de progreso (se actualiza)
h_prog_bar, = ax_prog.plot([], [], color='#3fb950',
                            linewidth=6, solid_capstyle='butt')
ax_prog.text(0, -0.1, '0 s', va='top', fontsize=7,
             color='#8b949e', transform=ax_prog.transData)
ax_prog.text(T_MAX, -0.1, f'{T_MAX} s', va='top', ha='right',
             fontsize=7, color='#8b949e', transform=ax_prog.transData)

# ── Leyenda ────────────────────────────────────────────────────
leyenda = [
    Line2D([0],[0], marker='*', color='w', markerfacecolor='#ff4444',
           markersize=13, label=f'Antena ({ANTENA_X},{ANTENA_Y})'),
    mpatches.Patch(facecolor='#ff4444', alpha=0.25,
                   edgecolor='#ff4444', linestyle='--', label='Zona de riesgo (r=1.0)'),
    Line2D([0],[0], color='#79c0ff', linestyle='--', linewidth=2,
           label=f'Ruta Dron A  (k={k_optimo} s)'),
    Line2D([0],[0], color='#ffa657', linestyle='-',  linewidth=2,
           label='Ruta Dron B  (vigilancia)'),
    Line2D([0],[0], color='#3fb950', linestyle=':', linewidth=2,
           label='Distancia entre drones d(t)'),
    Line2D([0],[0], color='#58a6ff', linestyle=':', linewidth=1.5,
           label=f'Punto de encuentro  t={T_ENCUENTRO:.2f} s'),
]
leg = ax.legend(handles=leyenda, loc='lower right', fontsize=9,
                frameon=True, framealpha=0.85,
                facecolor='#161b22', edgecolor='#30363d',
                labelcolor='#e6edf3')

# ══════════════════════════════════════════════════════════════
#  CONTROL DE ANIMACIÓN
# ══════════════════════════════════════════════════════════════
state = {'frame': 0, 'paused': False, 'encuentro_avisado': False}

def _telemetria(idx, modo='normal'):
    t_now = t_ani[idx]
    dd    = D_DRONES_ANI[idx]
    da    = D_ANTENA_ANI[idx]

    if da > RADIO_SEG + 0.3:
        estado_ant = "Fuera de peligro  [OK]"
    elif da > RADIO_SEG:
        estado_ant = "Cerca del limite   [!]"
    else:
        estado_ant = "ZONA DE RIESGO     [X]"

    SEP  = "-" * 32
    SEP2 = "=" * 32

    if modo == 'encuentro':
        header = f" PANEL DE MISION  >>  ENCUENTRO\n {SEP2}"
    else:
        header = f" PANEL DE MISION\n {SEP}"

    bloque1 = (
        f" SEGUIMIENTO EN TIEMPO REAL\n"
        f"  Tiempo transcurrido  : {t_now:>5.2f} s\n"
        f"  Separacion Dron A-B  : {dd:>5.2f} u\n"
        f"  Distancia A-Antena   : {da:>5.2f} u\n"
        f"  Estado               : {estado_ant}"
    )

    bloque2 = (
        f" RETRASO DE DESPEGUE (Dron A)\n"
        f"  Metodo: busqueda iterativa paso 0.1 s\n"
        f"  Retraso optimo k     : {k_optimo:>5.1f} s\n"
        f"  Dist. minima antena  : {D_MIN_ANTENA:>5.4f} u\n"
        f"  Condicion > 1.0 u    : CUMPLIDA"
    )

    if modo == 'encuentro':
        bloque3 = (
            f" VERIFICACION DE BATERIA\n"
            f"  Instante del encuentro : {T_ENCUENTRO:>5.2f} s\n"
            f"  Limite de bateria      : {T_MAX:>5.1f} s\n"
            f"  Resultado              : DENTRO DEL LIMITE\n"
            f"  Separacion minima      : {D_MIN_DRONES:>5.4f} u"
        )
    else:
        etiq = "Faltan   " if t_now < T_ENCUENTRO else "Paso hace"
        bloque3 = (
            f" VERIFICACION DE BATERIA\n"
            f"  Encuentro previsto a   : {T_ENCUENTRO:>5.2f} s\n"
            f"  Limite de bateria      : {T_MAX:>5.1f} s\n"
            f"  {etiq}             : {abs(T_ENCUENTRO - t_now):>5.2f} s\n"
            f"  Condicion t < 5 s      : CUMPLIDA"
        )

    return "\n".join([header, bloque1, f" {SEP}", bloque2, f" {SEP}", bloque3])

def init_anim():
    h_ruta_a.set_data([], [])
    h_ruta_b.set_data([], [])
    h_dron_a.set_data([], [])
    h_dron_b.set_data([], [])
    h_dist_line.set_data([], [])
    label_a.set_position((0, 0))
    label_b.set_position((0, 0))
    h_prog_bar.set_data([], [])
    panel_bg.set_text(_telemetria(0, 'normal'))
    panel_bg.get_bbox_patch().set_edgecolor('#30363d')
    panel_bg.get_bbox_patch().set_linewidth(1.2)
    state['frame'] = 0
    state['paused'] = False
    state['encuentro_avisado'] = False
    return (h_ruta_a, h_ruta_b, h_dron_a, h_dron_b,
            h_dist_line, panel_bg, h_prog_bar, label_a, label_b)

def update_anim(_):
    if state['paused']:
        return (h_ruta_a, h_ruta_b, h_dron_a, h_dron_b,
                h_dist_line, panel_bg, h_prog_bar, label_a, label_b)

    i = state['frame']

    # Rutas acumuladas
    h_ruta_a.set_data(X1_ANI[:i+1], Y1_ANI[:i+1])
    h_ruta_b.set_data(X2_ANI[:i+1], Y2_ANI[:i+1])

    # Posición actual
    h_dron_a.set_data([X1_ANI[i]], [Y1_ANI[i]])
    h_dron_b.set_data([X2_ANI[i]], [Y2_ANI[i]])
    label_a.set_position((X1_ANI[i], Y1_ANI[i] + 0.5))
    label_b.set_position((X2_ANI[i], Y2_ANI[i] + 0.5))

    # Línea de distancia
    h_dist_line.set_data([X1_ANI[i], X2_ANI[i]],
                         [Y1_ANI[i], Y2_ANI[i]])

    # Barra de progreso
    h_prog_bar.set_data([0, t_ani[i]], [0.5, 0.5])

    # ── Alerta visual si Dron A entra en zona de riesgo ───────
    da = D_ANTENA_ANI[i]
    if da < RADIO_SEG + 0.05:
        panel_bg.get_bbox_patch().set_edgecolor('#ff4444')
        panel_bg.get_bbox_patch().set_linewidth(2)
    else:
        panel_bg.get_bbox_patch().set_edgecolor('#30363d')
        panel_bg.get_bbox_patch().set_linewidth(1.2)

    # ── Autopausa en el encuentro (E3) ─────────────────────────
    modo = 'normal'
    if i == IDX_ENC_ANI and not state['encuentro_avisado']:
        modo = 'encuentro'
        panel_bg.get_bbox_patch().set_edgecolor('#58a6ff')
        panel_bg.get_bbox_patch().set_linewidth(2.5)
        state['paused'] = True
        state['encuentro_avisado'] = True
        anim.pause()
    elif state['encuentro_avisado']:
        modo = 'encuentro'

    panel_bg.set_text(_telemetria(i, modo))

    # Fin de animación
    if i == N_FRAMES - 1:
        anim.pause()
        state['paused'] = True
    elif not state['paused']:
        state['frame'] += 1

    return (h_ruta_a, h_ruta_b, h_dron_a, h_dron_b,
            h_dist_line, panel_bg, h_prog_bar, label_a, label_b)

anim = FuncAnimation(fig, update_anim, init_func=init_anim,
                     frames=N_FRAMES, blit=False, interval=30, repeat=True)

# ══════════════════════════════════════════════════════════════
#  BOTONES
# ══════════════════════════════════════════════════════════════
BTN_Y, BTN_H, BTN_W = 0.025, 0.065, 0.17
ESTILOS = dict(color='#21262d', hovercolor='#30363d')

ax_play  = fig.add_axes([0.22, BTN_Y, BTN_W, BTN_H])
ax_pause = fig.add_axes([0.42, BTN_Y, BTN_W, BTN_H])
ax_reset = fig.add_axes([0.62, BTN_Y, BTN_W, BTN_H])

from matplotlib.widgets import Button as Btn
btn_play  = Btn(ax_play,  'Continuar', **ESTILOS)
btn_pause = Btn(ax_pause, 'Pausar',    **ESTILOS)
btn_reset = Btn(ax_reset, 'Reiniciar', **ESTILOS)

for btn in (btn_play, btn_pause, btn_reset):
    btn.label.set_color('#e6edf3')
    btn.label.set_fontsize(10)

def cb_play(e):
    if state['paused'] and state['frame'] < N_FRAMES - 1:
        state['paused'] = False
        anim.resume()

def cb_pause(e):
    if not state['paused']:
        state['paused'] = True
        anim.pause()

def cb_reset(e):
    anim.pause()
    init_anim()
    anim.frame_seq = anim.new_frame_seq()
    fig.canvas.draw_idle()
    anim.resume()

btn_play.on_clicked(cb_play)
btn_pause.on_clicked(cb_pause)
btn_reset.on_clicked(cb_reset)

plt.show()