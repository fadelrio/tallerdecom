# F. Análisis de desempeño general del sistema

## Metodología

Se codificó con Huffman el archivo `textito.txt`, que produjo 5.619 bits. Por cada configuración se transmitieron los 5.619 bits en 1 tramos consecutivos de hasta 5.619 bits (el último puede ser más corto), con realizaciones independientes de ruido derivadas de la semilla 42. Los índices iniciales en el flujo Huffman, contados desde cero, fueron 0.

Se barrieron PAM y FSK ortogonal coherente, con $M=2,4,8,16$ y $E_b/N_0$ de 0 a 10 dB en pasos de 1 dB. PAM usó etiquetado Gray para que los niveles vecinos difieran en un bit. En FSK los símbolos tienen igual distancia entre sí, por lo que el orden de las etiquetas carece de la ventaja de vecindad de Gray.

Se fijó $E_b=1$ como energía nominal por bit de información. Para cada valor de $(E_b/N_0)_{\mathrm{dB}}$ se usó $N_0=E_b\,10^{-(E_b/N_0)_{\mathrm{dB}}/10}$ y se sumó ruido gaussiano de varianza $N_0/2$ por coordenada real. La energía nominal de símbolo fue $E_s=R\log_2(M)E_b$, con $R=1$ sin código y $R=0{,}4$ con el código sistemático $(10,4)$ del Grupo 4. El demodulador decidió por distancia mínima y el decodificador de canal aplicó corrección por síndrome con decisión dura.

La SER divide los símbolos decididos incorrectamente por los transmitidos. La BER de canal mide los bits errados a la salida del demodulador y excluye el relleno de modulación. La BER residual coteja los bits Huffman a la salida del decodificador de canal con el flujo original y excluye ambos rellenos. Las dos BER coinciden con el código apagado. Los errores y denominadores se sumaron entre tramos antes de calcular cada tasa.

Se usó escala logarítmica en las ordenadas. Un triángulo vacío en $1/N$ indica cero errores observados en $N$ observaciones de la métrica correspondiente. Señala la resolución de la muestra y lleva un leve desplazamiento horizontal para distinguir series coincidentes. Las tablas y el CSV conservan el cero observado.

## F.a y F.b. Desempeño sin codificación de canal

Las curvas teóricas suponen símbolos equiprobables. Para PAM se integraron las regiones de decisión gaussianas y se ponderaron los errores de bit por la distancia de Hamming. Para FSK ortogonal se integró la probabilidad de que algún eje competidor supere al transmitido. Por simetría, $P_b=P_e M/[2(M-1)]$. En la simulación, las frecuencias de símbolo provienen de los bits Huffman. La diferencia de frecuencias puede afectar los resultados de PAM porque los niveles interiores tienen dos fronteras de decisión.

![SER teórica y simulada de PAM sin código de canal.](pam_sin_codigo_ser.png)

*Figura F.1. SER teórica y simulada de PAM sin código de canal.*

![BER teórica y simulada de PAM sin código de canal.](pam_sin_codigo_ber.png)

*Figura F.2. BER teórica y simulada de PAM sin código de canal.*

![SER teórica y simulada de FSK sin código de canal.](fsk_sin_codigo_ser.png)

*Figura F.3. SER teórica y simulada de FSK sin código de canal.*

![BER teórica y simulada de FSK sin código de canal.](fsk_sin_codigo_ber.png)

*Figura F.4. BER teórica y simulada de FSK sin código de canal.*

## F.c. Energía y ancho de banda al aumentar M

| Esquema a 6 dB | M | SER teórica | SER simulada | BER teórica | BER simulada |
| --- | ---: | ---: | ---: | ---: | ---: |
| PAM | 2 | 0,0023883 | 0,0014237 | 0,0023883 | 0,0014237 |
| PAM | 4 | 0,055743 | 0,060854 | 0,027871 | 0,030432 |
| PAM | 8 | 0,25042 | 0,25627 | 0,083817 | 0,08578 |
| PAM | 16 | 0,50668 | 0,51744 | 0,14114 | 0,1438 |
| FSK | 2 | 0,023007 | 0,022958 | 0,023007 | 0,022958 |
| FSK | 4 | 0,0066642 | 0,005694 | 0,0044428 | 0,0039153 |
| FSK | 8 | 0,0017601 | 0,0010678 | 0,0010058 | 0,00071187 |
| FSK | 16 | 0,00045385 | 0 | 0,00024205 | 0 |

