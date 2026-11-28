"""Referencias condicionadas al texto para comparaciones de PAM."""

from dataclasses import dataclass
from math import erfc, sqrt

import numpy as np

from common.constellations import build_constellation
from common.modulation_metrics import theoretical_error_rates
from config import GROUP_4_CHANNEL_CODE, ModulationConfig, load_channel_config


@dataclass(frozen=True)
class Pam4Reference:
    ser: float
    channel_ber: float
    residual_ber: float


@dataclass(frozen=True)
class Pam2Reference:
    ser: float
    channel_ber: float
    residual_ber: float


def pam4_reference(
    eb_n0_db: int | float,
    symbol_counts: np.ndarray,
    *,
    message_codewords: np.ndarray | None = None,
    decoded_words: np.ndarray | None = None,
    message_counts: np.ndarray | None = None,
) -> Pam4Reference:
    """Pondera las transiciones de 4-PAM por los símbolos enviados.

    Las filas 1 y 2 de symbol_counts contienen los conteos por orden de
    constelación según cuántos bits del símbolo cuentan en la BER de canal.
    La fila 0 se deja en cero.

    Con FEC se pasan tres tablas en orden binario de bit más significativo a
    menos significativo: message_codewords mapea cada mensaje de 4 bits a
    su palabra de 10 bits; decoded_words mapea cada palabra posible de 10
    bits recibida a 4 bits decodificados; y las filas 1 a 4 de message_counts
    cuentan los mensajes según el número de bits Huffman previos al relleno.
    """
    coded = message_counts is not None
    if coded != (message_codewords is not None) or coded != (decoded_words is not None):
        raise ValueError("La referencia con FEC requiere las tres tablas de palabras.")

    code = GROUP_4_CHANNEL_CODE
    config = ModulationConfig(4, "PAM", code_rate=code.k / code.n if coded else 1.0)
    constellation = build_constellation(config)
    channel = load_channel_config(eb_n0_db, config.Eb)
    transitions = _decision_probabilities(constellation.symbols[:, 0], sqrt(channel.N0 / 2))
    labels = np.array([int(label, 2) for label in constellation.labels])

    symbol_errors = (transitions * ~np.eye(4, dtype=bool)).sum(axis=1)
    ser = float(symbol_counts.sum(axis=0) @ symbol_errors / symbol_counts.sum())

    differences = labels[:, None] ^ labels[None, :]
    weights = np.array([word.bit_count() for word in range(16)])
    channel_errors = sum(
        symbol_counts[bits] @ (transitions * weights[differences >> (2 - bits)]).sum(axis=1)
        for bits in (1, 2)
    )
    channel_ber = float(channel_errors / (symbol_counts[1] + 2 * symbol_counts[2]).sum())

    residual_ber = channel_ber
    if message_counts is not None:
        residual_ber = _coded_ber(
            transitions, labels, message_codewords, decoded_words, message_counts, weights,
        )
    return Pam4Reference(ser, channel_ber, residual_ber)


def pam2_reference(
    eb_n0_db: int | float,
    *,
    message_codewords: np.ndarray | None = None,
    decoded_words: np.ndarray | None = None,
    message_counts: np.ndarray | None = None,
) -> Pam2Reference:
    """Calcula la referencia de 2-PAM binaria, con o sin el código (10, 4)."""
    coded = message_counts is not None
    if coded != (message_codewords is not None) or coded != (decoded_words is not None):
        raise ValueError("La referencia con FEC requiere las tres tablas de palabras.")

    code = GROUP_4_CHANNEL_CODE
    config = ModulationConfig(2, "PAM", code_rate=code.k / code.n if coded else 1.0)
    rates = theoretical_error_rates(config, eb_n0_db)
    labels = np.array([int(label, 2) for label in build_constellation(config).labels])
    transitions = np.full((2, 2), rates.symbol_error_rate)
    np.fill_diagonal(transitions, 1 - rates.symbol_error_rate)

    residual_ber = rates.bit_error_rate
    if coded:
        residual_ber = _coded_ber(
            transitions, labels, message_codewords, decoded_words, message_counts,
            np.array([word.bit_count() for word in range(16)]),
        )
    return Pam2Reference(rates.symbol_error_rate, rates.bit_error_rate, residual_ber)


def _decision_probabilities(levels: np.ndarray, noise_std: float) -> np.ndarray:
    """Calcula P(decidido | enviado) integrando la gaussiana en cada región."""
    midpoints = (levels[1:] + levels[:-1]) / 2
    boundaries = np.concatenate(([-np.inf], midpoints, [np.inf]))
    offsets = (boundaries[None, :] - levels[:, None]) / noise_std
    probabilities = np.empty((4, 4))
    for sent, row in enumerate(offsets):
        for decided, (lower, upper) in enumerate(zip(row, row[1:])):
            # Reflejar el intervalo en la cola izquierda evita restar dos CDF
            # cercanas a uno cuando el error de decisión es improbable.
            if upper <= 0:
                lower, upper = -upper, -lower
            probabilities[sent, decided] = (erfc(lower / sqrt(2)) - erfc(upper / sqrt(2))) / 2
    return probabilities


def _coded_ber(
    transitions: np.ndarray,
    labels: np.ndarray,
    message_codewords: np.ndarray,
    decoded_words: np.ndarray,
    message_counts: np.ndarray,
    weights: np.ndarray,
) -> float:
    """Promedia errores sobre todas las decisiones de una palabra codificada."""
    symbol_width = (len(labels) - 1).bit_length()
    symbol_mask = (1 << symbol_width) - 1
    shifts = np.arange(GROUP_4_CHANNEL_CODE.n - symbol_width, -1, -symbol_width)
    index_for_label = np.argsort(labels)
    sent = index_for_label[(message_codewords[:, None] >> shifts) & symbol_mask]
    received = np.arange(1 << GROUP_4_CHANNEL_CODE.n)
    decided = index_for_label[(received[:, None] >> shifts) & symbol_mask]
    word_probabilities = transitions[sent[:, None, :], decided[None, :, :]].prod(axis=2)

    differences = np.arange(16)[:, None] ^ decoded_words[None, :]
    prefix_lengths = np.arange(1, 5)
    errors = sum(
        message_counts[bits] @ (word_probabilities * weights[differences >> (4 - bits)]).sum(axis=1)
        for bits in prefix_lengths
    )
    total_bits = prefix_lengths @ message_counts[1:].sum(axis=1)
    return float(errors / total_bits)
