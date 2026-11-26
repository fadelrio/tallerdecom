# Resultados del sistema de comunicaciones digitales

## B. Codificación de fuente

Se analizó `res/muchos_martin_fierro.txt` como texto UTF-8, incluidos sus
espacios y saltos de línea. El código Huffman cumple la propiedad de prefijo.

| Magnitud | Resultado |
| --- | ---: |
| Caracteres totales | 4.111.388 |
| Caracteres distintos | 104 |
| Entropía de la fuente | 4,698437 bits/carácter |
| Longitud media Huffman | 4,735282 bits/carácter |
| Longitudes mínima y máxima | 3 y 16 bits |
| Varianza de las longitudes | 2,865121 bits² |
| Suma de Kraft-McMillan | 1 |
| Eficiencia Huffman | 99,2219 % |
| Bits con código fijo Windows-1252 | 32.891.104 |
| Bits con Huffman | 19.468.580 |
| Ahorro respecto del código fijo | 40,8090 % |

Los totales corresponden a la carga útil y excluyen el diccionario y los
metadatos. La ida y vuelta directa de Huffman recuperó el texto completo con
igualdad exacta. [Tabla por carácter y muestra archivada](output_info.md).

## C. Código de canal del grupo 4

El código lineal sistemático convierte cada bloque de 4 bits de información
en una palabra de 10 bits. Los 6 bits de paridad preceden al mensaje. La tasa
es 0,4 y las operaciones son en GF(2). Con `G = [P | I₄]` y `H = [I₆ | Pᵀ]`,
se verifica `GHᵀ = 0`.

```text
G =
1 1 0 1 0 0  1 0 0 0
1 0 1 0 1 0  0 1 0 0
0 1 1 1 0 1  0 0 1 0
1 1 0 1 1 1  0 0 0 1

H =
1 0 0 0 0 0  1 1 0 1
0 1 0 0 0 0  1 0 1 1
0 0 1 0 0 0  0 1 1 0
0 0 0 1 0 0  1 0 1 1
0 0 0 0 1 0  0 1 0 1
0 0 0 0 0 1  0 0 1 1
```

La menor distancia de Hamming es 3, obtenida al enumerar las 15 palabras no
nulas. La prueba de síndrome detecta hasta dos errores por palabra y la
corrección garantiza recuperar la palabra con hasta un error. Entre los 64
líderes de peso mínimo hay 1 de peso cero, 10 de peso uno, 33 de peso dos
y 20 de peso tres. En un empate se elige la máscara lexicográficamente menor.

| Paso del ejemplo | Valor |
| --- | --- |
| Mensaje | `1011` |
| Palabra transmitida | `0111101011` |
| Error introducido en el tercer bit | `0010000000` |
| Palabra recibida | `0101101011` |
| Síndrome | `001000` |
| Líder aplicado por XOR | `0010000000` |
| Palabra corregida | `0111101011` |
| Últimos cuatro bits recuperados | `1011` |

Se verificaron los 160 errores de un bit posibles en las 16 palabras válidas
y el retiro del relleno en un flujo de 11 bits. Con varios errores en una
palabra, el líder puede llevar a otra palabra válida. Por ejemplo, si se
transmite `0000000000` y llega `0000000011`, el síndrome `101010` selecciona
`0000000100` y la salida es `0000000111`. El conteo de bloques detectados
sin corregir queda en cero con la tabla completa porque el receptor aplica
una máscara a cada síndrome. La tabla íntegra y las comprobaciones se
obtienen con `python -m experiments.informe_canal` y
`python -m experiments.test_channel`.

## D. Energías y etiquetado

El flujo de entrada para la modulación contiene los 19.468.580 bits Huffman
de `res/muchos_martin_fierro.txt`. Se usó energía nominal por bit de
información `Eb = 1` y tasa de código 1. Las
energías están normalizadas. Las probabilidades teóricas de error corresponden
a AWGN a 6 dB, recepción coherente y símbolos equiprobables.

