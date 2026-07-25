"""Coleta de pacotes via pyshark, ao vivo ou de um arquivo .pcap."""
from __future__ import annotations

from dataclasses import dataclass
from typing import Iterator, Optional

import pyshark


@dataclass
class PacketInfo:
    src: str
    dst: str
    protocol: str
    length: int
    src_port: Optional[str] = None
    dst_port: Optional[str] = None


def _extract_info(packet) -> Optional[PacketInfo]:
    if not hasattr(packet, "ip") and not hasattr(packet, "ipv6"):
        return None

    ip_layer = packet.ip if hasattr(packet, "ip") else packet.ipv6
    protocol = packet.transport_layer or packet.highest_layer

    src_port = dst_port = None
    if hasattr(packet, packet.transport_layer or ""):
        transport = packet[packet.transport_layer]
        src_port = getattr(transport, "srcport", None)
        dst_port = getattr(transport, "dstport", None)

    try:
        length = int(packet.length)
    except (AttributeError, ValueError):
        length = 0

    return PacketInfo(
        src=ip_layer.src,
        dst=ip_layer.dst,
        protocol=protocol or "OUTRO",
        length=length,
        src_port=src_port,
        dst_port=dst_port,
    )


def capture_live(
    interface: str,
    duration: Optional[int] = None,
    packet_count: Optional[int] = None,
    bpf_filter: Optional[str] = None,
) -> Iterator[PacketInfo]:
    """Captura pacotes ao vivo de uma interface de rede.

    Requer privilégios de captura (rodar como Administrador no Windows).
    """
    capture = pyshark.LiveCapture(interface=interface, bpf_filter=bpf_filter)
    try:
        sniffer = capture.sniff_continuously(packet_count=packet_count)
        if duration:
            import time

            end_time = time.time() + duration
            for packet in sniffer:
                info = _extract_info(packet)
                if info:
                    yield info
                if time.time() >= end_time:
                    break
        else:
            for packet in sniffer:
                info = _extract_info(packet)
                if info:
                    yield info
    finally:
        capture.close()


def capture_from_file(path: str, bpf_filter: Optional[str] = None) -> Iterator[PacketInfo]:
    """Lê pacotes de um arquivo .pcap/.pcapng já capturado."""
    capture = pyshark.FileCapture(path, bpf_filter=bpf_filter)
    try:
        for packet in capture:
            info = _extract_info(packet)
            if info:
                yield info
    finally:
        capture.close()
