"""Gráficos, datos e informe del barrido de la sección F."""

from __future__ import annotations

from collections.abc import Sequence
import csv
from pathlib import Path
import re
from typing import TYPE_CHECKING

from matplotlib.backends.backend_agg import FigureCanvasAgg
from matplotlib.figure import Figure
from matplotlib.lines import Line2D

if TYPE_CHECKING:
    from matplotlib.axes import Axes

    from experiments.performance import PerformancePoint, TextSample


ORDERS = (2, 4, 8, 16)
COLORS = ("#1F659D", "#B84B18", "#007A63", "#774796")
MARKERS = ("o", "s", "D", "P")


def write_performance_report(
    output_dir: Path,
    points: Sequence[PerformancePoint],
    *,
    input_file: Path,
    source_bits: int,
    frame_starts: Sequence[int],
    frame_bits: int,
    seed: int,
    sample: TextSample,
) -> None:
    """Escribe los datos, las diez figuras y el informe en el mismo directorio."""
    curves: dict[tuple[str, int, bool], list[PerformancePoint]] = {}
    for point in sorted(points, key=lambda row: row.db):
        curves.setdefault((point.scheme, point.order, point.coded), []).append(point)
    expected = {(scheme, order, coded) for scheme in ("PAM", "FSK")
                for order in ORDERS for coded in (False, True)}
    if curves.keys() != expected or any(
        [point.db for point in curve] != list(range(11)) for curve in curves.values()
    ):
        raise ValueError("El informe requiere un punto por modulación, orden, código y Eb/N₀.")

    output_dir.mkdir(parents=True, exist_ok=True)
    _write_csv(output_dir / "barrido.csv", points)
    for scheme in ("PAM", "FSK"):
        for coded in (False, True):
            by_order = [curves[scheme, order, coded] for order in ORDERS]
            for metric in ("ser", "ber"):
                _plot_orders(output_dir / _order_figure(scheme, coded, metric),
                             scheme, coded, metric, by_order)

    off = curves["PAM", 4, False]
    on = curves["PAM", 4, True]
    for metric in ("ser", "ber"):
        _plot_comparison(output_dir / _comparison_figure(metric), off, on, metric)
    report = _format_report(curves, input_file, source_bits, frame_starts, frame_bits, seed, sample)
    (output_dir / "informe.md").write_text(report, encoding="utf-8")


def _counts(point: PerformancePoint, metric: str) -> tuple[int, int]:
    if metric == "ser":
        return point.symbol_errors, point.symbols
    return point.info_bit_errors, point.info_bits


def _write_csv(path: Path, points: Sequence[PerformancePoint]) -> None:
    with path.open("w", encoding="utf-8", newline="") as file:
        writer = csv.writer(file, lineterminator="\n")
        writer.writerow([
            "modulacion", "M", "eb_n0_db", "codigo", "tasa_codigo", "simbolos_errados", "simbolos",
            "ser_simulada", "bits_canal_errados", "bits_canal", "ber_canal_simulada",
            "bits_huffman_errados", "bits_huffman", "ber_residual_simulada",
            "ser_teorica_equiprobable", "ber_canal_teorica_equiprobable",
            "ser_teorica_4pam_ponderada", "ber_canal_teorica_4pam_ponderada",
            "ber_residual_teorica_4pam_ponderada",
        ])
        for p in points:
            writer.writerow([
                p.scheme, p.order, p.db, "con" if p.coded else "sin", 0.4 if p.coded else 1,
                p.symbol_errors, p.symbols, p.symbol_errors / p.symbols,
                p.channel_bit_errors, p.channel_bits, p.channel_bit_errors / p.channel_bits,
                p.info_bit_errors, p.info_bits, p.info_bit_errors / p.info_bits,
                p.theoretical_ser, p.theoretical_channel_ber,
                p.comparison_ser, p.comparison_channel_ber, p.comparison_info_ber,
            ])


def _order_figure(scheme: str, coded: bool, metric: str) -> str:
    mode = "con" if coded else "sin"
    return f"{scheme.lower()}_{mode}_codigo_{metric}.png"


def _comparison_figure(metric: str) -> str:
    return f"pam4_comparacion_{metric}.png"


