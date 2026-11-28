# F. Análisis de desempeño general del sistema

## Metodología

Se codificó con Huffman el archivo `muchos_martin_fierro.txt`, que produjo 38.937.160 bits. Por cada configuración se transmitieron los 38.937.160 bits en 149 tramos consecutivos de hasta 262.144 bits (el último puede ser más corto), con realizaciones independientes de ruido derivadas de la semilla 42. Los índices iniciales en el flujo Huffman, contados desde cero, fueron 0, 262.144, 524.288, 786.432, 1.048.576, 1.310.720, 1.572.864, 1.835.008, 2.097.152, 2.359.296, 2.621.440, 2.883.584, 3.145.728, 3.407.872, 3.670.016, 3.932.160, 4.194.304, 4.456.448, 4.718.592, 4.980.736, 5.242.880, 5.505.024, 5.767.168, 6.029.312, 6.291.456, 6.553.600, 6.815.744, 7.077.888, 7.340.032, 7.602.176, 7.864.320, 8.126.464, 8.388.608, 8.650.752, 8.912.896, 9.175.040, 9.437.184, 9.699.328, 9.961.472, 10.223.616, 10.485.760, 10.747.904, 11.010.048, 11.272.192, 11.534.336, 11.796.480, 12.058.624, 12.320.768, 12.582.912, 12.845.056, 13.107.200, 13.369.344, 13.631.488, 13.893.632, 14.155.776, 14.417.920, 14.680.064, 14.942.208, 15.204.352, 15.466.496, 15.728.640, 15.990.784, 16.252.928, 16.515.072, 16.777.216, 17.039.360, 17.301.504, 17.563.648, 17.825.792, 18.087.936, 18.350.080, 18.612.224, 18.874.368, 19.136.512, 19.398.656, 19.660.800, 19.922.944, 20.185.088, 20.447.232, 20.709.376, 20.971.520, 21.233.664, 21.495.808, 21.757.952, 22.020.096, 22.282.240, 22.544.384, 22.806.528, 23.068.672, 23.330.816, 23.592.960, 23.855.104, 24.117.248, 24.379.392, 24.641.536, 24.903.680, 25.165.824, 25.427.968, 25.690.112, 25.952.256, 26.214.400, 26.476.544, 26.738.688, 27.000.832, 27.262.976, 27.525.120, 27.787.264, 28.049.408, 28.311.552, 28.573.696, 28.835.840, 29.097.984, 29.360.128, 29.622.272, 29.884.416, 30.146.560, 30.408.704, 30.670.848, 30.932.992, 31.195.136, 31.457.280, 31.719.424, 31.981.568, 32.243.712, 32.505.856, 32.768.000, 33.030.144, 33.292.288, 33.554.432, 33.816.576, 34.078.720, 34.340.864, 34.603.008, 34.865.152, 35.127.296, 35.389.440, 35.651.584, 35.913.728, 36.175.872, 36.438.016, 36.700.160, 36.962.304, 37.224.448, 37.486.592, 37.748.736, 38.010.880, 38.273.024, 38.535.168, 38.797.312.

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
| PAM | 2 | 0,0023883 | 0,0023938 | 0,0023883 | 0,0023938 |
| PAM | 4 | 0,055743 | 0,057158 | 0,027871 | 0,028579 |
| PAM | 8 | 0,25042 | 0,25632 | 0,083817 | 0,085793 |
| PAM | 16 | 0,50668 | 0,51331 | 0,14114 | 0,14311 |
| FSK | 2 | 0,023007 | 0,023019 | 0,023007 | 0,023019 |
| FSK | 4 | 0,0066642 | 0,0066639 | 0,0044428 | 0,0044495 |
| FSK | 8 | 0,0017601 | 0,0017623 | 0,0010058 | 0,0010129 |
| FSK | 16 | 0,00045385 | 0,00043681 | 0,00024205 | 0,00023512 |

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
| 0 | 0,07865 | 0,078634 (3.061.787/38.937.160) | 0,18555 | 0,18556 (18.063.157/97.342.900) |
| 1 | 0,056282 | 0,056235 (2.189.632/38.937.160) | 0,15779 | 0,15782 (15.362.384/97.342.900) |
| 2 | 0,037506 | 0,037482 (1.459.436/38.937.160) | 0,13008 | 0,1301 (12.664.056/97.342.900) |
| 3 | 0,022878 | 0,022883 (890.989/38.937.160) | 0,10322 | 0,10328 (10.053.633/97.342.900) |
| 4 | 0,012501 | 0,012507 (486.993/38.937.160) | 0,078158 | 0,07818 (7.610.287/97.342.900) |
| 5 | 0,0059539 | 0,0059341 (231.056/38.937.160) | 0,055856 | 0,055832 (5.434.844/97.342.900) |
| 6 | 0,0023883 | 0,0023938 (93.206/38.937.160) | 0,037162 | 0,037136 (3.614.921/97.342.900) |
| 7 | 0,00077267 | 0,00077199 (30.059/38.937.160) | 0,022622 | 0,022641 (2.203.917/97.342.900) |
| 8 | 0,00019091 | 0,00019074 (7.427/38.937.160) | 0,01233 | 0,012329 (1.200.135/97.342.900) |
| 9 | 3,3627e-05 | 3,4235e-05 (1.333/38.937.160) | 0,0058538 | 0,0058486 (569.316/97.342.900) |
| 10 | 3,8721e-06 | 4,1862e-06 (163/38.937.160) | 0,0023389 | 0,0023392 (227.702/97.342.900) |

