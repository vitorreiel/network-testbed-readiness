# P34 — prontidão funcional e custo de observação

Este pacote complementa os resultados publicados no repositório com o protocolo executável da avaliação de custo de observação. A campanha compara consultas separadas e agrupadas após recriar fluxos funcionais em Containerlab, KNE, netlab e Clabernetes. O conjunto de resultados agregado permanece nos arquivos JSON da raiz do repositório; este pacote contém o roteiro executável, as entradas e a coorte arquivada desta etapa.

## Estrutura

- `run.py`: executor parametrizado da campanha de observação.
- `analyze.py`: reextração e resumo dos registros arquivados.
- `plot.py`: geração da figura a partir do resumo.
- `inputs/`: topologias e comandos do contrato.
- `data/main/`: registros JSON da campanha e manifesto de integridade.
- `PROTOCOLO.md`, `QUALIFICACAO.md`: desenho, qualificações e limites.

## Selos considerados

Disponíveis e Funcionais para reanálise offline. Não reivindicamos Experimentos Reprodutíveis: a execução exige uma bancada Linux isolada, versões compatíveis das ferramentas e um cluster preparado, e não foi validada em instalação limpa independente.

## Informações básicas e dependências

A coorte publicada foi executada em uma VM Linux com quatro fluxos de rede preparados e imagem FRR 10.4.1. Para reanálise, use Python 3.10 ou superior; `analyze.py` usa apenas a biblioteca padrão. `plot.py` requer Matplotlib. A execução nova requer Docker, Containerlab, `kubectl`, KNE, netlab, Kind com os componentes necessários ao KNE e Clabernetes, além da imagem FRR registrada no protocolo. As versões exatas e seus limites estão descritos em `PROTOCOLO.md` e nos registros. Binários e imagens de terceiros não são redistribuídos.

## Segurança

Os roteiros criam e removem topologias e workloads de rede. Execute somente em VM/laboratório descartável e isolado, sem contexto Kubernetes de produção, credenciais de nuvem ou workloads de terceiros. Os executores verificam colisões e recusam diretórios de saída existentes; preserve os dados anteriores. O pacote não contém credenciais. Caminhos locais do host nos registros textuais foram substituídos por um marcador de anonimização; resultados, tempos e códigos de saída foram preservados.

## Instalação e teste mínimo

A partir de `experimentos/custo-observacao/`, confira a versão do Python. Para reanalisar a coorte incluída:

```sh
python3 analyze.py
```

O resumo resultante deve coincidir com `summary.json`. A reanálise não inicia containers nem acessa a rede.

## Experimentos

Para uma nova execução isolada, prepare antes as ferramentas e os clusters descritos no protocolo. Configure `P34_KNE_BIN` e `P34_NETLAB_BIN_DIR` quando os executáveis não estiverem no `PATH`. Os resultados novos vão para um diretório separado (`new_runs/` por padrão); não substitua a coorte publicada. Execute a qualificação e, após sua revisão, a campanha principal:

```sh
P34_OUTPUT_ROOT=/tmp/p34-run python3 run.py qualification2
P34_OUTPUT_ROOT=/tmp/p34-run python3 run.py main
P34_DATA_DIR=/tmp/p34-run/main python3 analyze.py
```

Cada fase contém 48 tentativas planejadas, em topologias controladas. A campanha principal demora conforme a disponibilidade da VM e dos orquestradores; reserve CPU, memória e espaço para imagens antes de executá-la. O agrupamento reduz o número de chamadas, mas não produz uma leitura atômica. As medições são de uma bancada e não representam um benchmark geral de plataformas.

## Licença

O código e a documentação do pacote seguem MIT, conforme `LICENSE` do repositório. Os resultados agregados já publicados mantêm CC BY 4.0 conforme o aviso da raiz. Ferramentas, imagens e dependências mantêm suas licenças próprias.
