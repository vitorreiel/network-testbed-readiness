# Qualificação e decisões de implementação

## Primeira tentativa

Três recriações foram tentadas. Containerlab e KNE chegaram ao contrato da rotina de configuração, mas o novo parser esperava `ipv4Unicast.peers`. A saída de `show bgp ipv4 unicast summary json` desta imagem usa `peers` na raiz. O registro `contract_ok=false` dessas tentativas não demonstra falha de BGP. As saídas originais permitem reextrair a sessão.

O netlab rejeitou o nome de 19 caracteres antes de criar os nós, pois aceita até 16. A chamada de limpeza também terminou com erro e o executor parou, como previsto. O Clabernetes não foi tentado nessa primeira qualificação.

## Correções e segunda tentativa

O parser passou a aceitar as duas estruturas JSON. O nome do laboratório netlab passou a `p34r2netlab`, com os nomes de contêiner correspondentes. Os arquivos anteriores ficam em `history/qualification1/`. O desenho, os comandos funcionais e os critérios de aceitação não mudaram.

Na segunda qualificação, os quatro fluxos passaram nas duas modalidades de consulta e na limpeza. Somente depois desse resultado foi iniciado `main`. Os sete registros de qualificação não integram as 48 recriações principais.

## Limite do contraste

O fator manipulado é a organização de três comandos em três invocações ou em uma. Isso muda também a quantidade de clientes e shells iniciados. A diferença não identifica apenas o transporte e não mede latência de pacote. O controle com `true` serve para descrever esse caminho de invocação, sem subtração ou decomposição causal adicional.