def _new_plot(title: str, metric: str) -> tuple[Figure, Axes]:
    figure = Figure(figsize=(8.5, 5.1), layout="constrained")
    FigureCanvasAgg(figure)
    axes = figure.subplots()
    axes.set(
        title=title,
        xlabel=r"$E_b/N_0$ (dB)",
        ylabel="Probabilidad de error de símbolo (SER)" if metric == "ser"
        else "Probabilidad de error de bit (BER)",
        yscale="log", xlim=(-0.3, 10.3), xticks=range(11),
    )
    axes.grid(which="major", color="#D9DEE4", linewidth=0.7)
    axes.set_axisbelow(True)
    return figure, axes


def _plot_measured(
    axes: Axes, rows: Sequence[PerformancePoint], metric: str, color: str, marker: str,
    *, has_theory: bool, zero_offset: float,
) -> bool:
    db = [row.db for row in rows]
    counts = [_counts(row, metric) for row in rows]
    rates = [errors / total if errors else float("nan") for errors, total in counts]
    axes.plot(db, rates, color=color, marker=marker, linestyle="none" if has_theory else "-",
              linewidth=1, markersize=5)
    zeros = [(x, 1 / total) for x, (errors, total) in zip(db, counts) if errors == 0]
    if zeros:
        x, resolution = zip(*zeros)
        axes.plot([value + zero_offset for value in x], resolution,
                  color=color, marker="v", linestyle="none", markerfacecolor="white",
                  markersize=7, zorder=4)
    return bool(zeros)


def _plot_orders(
    path: Path, scheme: str, coded: bool, metric: str, curves: Sequence[Sequence[PerformancePoint]],
) -> None:
    mode = "con código (10, 4)" if coded else "sin código"
    kind = "BER residual" if coded and metric == "ber" else metric.upper()
    figure, axes = _new_plot(f"{scheme} {mode} · {kind}", metric)
    has_theory = metric == "ser" or not coded
    zero_results = []
    handles = []
    for order, rows, color, marker, offset in zip(ORDERS, curves, COLORS, MARKERS, (-0.15, -0.05, 0.05, 0.15)):
        if has_theory:
            theory = [row.theoretical_ser if metric == "ser" else row.theoretical_channel_ber
                      for row in rows]
            axes.plot([row.db for row in rows], theory, color=color, linestyle="--", linewidth=1.5)
        zero_results.append(_plot_measured(axes, rows, metric, color, marker,
                                           has_theory=has_theory, zero_offset=offset))
        handles.append(Line2D([], [], linestyle="none", marker=marker, color=color, label=f"M = {order}"))
    _save_plot(figure, axes, path, handles, has_theory, any(zero_results))


def _comparison_value(point: PerformancePoint, metric: str) -> float:
    value = point.comparison_ser if metric == "ser" else point.comparison_info_ber
    if value is None:
        raise ValueError("Falta la referencia teórica ponderada de 4-PAM.")
    return value


def _plot_comparison(
    path: Path, off: Sequence[PerformancePoint], on: Sequence[PerformancePoint], metric: str,
) -> None:
    kind = "BER residual" if metric == "ber" else "SER"
    figure, axes = _new_plot(f"4-PAM Gray · {kind} con y sin código", metric)
    handles = []
    zero_results = []
    modes = ("Sin código", "Con código (10, 4)")
    for rows, mode, color, marker, offset in zip((off, on), modes, COLORS, MARKERS, (-0.06, 0.06)):
        axes.plot([row.db for row in rows], [_comparison_value(row, metric) for row in rows],
                  color=color, linestyle="--", linewidth=1.5)
        zero_results.append(_plot_measured(axes, rows, metric, color, marker,
                                           has_theory=True, zero_offset=offset))
        handles.append(Line2D([], [], linestyle="none", marker=marker, color=color, label=mode))
    _save_plot(figure, axes, path, handles, True, any(zero_results))


def _save_plot(
    figure: Figure, axes: Axes, path: Path, handles: list[Line2D], has_theory: bool, has_zeros: bool,
) -> None:
    if has_theory:
        handles.append(Line2D([], [], linestyle="--", color="#4B5563", label="Teoría"))
    handles.append(Line2D([], [], color="#4B5563", marker=".", label="Simulación",
                          linestyle="none" if has_theory else "-"))
    if has_zeros:
        handles.append(Line2D([], [], linestyle="none", marker="v", markerfacecolor="white",
                              color="#4B5563", label="Cero errores (1/N)"))
    axes.legend(handles=handles, loc="upper center", bbox_to_anchor=(0.5, -0.15),
                ncols=4, frameon=False, fontsize=9.5)
    figure.savefig(path, format="png", dpi=150)