| Esquema | M | Es teórica | Es estimada | Eb estimada | SER teórica | BER Gray | BER binaria |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| PAM | 2 | 1 | 1 | 1 | 0,00238829 | 0,00238829 | 0,00238829 |
| PAM | 4 | 2 | 1,882496 | 0,941248 | 0,05574261 | 0,02787133 | 0,03716173 |
| PAM | 8 | 3 | 2,770978 | 0,923659 | 0,25041800 | 0,08381678 | 0,13105664 |
| PAM | 16 | 4 | 3,693790 | 0,923447 | 0,50668063 | 0,14113988 | 0,21682923 |
| FSK | 2 | 1 | 1 | 1 | 0,02300714 | 0,02300714 | 0,02300714 |
| FSK | 4 | 2 | 2 | 1 | 0,00666417 | 0,00444278 | 0,00444278 |
| FSK | 8 | 3 | 3 | 1 | 0,00176009 | 0,00100577 | 0,00100577 |
| FSK | 16 | 4 | 4 | 1 | 0,00045385 | 0,00024205 | 0,00024205 |

En 4-PAM Gray, las etiquetas de menor a mayor amplitud son `00`, `01`,
`11` y `10`. Sus conteos son 2.037.892, 2.455.480, 2.769.108 y 2.471.810.
Los niveles interiores, de menor energía, reúnen el 53,6720 % de los
símbolos y reducen la energía media medida a 1,882496 frente a la referencia
equiprobable de 2. [Constelación transmitida](modulation_info.constellation.png)
· [Histograma](modulation_info.histogram.png).

## E. Recepción en AWGN

En la corrida 4-PAM Gray de D se agregó AWGN a 6 dB con semilla 42. Se usaron
`N₀ = 0,251188643` y varianza `N₀/2 = 0,125594322` por coordenada real.
El demodulador decidió por distancia mínima. Se evaluaron 9.734.290 símbolos
y 19.468.580 bits, con cero bits descartados al modular.

| Métrica | Errores / total | Medida | Referencia teórica |
| --- | ---: | ---: | ---: |
| SER | 555.276 / 9.734.290 | 5,7043 % | 5,5743 % |
| BER | 555.276 / 19.468.580 | 2,8522 % | 2,7871 % |

Cada símbolo errado aportó un bit errado en esta corrida. La figura muestra
400 observaciones a la entrada del receptor.
[Constelación recibida](modulation_info.received.png) ·
[Datos completos de D y E](modulation_info.md).

## F. Comparación preliminar con y sin código

Para las corridas puntuales de F se usó `res/textito.txt` (1.171 caracteres y
5.264 bits Huffman), 4-PAM Gray, `Eb = 1` y la semilla 42 reiniciada en cada
fila. La BER residual compara los bits Huffman originales con los bits que
llegan al decodificador de fuente.

| Eb/N₀ | Código | Símbolos errados / total | Bits errados al demodular / total | Bits residuales errados / total | BER residual | Caracteres recibidos |
| ---: | --- | ---: | ---: | ---: | ---: | ---: |
| 6 dB | OFF | 164 / 2.632 | 164 / 5.264 | 164 / 5.264 | 3,1155 % | 1.167 |
| 6 dB | ON | 1.278 / 6.580 | 1.280 / 13.160 | 212 / 5.264 | 4,0274 % | 1.172 |
| 12 dB | OFF | 1 / 2.632 | 1 / 5.264 | 1 / 5.264 | 0,0190 % | 1.172 |
| 12 dB | ON | 117 / 6.580 | 117 / 13.160 | 2 / 5.264 | 0,0380 % | 1.171 |

Con el código activo se procesaron 1.316 palabras. A 6 dB hubo 882 síndromes
no nulos y 109 bloques con errores residuales. A 12 dB hubo 114 síndromes
no nulos y un bloque con error residual. Los cuatro textos recuperados
difirieron del original, incluido el que recuperó la misma longitud.

A igual energía nominal por bit útil, la tasa 0,4 reduce la energía
nominal por símbolo de 2 a 0,8 (−3,98 dB) y requiere 2,5 veces la cantidad
de símbolos. El decodificador redujo los errores de su flujo en ambos puntos.
La BER residual de las corridas con código quedó por encima de la observada
sin código. El [informe F](seccion_f/informe.md) presenta el barrido completo
con curvas, tablas y una muestra de texto a 6 dB.
