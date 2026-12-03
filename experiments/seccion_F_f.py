"""Transmite textito.txt por AWGN con y sin codificación de canal.

Ejecutar desde la raíz del proyecto:
    python -m experiments.seccion_F_f
"""

from pathlib import Path

import numpy as np

from channel.channel import channel_effects
from common.channel_code import build_parity_check_matrix, build_syndrome_table
from common.data_types import EncodedSource
from common.file_utils import compare_data, read_file, write_file
from config import (
    GROUP_4_CHANNEL_CODE,
    ModulationConfig,
    load_channel_config,
)
from receiver.channel_decoder import decode_channel
from receiver.demodulation import demodulation
from receiver.source_decoder import decode_source
from transmitter.channel_encoder import encode_channel
from transmitter.huffman import build_huffman_code
from transmitter.modulation import modulation
from transmitter.source_analysis import analyze_source
from transmitter.source_encoder import encode_source


EB_N0_DB = 6.0
NOISE_SEED = 42


def _transmit(
    source: str,
    codebook: dict[str, str],
    output_file: Path,
    *,
    channel_coding: bool,
) -> None:
    """Codifica, transmite por AWGN, recibe y escribe un archivo."""
    encoded_source = encode_source(source, codebook)
    if channel_coding:
        channel_code = GROUP_4_CHANNEL_CODE
        parity_check_matrix = build_parity_check_matrix(channel_code)
        syndrome_table = build_syndrome_table(parity_check_matrix)
        encoded_channel = encode_channel(encoded_source, channel_code)
        bits_to_modulate = EncodedSource(bits=encoded_channel.bits)
        code_rate = channel_code.k / channel_code.n
    else:
        encoded_channel = None
        bits_to_modulate = encoded_source
        code_rate = 1.0

    modulation_config = ModulationConfig(
        M=2,
        tipo="PAM",
        Eb=1.0,
        code_rate=code_rate,
    )
    transmitted = modulation(bits_to_modulate, modulation_config)
    channel_config = load_channel_config(EB_N0_DB, modulation_config.Eb)
    received_signal = channel_effects(
        transmitted,
        modulation_config,
        channel_config,
        rng=np.random.default_rng(NOISE_SEED),
    )
    demodulated = demodulation(received_signal, modulation_config)

    if channel_coding:
        decoded_channel = decode_channel(
            demodulated.bits,
            parity_check_matrix,
            syndrome_table,
            source_bit_length=encoded_channel.source_bit_length,
        )
        received_source = decoded_channel.source
    else:
        received_source = EncodedSource(bits=demodulated.bits)

    received_text = decode_source(received_source, codebook)
    output_file.parent.mkdir(parents=True, exist_ok=True)
    write_file(output_file, received_text)

    comparison = compare_data(source, received_text)
    coding_status = "activada" if channel_coding else "desactivada"
    print(
        f"Codificación de canal {coding_status}: {output_file} "
        f"(Eb/N0={EB_N0_DB:g} dB, 2-PAM, texto idéntico={comparison.identical})"
    )


def run_experiment() -> None:
    """Genera las salidas recibidas con codificación de canal activada y desactivada."""
    project_root = Path(__file__).resolve().parents[1]
    input_file = project_root / "res" / "textito.txt"
    output_dir = project_root / "res" / "seccion_f"

    source = read_file(input_file)
    if not source:
        raise ValueError(f"El archivo de entrada está vacío: {input_file}")

    statistics = analyze_source(source)
    huffman = build_huffman_code(statistics.probabilities)

    _transmit(
        source,
        huffman.codebook,
        output_dir / "textito_CC_OFF.txt",
        channel_coding=False,
    )
    _transmit(
        source,
        huffman.codebook,
        output_dir / "textito_CC_ON.txt",
        channel_coding=True,
    )


if __name__ == "__main__":
    run_experiment()
