# F. Análisis de desempeño general del sistema

## Metodología

Se codificó con Huffman el archivo `muchos_martin_fierro.txt`, que produjo 19.468.580 bits. Por cada configuración se transmitieron 8 tramos de 262.144 bits con realizaciones independientes de ruido derivadas de la semilla 42. Los índices iniciales en el flujo Huffman, contados desde cero, fueron 0, 2.743.776, 5.487.553, 8.231.329, 10.975.106, 13.718.882, 16.462.659, 19.206.436.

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
| PAM | 2 | 0,0023883 | 0,0024457 | 0,0023883 | 0,0024457 |
| PAM | 4 | 0,055743 | 0,057445 | 0,027871 | 0,028722 |
| PAM | 8 | 0,25042 | 0,25661 | 0,083817 | 0,085897 |
| PAM | 16 | 0,50668 | 0,51332 | 0,14114 | 0,1431 |
| FSK | 2 | 0,023007 | 0,023005 | 0,023007 | 0,023005 |
| FSK | 4 | 0,0066642 | 0,0066719 | 0,0044428 | 0,0044513 |
| FSK | 8 | 0,0017601 | 0,0017195 | 0,0010058 | 0,00099277 |
| FSK | 16 | 0,00045385 | 0,00046921 | 0,00024205 | 0,0002532 |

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

## F.d y F.e. Comparación detallada para 4-PAM Gray

Las curvas teóricas de esta comparación usan las frecuencias de las etiquetas transmitidas en cada rama. Cada símbolo 4-PAM transmitido induce cuatro probabilidades de decisión obtenidas al integrar la gaussiana entre umbrales. Para el caso con código, se enumeraron las $4^5=1\,024$ secuencias posibles de cinco decisiones por palabra transmitida. Se multiplicaron sus probabilidades condicionadas bajo ruido independiente, se aplicó el mismo decodificador por síndrome que en la simulación y se ponderó la cantidad de bits de información errados por la frecuencia de cada grupo de cuatro bits del flujo Huffman. Los valores de las columnas simuladas se acompañan del conteo de errores y del denominador.

![SER de 4-PAM Gray con y sin código de canal.](pam4_comparacion_ser.png)

*Figura F.9. SER de 4-PAM Gray con y sin código de canal.*

| $E_b/N_0$ (dB) | Sin código, teoría | Sin código, simulación | Con código, teoría | Con código, simulación |
| ---: | ---: | ---: | ---: | ---: |
| 0 | 0,28518 | 0,28454 (298.363/1.048.576) | 0,4372 | 0,43688 (1.145.244/2.621.440) |
| 1 | 0,24253 | 0,24228 (254.048/1.048.576) | 0,40202 | 0,40193 (1.053.643/2.621.440) |
| 2 | 0,19993 | 0,19949 (209.185/1.048.576) | 0,36435 | 0,36416 (954.626/2.621.440) |
| 3 | 0,15865 | 0,15851 (166.212/1.048.576) | 0,3245 | 0,32468 (851.128/2.621.440) |
| 4 | 0,12013 | 0,12027 (126.115/1.048.576) | 0,28297 | 0,28306 (742.016/2.621.440) |
| 5 | 0,08585 | 0,085687 (89.849/1.048.576) | 0,2405 | 0,24079 (631.207/2.621.440) |
| 6 | 0,057117 | 0,057445 (60.235/1.048.576) | 0,19812 | 0,19821 (519.597/2.621.440) |
| 7 | 0,03477 | 0,034811 (36.502/1.048.576) | 0,15708 | 0,1564 (409.983/2.621.440) |
| 8 | 0,01895 | 0,018926 (19.845/1.048.576) | 0,11881 | 0,11884 (311.534/2.621.440) |
| 9 | 0,0089972 | 0,0090246 (9.463/1.048.576) | 0,084796 | 0,084838 (222.399/2.621.440) |
| 10 | 0,0035948 | 0,0036697 (3.848/1.048.576) | 0,056323 | 0,056313 (147.622/2.621.440) |