def _number(value: float) -> str:
    return f"{value:.5g}".replace(".", ",")


def _integer(value: int) -> str:
    return f"{value:,}".replace(",", ".")


def _figure(path: str, number: int, caption: str) -> str:
    return f"![{caption}]({path})\n\n*Figura F.{number}. {caption}*"


def _comparison_table(
    off: Sequence[PerformancePoint], on: Sequence[PerformancePoint], metric: str,
) -> str:
    lines = [
        "| $E_b/N_0$ (dB) | Sin código, teoría | Sin código, simulación | Con código, teoría | Con código, simulación |",
        "| ---: | ---: | ---: | ---: | ---: |",
    ]
    for uncoded, coded in zip(off, on):
        off_errors, off_total = _counts(uncoded, metric)
        on_errors, on_total = _counts(coded, metric)
        lines.append(
            f"| {uncoded.db} | {_number(_comparison_value(uncoded, metric))} | "
            f"{_number(off_errors / off_total)} ({_integer(off_errors)}/{_integer(off_total)}) | "
            f"{_number(_comparison_value(coded, metric))} | "
            f"{_number(on_errors / on_total)} ({_integer(on_errors)}/{_integer(on_total)}) |"
        )
    return "\n".join(lines)


def _bandwidth_analysis(curves: dict[tuple[str, int, bool], list[PerformancePoint]]) -> str:
    lines = [
        "| Esquema a 6 dB | M | SER teórica | SER simulada | BER teórica | BER simulada |",
        "| --- | ---: | ---: | ---: | ---: | ---: |",
    ]
    for scheme in ("PAM", "FSK"):
        for order in ORDERS:
            point = curves[scheme, order, False][6]
            lines.append(
                f"| {scheme} | {order} | {_number(point.theoretical_ser)} | "
                f"{_number(point.symbol_errors / point.symbols)} | {_number(point.theoretical_channel_ber)} | "
                f"{_number(point.info_bit_errors / point.info_bits)} |"
            )
    return "\n".join(lines)


def _format_sample(value: str) -> str:
    visible = "".join(
        character if character.isprintable() else character.encode("unicode_escape").decode("ascii")
        for character in value
    )
    longest_run = max(map(len, re.findall(r"`+", visible)), default=0)
    fence = "`" * max(3, longest_run + 1)
    return f"{fence}\n{visible}\n{fence}"


