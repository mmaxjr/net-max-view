"""Renderização do grafo de topologia em HTML interativo (pyvis)."""
from __future__ import annotations

import networkx as nx
from pyvis.network import Network


def render_pyvis(graph: nx.Graph, output_path: str, physics: bool = True) -> str:
    """Gera um HTML interativo do grafo e retorna o caminho do arquivo."""
    net = Network(height="800px", width="100%", bgcolor="#111111", font_color="white")

    max_bytes = max((d.get("bytes_total", 1) for _, d in graph.nodes(data=True)), default=1)

    for node, data in graph.nodes(data=True):
        bytes_total = data.get("bytes_total", 0)
        size = 10 + 30 * (bytes_total / max_bytes if max_bytes else 0)
        title = (
            f"{node}<br>"
            f"Pacotes enviados: {data.get('packets_sent', 0)}<br>"
            f"Pacotes recebidos: {data.get('packets_received', 0)}<br>"
            f"Bytes totais: {bytes_total}"
        )
        net.add_node(node, label=node, title=title, size=size)

    max_weight = max((d.get("packet_count", 1) for _, _, d in graph.edges(data=True)), default=1)

    for src, dst, data in graph.edges(data=True):
        width = 1 + 8 * (data.get("packet_count", 1) / max_weight if max_weight else 0)
        protocols = ", ".join(sorted(data.get("protocols", [])))
        title = (
            f"{protocols}<br>"
            f"Pacotes: {data.get('packet_count', 0)}<br>"
            f"Bytes: {data.get('bytes_total', 0)}"
        )
        net.add_edge(src, dst, value=width, title=title, label=protocols)

    if physics:
        net.force_atlas_2based()
    else:
        net.toggle_physics(False)

    net.write_html(output_path, open_browser=False)
    return output_path
