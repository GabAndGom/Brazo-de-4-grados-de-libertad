# Cinemática y modelo 3D del brazo XK-JS1-1

Resumen del gemelo digital geométrico (II-2026). El desarrollo completo está en
[`informe/informe_cinematica_modelo_3d.tex`](informe/informe_cinematica_modelo_3d.tex) y el levantamiento de
medidas en [`levantamiento/levantamiento_medidas.md`](levantamiento/levantamiento_medidas.md).

> **Cotas.** Desde el 17/11/2026 las cotas del mecanismo vienen del **modelo de Inventor del equipo**
> (`planta/modelo-3d/inventor/`), extraídas con `levantamiento/medidas_inventor.py`: el modelo reproduce la pose
> del ensamble con 0.4 mm de error como máximo. La holgura en los finales, el paso del husillo, los micropasos y la
> reducción de la base se corroboraron en la planta. Están todas en un solo lugar: `web/js/cinematica.js`.

![Esquema cinemático](levantamiento/esquema_cinematico.svg)

## 1. Variables

| Símbolo | Significado | Rango |
|---|---|---|
| $\theta$ | giro de la base (motor Z, NEMA 17) | −175° a 175° (límite por los cables, medido) |
| $s_X$ | carrera del carro X desde su final trasero (homing): el bastidor completo se desliza por el bloque 2 | 0 a 170 mm (dato del equipo) |
| $s_Y$ | carrera del carro Y desde su final inferior (homing): al crecer, el bloque 1 retrocede sobre el bastidor y el brazo sube | 0 a 170 mm (dato del equipo; carrera libre 202 mm) |
| $\varphi$ | ángulo del brazo 9 respecto a la horizontal (pasivo) | −44.5° (homing) a 47.0° |
| $\gamma$ | inclinación de la pinza (pasiva; la varilla 13 no forma un paralelogramo) | 0.2° a 13.3° |
| $(X, Y, Z)$ | posición de la garra (TCP); origen en el eje de giro sobre la mesa | — |

Grados de libertad en el plano del brazo (Grübler-Kutzbach, $n = 7$ eslabones, $j = 8$ pares de 1 GDL):

$$ M = 3(n-1) - 2j = 3\cdot 6 - 2\cdot 8 = 2 $$

Con el giro de la base y la garra ON/OFF quedan los **4 GDL** del equipo.

## 2. Cinemática directa

**Lazo de la biela 12.** Con $A$ como origen en el bastidor, el pivote $C$ de la escuadra 6 está en

$$ \mathbf{C} - \mathbf{A} = \begin{bmatrix} g + c_{u0} \\ c_h \end{bmatrix},\qquad g = S_Y - s_Y,\qquad c_{u0} = -273.5\ \text{mm},\quad c_h = 109.4\ \text{mm} $$

donde $g$ es cuánto se alejó el bloque 1 de su tope trasero y $S_Y = 202 - 2\cdot2 = 198$ mm (carrera libre menos la holgura en cada tope).

y el vértice $B$ del balancín en $\mathbf{B} - \mathbf{A} = a\,[\cos\psi,\ \sin\psi]^T$. Cerrar el lazo
$|\mathbf{B} - \mathbf{C}| = L_{12}$ da (ley de cosenos):

$$ d = \sqrt{(g + c_{u0})^2 + c_h^2},\qquad \psi = \operatorname{atan2}(c_h,\ g + c_{u0}) - \arccos\!\left(\frac{a^2 + d^2 - L_{12}^2}{2\,a\,d}\right) $$

El signo menos elige la rama de montaje real. El brazo forma un ángulo fijo $\beta$ con $A$-$B$:

$$ \varphi = \psi - \beta $$

**Inclinación de la pinza.** La varilla 13 ($L_{13} = 295$) une $A'$, fijo 56 mm sobre $A$, con $E'$, que está en la
pinza a $\mathbf{v} = (0.5,\ 63.5)$ mm de $E$. No es un paralelogramo: cerrando $|\mathbf{E} + R(\gamma)\mathbf{v} - \mathbf{A}'| = L_{13}$
con $\mathbf{w} = \mathbf{A}' - \mathbf{E}$:

$$ \gamma = \operatorname{atan2}(w_h, w_u) - \operatorname{atan2}(v_h, v_u) - \arccos\!\left(\frac{|\mathbf{v}|^2 + |\mathbf{w}|^2 - L_{13}^2}{2|\mathbf{v}||\mathbf{w}|}\right) $$