Para PAM, cada símbolo representa $\log_2(M)$ bits y el ancho de banda a igual ritmo de símbolos depende del pulso. Con $E_b$ fija, aumentar $M$ reduce la separación entre niveles vecinos y aumenta la probabilidad de error observada a 6 dB. ASK coherente con niveles de amplitud comparte ese compromiso. En PSK los puntos se acercan en ángulo al crecer $M$. QAM cuadrada reparte sus puntos en dos dimensiones y aprovecha mejor la separación a órdenes altos que PSK, aunque la densidad de puntos también aumenta. Con la misma duración de símbolo $T_s$ y conformación de pulsos, el ancho de banda se mantiene aproximadamente fijo y la tasa binaria crece como $\log_2(M)/T_s$.

En FSK ortogonal, $M$ símbolos requieren $M$ tonos. Con duración de símbolo fija, el espaciado proporcional a $1/T_s$ que asegura ortogonalidad hace que el ancho de banda crezca aproximadamente como $M/T_s$. La energía por símbolo crece como $\log_2(M)E_b$ y los tonos siguen siendo ortogonales. En el barrido sin código, la BER teórica disminuye con $M$ en todo el rango y la SER teórica disminuye con $M$ a partir de 2 dB. Cerca de 0 dB, el mayor número de tonos competidores puede elevar la SER aunque la BER baje. Los resultados muestran la ventaja energética de FSK a órdenes altos a cambio de menor eficiencia espectral. ASK, QAM y PSK se comparan por la geometría de sus constelaciones y el uso del ancho de banda.

## F.2. Barrido con el código del Grupo 4

Las figuras de SER incluyen la referencia equiprobable a tasa 0,4. Las figuras de BER muestran la probabilidad de error de los bits de información a la salida de la decodificación de canal. Los conteos de BER anteriores a la decodificación también están en el CSV.

![SER teórica y simulada de PAM con código (10, 4).](pam_con_codigo_ser.png)

*Figura F.5. SER teórica y simulada de PAM con código (10, 4).*

![BER residual simulada de PAM con código (10, 4).](pam_con_codigo_ber.png)

*Figura F.6. BER residual simulada de PAM con código (10, 4).*

![SER teórica y simulada de FSK con código (10, 4).](fsk_con_codigo_ser.png)

*Figura F.7. SER teórica y simulada de FSK con código (10, 4).*

![BER residual simulada de FSK con código (10, 4).](fsk_con_codigo_ber.png)

*Figura F.8. BER residual simulada de FSK con código (10, 4).*

## F.d y F.e. Comparación detallada para 2-PAM

Las curvas teóricas usan las probabilidades de decisión binaria de 2-PAM, obtenidas integrando el ruido gaussiano en las dos regiones de decisión. Para el caso con código, se enumeraron las $2^{10}=1\,024$ secuencias recibidas posibles por palabra transmitida. Se multiplicaron sus probabilidades condicionadas bajo ruido independiente, se aplicó el mismo decodificador por síndrome que en la simulación y se ponderó la cantidad de bits de información errados por la frecuencia de cada grupo de cuatro bits del flujo Huffman. Los valores de las columnas simuladas se acompañan del conteo de errores y del denominador.

![SER de 2-PAM con y sin código de canal.](pam2_comparacion_ser.png)

*Figura F.9. SER de 2-PAM con y sin código de canal.*

| $E_b/N_0$ (dB) | Sin código, teoría | Sin código, simulación | Con código, teoría | Con código, simulación |
| ---: | ---: | ---: | ---: | ---: |
| 0 | 0,07865 | 0,074746 (420/5.619) | 0,18555 | 0,19018 (2.672/14.050) |
| 1 | 0,056282 | 0,055704 (313/5.619) | 0,15779 | 0,15744 (2.212/14.050) |
| 2 | 0,037506 | 0,039331 (221/5.619) | 0,13008 | 0,12804 (1.799/14.050) |
| 3 | 0,022878 | 0,022068 (124/5.619) | 0,10322 | 0,1047 (1.471/14.050) |
| 4 | 0,012501 | 0,015127 (85/5.619) | 0,078158 | 0,079359 (1.115/14.050) |
| 5 | 0,0059539 | 0,005339 (30/5.619) | 0,055856 | 0,055943 (786/14.050) |
| 6 | 0,0023883 | 0,0014237 (8/5.619) | 0,037162 | 0,03573 (502/14.050) |
| 7 | 0,00077267 | 0,00088984 (5/5.619) | 0,022622 | 0,021423 (301/14.050) |
| 8 | 0,00019091 | 0,00017797 (1/5.619) | 0,01233 | 0,011459 (161/14.050) |
| 9 | 3,3627e-05 | 0 (0/5.619) | 0,0058538 | 0,006548 (92/14.050) |
| 10 | 3,8721e-06 | 0 (0/5.619) | 0,0023389 | 0,0025623 (36/14.050) |