def _format_report(
    curves: dict[tuple[str, int, bool], list[PerformancePoint]],
    input_file: Path,
    source_bits: int,
    frame_starts: Sequence[int],
    frame_bits: int,
    seed: int,
    sample: TextSample,
) -> str:
    off = curves["PAM", 4, False]
    on = curves["PAM", 4, True]
    off_6, on_6 = off[6], on[6]
    code_gain = [str(a.db) for a, b in zip(off, on)
                 if _comparison_value(b, "ber") < _comparison_value(a, "ber")]
    measured_gain = sum(
        b.info_bit_errors * a.info_bits < a.info_bit_errors * b.info_bits for a, b in zip(off, on)
    )
    gain_sentence = (
        f"En el barrido teórico, el código redujo la BER residual frente al caso sin código "
        f"en los siguientes puntos de $E_b/N_0$ (dB) — {', '.join(code_gain)}."
        if code_gain else
        "En la malla de 0 a 10 dB, la BER residual teórica con código fue igual o mayor en todos los puntos."
    )
    parts = [
        "# F. Análisis de desempeño general del sistema",
        "## Metodología",
        f"Se codificó con Huffman el archivo `{input_file.name}`, que produjo {_integer(source_bits)} bits. "
        f"Por cada configuración se transmitieron {len(frame_starts)} tramos de {_integer(frame_bits)} bits "
        f"con realizaciones independientes de ruido derivadas de la semilla {seed}. "
        f"Los índices iniciales en el flujo Huffman, contados desde cero, fueron "
        f"{', '.join(_integer(index) for index in frame_starts)}.",
        "Se barrieron PAM y FSK ortogonal coherente, con $M=2,4,8,16$ y $E_b/N_0$ de 0 a 10 dB "
        "en pasos de 1 dB. PAM usó etiquetado Gray para que los niveles vecinos difieran en un bit. "
        "En FSK los símbolos tienen igual distancia entre sí, por lo que el orden de las etiquetas "
        "carece de la ventaja de vecindad de Gray.",
        "Se fijó $E_b=1$ como energía nominal por bit de información. Para cada valor de "
        "$(E_b/N_0)_{\\mathrm{dB}}$ se usó $N_0=E_b\\,10^{-(E_b/N_0)_{\\mathrm{dB}}/10}$ "
        "y se sumó ruido gaussiano de varianza $N_0/2$ por coordenada real. La energía nominal de "
        "símbolo fue $E_s=R\\log_2(M)E_b$, con $R=1$ sin código y $R=0{,}4$ con el código "
        "sistemático $(10,4)$ del Grupo 4. El demodulador decidió por distancia mínima y el "
        "decodificador de canal aplicó corrección por síndrome con decisión dura.",
        "La SER divide los símbolos decididos incorrectamente por los transmitidos. La BER de canal "
        "mide los bits errados a la salida del demodulador y excluye el relleno de modulación. "
        "La BER residual coteja los bits Huffman a la salida del decodificador de canal con el flujo "
        "original y excluye ambos rellenos. Las dos BER coinciden con el código apagado. Los errores "
        "y denominadores se sumaron entre tramos antes de calcular cada tasa.",
        "Se usó escala logarítmica en las ordenadas. Un triángulo vacío en $1/N$ indica cero errores "
        "observados en $N$ observaciones de la métrica correspondiente. Señala la resolución de "
        "la muestra y lleva un leve desplazamiento horizontal para distinguir series coincidentes. "
        "Las tablas y el CSV conservan el cero observado.",
        "## F.a y F.b. Desempeño sin codificación de canal",
        "Las curvas teóricas suponen símbolos equiprobables. Para PAM se integraron las regiones "
        "de decisión gaussianas y se ponderaron los errores de bit por la distancia de Hamming. "
        "Para FSK ortogonal se integró la probabilidad de que algún eje competidor supere al "
        "transmitido. Por simetría, $P_b=P_e M/[2(M-1)]$. En la simulación, las frecuencias de "
        "símbolo provienen de los bits Huffman. La diferencia de frecuencias puede afectar "
        "los resultados de PAM porque los niveles interiores tienen dos fronteras de decisión.",
    ]
    number = 0
    for scheme in ("PAM", "FSK"):
        for metric, label in (("ser", "SER"), ("ber", "BER")):
            number += 1
            parts.append(_figure(_order_figure(scheme, False, metric), number,
                                 f"{label} teórica y simulada de {scheme} sin código de canal."))

    parts.extend([
        "## F.c. Energía y ancho de banda al aumentar M",
        _bandwidth_analysis(curves),
        "Para PAM, cada símbolo representa $\\log_2(M)$ bits y el ancho de banda a igual ritmo "
        "de símbolos depende del pulso. Con $E_b$ fija, aumentar $M$ reduce la separación entre "
        "niveles vecinos y aumenta la probabilidad de error observada a 6 dB. ASK coherente con "
        "niveles de amplitud comparte ese compromiso. En PSK los puntos se acercan en ángulo al "
        "crecer $M$. QAM cuadrada reparte sus puntos en dos dimensiones y aprovecha mejor la "
        "separación a órdenes altos que PSK, aunque la densidad de puntos también aumenta. "
        "Con la misma duración de símbolo $T_s$ y conformación de pulsos, el ancho de banda "
        "se mantiene aproximadamente fijo y la tasa binaria crece como $\\log_2(M)/T_s$.",
        "En FSK ortogonal, $M$ símbolos requieren $M$ tonos. Con duración de símbolo fija, el "
        "espaciado proporcional a $1/T_s$ que asegura ortogonalidad hace que el ancho de banda "
        "crezca aproximadamente como $M/T_s$. La energía por símbolo crece como "
        "$\\log_2(M)E_b$ y los tonos siguen siendo "
        "ortogonales. En el barrido sin código, la BER teórica disminuye con $M$ en todo el rango "
        "y la SER teórica disminuye con $M$ a partir de 2 dB. Cerca de 0 dB, el mayor número de tonos "
        "competidores puede elevar la SER aunque la BER baje. Los resultados muestran la ventaja "
        "energética de FSK a órdenes altos a cambio de menor eficiencia espectral. "
        "ASK, QAM y PSK se comparan por la geometría de sus constelaciones y el uso del ancho de banda.",
        "## F.2. Barrido con el código del Grupo 4",
        "Las figuras de SER incluyen la referencia equiprobable a tasa 0,4. Las figuras de BER "
        "muestran la probabilidad de error de los bits de información a la salida de la "
        "decodificación de canal. Los conteos de BER anteriores a la decodificación también "
        "están en el CSV.",
    ])
    for scheme in ("PAM", "FSK"):
        for metric, label in (("ser", "SER teórica y simulada"), ("ber", "BER residual simulada")):
            number += 1
            parts.append(_figure(_order_figure(scheme, True, metric), number, f"{label} de {scheme} con código (10, 4)."))

    parts.extend([
        "## F.d y F.e. Comparación detallada para 4-PAM Gray",
        "Las curvas teóricas de esta comparación usan las frecuencias de las etiquetas "
        "transmitidas en cada rama. Cada símbolo 4-PAM transmitido induce cuatro "
        "probabilidades de decisión obtenidas al integrar la gaussiana entre umbrales. "
        "Para el caso con código, se enumeraron las $4^5=1\\,024$ secuencias posibles de cinco "
        "decisiones por palabra transmitida. Se multiplicaron sus probabilidades condicionadas "
        "bajo ruido independiente, se aplicó el mismo decodificador por síndrome que en la "
        "simulación y se ponderó la cantidad de bits de información errados por la frecuencia "
        "de cada grupo de cuatro bits del flujo Huffman. Los valores de las columnas simuladas se "
        "acompañan del conteo de errores y del denominador.",
        _figure(_comparison_figure("ser"), 9, "SER de 4-PAM Gray con y sin código de canal."),
        _comparison_table(off, on, "ser"),
        _figure(_comparison_figure("ber"), 10, "BER residual de 4-PAM Gray con y sin código de canal."),
        _comparison_table(off, on, "ber"),
        "A igual $E_b/N_0$, la tasa 0,4 reduce la energía nominal de símbolo de 2 a 0,8 "
        "en 4-PAM, una diferencia de −3,98 dB. Se aproximan los niveles de la constelación "
        "y se eleva la SER. El código agrega redundancia, por lo que se enviaron "
        f"{_integer(on_6.symbols)} símbolos con código frente a {_integer(off_6.symbols)} sin código "
        f"para la misma cantidad de bits Huffman, un factor de {_number(on_6.symbols / off_6.symbols)}.",
        f"A 6 dB, la BER de canal simulada con código fue {_number(on_6.channel_bit_errors / on_6.channel_bits)} "
        f"y la BER después de decodificar fue {_number(on_6.info_bit_errors / on_6.info_bits)}. "
        f"En el caso sin código, la BER fue {_number(off_6.info_bit_errors / off_6.info_bits)}. "
        "La distancia mínima del código es 3 y sólo se garantiza la corrección de un bit por palabra. "
        "Errores múltiples y correlación entre los dos bits que decide un mismo símbolo pueden "
        "limitar el beneficio de la corrección. " + gain_sentence + " En la simulación, "
        f"la BER residual con código fue menor que sin código en {measured_gain} de los {len(on)} puntos.",
        "## F.f. Muestra de texto a 6 dB",
        f"Se transmitió la línea {sample.line_number} de `res/textito.txt` con 4-PAM Gray y el código "
        f"Huffman del archivo completo. Cada corrida reinició el generador de ruido con semilla {seed}. "
        "Las dos salidas ilustran una realización puntual a 6 dB. Los caracteres "
        "de control de la salida se muestran con sus secuencias de escape.",
        "**Línea transmitida**\n\n" + _format_sample(sample.original),
        "**Línea recibida sin código de canal**\n\n" + _format_sample(sample.uncoded),
        "**Línea recibida con el código (10, 4)**\n\n" + _format_sample(sample.coded),
        "## Datos y reproducción",
        "El archivo [barrido.csv](barrido.csv) contiene los 176 puntos del barrido con sus "
        "tasas simuladas, conteos y referencias teóricas. Las columnas terminadas en "
        "`4pam_ponderada` corresponden a la comparación de 4-PAM Gray y quedan vacías para "
        "las demás modulaciones y órdenes. Las probabilidades se expresan como proporciones.",
        "```bash\npython main.py --seccion-f --output-dir res/seccion_f\n```",
    ])
    return "\n\n".join(parts) + "\n"
