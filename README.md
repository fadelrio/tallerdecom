# Sistema de comunicaciones digitales

Proyecto académico TA137. Simula un sistema de comunicaciones con fuente
de texto, compresión Huffman, codificación de canal opcional y modulación
en el espacio de señales.

## Arquitectura

```text
TXT UTF-8 → análisis de fuente → Huffman → [codificación de canal]
→ 4-PAM Gray → canal AWGN → demodulación → [decodificación de canal]
→ decodificación Huffman → TXT recuperado → comparación
```

Este es el recorrido de `python main.py`. Los bloques entre corchetes se
habilitan juntos con `CHANNEL_CODING_ENABLED` en `main.py`.
La API `run_modulation_simulation` ofrece una corrida separada sin ruido
con métricas de modulación, constelación e histograma.

La lectura y la escritura conservan mayúsculas, acentos, espacios, controles,
BOM y saltos CR/LF/CRLF.
No se normaliza Unicode: `é` y `e` seguido de acento combinante son secuencias
distintas. Un emoji compuesto puede contener varios puntos de código.
La representación como bytes solo aparece al leer/escribir el archivo UTF-8.

## Estructura

- `main.py` contiene la CLI y los orquestadores `run_simulation` y
  `run_modulation_simulation`.
- `config.py` define las rutas de fuente, los parámetros de modulación y el
  cálculo de `N0` a partir de `Eb/N0`.
- `channel/channel.py` aplica ruido AWGN a las coordenadas moduladas.
- `common/data_types.py`: dataclasses compartidas.
- `common/file_utils.py`: lectura/escritura UTF-8 y comparación textual exacta.
- `common/report_utils.py` prepara las tablas y la muestra de texto del apartado B.
- `transmitter/source_analysis.py`: conteos, probabilidades y entropía.
- `transmitter/huffman.py`: árbol, código, estadísticas y eficiencia.
- `transmitter/source_encoder.py`: codificación por bloques de 65536 caracteres.
- `receiver/source_decoder.py`: reconstrucción de texto desde los bits.
- `common/channel_code.py` construye la matriz de paridad y la tabla de
  síndromes, y calcula los parámetros del código.
- `transmitter/channel_encoder.py` y `receiver/channel_decoder.py` implementan
  la codificación de canal y la decodificación por síndromes.
- `transmitter/modulation.py`: moduladores PAM y FSK ortogonal.
- `receiver/demodulation.py`: decisiones PAM y FSK por distancia mínima.
- `common/constellations.py`: definición común de coordenadas y etiquetas.
- `common/modulation_metrics.py` calcula energías, tasas de error y frecuencias
  por símbolo.
- `common/modulation_plots.py` genera constelaciones e histogramas en PNG.
- `common/modulation_report.py`: presentación Markdown implementada, sin cálculos.
- `tests/`: pruebas automáticas; `pytest.ini` limita su recolección a esta carpeta.
- `experiments/` contiene los scripts exploratorios y el generador de datos de D/E.
- `requirements.txt`: pytest, NumPy y Matplotlib.
- `ENTORNO.md`: preparación del entorno sin depender de ningún editor o agente.
- Los README de cada área detallan sus interfaces y modos de ejecución.

## Contratos de fuente

`read_file(Path) -> str`, `analyze_source(str) -> SourceStatistics`,
`build_huffman_code(dict[str, float]) -> HuffmanResult`,
`encode_source(str, dict[str, str]) -> EncodedSource`,
`decode_source(EncodedSource, dict[str, str], discard_incomplete=True) -> str`,
`write_file(Path, str) -> None` y `compare_data(str, str) -> FileComparison`.

Los conteos, probabilidades y códigos usan caracteres como claves. Los tamaños
se expresan en caracteres. `EncodedSource.bits` contiene la secuencia binaria;
`list(encoded.iter_codewords(codebook))` permite obtener el vector de palabras
por carácter solicitado en B.6, sin almacenarlo también durante la transmisión.
La decodificación devuelve `str`, que ya se puede imprimir directamente.

