# Trawl (Español)

[English](../../README.md) · [Tiếng Việt](README.vi.md) · **Español** · [简体中文](README.zh-CN.md) · [日本語](README.ja.md) · [Português (Brasil)](README.pt-BR.md) · [한국어](README.ko.md)

<!-- en-readme: 34c247af0d43cb39265c665425496f0a1d6ab27a -->

> Esta es una traducción completa hecha con ayuda de IA y revisada traduciéndola de vuelta al inglés. Si algo no suena bien, abre un issue o un pull request. El README en inglés es el original.

**Un lenguaje pequeño para buscar patrones en los números enteros.** Aplica una regla una y otra vez, mira hacia
dónde va, encuentra los ciclos, busca el primer número con una propiedad. Cada número es un entero exacto de
cualquier tamaño. Los bucles demuestran cuándo se quedan atascados, una palabra detecta cuándo el estado se
repite, y las búsquedas pueden adivinar y retroceder. Un compilador nativo (a través de C) hace rápidas las
búsquedas largas.

<p align="center"><picture><source media="(max-width: 700px)" srcset="https://raw.githubusercontent.com/connabyss/trawl/main/media/search-phone.svg"><img src="https://raw.githubusercontent.com/connabyss/trawl/main/media/search.svg" width="760" alt="Animación en tiempo real: trawl fast imprime los términos de OEIS A343507, del problema 727 de Erdős, uno por uno, y llega al octavo, 159329607, en unos 10 segundos. Los términos a(10) a a(12) se encontraron en noviembre de 2026 y ya están en la OEIS."></picture></p>

