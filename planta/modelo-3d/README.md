# Modelo 3D del brazo XK-JS1-1

`brazo_xk-js1-1.glb` es el modelo articulado a escala real (metros, Y hacia arriba) que usa la sección
**Modelo 3D** de la página. Usa las piezas del **modelo de Inventor del equipo** (`inventor/`: piezas `.ipt`,
ensambles `.iam` y el ensamble exportado a STL, un archivo por pieza en `inventor/stl/`). Se genera con un
script, sin Blender:

```bash
node planta/modelo-3d/generar_modelo.js
```

El script lee los STL, calcula con `web/js/cinematica.js` la pose en que se exportó el ensamble y lleva cada pieza
al marco de su nodo. Lo que no está en el ensamble de Inventor se dibuja con primitivas, en la posición de las
fotos de `galeria/`:

- el disco fijo de abajo;
- los **dos NEMA 23** (JMC 57J1854) apilados detrás de la placa 10, sobre sus adaptadores de 57 × 57 × 50 mm, y
  los **dos husillos** (Ø16 mm, SFU1605), uno por nivel de guías; viajan con el carro X;
- el **NEMA 17** (JMC 42J1848), vertical en el eje de la base, sobre el disco giratorio y entre las columnas,
  con su acople hacia el disco fijo. El informe de cinemática cita engranajes según el manual; en la foto solo
  se ve el acople.

- los **cuatro finales de carrera** (microinterruptores con palanca), dos en la cara interior de cada placa del
  bastidor: el de arriba lo pisa el bloque 1 (eje Y) y el de abajo el bloque 2 (eje X);
- el **sensor inductivo** LJ12A3-4-Z/BX (M12), en el disco giratorio apuntando hacia abajo, y su leva en el disco
  fijo, que queda debajo con θ = 0.

Las medidas de los motores son las nominales del catálogo para esos modelos, y el lado lateral de los finales y la
posición del inductivo en el disco se tomaron de las fotos y se comprobaron en la planta. Para
dibujar el modelo en una pose (figuras de los informes): `python3 planta/modelo-3d/dibujar_modelo.py`.

Si cambia el modelo de Inventor: exportar de nuevo `ensambleGeneral.iam` a STL ("un archivo por instancia",
en mm) a `inventor/stl/`, ejecutar `python3 documentos/desarrollo/fuentes/modelo-3d/levantamiento/medidas_inventor.py`,
pasar las cotas que cambien a `web/js/cinematica.js` y seguir los pasos de abajo. Para corregir una medida:

1. Se cambia en `PARAMETROS`, dentro de `web/js/cinematica.js`.
2. Se vuelve a generar el modelo con el comando de arriba.
3. Se ejecuta `node planta/modelo-3d/cinematica/pruebas_cinematica.js`, y después
   `python3 planta/modelo-3d/cinematica/graficas_cinematica.py` para actualizar las figuras.

## Nodos

Cada pieza móvil tiene el origen en su eje de giro o en su guía lineal. La página solo mueve estos nodos:

| Nodo | Articulación | Valor que aplica la página |
|---|---|---|
| `base_giratoria` | revoluta, eje Y | θ base |
| `carro_x` | prismática, eje X | posición inicial + carro X |
| `carro_y` | prismática, eje X | posición inicial + carro Y |
| `biela_12` | revoluta, eje Z (pasiva) | ángulo de la biela, de la cinemática |
| `brazo_9` | revoluta, eje Z (pasiva) | φ, de la cinemática |
| `pinza` | revoluta, eje Z (pasiva) | γ − φ (la varilla 13 no forma un paralelogramo: la pinza se inclina γ) |
| `varilla_13` | revoluta, eje Z (pasiva) | ángulo de la varilla 13, de la cinemática |
| `mordaza_izq`, `mordaza_der` | revoluta, eje Y (garra) | dedos en el plano horizontal: paralelos con la garra cerrada (Q0.7 ON) y ±25° abierta (medido) |
| `tcp` | — | punto de trabajo (centro de las mordazas) |

Las mordazas son la misma pieza de Inventor: en el STL una está abierta, así que el modelo usa la cerrada y su
espejo; su pivote de apertura se ubicó en la pieza real.

El modelo anterior (`brazo_robotico_v2.glb`, 4.5 MB, malla generada por IA y cortada en nodos) queda fuera
del repositorio: tenía la escala aproximada y los orígenes de los nodos no estaban en los ejes.