La codificación limita la lista temporal por bloque, pero conserva toda la
entrada y salida en memoria. No es streaming ni empaquetado de bits. No se
hicieron mediciones de tiempo o memoria.

## Métricas y referencia de 8 bits

`minimum_length: float` representa H(X), límite inferior teórico del promedio.
No es la palabra más corta ni siempre es alcanzable por Huffman símbolo a
símbolo. `average_length` es el promedio real; la eficiencia es H(X)/promedio.
Para símbolo único se usa "0": entropía 0 y promedio 1.

La referencia fija de la consigna es 8 bits por carácter, distinta del tamaño
del archivo UTF-8. Solo es representable si todos los caracteres pertenecen a
la tabla de 8 bits elegida. Se adopta explícitamente Windows-1252 (cp1252) para esta referencia.
Si hay caracteres fuera de esa tabla, el reporte indica "No aplicable" y
los enumera; el recorrido Huffman sigue funcionando con Unicode. El total
8*N en CodingReport es nominal cuando fixed_representable es False.

## Estado

### Apartado A

- [x] Arquitectura, configuración y orquestador.
- [x] Lectura y escritura textual UTF-8 sin traducción de saltos de línea.
- [x] Rechazo controlado de archivo vacío y comparación textual.

### Apartado B

- [x] Análisis de caracteres, probabilidades y entropía.
- [x] Huffman, mínimo promedio teórico, promedio, varianza y propiedad prefijo.
- [x] Eficiencia, codificación, decodificación y archivo recibido.
- [x] Acceso a palabras binarias por carácter y funciones para el informe B.
- [x] Referencia fija Windows-1252 de 8 bits identificada en la salida.
- [ ] Completar validaciones de códigos malformados del decodificador.

### Modulación y demodulación: PAM y FSK

- [x] Modulación y demodulación PAM/FSK para grupos completos de bits.
- [x] Experimentos de modulación, BER y energía media.
- [x] Validación de configuración, conectada al cargador y al orquestador sin ruido.
- [x] Presentación de energías, errores e histograma en Markdown.
- [x] Orquestación sin ruido con pruebas de recuperación de texto.
- [x] Constelación compartida con etiquetado configurable y ajuste de energía por tasa.
- [x] SER y BER teóricas en AWGN y gráfico con etiquetas y regiones de decisión.
- [x] BER medida con conteos de bits errados, incluyendo los descartados al modular.
- [x] Energías teóricas y estimadas, frecuencias por símbolo e histograma.
- [x] Datos de D y E, con una corrida reproducible de AWGN a 6 dB.
- [ ] Corregir `Eb` estimada para tasas de código menores que 1.

### Apartados C y F

- [x] Codificación y decodificación de canal del grupo 4, integradas en la CLI.
- [x] Generador de datos y demostración de corrección del apartado C.
- [x] Comparación puntual con y sin código a 6 y 12 dB.
- [x] Barrido de desempeño PAM y FSK con y sin codificación de canal.

El [fragmento para el informe](res/fragmento_informe.md) reúne los resultados
de fuente, código de canal y modulación, y la comparación preliminar de F.

El [informe F](res/seccion_f/informe.md) incluye curvas de SER y BER en AWGN
de 0 a 10 dB, la comparación detallada de 4-PAM Gray y el CSV de resultados.
Para regenerarlo desde la raíz del repositorio:

```bash
python main.py --seccion-f --output-dir res/seccion_f
```

`--input` permite elegir otro TXT UTF-8 para el barrido. La muestra de una
línea a 6 dB se toma de `res/textito.txt`.

## Codificación de canal

`config.GROUP_4_CHANNEL_CODE` contiene la matriz generadora del código
sistemático (10, 4), con tasa 0.4 y distancia mínima 3. El código permite
detectar hasta dos errores por palabra al comprobar el síndrome y garantiza
corregir un error por palabra. El receptor aplica el líder de peso mínimo
asociado a cada síndrome. Con varios errores por palabra puede elegir una
palabra de código distinta de la transmitida, incluso si el conteo de bloques
detectados sin corregir es cero.

