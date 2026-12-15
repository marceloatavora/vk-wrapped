# Execução por organização

Preencha os campos a partir dos resultados de leitura. Refaça o resumo para cada conta, sem herdar configurações da anterior. O modelo conversa com o MCP. O Python só processa o resumo e as mídias locais.

## Antes de escolher as cenas

- Informe moedas como lista de códigos ISO distintos. Confira por mês os totais de vendas novas e a receita, por moeda, com os filtros do VK. Um preço convertido idêntico ao preço estrangeiro com taxa 1 exige investigação. Não force a conciliação retirando transações sem base na definição da métrica.
- Se só houver BRL, use centavos. Se houver várias moedas, use centavos para o total convertido apenas quando a conversão estiver comprovada e marque conversao_validada como true. Sem validação, omita centavos e forneça receita_brl_centavos para o subtotal original em BRL, se verificável. Nesse caso, envie somente recordes financeiros com moeda igual a BRL e marcos calculados sobre esse mesmo subtotal. Sem BRL confiável, omita todos os valores financeiros de vendas. As contagens continuam considerando todas as moedas. Use financeiro igual a true em recordes de receita. Não misture as moedas do investimento em mídia.
- Quando existirem vendas de valor zero, envie vendas_zero e primeira_paga com a primeira venda nova aprovada de valor positivo, em hora local. Sem horário comprovado, omita a abertura de primeira venda. Não retire os registros gratuitos do total oficial se a definição do VK os inclui. Explique na nota.
- Para sequência, informe inicio_sequencia e fim_sequencia no formato AAAA-MM-DD, inclusivos. Informe rede_cliques com o nome da plataforma ou conjunto efetivamente medido. Se a unidade for publicações patrocinadas únicas, use posts_patrocinados em vez de criativos. Não conte anúncios repetidos como peças. Para um anúncio campeão de gancho, use min_impressoes com o corte real, quando aplicado. Sem mídia autorizada e reproduzível por 5 segundos, descarte o vídeo antes do plano.
- Se o MCP devolver somente mediana, grupo incompatível, recorte sem base ou ausência de taxa própria, omita a comparação. Não use a mediana como se fosse a taxa do cliente. Descreva limitações na entrega.

## Como calcular os marcos

Execute `python3 scripts/marcos.py 5000000000`, substituindo o argumento pelo total elegível em **centavos**. A saída é uma lista crescente em **reais**, com até quatro patamares a partir de R$ 500 mil. Em R$ 50 milhões retorna 5, 20, 40 e 50 milhões. De R$ 500 mil até antes de R$ 1 milhão, retorna apenas R$ 500 mil. De um a quatro milhões inteiros, prioriza os milhões completos. Abaixo do piso não há cena.

Escolha uma via, sem inserir manualmente cenas no roteiro.

1. Preferencialmente consulte o MCP em uma segunda leitura apenas para os alvos retornados. Use o mesmo conjunto reconciliado, ordenado pelo instante da venda, no fuso da operação. Agrupe valores de mesmo instante antes da soma acumulada. Para cada alvo em reais obtenha o primeiro horário em que o total em centavos alcançou ou ultrapassou 100 vezes o alvo. Use o padrão SQL abaixo adaptando a origem à consulta já verificada. Retorne apenas agregados. Envie os resultados no campo marcos, por exemplo `[{"reais":1000000,"quando":"2026-08-10T16:22:09"}]`.
2. Quando já dispuser da sequência financeira completa sem identificadores, envie serie, uma lista de objetos com quando em data e hora local e centavos incrementais por instante. O gerador ordena, reconcilia e encontra as passagens automaticamente. Não use somas diárias para deduzir horários.

```sql
WITH instantes AS (
 SELECT instante_local, SUM(valor_centavos) AS valor
 FROM base_reconciliada
 GROUP BY instante_local
), curva AS (
 SELECT instante_local, SUM(valor) OVER (ORDER BY instante_local) AS acumulado
 FROM instantes
), alvos(reais) AS (VALUES (5000000),(20000000),(40000000),(50000000))
SELECT reais, MIN(instante_local) AS quando
FROM curva JOIN alvos ON acumulado >= reais::bigint * 100
GROUP BY reais ORDER BY reais
```

Sem hora confirmada ou com lacunas, omita os marcos afetados. Se uma mesma venda cruzar mais de um patamar, entra só o maior daquele instante. As datas correspondem à janela analisada, sem alegar recordes históricos da empresa. Confira o roteiro antes de renderizar.
