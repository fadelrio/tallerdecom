"""Pruebas del barrido F y de su recepción por lotes."""

import numpy as np
import pytest

from channel.channel import channel_effects
from common.channel_code import build_parity_check_matrix, build_syndrome_table
from common.constellations import build_constellation
from common.data_types import EncodedSource, ModulatedData
from config import GROUP_4_CHANNEL_CODE, ModulationConfig, load_channel_config
from experiments import performance
from receiver.channel_decoder import decode_channel
from receiver.demodulation import demodulation
from transmitter.channel_encoder import encode_channel
from transmitter.modulation import modulation


@pytest.fixture(scope="module")
def tables():
    return performance._code_tables()


@pytest.mark.parametrize("scheme", ["PAM", "FSK"])
@pytest.mark.parametrize("order", [2, 4, 8, 16])
@pytest.mark.parametrize("coded", [False, True])
def test_batch_matches_link(scheme, order, coded, tables):
    code = GROUP_4_CHANNEL_CODE
    source = EncodedSource(bits="0000110111010100011011" * 4 + "1")
    config = ModulationConfig(order, scheme, code_rate=code.k / code.n if coded else 1.0)
    constellation = build_constellation(config)
    labels = np.array([int(label, 2) for label in constellation.labels], dtype=np.uint16)
    width = len(constellation.labels[0])
    active_tables = tables if coded else None
    frame = performance._prepare_frame(
        performance._as_bit_array(source), constellation, labels, active_tables,
    )
    channel_bits = encode_channel(source, code).bits if coded else source.bits
    padded = EncodedSource(bits=channel_bits + "0" * (-len(channel_bits) % width))
    reference_tx = modulation(padded, config)
    np.testing.assert_array_equal(reference_tx.symbols, frame.modulated.symbols)
    noiseless = performance._decide_indices(frame.modulated, constellation, scheme)
    assert performance._measure(frame, noiseless, labels, width, active_tables) == (0, 0, 0)

    noisy = channel_effects(
        reference_tx, config, load_channel_config(4, config.Eb), rng=np.random.default_rng(43),
    )
    reference_rx = demodulation(noisy, config)
    decided = performance._decide_indices(noisy, constellation, scheme)
    np.testing.assert_array_equal(reference_rx.symbols, constellation.symbols[decided])
    received_channel = reference_rx.bits[:len(channel_bits)]
    received_source = received_channel
    if coded:
        parity_check = build_parity_check_matrix(code)
        received_source = decode_channel(
            received_channel, parity_check, build_syndrome_table(parity_check),
            source_bit_length=len(source.bits),
        ).source.bits
    assert performance._measure(frame, decided, labels, width, active_tables) == (
        int(np.count_nonzero(np.any(reference_tx.symbols != reference_rx.symbols, axis=1))),
        sum(a != b for a, b in zip(channel_bits, received_channel, strict=True)),
        sum(a != b for a, b in zip(source.bits, received_source, strict=True)),
    )


def test_m8_last_modulation_padding_does_not_count_as_a_bit_error(tables):
    config = ModulationConfig(8, "PAM", code_rate=0.4)
    constellation = build_constellation(config)
    labels = np.array([int(label, 2) for label in constellation.labels], dtype=np.uint16)
    frame = performance._prepare_frame(np.array([0, 1, 0, 1]), constellation, labels, tables)
    assert frame.channel_size == 10
    assert frame.sent_indices.size == 4
    decided = frame.sent_indices.copy()
    decided[-1] = np.flatnonzero(labels == (frame.sent_labels[-1] ^ 1))[0]
    assert performance._measure(frame, decided, labels, 3, tables) == (1, 0, 0)


@pytest.mark.parametrize("scheme, observations", [("PAM", [[0.0]]), ("FSK", [[0.5, 0.5]])])
def test_tie_chooses_first_symbol(scheme, observations):
    config = ModulationConfig(2, scheme)
    constellation = build_constellation(config)
    noisy = ModulatedData(symbols=np.asarray(observations), flag_descarte=False)
    assert performance._decide_indices(noisy, constellation, scheme).tolist() == [0]


def test_sweep_covers_all_conditions_and_repeats(tmp_path, monkeypatch):
    source = tmp_path / "entrada.txt"
    source.write_text("Árbol y rayuela.\n" * 7, encoding="utf-8")
    captured = []
    frame_lengths = []
    channel_configurations = []
    sweep_case = performance._sweep_case
    channel_effects = performance.channel_effects

    def record_frame_lengths(config, source_frames, seed, tables):
        frame_lengths.append([frame.size for frame in source_frames])
        return sweep_case(config, source_frames, seed, tables)

    def record_channel_config(modulated, config, channel_config, *, rng):
        channel_configurations.append((config.tipo, config.M, config.code_rate))
        return channel_effects(modulated, config, channel_config, rng=rng)

    monkeypatch.setattr(
        performance, "write_performance_report",
        lambda output_dir, points, **metadata: captured.append((points, metadata)),
    )
    monkeypatch.setattr(performance, "_sweep_case", record_frame_lengths)
    monkeypatch.setattr(performance, "channel_effects", record_channel_config)
    for _ in range(2):
        performance.run_performance(source, tmp_path, frame_bit_limit=37)
    assert captured[0] == captured[1]
    points, metadata = captured[0]
    assert len(points) == 176
    assert {(point.scheme, point.order, point.db, point.coded) for point in points} == {
        (scheme, order, db, coded)
        for scheme in ("PAM", "FSK") for order in (2, 4, 8, 16)
        for db in range(11) for coded in (False, True)
    }
    starts = list(range(0, metadata["source_bits"], 37))
    expected_frame_lengths = [
        min(37, metadata["source_bits"] - start) for start in starts
    ]
    assert metadata["frame_starts"] == starts
    assert 0 < expected_frame_lengths[-1] < 37
    assert frame_lengths == [expected_frame_lengths] * 32
    assert all(point.info_bits == metadata["source_bits"] for point in points)
    expected_coded_bits = sum(((length + 3) // 4) * 10 for length in expected_frame_lengths)
    assert all(point.channel_bits == (expected_coded_bits if point.coded else metadata["source_bits"])
               for point in points)
    assert all((point.comparison_ser is not None) == (point.scheme == "PAM" and point.order == 2)
               for point in points)
    assert metadata["sample"].original == "Aquí me pongo a cantar"
    source_lines = performance.read_file(performance.load_config().input_file).splitlines()
    assert metadata["sample"].line_number == source_lines.index("Aquí me pongo a cantar") + 1
    assert channel_configurations[-2:] == [("PAM", 2, 1.0), ("PAM", 2, 0.4)]
