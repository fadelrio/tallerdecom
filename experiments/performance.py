"""Barrido reproducible del enlace AWGN del apartado F."""

from dataclasses import dataclass
from pathlib import Path

import numpy as np

from channel.channel import channel_effects
from common.channel_code import build_parity_check_matrix, build_syndrome_table
from common.constellations import build_constellation
from common.data_types import Constellation, EncodedSource, ModulatedData
from common.file_utils import read_file
from common.modulation_metrics import theoretical_error_rates
from common.performance_theory import pam4_reference
from config import GROUP_4_CHANNEL_CODE, ModulationConfig, load_channel_config, load_config
from experiments.performance_report import write_performance_report
from receiver.channel_decoder import decode_channel_word
from receiver.source_decoder import decode_source
from transmitter.channel_encoder import encode_channel_word
from transmitter.huffman import build_huffman_code
from transmitter.source_analysis import analyze_source
from transmitter.source_encoder import encode_source


_CODE = GROUP_4_CHANNEL_CODE
_BIT_COUNTS = np.array([word.bit_count() for word in range(16)], dtype=np.uint8)


@dataclass(frozen=True)
class PerformancePoint:
    scheme: str
    order: int
    db: int
    coded: bool
    symbol_errors: int
    symbols: int
    channel_bit_errors: int
    channel_bits: int
    info_bit_errors: int
    info_bits: int
    theoretical_ser: float
    theoretical_channel_ber: float
    comparison_ser: float | None
    comparison_channel_ber: float | None
    comparison_info_ber: float | None


@dataclass(frozen=True)
class TextSample:
    original: str
    uncoded: str
    coded: str
    line_number: int


@dataclass(frozen=True)
class _CodeTables:
    codewords: np.ndarray
    decoded_words: np.ndarray


@dataclass(frozen=True)
class _Transmission:
    modulated: ModulatedData
    sent_indices: np.ndarray
    sent_labels: np.ndarray
    source_size: int
    channel_size: int
    source_words: np.ndarray | None


def _code_tables() -> _CodeTables:
    parity_check = build_parity_check_matrix(_CODE)
    syndromes = build_syndrome_table(parity_check)
    codewords = [
        int(encode_channel_word(f"{message:0{_CODE.k}b}", _CODE), 2)
        for message in range(2**_CODE.k)
    ]
    decoded_words = []
    for word in range(2**_CODE.n):
        decoded = decode_channel_word(f"{word:0{_CODE.n}b}", parity_check, syndromes)
        decoded_words.append(int(decoded.corrected_word[-_CODE.k:], 2))
    return _CodeTables(np.array(codewords, dtype=np.uint16), np.array(decoded_words))


def _word_shifts(width: int) -> np.ndarray:
    return np.arange(width - 1, -1, -1, dtype=np.uint16)


def _pack_bits(bits: np.ndarray, width: int) -> np.ndarray:
    padding = -bits.size % width
    if padding:
        bits = np.pad(bits, (0, padding))
    return bits.reshape(-1, width) @ (1 << _word_shifts(width))


def _unpack_words(words: np.ndarray, width: int) -> np.ndarray:
    return ((words[:, None] >> _word_shifts(width)) & 1).astype(np.uint8).ravel()


def _prepare_frame(
    bits: np.ndarray, constellation: Constellation, label_words: np.ndarray,
    tables: _CodeTables | None,
) -> _Transmission:
    width = len(constellation.labels[0])
    channel_bits = bits
    source_words = None
    if tables is not None:
        source_words = _pack_bits(bits, _CODE.k)
        channel_bits = _unpack_words(tables.codewords[source_words], _CODE.n)
    sent_labels = _pack_bits(channel_bits, width)
    sent_indices = np.argsort(label_words)[sent_labels]
    return _Transmission(
        ModulatedData(symbols=constellation.symbols[sent_indices], flag_descarte=False),
        sent_indices, sent_labels, bits.size, channel_bits.size, source_words,
    )


