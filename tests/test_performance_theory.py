"""Verificaciones para las referencias teóricas condicionadas a la fuente."""

from math import erfc, sqrt
from pathlib import Path

import numpy as np
import pytest

from common.channel_code import build_parity_check_matrix, build_syndrome_table
from common.constellations import build_constellation
from common.file_utils import read_file
from common.modulation_metrics import theoretical_error_rates
from common.performance_theory import pam2_reference, pam4_reference
from config import GROUP_4_CHANNEL_CODE, ModulationConfig, load_channel_config
from receiver.channel_decoder import decode_channel_word
from transmitter.channel_encoder import encode_channel, encode_channel_word
from transmitter.huffman import build_huffman_code
from transmitter.source_analysis import analyze_source
from transmitter.source_encoder import encode_source


@pytest.mark.parametrize("eb_n0_db", [0, 6, 10])
def test_equiprobable_reference_agrees_with_existing_pam(eb_n0_db: int) -> None:
    counts = np.zeros((3, 4), dtype=int)
    counts[2] = 23
    weighted = pam4_reference(eb_n0_db, counts)
    equiprobable = theoretical_error_rates(ModulationConfig(4, "PAM"), eb_n0_db)

    assert weighted.ser == pytest.approx(equiprobable.symbol_error_rate)
    assert weighted.channel_ber == pytest.approx(equiprobable.bit_error_rate)
    assert weighted.residual_ber == weighted.channel_ber


@pytest.mark.parametrize("eb_n0_db", [0, 6, 10])
def test_pam2_reference_matches_equiprobable_theory(eb_n0_db: int) -> None:
    reference = pam2_reference(eb_n0_db)
    equiprobable = theoretical_error_rates(ModulationConfig(2, "PAM"), eb_n0_db)

    assert reference.ser == pytest.approx(equiprobable.symbol_error_rate)
    assert reference.channel_ber == pytest.approx(equiprobable.bit_error_rate)
    assert reference.residual_ber == reference.channel_ber


def test_pam2_coded_reference_enumerates_decoded_word_errors() -> None:
    code = GROUP_4_CHANNEL_CODE
    parity_matrix = build_parity_check_matrix(code)
    syndrome_table = build_syndrome_table(parity_matrix)
    codewords = np.array([
        int(encode_channel_word(f"{word:04b}", code), 2) for word in range(16)
    ])
    decoded = np.array([
        int(decode_channel_word(f"{word:010b}", parity_matrix, syndrome_table).corrected_word[-4:], 2)
        for word in range(1024)
    ])
    message_counts = np.zeros((5, 16), dtype=int)
    message_counts[4, 0] = 1
    reference = pam2_reference(
        6, message_codewords=codewords, decoded_words=decoded, message_counts=message_counts,
    )

    config = ModulationConfig(2, "PAM", code_rate=code.k / code.n)
    rates = theoretical_error_rates(config, 6)
    labels = np.array([int(label, 2) for label in build_constellation(config).labels])
    index_for_label = np.argsort(labels)
    transitions = np.full((2, 2), rates.symbol_error_rate)
    np.fill_diagonal(transitions, 1 - rates.symbol_error_rate)
    shifts = np.arange(9, -1, -1)
    sent = index_for_label[(codewords[0] >> shifts) & 1]
    expected_errors = 0.0
    for received_word in range(1024):
        decided = index_for_label[(received_word >> shifts) & 1]
        probability = np.prod(transitions[sent, decided])
        expected_errors += probability * int(decoded[received_word]).bit_count()

    assert reference.ser == pytest.approx(rates.symbol_error_rate)
    assert reference.channel_ber == pytest.approx(rates.bit_error_rate)
    assert reference.residual_ber == pytest.approx(expected_errors / 4)


def test_uncoded_padding_is_excluded_from_bit_errors() -> None:
    counts = np.zeros((3, 4), dtype=int)
    counts[1, 0] = 1
    result = pam4_reference(6, counts)
    sigma = sqrt(load_channel_config(6, 1.0).N0 / 2)
    spacing = sqrt(2 / 5)

    # Para 00, el error de símbolo empieza en -2a y el del primer bit en 0.
    assert result.ser == pytest.approx(erfc(spacing / (sqrt(2) * sigma)) / 2)
    assert result.residual_ber == pytest.approx(erfc(3 * spacing / (sqrt(2) * sigma)) / 2)


def test_coded_padding_is_excluded_from_residual_ber() -> None:
    symbol_counts = np.zeros((3, 4), dtype=int)
    symbol_counts[2, 0] = 5
    message_counts = np.zeros((5, 16), dtype=int)
    message_counts[2, 0] = 1
    codewords = np.zeros(16, dtype=int)
    # Este decodificador artificial erra siempre los dos bits de relleno.
    decoded = np.full(1024, 3)

    padded = pam4_reference(
        6, symbol_counts, message_codewords=codewords, decoded_words=decoded,
        message_counts=message_counts,
    )
    assert padded.residual_ber == 0

    message_counts[2, 0] = 0
    message_counts[4, 0] = 1
    full = pam4_reference(
        6, symbol_counts, message_codewords=codewords, decoded_words=decoded,
        message_counts=message_counts,
    )
    assert full.residual_ber == pytest.approx(0.5)
    assert full.channel_ber == padded.channel_ber


def test_short_text_matches_defense_guide_at_6_db() -> None:
    code = GROUP_4_CHANNEL_CODE
    source = read_file(Path(__file__).resolve().parents[1] / "res" / "textito.txt")
    codebook = build_huffman_code(analyze_source(source).probabilities).codebook
    encoded = encode_source(source, codebook)
    channel_bits = encode_channel(encoded, code).bits
    labels = build_constellation(ModulationConfig(4, "PAM")).labels
    parity_matrix = build_parity_check_matrix(code)
    syndrome_table = build_syndrome_table(parity_matrix)
    codewords = np.array([
        int(encode_channel_word(f"{word:04b}", code), 2) for word in range(16)
    ])
    decoded = np.array([
        int(decode_channel_word(f"{word:010b}", parity_matrix, syndrome_table).corrected_word[-4:], 2)
        for word in range(1024)
    ])

    source_labels = [encoded.bits[i:i + 2] for i in range(0, len(encoded.bits), 2)]
    channel_labels = [channel_bits[i:i + 2] for i in range(0, len(channel_bits), 2)]
    uncoded_counts = np.zeros((3, 4), dtype=int)
    coded_counts = np.zeros((3, 4), dtype=int)
    uncoded_counts[2] = [source_labels.count(label) for label in labels]
    coded_counts[2] = [channel_labels.count(label) for label in labels]
    messages = [int(encoded.bits[i:i + 4], 2) for i in range(0, len(encoded.bits), 4)]
    message_counts = np.zeros((5, 16), dtype=int)
    message_counts[4] = np.bincount(messages, minlength=16)

    uncoded = pam4_reference(6, uncoded_counts)
    coded = pam4_reference(
        6, coded_counts, message_codewords=codewords, decoded_words=decoded,
        message_counts=message_counts,
    )
    assert uncoded.residual_ber == pytest.approx(0.0286973, abs=5e-8)
    assert coded.channel_ber == pytest.approx(0.0988383, abs=5e-8)
    assert coded.residual_ber == pytest.approx(0.0423571, abs=5e-8)