Con el selector apagado, la tasa es 1.0 y el modulador descarta el último bit
Huffman si el total es impar. Con el selector encendido, el codificador completa
el último bloque de cuatro bits con ceros y el decodificador recorta el relleno
usando la longitud original. Cada palabra de diez bits ocupa cinco símbolos
4-PAM. En el barrido de F, el relleno de modulación se agrega y se retira por
separado del relleno de canal, de modo que (M=8) también recupera palabras
de canal completas.

La comparación de texto de la CLI mide el resultado final del flujo con
ruido. Los archivos [CC_OFF.txt](res/CC_OFF.txt) y [CC_ON.txt](res/CC_ON.txt)
son muestras guardadas de ejecuciones anteriores.

```bash
python -m experiments.informe_canal
python -m experiments.test_channel
```

El primer comando imprime G, H, los parámetros, la tabla de síndromes y un
ejemplo de corrección. El segundo comprueba el código y los 160 errores
posibles de un bit sobre las 16 palabras válidas. Los README de
[transmisor](transmitter/README.md), [receptor](receiver/README.md) y
[utilidades comunes](common/README.md) detallan las interfaces.

## Ejecución y pruebas

Requiere Python 3.10 o posterior. Ver [ENTORNO.md](ENTORNO.md) para instalar las
dependencias.

```bash
python main.py
python main.py --input "textos/pg12345.txt" --output "recibido_gutenberg.txt" > resumen.md
python -m pytest -q
```

La CLI usa por defecto `res/textito.txt` y crea o sobrescribe `res/output.txt`.
Transmite con 4-PAM Gray, Eb nominal de 1 y AWGN a 12 dB de Eb/N0, con semilla
42 y codificación de canal activa (tasa 0,4). Para desactivarla, asignar
`False` a `CHANNEL_CODING_ENABLED` en `main.py`. Usar `--output` para
conservar el `res/output.txt` versionado. El resumen impreso indica la cantidad
de bits Huffman, la configuración del canal, si los textos coinciden y su
cantidad de caracteres. Con el código activo, también muestra la longitud
del flujo codificado y los conteos de bloques detectados.

Para usar un texto propio, pasar su ruta con `--input`. En Gutenberg, descargar
la versión de texto plano UTF-8 y pasar la ruta del TXT. El archivo completo,
incluidos encabezado y licencia, participa en el análisis. Las rutas explícitas
se resuelven desde el directorio de trabajo. La carpeta de salida debe existir
y los destinos del texto recibido y de la redirección deben ser distintos del
original y entre sí. Si la entrada falta, está vacía, tiene UTF-8 inválido o
coincide con la ruta de salida, la CLI informa el error.

Ver el [estado de las pruebas](tests/README.md) y la
[guía de experimentos](experiments/README.md).

## Contratos del apartado de modulación

`ModulationConfig(M, tipo, Eb=1.0, labeling="gray", code_rate=1.0)` agrega
metadatos para las implementaciones. El constructor no valida.
`validate_modulation_config` comprueba tipos, M en 2/4/8/16, esquema PAM/FSK,
etiquetas Gray/binarias, Eb finita positiva y tasa finita en (0, 1].
El cargador ya lo utiliza y rechaza M=1. No se aceptan booleanos como números.
PAM y FSK usan Gray por defecto y admiten `labeling="binary"`.

Las coordenadas son matrices reales `(N, D)` en bases ortonormales: `D=1`
para PAM y `D=M` para FSK ortogonal coherente. `Constellation` asocia filas
con etiquetas. El modulador indica el descarte de bits con `flag_descarte`.
El demodulador devuelve los símbolos decididos y sus bits.
La BER medida cuenta como error cada bit sin contraparte y usa como denominador
la longitud de la secuencia más larga. El informe muestra la tasa y los conteos.
Las decisiones empatadas eligen la primera fila de la constelación.

`EnergyStatistics` distingue energía de símbolo, de bit de canal y de bit de
información. `ErrorRates` conserva SER y BER. `SymbolStatistics` incluye
conteos y probabilidades de todos los símbolos, incluso los no observados.
Estas dataclasses no calculan ni validan sus datos.

