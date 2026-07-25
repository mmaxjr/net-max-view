# net-max-view

Visualizador de topologia de rede: captura tráfego (ao vivo ou de um arquivo `.pcap`)
usando [pyshark](https://github.com/KimiNewt/pyshark), agrega os hosts e conexões em um
grafo com [networkx](https://networkx.org/) e gera uma visualização interativa em HTML
com [pyvis](https://pyvis.readthedocs.io/).

## Pré-requisitos

- Python 3.9+
- [Wireshark/tshark](https://www.wireshark.org/download.html) instalado (pyshark depende
  do `tshark` para capturar e decodificar pacotes). No Windows, marque a opção de instalar
  o TShark durante a instalação do Wireshark e garanta que ele esteja no `PATH`.
- Para captura ao vivo no Windows, rode o terminal como **Administrador**.

## Instalação

```bash
cd net-max-view
pip install -r requirements.txt
pip install -e .
```

## Uso

Captura ao vivo por 60 segundos em uma interface:

```bash
net-max-view --interface "Wi-Fi" --duration 60 --output topology.html --open
```

Analisar um arquivo `.pcap` já existente:

```bash
net-max-view --file captura.pcap --output topology.html --open
```

Filtrar apenas tráfego HTTPS:

```bash
net-max-view --interface "Ethernet" --filter "tcp port 443" --duration 30
```

## Opções principais

| Flag | Descrição |
|---|---|
| `-i, --interface` | Interface de rede para captura ao vivo |
| `-f, --file` | Arquivo `.pcap`/`.pcapng` para análise offline |
| `-d, --duration` | Duração da captura ao vivo (segundos) |
| `-c, --count` | Número máximo de pacotes |
| `-F, --filter` | Filtro BPF (ex: `tcp port 443`) |
| `-o, --output` | Caminho do HTML gerado (padrão: `topology.html`) |
| `--no-physics` | Desativa a simulação de física do grafo |
| `--open` | Abre o resultado automaticamente no navegador |

## Como funciona

1. `net_max_view/capture.py` itera pacotes via `pyshark.LiveCapture` ou `pyshark.FileCapture`
   e extrai IP de origem/destino, protocolo e tamanho.
2. `net_max_view/graph.py` agrega esses pacotes em um `networkx.Graph`: cada host é um nó,
   cada par de hosts que conversou é uma aresta (com contagem de pacotes, bytes e protocolos).
3. `net_max_view/visualize.py` renderiza o grafo com `pyvis`: tamanho do nó proporcional ao
   tráfego, espessura da aresta proporcional ao número de pacotes, tooltips com detalhes.

## Próximos passos sugeridos

- Colorir nós por tipo de host (gateway, DNS, local vs. externo).
- Resolver hostnames via DNS reverso para os IPs.
- Detectar e destacar possíveis port scans (muitos destinos/portas em pouco tempo).