def _decide_indices(
    noisy: ModulatedData, constellation: Constellation, scheme: str,
) -> np.ndarray:
    """Decide por mínima distancia, con prioridad para el primer símbolo."""
    if scheme == "PAM":
        levels = constellation.symbols[:, 0]
        thresholds = (levels[:-1] + levels[1:]) / 2
        return np.searchsorted(thresholds, noisy.symbols[:, 0], side="left")
    # En FSK ortogonal los símbolos tienen igual energía y ocupan un eje cada uno.
    return np.argmax(noisy.symbols, axis=1)


def _bit_errors(sent: np.ndarray, received: np.ndarray, width: int, length: int) -> int:
    differences = sent ^ received
    padding = -length % width
    if padding:
        differences[-1] >>= padding
    return int(_BIT_COUNTS[differences].sum())


def _recover_words(
    received_labels: np.ndarray, width: int, channel_size: int, tables: _CodeTables,
) -> np.ndarray:
    channel_bits = _unpack_words(received_labels, width)[:channel_size]
    return tables.decoded_words[_pack_bits(channel_bits, _CODE.n)]


def _measure(
    frame: _Transmission, decided: np.ndarray, label_words: np.ndarray, width: int,
    tables: _CodeTables | None,
) -> tuple[int, int, int]:
    received_labels = label_words[decided]
    symbol_errors = int(np.count_nonzero(frame.sent_indices != decided))
    channel_errors = _bit_errors(frame.sent_labels, received_labels, width, frame.channel_size)
    info_errors = channel_errors
    if tables is not None:
        assert frame.source_words is not None
        decoded = _recover_words(received_labels, width, frame.channel_size, tables)
        info_errors = _bit_errors(frame.source_words, decoded, _CODE.k, frame.source_size)
    return symbol_errors, channel_errors, info_errors


def _source_weights(frames: list[_Transmission]) -> tuple[np.ndarray, np.ndarray]:
    """Cuenta símbolos 4-PAM y palabras de información por longitud válida."""
    symbol_counts = np.zeros((3, 4), dtype=np.int64)
    message_counts = np.zeros((5, 16), dtype=np.int64)
    for frame in frames:
        symbol_counts[2] += np.bincount(frame.sent_indices, minlength=4)
        if frame.channel_size % 2:
            symbol_counts[2, frame.sent_indices[-1]] -= 1
            symbol_counts[1, frame.sent_indices[-1]] += 1
        if frame.source_words is not None:
            message_counts[_CODE.k] += np.bincount(frame.source_words, minlength=16)
            tail = frame.source_size % _CODE.k
            if tail:
                message_counts[_CODE.k, frame.source_words[-1]] -= 1
                message_counts[tail, frame.source_words[-1]] += 1
    return symbol_counts, message_counts


def _sweep_case(
    config: ModulationConfig, source_frames: list[np.ndarray], seed: int,
    tables: _CodeTables | None,
) -> list[PerformancePoint]:
    constellation = build_constellation(config)
    label_words = np.array([int(label, 2) for label in constellation.labels], dtype=np.uint16)
    width = len(constellation.labels[0])
    frames = [_prepare_frame(bits, constellation, label_words, tables) for bits in source_frames]
    total_symbols = sum(frame.sent_indices.size for frame in frames)
    total_channel_bits = sum(frame.channel_size for frame in frames)
    total_info_bits = sum(frame.source_size for frame in frames)
    compare_pam4 = config.tipo == "PAM" and config.M == 4
    if compare_pam4:
        symbol_counts, message_counts = _source_weights(frames)

    points = []
    for db in range(11):
        channel_config = load_channel_config(db, config.Eb)
        counts = np.zeros(3, dtype=np.int64)
        for index, frame in enumerate(frames):
            stream = np.random.SeedSequence([
                seed, int(config.tipo == "FSK"), config.M, int(tables is not None), db, index,
            ])
            noisy = channel_effects(
                frame.modulated, config, channel_config, rng=np.random.default_rng(stream),
            )
            decided = _decide_indices(noisy, constellation, config.tipo)
            counts += _measure(frame, decided, label_words, width, tables)

        theory = theoretical_error_rates(config, db)
        comparison = None
        if compare_pam4:
            if tables is None:
                comparison = pam4_reference(db, symbol_counts)
            else:
                comparison = pam4_reference(
                    db, symbol_counts, message_codewords=tables.codewords,
                    decoded_words=tables.decoded_words, message_counts=message_counts,
                )
        symbol_errors, channel_errors, info_errors = map(int, counts)
        points.append(PerformancePoint(
            config.tipo, config.M, db, tables is not None,
            symbol_errors, total_symbols, channel_errors, total_channel_bits,
            info_errors, total_info_bits, theory.symbol_error_rate, theory.bit_error_rate,
            comparison.ser if comparison else None,
            comparison.channel_ber if comparison else None,
            comparison.residual_ber if comparison else None,
        ))
    return points