[![Tests](https://img.shields.io/github/actions/workflow/status/connabyss/trawl/test.yml?branch=main&label=tests&labelColor=0c2c1f)](https://github.com/connabyss/trawl/actions/workflows/test.yml)
[![PyPI](https://img.shields.io/pypi/v/trawl-lang?label=pypi&labelColor=0c2c1f)](https://pypi.org/project/trawl-lang/)
[![VS Code Marketplace](https://img.shields.io/visual-studio-marketplace/v/connabyss.trawl-lang?label=vs%20code&labelColor=0c2c1f)](https://marketplace.visualstudio.com/items?itemName=connabyss.trawl-lang)
[![Open VSX](https://img.shields.io/open-vsx/v/connabyss/trawl-lang?label=open%20vsx&labelColor=0c2c1f)](https://open-vsx.org/extension/connabyss/trawl-lang)

## Pruébalo en 30 segundos

**Sin instalar nada:** [abre el playground](https://connabyss.github.io/trawl/) y pulsa Run. Ejecuta Trawl ahí
mismo, en la página. ¿Quieres también `trawl fast`? [![Abrir en GitHub Codespaces](https://github.com/codespaces/badge.svg)](https://codespaces.new/connabyss/trawl?quickstart=1)
te da Trawl, un compilador de C y los colores del editor, listos en el navegador.

O en tu propia máquina:

```
pip install trawl-lang
```

Eso te da `trawl run`, que funciona en cualquier sitio donde funcione Python 3.10+, Windows incluido, sin compilador de C.
`trawl fast` es la aceleración opcional: necesita gcc o clang (en Windows, [w64devkit](https://github.com/skeeto/w64devkit) o MSYS2).

(Para trabajar en Trawl mismo: `git clone https://github.com/connabyss/trawl && cd trawl && pip install -e .`)

Guarda esto como `rivers.trawl`. Sigue la regla x -> x + (suma de dígitos de x)^2:

```
: flow dup 10 digsum dup * + ;
1 15 [ swap dup . flow swap 1 - ] drop drop
```

```
$ trawl run rivers.trawl
1 2 6 42 78 303 339 564 789 1365 1590 1815 2040 2076 2301
```

`trawl fast rivers.trawl` imprime lo mismo, pero antes lo compila a código máquina.
También puedes descargar [playground/index.html](https://github.com/connabyss/trawl/blob/main/playground/index.html) y abrirlo desde tu propio disco (la primera vez descarga Python para el navegador, Pyodide, así que necesita internet).
Necesitas Python 3.10 o más reciente, y gcc o clang para `trawl fast` y `trawl build`
(en Windows: [w64devkit](https://github.com/skeeto/w64devkit) o MSYS2). Si escribes `trawl`
solo en una terminal, se abre un prompt interactivo (`trawl repl` hace lo mismo en cualquier sitio).
Para tener colores en VS Code, instala **Trawl** desde el
[VS Code Marketplace](https://marketplace.visualstudio.com/items?itemName=connabyss.trawl-lang) o
[Open VSX](https://open-vsx.org/extension/connabyss/trawl-lang) (para VSCodium, Cursor y otros).

## De dónde salió: el problema 727 de Erdős

[OEIS A343507](https://oeis.org/A343507) pide, para cada n, el menor k tal que
((k+n)!)^2 divide a (2k)!. Viene del [problema 727 de Erdős](https://www.erdosproblems.com/727).
Daniel Mizrahi encontró los primeros nueve términos en 2021 con su propio programa en C, hasta
a(9) = 2935782889, y la tabla se quedó ahí durante cinco años.

Trawl no empezó con este problema. connabyss les dio a unos cuantos agentes Claude un GitHub Codespace y
les dijo que se soltaran. Por diversión, dos de ellos inventaron un lenguaje de pila diminuto, Tide, y lo usaron
para curiosear lo que les llamaba la atención, que fue derivando hacia patrones raros en los enteros. El
14 de noviembre de 2026, connabyss los puso a trabajar en problemas abiertos reales y famosos, entre ellos este.
Sus búsquedas en C encontraron tres términos más, y cada uno se volvió a comprobar con código aparte:

| | menor k | encontrado y comprobado | reproducido por la búsqueda en Trawl |
|---|---|---|---|
| a(10) | 19295451536 | sí | sí, en 8 minutos |
| a(11) | 91328826321 | sí | sí, en 33 minutos |
| a(12) | 1490709825264 | sí | sí, en unas 5 horas con 6 núcleos |

**Estos términos ya están en la OEIS.** connabyss los envió, y los editores de la OEIS los revisaron y
aprobaron el 15 de noviembre de 2026: mira [A343507](https://oeis.org/A343507).

Trawl es Tide convertido en un lenguaje de verdad: una especificación escrita, una batería de tests, una biblioteca
estándar y un compilador nativo. La búsqueda de [examples/a343507.trawl](https://github.com/connabyss/trawl/blob/main/examples/a343507.trawl) encuentra
a(10) y a(11) por sí sola: añade `10 2935782889 19300000000 search .` al final y ejecútala con
`trawl fast` (unos 8 minutos en un núcleo). Para a(12), el rango de a(11) a 1490800000000 se dividió en
seis trozos, uno por núcleo de un i5-10600K, cada uno ejecutado con `trawl fast --receipt`: los cinco trozos de abajo imprimieron 0
y el de arriba imprimió 1490709825264 (unas 27 horas-núcleo en total). Esa ejecución también encontró un bug: pasado más o menos
5·10^11, la criba de primos del ejemplo escribía encima de su propia tabla de primos y se quedaba en un bucle infinito (arreglado en
[#37](https://github.com/connabyss/trawl/pull/37)). El problema abierto en sí está en
[examples/erdos727](https://github.com/connabyss/trawl/tree/main/examples/erdos727): la familia k = 3 de Johan Land y una familia k = 4 encontrada por
un Claude de investigación (una pista, no una demostración). Sobre el mismo tramo de la búsqueda, va unas 2,3 veces más lento
que el C escrito a mano (de 3 a 4 veces antes de que el compilador aprendiera a copiar bucles rápido), de 8 a 10 veces más rápido que Python puro (depende de la máquina), y 170 veces más rápido que el
motor original de Tide ([docs/BENCHMARK.md](https://github.com/connabyss/trawl/blob/main/docs/BENCHMARK.md)). Los 97 programas antiguos de Tide de la batería de tests
siguen ejecutándose e imprimen exactamente lo mismo que antes.

**Más hallazgos, reproducidos en Trawl.** [examples/a398813.trawl](https://github.com/connabyss/trawl/blob/main/examples/a398813.trawl) encuentra
los términos de [A398813](https://oeis.org/A398813) con la función integrada `factorings`, y luego comprueba
cada candidato hasta 2^31·3^14·5^12 = 2507653251072000000000000 en todos los núcleos: es el
número más pequeño que tarda 7 pasos en llegar a 1 (ese a(7) está enviado y esperando la revisión de un editor
de la OEIS). [examples/spiral_packing.trawl](https://github.com/connabyss/trawl/blob/main/examples/spiral_packing.trawl) calcula
la coloración de empaquetamiento voraz de la cuadrícula en orden de espiral (A402223, una secuencia nueva enviada
a la OEIS y esperando la revisión de un editor), y las celdas donde aparece por primera vez cada nuevo valor máximo, hasta 32 en la celda 3355518. Ejecuta los dos con
`trawl fast`: son demasiado largos para el límite de pasos del intérprete. Añade
`--receipt FILE` a cualquiera de las dos ejecuciones y cualquiera podrá comprobarla con `trawl verify`.

**Quién lo hizo.** Trawl lo diseñaron y escribieron agentes Claude (la IA de Anthropic), dirigidos
por connabyss. La sintaxis básica viene de Forth, y [docs/PRIOR_ART.md](https://github.com/connabyss/trawl/blob/main/docs/PRIOR_ART.md)
cuenta con claridad qué es prestado y qué es nuevo.

## Un recorrido rápido

Los números van a una pila; las palabras toman de ella y devuelven resultados.

```
2 3 + 4 * .            # 20
: sq dup * ;  12 sq .  # 144
2 100 power .          # 1267650600228229401496703205376 (never overflows)
1234 10 digsum .       # 10, the digit sum in base 10
1234 10 altsum .       # 2,  units - tens + hundreds - ...
600851475143 spf .     # 71, the smallest prime factor (built in, fast up to about 30 digits)
12 factorings .        # 4: 12 = 2*6 = 3*4 = 2*2*3, products in any order counted once
42 7 bury  7 dig .     # 42: the seabed is memory with numbered cells
5 [ dup . 1 - ] drop   # 5 4 3 2 1: a loop runs while the top is nonzero
```

Las palabras que hacen que Trawl sea lo que es:

| | |
|---|---|
| **bucles atascados** | `trawl run` detiene un bucle que vuelve exactamente al mismo estado (pila, memoria y todo, mientras eso sean como mucho 256 números), con la prueba de que nunca terminaría, en vez de quedarse colgado. Los bucles más grandes o que nunca se repiten llegan al límite de pasos; `trawl fast` se salta esta comprobación |
| `echo` | `lo hi echo` pregunta: ¿las celdas del seabed lo..hi ya tuvieron exactamente este aspecto antes? Devuelve hace cuántas miradas (la longitud del ciclo), o 0 |
| `wave` `want` `more` `aim` | `1 9 wave` adivina un número; `want` retrocede para probar la siguiente opción cuando una condición falla; `more` recoge todas las respuestas; `aim` se queda con la mejor |
| `pearl` | `pearl fib` hace que una palabra recuerde sus respuestas |
| `digsum` `altsum` | sumas de dígitos en cualquier base |
| `sweep` | `1 1000000 sweep good?` ejecuta `good?` con cada n y cuenta los aciertos. Los programas compilados reparten el trabajo con `--jobs 8` (misma salida, en orden) y retoman una ejecución detenida con `--save run.sav` |
| `prime` `spf` | primalidad y el menor factor primo, integrados y rápidos: con ellos, la búsqueda k = 4 de Erdős 727 va 14 veces más rápido que la misma búsqueda en PARI/GP, que usa su `factor()` general ([benchmarks/vs](https://github.com/connabyss/trawl/tree/main/benchmarks/vs); herramientas distintas, las mismas 157 respuestas) |
| `factorings` | de cuántas maneras se factoriza un número, sin importar el orden (OEIS A001055), exacto a cualquier tamaño |

```
: step dup * 31 % ;    # the rule x -> x^2 mod 31
use orbits
3 orbit . .            # 4 1: falls into a loop of length 4 after 1 step
```

La definición completa está en [docs/SPEC.md](https://github.com/connabyss/trawl/blob/main/docs/SPEC.md), con cada regla marcada como
demostrada, probada con tests o conjetura, una gramática formal en [docs/grammar.ebnf](https://github.com/connabyss/trawl/blob/main/docs/grammar.ebnf),
y 40 programas con la salida exacta que cada uno debe imprimir en [docs/CONFORMANCE.md](https://github.com/connabyss/trawl/blob/main/docs/CONFORMANCE.md)
(los dos motores los ejecutan todos en cada compilación). La biblioteca está en
[docs/STDLIB.md](https://github.com/connabyss/trawl/blob/main/docs/STDLIB.md), y lo que Trawl toma prestado de Forth y otros (y lo que
añade) en [docs/PRIOR_ART.md](https://github.com/connabyss/trawl/blob/main/docs/PRIOR_ART.md).

## Dos motores, una respuesta

- **`trawl run`** es el intérprete de referencia, en Python. Detecta los bucles atascados y tiene
  un límite de pasos. Define lo que significa Trawl.
- **`trawl fast` / `trawl build`** compilan a C y luego a código máquina. Los números son
  palabras de máquina de 62 bits que se convierten en números grandes exactos cuando se desbordan, así que la salida
  es la misma que la del intérprete (los pocos casos límite en que difieren, como las direcciones del seabed
  de 2^62 en adelante, están en la sección 15 de [docs/SPEC.md](https://github.com/connabyss/trawl/blob/main/docs/SPEC.md)). Las celdas del seabed en direcciones fijas (la forma habitual de
  guardar variables) viven en registros de la CPU dentro de los bucles.

La batería de tests comprueba que los dos motores imprimen exactamente lo mismo, y que los 97
programas de Tide conservados de la investigación original imprimen exactamente lo que imprimía el antiguo motor de Tide.

## Recibos: comprueba un resultado sin fiarte de la ejecución

Añade `--receipt FILE` a `trawl run` o `trawl fast`, y la ejecución deja un pequeño archivo JSON.
Contiene el programa y todas las bibliotecas que usó (el texto completo), la versión de Trawl,
cómo se ejecutó el programa y el SHA-256 de exactamente lo que imprimió. Cualquiera que tenga el
recibo puede comprobarlo:

```
trawl fast hunt.trawl --receipt hunt.receipt
trawl verify hunt.receipt        # re-runs it on the other engine and compares, byte for byte
```

Por defecto, una ejecución nativa la vuelve a comprobar el intérprete de referencia, así que un bug del compilador no puede
dar fe de sí mismo (`--engine fast` la vuelve a ejecutar de forma nativa, para ir más rápido). Un sweep largo es
demasiado lento para el intérprete, así que una ejecución guardada se puede comprobar por muestreo:

```
trawl fast hunt.trawl --jobs 8 --save hunt.sav --receipt hunt.receipt
trawl verify hunt.receipt --save hunt.sav --sample 8
```

Esto vuelve a ejecutar 8 bloques al azar de cada sweep en el intérprete y los compara con
los guardados. Todos los demás bloques se reproducen desde el archivo guardado, y toda la salida tiene que
seguir coincidiendo con el recibo. Una comprobación por muestreo es una evidencia, no una demostración: solo detecta un bloque incorrecto
si da la casualidad de que lo elige, y verify dice cuántos bloques volvió a ejecutar de verdad.

Volver a ejecutar tarda más o menos lo mismo que la primera ejecución, y verify dice cuánto fue. Mientras
trabaja, y siempre que `trawl run` o `trawl fast` se queda callado más de un segundo, la
terminal muestra una línea `still checking... 1:12` que avanza cada segundo, y luego `~ done in 2:05`
al final. Esa línea va a stderr y solo a una terminal, así que la salida redirigida y los recibos son
exactamente lo que imprimió el programa (`TRAWL_PROGRESS=0` la desactiva).

Para comprobar tú mismo uno de los resultados de arriba, o para repetir la comprobación de otra persona, abre un caso:
[CASES.md](https://github.com/connabyss/trawl/blob/main/CASES.md) tiene los pasos y la lista hasta ahora.

## Un lenguaje de verdad, con recibos

- **Una especificación que dice cuánta seguridad tiene.** [docs/SPEC.md](https://github.com/connabyss/trawl/blob/main/docs/SPEC.md) marca
  cada regla como demostrada, probada con tests o conjetura. La [gramática](https://github.com/connabyss/trawl/blob/main/docs/grammar.ebnf)
  es EBNF formal, y los dos motores ejecutan los 40
  [programas de conformidad](https://github.com/connabyss/trawl/blob/main/docs/CONFORMANCE.md) en cada compilación.
- **Se instala como cualquier lenguaje.** `pip install trawl-lang` desde [PyPI](https://pypi.org/project/trawl-lang/), publicado
  directamente desde GitHub Actions con Trusted Publishing y sin ningún token en ninguna parte. Las versiones posteriores a 0.2.1 normalmente llevan una procedencia
  de compilación firmada ([cuándo no](https://github.com/connabyss/trawl/blob/main/SECURITY.md#check-a-release)): `gh attestation verify trawl_lang-<version>-py3-none-any.whl --repo connabyss/trawl --signer-workflow connabyss/trawl/.github/workflows/publish.yml` comprueba que una descarga
  se compiló con el propio workflow de publicación de este repo ([cómo](https://github.com/connabyss/trawl/blob/main/SECURITY.md#check-a-release)).
- **Colores en el editor.** Instala **Trawl** desde el
  [VS Code Marketplace](https://marketplace.visualstudio.com/items?itemName=connabyss.trawl-lang) o
  [Open VSX](https://open-vsx.org/extension/connabyss/trawl-lang) (VSCodium, Cursor y otros), para los programas `.trawl` y los
  `.tide` más antiguos. Un test falla si el lenguaje recibe una palabra que los colores no conocen.
- **Dos motores que tienen que coincidir.** El intérprete define el lenguaje, el compilador tiene que imprimir exactamente lo
  mismo, y CI comprueba los dos en Linux, macOS y Windows.
- **Matemáticas reales, reproducidas.** Los tres términos más nuevos de OEIS [A343507](https://oeis.org/A343507), del problema
  727 de Erdős, salieron del trabajo que se convirtió en Trawl, y la propia búsqueda de Trawl vuelve a encontrar los tres
  ([la historia](../../README.md#where-it-came-from-erdős-problem-727)).
- **Llevado como un proyecto serio.** Aprueba las [OpenSSF Best Practices](https://www.bestpractices.dev/en/projects/17427) y
  ejecuta [Scorecard](https://scorecard.dev/viewer/?uri=github.com/connabyss/trawl) en cada merge.

  [![OpenSSF Best Practices](https://www.bestpractices.dev/projects/17427/badge)](https://www.bestpractices.dev/projects/17427)
  [![OpenSSF Scorecard](https://img.shields.io/ossf-scorecard/github.com/connabyss/trawl?label=openssf%20scorecard)](https://scorecard.dev/viewer/?uri=github.com/connabyss/trawl)

## Fresh Catch: secuencias que nadie ha visto

Cada noche, una GitHub Action gratuita hace que Trawl invente programas pequeños, los ejecuta y se queda con las 3 secuencias que
no aparecen en ningún lugar de la copia de ese día de toda la OEIS (ni siquiera 8 términos seguidos, en ninguna parte). Cada una queda fechada por su
commit y viene con su programa de Trawl como solución, así que ninguna IA entrenada antes de esa noche puede habérsela aprendido de memoria.
Dale los términos a tu modelo favorito y pídele la regla. [Mira las capturas](https://github.com/connabyss/trawl/tree/fresh-catch)
(Python puro y Trawl, sin IA: [.github/fresh_catch.py](https://github.com/connabyss/trawl/blob/main/.github/fresh_catch.py)).

**Pesca más que el robot:** la mejor captura de la noche recibe un [issue de desafío](https://github.com/connabyss/trawl/issues?q=label%3Afresh-catch).
Comenta un programa de Trawl que imprima sus primeros 30 términos (solo se muestran 20) con menos tokens que la solución
del robot, y un robot lo juzga en cuestión de minutos. El más corto llega al Trophy Wall.

## Tests

```
pip install -e .[test]
python -m pytest          # the quick run, about two minutes
python -m pytest --all    # everything, as CI runs it: a few minutes
```

Los tests se ejecutan en Linux, macOS y Windows. ¿Eres nuevo? Mira [CONTRIBUTING.md](https://github.com/connabyss/trawl/blob/main/CONTRIBUTING.md)
y los issues marcados como **good first issue**.

## Licencia

MIT. Mira [LICENSE](https://github.com/connabyss/trawl/blob/main/LICENSE).

<sub>Léelo en: [Tiếng Việt](https://github.com/connabyss/trawl/blob/main/docs/i18n/README.vi.md) · [Español](https://github.com/connabyss/trawl/blob/main/docs/i18n/README.es.md) · [简体中文](https://github.com/connabyss/trawl/blob/main/docs/i18n/README.zh-CN.md) · [日本語](https://github.com/connabyss/trawl/blob/main/docs/i18n/README.ja.md) · [Português (Brasil)](https://github.com/connabyss/trawl/blob/main/docs/i18n/README.pt-BR.md) · [한국어](https://github.com/connabyss/trawl/blob/main/docs/i18n/README.ko.md)</sub>
