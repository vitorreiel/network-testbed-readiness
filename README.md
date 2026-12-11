# Prontidão funcional e custo de observação de laboratórios de rede

Este artefato acompanha o estudo de prontidão funcional e custo de observação em Containerlab, KNE, netlab e Clabernetes. Reúne os resultados preservados das coortes e disponibiliza também o protocolo executável da avaliação de observação.

## Estrutura

- `prontidao-vm.json`, `prontidao-servidor.json`: medições de prontidão por bancada.
- `consultas-pareadas.json`: medidas dos dois modos de consulta após prontidão.
- `contratos-ebgp.json`: resultados do contrato funcional eBGP.
- `auditoria-ospf-e-tempos.json`: reanálise de tempos e contrato OSPF.
- [`artifacts/p34-execution-artifact.zip`](artifacts/p34-execution-artifact.zip): scripts, entradas, protocolo e registros da etapa de custo de observação.
- `SHA256SUMS`: hashes dos resultados e do pacote de execução.

## Selos considerados

Disponíveis e Funcionais para reanálise offline. Não reivindicamos Experimentos Reprodutíveis em instalação limpa independente: a repetição exige bancada isolada com versões e serviços preparados, além de revisão das instruções específicas por fluxo.

## Informações básicas e dependências

Os resultados foram obtidos em VM Linux e servidor físico com fluxos de rede preparados. A reanálise da campanha de observação usa Python 3.10 ou superior e biblioteca padrão; gráficos requerem Matplotlib. A execução requer Docker, Containerlab, `kubectl`, KNE, netlab, Kind com componentes de rede e Clabernetes. As versões observadas e limitações estão no protocolo incluído no ZIP. Binários e imagens de terceiros não são redistribuídos.

## Segurança

Os executores criam e removem topologias e workloads. Execute apenas em uma VM de laboratório descartável e isolada, sem contextos de produção, credenciais de nuvem ou workloads de terceiros. Os scripts verificam colisões de recursos e recusam reutilizar diretórios de saída existentes. Preserve as saídas anteriores. Caminhos locais de host foram removidos dos registros textuais; os resultados experimentais foram preservados.

## Instalação

Baixe e extraia o pacote em `artifacts/p34-execution-artifact.zip`. O README interno descreve dependências, parâmetros de ambiente e organização. Para validar a integridade dos arquivos na raiz do repositório:

```sh
shasum -a 256 -c SHA256SUMS
```

No Linux, `sha256sum -c SHA256SUMS` substitui `shasum`.

## Teste mínimo

Dentro da pasta `p34-observation/` extraída, execute:

```sh
python3 analyze.py
```

Esse comando reanalisa a coorte arquivada, sem criar containers ou acessar serviços. O resumo deve coincidir com `summary.json`.

## Experimentos

O arquivo incluído contém os executores da avaliação de custo de observação, topologias, comandos funcionais e dados de referência. Siga o README e o protocolo internos para qualificar a bancada e executar em diretório vazio. Uma reprodução nova deve usar diretório separado e não substituir os resultados arquivados. O pacote não oferece um comando único para reconstruir todas as campanhas históricas; essas etapas têm dependências e preparação próprias descritas no artefato local.

## Licença

Os dados agregados e a documentação da raiz seguem CC BY 4.0. O pacote de execução inclui seu aviso MIT para código e documentação próprios. Ferramentas, imagens e dependências de terceiros mantêm suas licenças originais.