def _as_bit_array(encoded: EncodedSource) -> np.ndarray:
    return np.frombuffer(encoded.bits.encode("ascii"), dtype=np.uint8) - ord("0")


def _text_sample(tables: _CodeTables, seed: int) -> TextSample:
    text = read_file(load_config().input_file.with_name("textito.txt"))
    line_number = 7
    line = text.splitlines()[line_number - 1]
    codebook = build_huffman_code(analyze_source(text).probabilities).codebook
    bits = _as_bit_array(encode_source(line, codebook))
    recovered = []
    for active_tables in (None, tables):
        rate = _CODE.k / _CODE.n if active_tables is not None else 1.0
        config = ModulationConfig(4, "PAM", code_rate=rate)
        constellation = build_constellation(config)
        labels = np.array([int(label, 2) for label in constellation.labels], dtype=np.uint16)
        frame = _prepare_frame(bits, constellation, labels, active_tables)
        noisy = channel_effects(
            frame.modulated, config, load_channel_config(6, config.Eb),
            rng=np.random.default_rng(seed),
        )
        received = labels[_decide_indices(noisy, constellation, config.tipo)]
        if active_tables is not None:
            received = _recover_words(received, 2, frame.channel_size, active_tables)
            received_bits = _unpack_words(received, _CODE.k)[:bits.size]
        else:
            received_bits = _unpack_words(received, 2)[:bits.size]
        binary = (received_bits + ord("0")).tobytes().decode("ascii")
        recovered.append(decode_source(EncodedSource(bits=binary), codebook))
    return TextSample(line, recovered[0], recovered[1], line_number)


def run_performance(
    input_file: Path, output_dir: Path, *, frame_count: int = 8,
    frame_bit_limit: int = 262_144, seed: int = 42,
) -> None:
    """Genera los resultados de F a partir de un texto UTF-8."""
    text = read_file(input_file)
    if not text:
        raise ValueError("El apartado F requiere un archivo con texto.")
    if frame_count < 1 or frame_bit_limit < 1:
        raise ValueError("El apartado F requiere tramas no vacías.")

    codebook = build_huffman_code(analyze_source(text).probabilities).codebook
    bits = _as_bit_array(encode_source(text, codebook))
    frame_bits = min(frame_bit_limit, bits.size)
    starts = np.linspace(0, bits.size - frame_bits, frame_count, dtype=int).tolist()
    frames = [bits[start:start + frame_bits] for start in starts]
    tables = _code_tables()
    points = []
    for scheme in ("PAM", "FSK"):
        for order in (2, 4, 8, 16):
            for active_tables in (None, tables):
                rate = _CODE.k / _CODE.n if active_tables is not None else 1.0
                config = ModulationConfig(order, scheme, code_rate=rate)
                points.extend(_sweep_case(config, frames, seed, active_tables))

    write_performance_report(
        output_dir, points, input_file=input_file, source_bits=bits.size,
        frame_starts=starts, frame_bits=frame_bits, seed=seed, sample=_text_sample(tables, seed),
    )
