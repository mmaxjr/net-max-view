"""Construção do grafo de topologia a partir de pacotes capturados."""
from __future__ import annotations

from typing import Iterable

import networkx as nx

from .capture import PacketInfo


def build_graph(packets: Iterable[PacketInfo]) -> nx.Graph:
    """Agrega pacotes em um grafo não-direcionado host-a-host.

    Cada nó é um endereço IP. Cada aresta acumula contagem de pacotes,
    total de bytes e o conjunto de protocolos observados entre os dois hosts.
    """
    graph = nx.Graph()

    for pkt in packets:
        for host in (pkt.src, pkt.dst):
            if host not in graph:
                graph.add_node(host, packets_sent=0, packets_received=0, bytes_total=0)

        graph.nodes[pkt.src]["packets_sent"] += 1
        graph.nodes[pkt.dst]["packets_received"] += 1
        graph.nodes[pkt.src]["bytes_total"] += pkt.length
        graph.nodes[pkt.dst]["bytes_total"] += pkt.length

        if graph.has_edge(pkt.src, pkt.dst):
            edge = graph.edges[pkt.src, pkt.dst]
            edge["packet_count"] += 1
            edge["bytes_total"] += pkt.length
            edge["protocols"].add(pkt.protocol)
        else:
            graph.add_edge(
                pkt.src,
                pkt.dst,
                packet_count=1,
                bytes_total=pkt.length,
                protocols={pkt.protocol},
            )

    return graph


def graph_summary(graph: nx.Graph) -> str:
    lines = [
        f"Hosts: {graph.number_of_nodes()}",
        f"Conexões: {graph.number_of_edges()}",
    ]
    top_hosts = sorted(
        graph.nodes(data=True),
        key=lambda item: item[1].get("bytes_total", 0),
        reverse=True,
    )[:5]
    if top_hosts:
        lines.append("Top hosts por tráfego:")
        for host, data in top_hosts:
            lines.append(f"  {host}: {data.get('bytes_total', 0)} bytes")
    return "\n".join(lines)