![BER residual de 4-PAM Gray con y sin código de canal.](pam4_comparacion_ber.png)

*Figura F.10. BER residual de 4-PAM Gray con y sin código de canal.*

| $E_b/N_0$ (dB) | Sin código, teoría | Sin código, simulación | Con código, teoría | Con código, simulación |
| ---: | ---: | ---: | ---: | ---: |
| 0 | 0,14441 | 0,14411 (302.211/2.097.152) | 0,23825 | 0,23853 (500.242/2.097.152) |
| 1 | 0,12192 | 0,12179 (255.411/2.097.152) | 0,19885 | 0,19862 (416.528/2.097.152) |
| 2 | 0,10015 | 0,099937 (209.584/2.097.152) | 0,16002 | 0,16 (335.553/2.097.152) |
| 3 | 0,079362 | 0,079294 (166.292/2.097.152) | 0,12373 | 0,12391 (259.848/2.097.152) |
| 4 | 0,060069 | 0,060142 (126.127/2.097.152) | 0,091528 | 0,091478 (191.843/2.097.152) |
| 5 | 0,042926 | 0,042843 (89.849/2.097.152) | 0,064347 | 0,064553 (135.377/2.097.152) |
| 6 | 0,028559 | 0,028722 (60.235/2.097.152) | 0,042534 | 0,042502 (89.133/2.097.152) |
| 7 | 0,017385 | 0,017406 (36.502/2.097.152) | 0,026033 | 0,026238 (55.026/2.097.152) |
| 8 | 0,0094752 | 0,0094628 (19.845/2.097.152) | 0,014473 | 0,014549 (30.511/2.097.152) |
| 9 | 0,0044986 | 0,0045123 (9.463/2.097.152) | 0,0071477 | 0,007216 (15.133/2.097.152) |
| 10 | 0,0017974 | 0,0018349 (3.848/2.097.152) | 0,003056 | 0,0031166 (6.536/2.097.152) |

A igual $E_b/N_0$, la tasa 0,4 reduce la energía nominal de símbolo de 2 a 0,8 en 4-PAM, una diferencia de −3,98 dB. Se aproximan los niveles de la constelación y se eleva la SER. El código agrega redundancia, por lo que se enviaron 2.621.440 símbolos con código frente a 1.048.576 sin código para la misma cantidad de bits Huffman, un factor de 2,5.

A 6 dB, la BER de canal simulada con código fue 0,099282 y la BER después de decodificar fue 0,042502. En el caso sin código, la BER fue 0,028722. La distancia mínima del código es 3 y sólo se garantiza la corrección de un bit por palabra. Errores múltiples y correlación entre los dos bits que decide un mismo símbolo pueden limitar el beneficio de la corrección. En la malla de 0 a 10 dB, la BER residual teórica con código fue igual o mayor en todos los puntos. En la simulación, la BER residual con código fue menor que sin código en 0 de los 11 puntos.

## F.f. Muestra de texto a 6 dB

Se transmitió la línea 7 de `res/textito.txt` con 4-PAM Gray y el código Huffman del archivo completo. Cada corrida reinició el generador de ruido con semilla 42. Las dos salidas ilustran una realización puntual a 6 dB. Los caracteres de control de la salida se muestran con sus secuencias de escape.

**Línea transmitida**

```
Aquí me pongo a cantar
```

**Línea recibida sin código de canal**

```
As\neí me pongo a cantar
```

**Línea recibida con el código (10, 4)**

```
Aquí me pongo a cantar
```

## Datos y reproducción

El archivo [barrido.csv](barrido.csv) contiene los 176 puntos del barrido con sus tasas simuladas, conteos y referencias teóricas. Las columnas terminadas en `4pam_ponderada` corresponden a la comparación de 4-PAM Gray y quedan vacías para las demás modulaciones y órdenes. Las probabilidades se expresan como proporciones.

```bash
python main.py --seccion-f --output-dir res/seccion_f
```