**Posición de la garra.** El TCP está en $(d_g, -h_g)$ del marco de la pinza, girado $\gamma$:

$$ r = u_{50} + s_X + u_A + L_9\cos\varphi + d_g\cos\gamma + h_g\sin\gamma, \qquad z = h_A + L_9\sin\varphi + d_g\sin\gamma - h_g\cos\gamma $$

$$ X = r\cos\theta,\qquad Y = r\sin\theta,\qquad Z = z $$

El carro X solo traslada el brazo en dirección radial. El carro Y cambia $\varphi$, y con ello mueve la garra
sobre un arco que cambia a la vez $r$ y $z$.

| Parámetro | Valor | Origen |
|---|---|---|
| $a$, $\beta$ | 134.1 mm, 50.2° | Inventor |
| $L_{12}$ | 230 mm | Inventor |
| $L_9$ | 300 mm | Inventor |
| $L_{14}$, $L_{14E}$, $L_{13}$ | 56, 63.5, 295 mm | Inventor (no es paralelogramo) |
| $u_{50} + u_A$ | 53.55 + 23.5 mm | Inventor |
| $h_A$ | 270.9 mm | Inventor (+ discos del levantamiento) |
| $d_g$, $h_g$ | 120.8 mm, 0 mm | Inventor |

## 3. Cinemática inversa

Dado $(X, Y, Z)$:

$$ \theta = \operatorname{atan2}(Y, X)\ \ (\text{o } \theta \pm 360^\circ,\ \text{la más cercana a la actual dentro del rango}),\qquad r = \sqrt{X^2+Y^2} $$

$$ z(\varphi) = h_A + L_9\sin\varphi + d_g\sin\gamma(\varphi) - h_g\cos\gamma(\varphi) = Z $$

se resuelve por bisección en dos ramas, $\varphi_1 \in [-90^\circ, 90^\circ]$ y $\varphi_2 \in [90^\circ, 270^\circ]$ (no hay fórmula
cerrada porque la pinza se inclina). Luego

$$ s_X = r - d_g\cos\gamma - h_g\sin\gamma - L_9\cos\varphi - u_{50} - u_A $$

$$ g = a\cos(\varphi+\beta) \pm \sqrt{L_{12}^2 - \big(c_h - a\sin(\varphi+\beta)\big)^2} - c_{u0},\qquad s_Y = S_Y - g $$

Se generan las combinaciones de $\theta$, $\varphi_{1,2}$ y $\pm$. Solo se acepta la que reproduce la rama de
montaje de la directa ($\varphi_2$, con el brazo hacia atrás, nunca la cumple). Además deben respetarse los
recorridos de los carros y no debe haber colisión con la mesa. Si no hay raíz de $z(\varphi) = Z$, si el radicando es
negativo o si ninguna solución cumple los límites, la posición es **inalcanzable**.

## 4. Jacobiano y singularidades

Derivando el cierre del lazo $f = |a\,\mathbf{e}(\psi) - (\mathbf{C} - \mathbf{A})|^2 - L_{12}^2 = 0$ respecto de $g$:

$$ \frac{d\varphi}{ds_Y} = -\frac{d\psi}{dg} = -\frac{(B-C)_u}{a\,(\mathbf{B}-\mathbf{C})\cdot\mathbf{e}_\perp(\psi)} $$

$$ J = \frac{\partial(X,Y,Z)}{\partial(\theta, s_X, s_Y)} = \begin{bmatrix} -r\sin\theta & \cos\theta & \cos\theta\,\rho\,\varphi' \\ r\cos\theta & \sin\theta & \sin\theta\,\rho\,\varphi' \\ 0 & 0 & \zeta\,\varphi' \end{bmatrix},\qquad |\det J| = r\,\zeta\,\varphi' $$

con $\rho = \partial r/\partial\varphi$ y $\zeta = \partial z/\partial\varphi$, que incluyen la inclinación de la pinza ($d\gamma/d\varphi$).
`cinematica.js` calcula $J$ por diferencias centradas.

Hay singularidad si $r = 0$, si $\zeta = 0$ (la garra no sube con el brazo), si $\varphi' = 0$ (biela 12 vertical) o si
$\varphi' \to \infty$ (punto muerto: biela 12 alineada con $A$-$B$). **Con los parámetros actuales ninguna ocurre
dentro del recorrido.** El ángulo de transmisión de la biela varía entre 30° y 91°.

## 5. Relación motor → articulación

