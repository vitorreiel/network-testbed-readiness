# P34 R2: custo de observar um contrato funcional

Protocolo registrado em 15/10/2026, antes da qualificação e da coleta. Questão exploratória motivada pela auditoria dos cronômetros históricos: quanto a organização das consultas altera o tempo para observar um contrato já satisfeito?

## Desenho

- Quatro fluxos: Containerlab, KNE, netlab com Containerlab e Clabernetes. VM 120 existente, cache e Kubernetes preparados, mesma imagem FRR e dois nós eBGP das coortes anteriores.
- Uma qualificação por fluxo, separada da campanha principal. Depois, doze blocos com os quatro fluxos em ordem cíclica, total de 48 recriações. Sem execução concorrente de laboratórios desta campanha.
- Após configurar e confirmar o contrato, comparar três chamadas remotas separadas com uma chamada agrupada. Mesmos comandos e ordem: sessão BGP, rota e três pings com origem na loopback. Alternar a ordem das duas modalidades por bloco. Cada fluxo terá seis pares em cada ordem.
- Cada modalidade usa `sh -c`. A separada repete o transporte Docker ou Kubernetes três vezes. A agrupada usa um único transporte e delimitadores de saída, executando os mesmos três comandos em sequência. Não é um snapshot atômico.
- Controle de transporte: três comandos `true` em chamadas separadas versus os mesmos três em uma chamada. Executado depois do contrato, na mesma ordem balanceada. Não subtrair esse controle dos resultados para fabricar um tempo de rede.
- Relógio monotônico no controlador dentro da VM, com duração de cada chamada, stdout, stderr, código de saída, ordem e fases preservadas. Registrar carga e memória antes/depois de cada recriação, identidade das imagens e versões. Não chamar esse registro pontual de monitoramento contínuo.

## Critérios e análise

Aceitar o contrato apenas com vizinho Established, rota via 10.34.0.2 e três respostas de três pings. Preservar falhas e timeouts com seu denominador. Par incompleto não recebe tempo imputado. Interromper diante de falha de limpeza para evitar contaminação do próximo bloco.

Relatar sucesso, mediana, intervalo observado e diferença pareada separado menos agrupado por fluxo e por ordem. As recriações são repetições técnicas em uma sessão, não amostras de instalações independentes. Não aplicar teste populacional nem corrigir retroativamente os tempos históricos. A duração medida é de observação depois da qualificação, não tempo de convergência ou de implantação.

## Segurança e reprodução

Usar apenas recursos com prefixo `p34-r2-observer` e recusar o início se já existirem. Limpar somente recursos criados por esta campanha. Preservar o cluster e laboratórios anteriores. Qualificação, campanha, manifestos, comandos e resultados ficam em diretórios separados. Não usar a máquina GPU.

O resultado poderá delimitar o custo do observador e tornar a comparação mais auditável. Não demonstrará nova lógica de detecção, fidelidade do plano de dados, custo de instalação ou vantagem geral de uma ferramenta.