![BER residual de 2-PAM con y sin código de canal.](pam2_comparacion_ber.png)

*Figura F.10. BER residual de 2-PAM con y sin código de canal.*

| $E_b/N_0$ (dB) | Sin código, teoría | Sin código, simulación | Con código, teoría | Con código, simulación |
| ---: | ---: | ---: | ---: | ---: |
| 0 | 0,07865 | 0,078634 (3.061.787/38.937.160) | 0,15997 | 0,15998 (6.229.047/38.937.160) |
| 1 | 0,056282 | 0,056235 (2.189.632/38.937.160) | 0,12175 | 0,12174 (4.740.163/38.937.160) |
| 2 | 0,037506 | 0,037482 (1.459.436/38.937.160) | 0,086357 | 0,086389 (3.363.743/38.937.160) |
| 3 | 0,022878 | 0,022883 (890.989/38.937.160) | 0,056163 | 0,056163 (2.186.844/38.937.160) |
| 4 | 0,012501 | 0,012507 (486.993/38.937.160) | 0,032862 | 0,032883 (1.280.354/38.937.160) |
| 5 | 0,0059539 | 0,0059341 (231.056/38.937.160) | 0,016926 | 0,016869 (656.814/38.937.160) |
| 6 | 0,0023883 | 0,0023938 (93.206/38.937.160) | 0,0074826 | 0,0074645 (290.645/38.937.160) |
| 7 | 0,00077267 | 0,00077199 (30.059/38.937.160) | 0,0027529 | 0,0027447 (106.872/38.937.160) |
| 8 | 0,00019091 | 0,00019074 (7.427/38.937.160) | 0,00081049 | 0,00079094 (30.797/38.937.160) |
| 9 | 3,3627e-05 | 3,4235e-05 (1.333/38.937.160) | 0,00018134 | 0,00017369 (6.763/38.937.160) |
| 10 | 3,8721e-06 | 4,1862e-06 (163/38.937.160) | 2,8815e-05 | 2,558e-05 (996/38.937.160) |

A igual $E_b/N_0$, la tasa 0,4 reduce la energía nominal de símbolo de 1 a 0,4 en 2-PAM, una diferencia de −3,98 dB. La menor energía por símbolo eleva la probabilidad de error. El código agrega redundancia, por lo que se enviaron 97.342.900 símbolos con código frente a 38.937.160 sin código para la misma cantidad de bits Huffman, un factor de 2,5.

A 6 dB, la BER de canal simulada con código fue 0,037136 y la BER después de decodificar fue 0,0074645. En el caso sin código, la BER fue 0,0023938. La distancia mínima del código es 3 y sólo se garantiza la corrección de un bit por palabra. Los errores múltiples dentro de una palabra pueden limitar el beneficio de la corrección. En la malla de 0 a 10 dB, la BER residual teórica con código fue igual o mayor en todos los puntos. En la simulación, la BER residual con código fue menor que sin código en 0 de los 11 puntos.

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