$$ \Delta s = \frac{p}{N_{\text{paso}}\,\mu}\,N_p,\qquad \Delta\theta = \frac{360^\circ}{N_{\text{paso}}\,\mu_Z\,i_\theta}\,N_p $$

| Eje | Dato | Resolución |
|---|---|---|
| Carros X, Y | $p = 5$ mm/rev (medido), $N_{\text{paso}} = 200$, $\mu = 5$ (leído: JMC 2M542-N con SW5-SW8 = ON ON ON OFF, 1000 pulsos/rev) | **0.005 mm/pulso** (200 pulsos/mm) |
| Base | $\mu_Z = 5$ (mismos DIP, 1000 pulsos/rev), reducción efectiva $i_\theta = 68{,}5$ (medida: 190,3 pulsos/° con transportador) | **0.00526 °/pulso** (190,3 pulsos/°) |

A 20 kHz (máximo del PTO) esto da 100 mm/s en los carros y 1440 °/s en la base; el programa actual del PLC usa 6000 pulsos/s de arranque y 10000 pulsos/s de máximo (30 y 50 mm/s). La reducción de la base hay que medirla: el programa del laboratorio 4 lleva la base a 88500 pulsos, que con 5:1 serían casi 18 vueltas. La posición se estima contando
pulsos desde el homing, $q_{\text{est}} = q_0 + N_p\,\Delta q$. El homing lleva el carro X a su final trasero (I0.1) y
el carro Y a su final inferior (I0.3, según la subrutina Origen del programa del PLC), los dos a la vez, y después la base al inductivo (I0.0): ahí $s_X = s_Y = 0$ y los contadores parten de cero.

**Observación sobre las salidas.** La CPU 224 solo tiene PTO en Q0.0 y Q0.1. Según el manual (tabla 2-1) y el
Informe Lab 2, Q0.0 da los pulsos de la base, Q0.1 es un **PTO compartido** para X e Y, y Q0.5/Q0.6 accionan
los relés K1/K2, independientes, que llevan esos pulsos a uno o a los dos drivers. Por eso **X e Y sí pueden moverse
a la vez**, cada uno con su DIR (Q0.3/Q0.4), pero mientras van juntos reciben **los mismos pulsos a la misma
frecuencia**: avanzan la misma distancia a la misma velocidad. Un movimiento con $|\Delta N_X| \ne |\Delta N_Y|$
se hace en dos tramos:

$$ N_{\text{común}} = \min(|\Delta N_X|, |\Delta N_Y|)\ \text{(K1 y K2 cerrados)},\qquad N_{\text{resto}} = \big||\Delta N_X| - |\Delta N_Y|\big|\ \text{(solo el relé del eje más largo)} $$

En la planta, entonces, la trayectoria cartesiana recta no es posible en general (pediría velocidades distintas
en X e Y), pero sí el movimiento simultáneo. La página simula ambos casos y el CSV de pulsos ya trae los dos tramos.

## 6. Espacio de trabajo

![Corte r-z](informe/figuras/espacio_trabajo_rz.png)

![Vista superior](informe/figuras/espacio_trabajo_superior.png)

Alcance $r$ de 399 a 667 mm y altura $z$ de 61 a 518 mm. Son unos 457 mm de recorrido vertical: la ficha
comercial del fabricante indica 0-400 mm en vertical y 0-120 mm adelante-atrás, y el manual 440 mm para el eje Y. En planta el alcance es una corona de ±175°.

## 7. Modelo 3D y validación

- `planta/modelo-3d/brazo_xk-js1-1.glb` (435 KB) se genera con `node planta/modelo-3d/generar_modelo.js` a partir
  de las piezas del modelo de Inventor (`planta/modelo-3d/inventor/stl/`), acomodadas con los mismos parámetros.
  Cada pieza móvil es un nodo con el origen en su pivote o su guía.
- La pose del ensamble de Inventor se reproduce con 0.4 mm de error como máximo
  (`levantamiento/comparacion_inventor.png`).
- Las pruebas (`node planta/modelo-3d/cinematica/pruebas_cinematica.js`) dan:
  - directa → inversa → directa: error < 1e-12 mm;
  - jacobiano frente a diferencias finitas independientes: error < 1e-6;
  - Python frente a JavaScript: diferencia < 0.05 mm (redondeo de la tabla).
- En la página, la tarjeta "Modelo vs FK" compara en vivo el TCP del modelo 3D con la cinemática directa.
- Falta la validación contra la planta: medir $(r, z)$ de la garra en las 25 posiciones de
  `cinematica/tabla_cinematica.csv`.
