"""CLI: captura tráfego (ao vivo ou de .pcap) e gera um grafo de topologia."""
from __future__ import annotations

import argparse
import sys
import webbrowser

from .capture import capture_from_file, capture_live
from .graph import build_graph, graph_summary
from .visualize import render_pyvis


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="netviz",
        description="Visualizador de topologia de rede a partir de tráfego capturado.",
    )
    source = parser.add_mutually_exclusive_group(required=True)
    source.add_argument("-i", "--interface", help="Interface de rede para captura ao vivo (ex: Wi-Fi, Ethernet)")
    source.add_argument("-f", "--file", help="Caminho de um arquivo .pcap/.pcapng existente")

    parser.add_argument("-d", "--duration", type=int, default=None, help="Duração da captura ao vivo em segundos")
    parser.add_argument("-c", "--count", type=int, default=None, help="Número máximo de pacotes a capturar")
    parser.add_argument("-F", "--filter", dest="bpf_filter", default=None, help="Filtro BPF (ex: 'tcp port 443')")
    parser.add_argument("-o", "--output", default="topology.html", help="Arquivo HTML de saída")
    parser.add_argument("--no-physics", action="store_true", help="Desativa a simulação de física no grafo")
    parser.add_argument("--open", action="store_true", help="Abre o HTML gerado no navegador padrão")

    return parser


def main(argv=None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)

    if args.interface:
        print(f"Capturando na interface '{args.interface}'...", file=sys.stderr)
        packets = capture_live(
            interface=args.interface,
            duration=args.duration,
            packet_count=args.count,
            bpf_filter=args.bpf_filter,
        )
    else:
        print(f"Lendo pacotes de '{args.file}'...", file=sys.stderr)
        packets = capture_from_file(args.file, bpf_filter=args.bpf_filter)

    graph = build_graph(packets)

    if graph.number_of_nodes() == 0:
        print("Nenhum pacote IP capturado. Verifique interface/filtro/permissões.", file=sys.stderr)
        return 1

    print(graph_summary(graph), file=sys.stderr)

    output_path = render_pyvis(graph, args.output, physics=not args.no_physics)
    print(f"Grafo gerado em: {output_path}", file=sys.stderr)

    if args.open:
        webbrowser.open(output_path)

    return 0


if __name__ == "__main__":
    raise SystemExit(main())