![BER residual de 2-PAM con y sin código de canal.](pam2_comparacion_ber.png)

*Figura F.10. BER residual de 2-PAM con y sin código de canal.*

| $E_b/N_0$ (dB) | Sin código, teoría | Sin código, simulación | Con código, teoría | Con código, simulación |
| ---: | ---: | ---: | ---: | ---: |
| 0 | 0,07865 | 0,074746 (420/5.619) | 0,15997 | 0,16622 (934/5.619) |
| 1 | 0,056282 | 0,055704 (313/5.619) | 0,12175 | 0,12137 (682/5.619) |
| 2 | 0,037506 | 0,039331 (221/5.619) | 0,086357 | 0,079907 (449/5.619) |
| 3 | 0,022878 | 0,022068 (124/5.619) | 0,056163 | 0,055526 (312/5.619) |
| 4 | 0,012501 | 0,015127 (85/5.619) | 0,032862 | 0,033636 (189/5.619) |
| 5 | 0,0059539 | 0,005339 (30/5.619) | 0,016926 | 0,017797 (100/5.619) |
| 6 | 0,0023883 | 0,0014237 (8/5.619) | 0,0074825 | 0,0097882 (55/5.619) |
| 7 | 0,00077267 | 0,00088984 (5/5.619) | 0,0027529 | 0,0019576 (11/5.619) |
| 8 | 0,00019091 | 0,00017797 (1/5.619) | 0,00081047 | 0,00088984 (5/5.619) |
| 9 | 3,3627e-05 | 0 (0/5.619) | 0,00018134 | 0,00035594 (2/5.619) |
| 10 | 3,8721e-06 | 0 (0/5.619) | 2,8815e-05 | 0 (0/5.619) |

A igual $E_b/N_0$, la tasa 0,4 reduce la energía nominal de símbolo de 1 a 0,4 en 2-PAM, una diferencia de −3,98 dB. La menor energía por símbolo eleva la probabilidad de error. El código agrega redundancia, por lo que se enviaron 14.050 símbolos con código frente a 5.619 sin código para la misma cantidad de bits Huffman, un factor de 2,5004.

A 6 dB, la BER de canal simulada con código fue 0,03573 y la BER después de decodificar fue 0,0097882. En el caso sin código, la BER fue 0,0014237. La distancia mínima del código es 3 y sólo se garantiza la corrección de un bit por palabra. Los errores múltiples dentro de una palabra pueden limitar el beneficio de la corrección. En la malla de 0 a 10 dB, la BER residual teórica con código fue igual o mayor en todos los puntos. En la simulación, la BER residual con código fue menor que sin código en 0 de los 11 puntos.

## F.f. Muestra de texto a 6 dB

Se transmitió la línea 127 de `res/muchos_martin_fierro.txt` con 2-PAM Gray y el código Huffman del archivo completo. Cada corrida reinició el generador de ruido con semilla 42. Las dos salidas ilustran una realización puntual a 6 dB. Los caracteres de control de la salida se muestran con sus secuencias de escape.

**Línea transmitida**

```
Aquí me pongo a cantar
```

**Línea recibida sin código de canal**

```
Aquí me pongo a cantar
```

**Línea recibida con el código (10, 4)**

```
Aquí me pongo a cantar
```

## Datos y reproducción

El archivo [barrido.csv](barrido.csv) contiene los 176 puntos del barrido con sus tasas simuladas, conteos y referencias teóricas. Las columnas terminadas en `2pam_comparativa` corresponden a la comparación de 2-PAM y quedan vacías para las demás modulaciones y órdenes. Las probabilidades se expresan como proporciones.

```bash
python main.py --seccion-f --output-dir res/seccion_f
```
