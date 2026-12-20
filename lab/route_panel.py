"""Percursos complementares fixos. Critérios e limites em ROTAS_ADICIONAIS.md."""

# O deslocamento em horas indica o início da janela de chuva em cada ponto.
# Não reordenar o painel a cada rodada pela disponibilidade nem pelo desfecho.
EXPANDED = (
    # Norte
    ("Araguaína → Araguatins", (("CM9481", 0), ("IN81821", 3))),
    ("Altamira → Pacajá", (("CM9080", 0), ("IN81742", 4))),
    ("Feijó → Cruzeiro do Sul", (("CM17602", 0), ("CM17595", 5))),
    ("Porto Velho → Guajará-Mirim", (("CM3151", 0), ("CM17352", 5))),
    # Nordeste
    ("Teresina → Caxias", (("CM8066", 0), ("IN81792", 2))),
    ("Camaragibe → Tibau do Sul", (("CM2997", 0), ("CM19735", 4))),
    ("Petrolina → Crato", (("CM8213", 0), ("CM3592", 5))),
    # Centro-Oeste
    ("Campo Verde → Chapada dos Guimarães", (("IN86707", 0), ("CM7889", 2))),
    ("Campo Grande → Dourados", (("IN86810", 0), ("CM7919", 4))),
    # Sudeste
    ("Belo Horizonte → São João del-Rei", (("CM3064", 0), ("IN86849", 3))),
    ("Itapira → Santos", (("IN86869", 0), ("CM3886", 4))),
    # Sul
    ("Itajaí → Florianópolis", (("IN86948", 0), ("CM6291", 2))),
    ("Santo Augusto → Passo Fundo", (("IN86952", 0), ("IN86963", 3))),
    ("Caxias do Sul → São Joaquim", (("CM17784", 0), ("IN86969", 4))),
)
