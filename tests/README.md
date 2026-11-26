# Pruebas automáticas

- `__init__.py`: paquete de pruebas.
- `test_source.py`: imports, dataclasses, interfaces textuales; ejecución del principal sin entrada.
- `test_transmitter.py`: codificación por bloques, análisis, Huffman, entropía,
  eficiencia e ida y vuelta; Unicode, acentos y palabras por carácter.
- `test_main.py`: E/S UTF-8, preservación de BOM y CR/LF/CRLF, rechazo del vacío,
  UTF-8 inválido e integración de la CLI y el código de canal con archivos temporales.
- `test_report.py`: tablas, métricas, totales, muestra y referencia no aplicable.
- `test_channel_coding_contracts.py`: imports, firmas, anotaciones, docstrings,
  campos de las dataclasses y parámetros asignados al grupo 4.
- `test_modulation_contracts.py`: imports, firmas, anotaciones, estructuras,
  campos opcionales de configuración y pruebas de la antigua entrada PAM.
- `test_modulation.py` cubre PAM, FSK, constelaciones Gray/binarias y
  normalización de energía.
- `test_modulation_config.py`: validación activa de tipos, valores finitos,
  tasas de código y conexión del cargador con el validador completo.
- `test_demodulation.py`: decisiones conocidas, empates, etiquetas, dimensiones,
  tasa de canal e ida y vuelta PAM/FSK para M=2, 4, 8 y 16. Algunos casos
  conservan la expectativa anterior de relleno.
- `test_modulation_metrics.py`: ejemplos manuales de Es/Ec/Eb, SER, BER,
  referencias binarias coherentes en AWGN e histogramas con conteos cero.
- `test_modulation_presentation.py` verifica tablas Markdown y la creación
  de PNG de constelación e histograma.
- `test_modulation_main.py` verifica la orquestación, el informe de un bloque
  truncado, errores de E/S y la recuperación real de texto UTF-8 sin ruido.
- `test_performance.py` verifica el barrido F, la equivalencia con el receptor,
  el relleno y la reproducibilidad.
- `test_performance_theory.py` verifica las referencias teóricas de 4-PAM Gray.
- `_pending.py`: auxiliar de pruebas que omite solo llamadas que todavía
  lanzan `NotImplementedError`; las aserciones se ejecutan fuera del auxiliar.
- `README.md`: documentación de pruebas.

Desde la raíz con el entorno activo, ejecutar `python -m pytest -q -rs`.
Los datos fuente son texto; los bytes se usan únicamente para comprobar el
contenido físico de archivos UTF-8 o generar una entrada inválida.

Queda pendiente ampliar los casos de diccionarios malformados y la cobertura de
los formatos de presentación. La configuración de pytest recolecta las pruebas
desde `tests/`. Los [scripts manuales](../experiments/README.md) se ejecutan
por separado.

La selección por terminal se prueba sin conexión con archivos temporales de
nombre propio y de estilo Gutenberg.

## Pruebas de contrato de codificación de canal

```bash
python -m pytest -q tests/test_channel_coding_contracts.py
python -m experiments.test_channel
```

La suite de contratos verifica interfaces y parámetros. El script manual
comprueba la corrección de los diez errores de un bit sobre las 16 palabras
válidas y una ida y vuelta con longitud de fuente no múltiplo de cuatro.

## Pruebas del informe de modulación

```bash
python -m pytest -q tests/test_modulation_metrics.py tests/test_modulation_presentation.py tests/test_modulation_main.py
```

Las pruebas de gráficos requieren Matplotlib. Comprueban que se genere un
PNG de dimensiones positivas. Las etiquetas, regiones de decisión y
proyecciones se revisan visualmente en los gráficos generados.

## Fallos conocidos

Con base en `3514213`, la suite completa registró 290 pruebas aprobadas y
57 fallidas con Python 3.14.10 y las dependencias de `requirements.txt`. Al
incorporar F, el resultado fue de 316 aprobadas y los mismos 57 fallos.

- Hay pruebas que esperan las firmas antiguas de los moduladores, relleno de
  bits o el módulo `experiments.experimento_PAM`. Otras esperan que el
  demodulador rechace coordenadas de forma incompatible o valores no finitos.
- En la CLI, una prueba aún espera 2-PAM a 9 dB con codificación de canal
  activa. La prueba que desactiva el código espera recuperar el texto completo
  de una entrada cuyo flujo Huffman tiene longitud impar. 4-PAM descarta el
  último bit en ese caso.
- La estimación de `Eb` para una tasa de `0.5` devuelve `Ec`. La prueba espera
  `Eb = Ec / code_rate`.
- Cuatro casos del informe B usan entradas de menos de 128 líneas y fallan
  con `IndexError` al preparar la muestra. Otra prueba espera un filtrado y
  orden distintos de los que aplica la impresión de síndromes.
- El contrato de fuente espera la firma previa de `decode_source`, anterior
  al parámetro `discard_incomplete`.