Las referencias teóricas suponen símbolos equiprobables y AWGN. `Eb/N0` se
expresa en dB respecto del bit de información. La SER y la BER se miden sobre
las decisiones del demodulador. Las métricas requieren muestras no vacías y
entradas compatibles. El histograma incluye la referencia equiprobable `1/M`
para comparar con las frecuencias observadas.

Los README de [transmisor](transmitter/README.md), [receptor](receiver/README.md)
y [utilidades comunes](common/README.md) detallan las interfaces y sus limitaciones.

## Constelaciones y referencia en AWGN

```python
from pathlib import Path

from common.constellations import build_constellation
from common.modulation_metrics import theoretical_error_rates
from common.modulation_plots import plot_constellation
from config import ModulationConfig

config = ModulationConfig(4, "FSK")
constellation = build_constellation(config)
plot_constellation(constellation, Path("constelacion.png"))
rates = [theoretical_error_rates(config, db) for db in range(11)]
```

`plot_constellation` admite `received_symbols` para superponer las muestras
del canal. En FSK de más de dos dimensiones, el gráfico muestra las regiones
en un corte ortonormal por el origen y proyecta las muestras en ese plano.

## Datos para los apartados D y E

El [Markdown de datos](res/modulation_info.md) y sus tres PNG versionados usan
`res/muchos_martin_fierro.txt`. La tabla cubre PAM y FSK con M = 2, 4, 8 y 16.
Los gráficos y la corrida AWGN usan 4-PAM Gray a 6 dB, con tasa 1 y semilla 42.
Para reproducirlos en una carpeta aparte, ejecutar desde la raíz con el
entorno activado.

```bash
python -m experiments.modulation_data --input res/muchos_martin_fierro.txt --output output/informe/modulation_info.md
```

El generador usa `res/textito.txt` cuando se omite `--input`. También admite
`--tipo` y `--orden` para cambiar la modulación de los gráficos y la corrida.

## Uso de la orquestación de modulación

La llamada compatible con dos argumentos sigue disponible. El parámetro
opcional `eb_n0_db`, solo por nombre y por defecto 0 dB, identifica la referencia
teórica en AWGN; las muestras transmitidas siguen sin ruido.

```python
from pathlib import Path

from config import SimulationConfig, load_modulation_config
from main import run_modulation_simulation

run_modulation_simulation(
    SimulationConfig(Path("res/textito.txt"), Path("recibido_modulacion.txt")),
    load_modulation_config(4, "PAM"), eb_n0_db=0.0,
)
```

Se guardan `<salida>.constellation.png` y `<salida>.histogram.png` junto al
archivo recibido. El directorio debe existir. El Markdown se imprime por
consola y se informan los errores de E/S.
Esta entrada admite Gray y tasa 1.0.

## Datos para el informe B

[El informe guardado](res/output_info.md) corresponde al recorrido directo
Huffman sobre `res/muchos_martin_fierro.txt`. Contiene las métricas de fuente,
la referencia de 8 bits, la muestra y la comparación del texto recuperado.
Para volver a generar las tablas, usar `format_source_report` con una entrada
de al menos 128 líneas. La muestra actual usa las líneas 127 y 128 bajo el
rótulo histórico «Primera línea». El campo «En archivo recibido» muestra el
prefijo del texto recuperado.

```bash
python - <<'PYTHON' > datos_informe_B.md
from pathlib import Path

from common.file_utils import compare_data, read_file
from common.report_utils import format_source_report
from receiver.source_decoder import decode_source
from transmitter.huffman import build_huffman_code
from transmitter.source_analysis import analyze_source
from transmitter.source_encoder import encode_source

original = read_file(Path("res/muchos_martin_fierro.txt"))
statistics = analyze_source(original)
huffman = build_huffman_code(statistics.probabilities)
encoded = encode_source(original, huffman.codebook)
received = decode_source(encoded, huffman.codebook)
comparison = compare_data(original, received)
print(format_source_report(original, received, statistics, huffman, encoded, comparison))
PYTHON
```
