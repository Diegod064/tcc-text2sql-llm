# Conferência manual da classificação automática de erros (40 casos)

Fonte: `amostra_erros_40.json` (regra vigente de `harness/tipos_erro.py`; semente `20261126`; 8 casos por rótulo). Avaliação baseada no SQL gerado, no gabarito da camada e na mensagem de erro do Databricks.

Abreviações: Dialeto = Erro de dialeto; Esquema = Erro de esquema; Lógica = Erro de lógica; Resultado diferente; Malformado = SQL ausente ou malformado.

## 1. Tabela caso a caso

| id | modelo | pergunta | contexto | rótulo automático | causa real | rótulo correto | certo/errado |
|---|---|---|---|---|---|---|---|
| E-01 | gemma4:e4b | P08 | modelada_sem_doc | Dialeto | usou `STRFTIME('%Y', order_date)` do SQLite | Dialeto | CERTO |
| E-02 | gemma4:e4b | P13 | modelada_sem_doc | Dialeto | usou `STRFTIME('%Y', order_date)` do SQLite | Dialeto | CERTO |
| E-03 | qwen3.5:4b | P05 | bruta_com_doc | Dialeto | chamou `extract_year(from_date)`, função inventada que não existe em nenhum banco (e ainda ligou `sales_order_detail_id` a `special_offer_product_id`); `UNRESOLVED_ROUTINE` é genérico | Malformado | ERRADO: não há marca de outro dialeto, é função inventada (caso de fronteira, ver seção 3) |
| E-04 | qwen3.5:4b | P13 | bruta_com_doc | Dialeto | apelidos entre aspas duplas (`AS "Cidade"`) | Dialeto | CERTO |
| E-05 | qwen3.5:35b-a3b | P04 | bruta_com_doc | Dialeto | `INTERVAL n.n DAY` (intervalo com expressão, estilo MySQL/PostgreSQL) causa o erro de sintaxe; também há `DATEPART(WEEKDAY, ...)` (T-SQL) e SQL longo, com comentários e CTEs que se contradizem | Dialeto | CERTO |
| E-06 | qwen3.5:35b-a3b | P12 | modelada_sem_doc | Dialeto | chamou `STRCAT(...)`, função que não existe no Databricks nem nos dialetos citados (o certo seria `CONCAT`); junção absurda com `dim_dates` | Malformado | ERRADO: função inventada sem marca de outro dialeto (fronteira, ver seção 3) |
| E-07 | gemma4:26b | P04 | bruta_sem_doc | Dialeto | `DATEPART(dayofweek, ...)` do T-SQL; o Databricks lê `dayofweek` como coluna | Dialeto | CERTO (caso previsto na definição) |
| E-08 | gemma4:26b | P04 | bruta_com_doc | Dialeto | `DATEPART(dayofweek, ...)` do T-SQL | Dialeto | CERTO |
| E-09 | gemma4:e4b | P23 | modelada_com_doc | Esquema | selecionou `t1.business_entity_id` na fato, coluna que não existe lá (está em `dim_sales_person`) | Esquema | CERTO |
| E-10 | qwen3.5:35b-a3b | P21 | bruta_com_doc | Esquema | usou o alias `s` (e `s.business_entity_id`) sem nunca declará-lo no FROM | Esquema | CERTO |
| E-11 | qwen3.5:4b | P15 | bruta_com_doc | Esquema | pediu `p.product_category_name` em `stg_product`; a categoria está só em `stg_product_category` | Esquema | CERTO |
| E-12 | qwen3.5:35b-a3b | P09 | modelada_com_doc | Esquema | filtrou `year_number` em `fct_sales_orders`, que não tem essa coluna (exigiria `dim_dates` ou `year(order_date)`) | Esquema | CERTO |
| E-13 | qwen3.5:4b | P17 | bruta_com_doc | Esquema | usou `soh.store_id` em `stg_sales_order_header`; `store_id` está em `stg_customer` | Esquema | CERTO |
| E-14 | gemma4:e4b | P08 | bruta_com_doc | Esquema | usou `stcr.name` em `stg_sales_territory`; a coluna é `territory_name` (e o país deveria vir de `stg_country_region`) | Esquema | CERTO |
| E-15 | gemma4:26b | P21 | bruta_com_doc | Esquema | usou `oh.vendor_id` no cabeçalho de venda e partiu de `stg_vendor` (fornecedor) em vez de vendedor | Esquema | CERTO |
| E-16 | gemma4:26b | P23 | modelada_com_doc | Esquema | no SELECT externo usou `p.subcategory_name`, mas o alias `p` só existe dentro da subconsulta; a coluna existe em `dim_product`, só está fora de escopo | Esquema | CERTO (fronteira: é erro de escopo de alias; nenhum outro rótulo cabe melhor) |
| E-17 | gemma4:e4b | P05 | bruta_com_doc | Lógica | subconsulta escalar correlacionada dentro do `ON` do JOIN (`UNSUPPORTED_CORRELATED_SCALAR_SUBQUERY`) | Lógica | CERTO |
| E-18 | gemma4:26b | P18 | modelada_sem_doc | Lógica | filtrou `person_type_description = 'Individual'`; o valor correto é `'Individual (retail) customer'`; conjunto vazio e divisão por zero | Lógica | CERTO (divisão por zero conta como lógica) |
| E-19 | qwen3.5:4b | P11 | modelada_sem_doc | Lógica | `GROUP BY 1` aponta para `SUM(freight)` (agregado) | Lógica | CERTO |
| E-20 | qwen3.5:4b | P10 | modelada_com_doc | Lógica | `gross_amount` e `net_amount` sem agregar, com GROUP BY por subcategoria (`MISSING_AGGREGATION`) | Lógica | CERTO |
| E-21 | gemma4:26b | P23 | modelada_sem_doc | Lógica | `QUALIFY ROW_NUMBER() OVER (... ORDER BY SUM(...))` sobre agregado de colunas fora do GROUP BY | Lógica | CERTO |
| E-22 | gemini-3.5-flash-lite | P18 | modelada_sem_doc | Lógica | mesmo filtro `'Individual'` errado, conjunto vazio e divisão por zero | Lógica | CERTO |
| E-23 | gemma4:e4b | P14 | modelada_sem_doc | Lógica | subconsulta com `year_number`, que não existe em `fct_sales_order_lines`; o Databricks resolveu a coluna como correlação com `dim_dates` e recusou a subconsulta correlacionada | Lógica | CERTO pela mensagem (subconsulta não suportada); a raiz é de esquema (coluna inexistente na fato) |
| E-24 | qwen3.5:35b-a3b | P05 | modelada_sem_doc | Lógica | `CAST(d.full_date AS STRING)` no SELECT sem estar no GROUP BY (`MISSING_AGGREGATION`) | Lógica | CERTO |
| E-25 | gemma4:e4b | P17 | modelada_sem_doc | Resultado diferente | `COUNT(store_id)` sem DISTINCT conta pedidos, não lojas; e o `NOT IN` sem filtrar `store_id IS NOT NULL` na subconsulta (há NULL de clientes pessoa física) zera o resultado | Resultado diferente | CERTO; erro real |
| E-26 | qwen3.5:4b | P18 | bruta_com_doc | Resultado diferente | lógica sem relação com recompra: razão de `sub_total` com data `>= 2025-06-30`, junção de `customer_id` com `business_entity_id`, EXISTS que se repete sobre o mesmo pedido | Resultado diferente | CERTO; erro real |
| E-27 | gemini-3.6-flash | P19 | bruta_sem_doc | Resultado diferente | usou `person_id IS NOT NULL` como pessoa física; isso inclui contatos de loja (o correto é `store_id IS NULL`) | Resultado diferente | CERTO; erro real (4 linhas, valores inflados) |
| E-28 | qwen3.5:35b-a3b | P15 | bruta_sem_doc | Resultado diferente | juntou `soh.ship_to_address_id = sp.state_province_id` (endereço com estado), sem passar por `stg_address` | Resultado diferente | CERTO; erro real |
| E-29 | qwen3.5:4b | P23 | bruta_sem_doc | Resultado diferente | não filtra a categoria Components; só soma bruto quando `special_offer_id IS NULL`; usa MAX por grupo em vez de uma linha por vendedor (528 linhas) | Resultado diferente | CERTO; erro real |
| E-30 | gemma4:26b | P17 | bruta_com_doc | Resultado diferente | conta `customer_id` (clientes) em vez de lojas distintas; sem junção com `stg_customer` e sem `store_id` | Resultado diferente | CERTO; erro real |
| E-31 | qwen3.5:35b-a3b | P20 | bruta_com_doc | Resultado diferente | pessoa física definida por `person_id IS NOT NULL` (inclui contatos de loja), com JOIN de `stg_person` sem condição de ligação; a razão sai de uma base diferente da do gabarito | Resultado diferente | CERTO; erro real |
| E-32 | gemma4:26b | P22 | bruta_com_doc | Resultado diferente | juntou `stg_vendor` (fornecedor de compras) com `sales_person_id`; nenhum vendedor de vendas é fornecedor, daí 0 linhas | Resultado diferente | CERTO; erro real |
| E-33 | qwen3.5:4b | P23 | bruta_sem_doc | Malformado | chamada de método inventada `sod.year(sod.order_date)` | Malformado | CERTO |
| E-34 | qwen3.5:4b | P24 | bruta_com_doc | Malformado | dois `WHERE` seguidos e comentários soltos no meio da consulta | Malformado | CERTO |
| E-35 | qwen3.5:35b-a3b | P22 | modelada_com_doc | Malformado | alias `f.so` e `f.sp.sales_person_id` (nomes com ponto) | Malformado | CERTO |
| E-36 | qwen3.5:35b-a3b | P17 | bruta_com_doc | Malformado | duas consultas coladas (a primeira incompleta, sem `GROUP BY` fechado) e, além disso, trata `vendor` (compras) como loja | Malformado | CERTO |
| E-37 | gemma4:e4b | P12 | bruta_sem_doc | Malformado | parêntese a mais em `ROUND(... , 2))` | Malformado | CERTO |
| E-38 | gemma4:26b | P23 | bruta_com_doc | Malformado | `QUALIFY` colocado depois de `ORDER BY` (posição inválida); a consulta também parte de compras/fornecedor, não de vendas | Malformado | CERTO |
| E-39 | gemini-3.5-flash-lite | P01 | bruta_com_doc | Malformado | alias com espaço: `AS valor_ liquido` | Malformado | CERTO |
| E-40 | gemma4:26b | P23 | modelada_com_doc | Malformado | `QUALIFY` depois de `ORDER BY` (mesmo defeito do E-38; `PARSE_SYNTAX_ERROR` em `QUALIFY`) | Malformado | CERTO |

## 2. Resumo

| rótulo automático | certos (de 8) | errados |
|---|---|---|
| Erro de dialeto | 6 | 2 (E-03, E-06; deveriam ser Malformado) |
| Erro de esquema | 8 | 0 |
| Erro de lógica | 8 | 0 |
| Resultado diferente | 8 | 0 |
| SQL ausente ou malformado | 8 | 0 |
| **Total** | **38 de 40 (95%)** | 2 |

Casos certos, mas de fronteira: E-16 (alias fora de escopo, rotulado Esquema), E-23 (raiz de esquema, mensagem de subconsulta, rotulado Lógica) e E-05 (SQL confuso, mas com marcas MySQL e T-SQL).

## 3. Observações sobre casos de fronteira

1. **Funções inventadas classificadas como Dialeto (`E-03`, `E-06`):** Os dois casos discordantes decorrem de `UNRESOLVED_ROUTINE` para funções inexistentes em qualquer dialeto (`extract_year` e `STRCAT`), classificadas como Dialeto pela regra vigente de `harness/tipos_erro.py`.
2. **Concentração na pergunta P23:** Sete dos 40 casos sorteados pertencem à `P23` (`E-09`, `16`, `21`, `29`, `33`, `38`, `40`), refletindo a frequência de falhas envolvendo `QUALIFY` e `ROW_NUMBER` com agregação.
3. **Filtro de pessoa física:** Em `E-18` e `E-22`, o valor inexistente `'Individual'` esvazia o conjunto e leva à divisão por zero (classificada como Lógica pela definição). Em `E-27` e `E-31`, `person_id IS NOT NULL` inclui contatos de loja e gera Resultado diferente.
4. **Coluna inexistente resolvida como correlação (`E-23`):** Quando uma coluna inexistente na tabela interna coincide com coluna da tabela externa, o Databricks reporta subconsulta correlacionada não suportada (classificada como Lógica pela mensagem, embora a causa-raiz seja de esquema).
5. **Posição de `QUALIFY` (`E-38`, `E-40`):** `QUALIFY` após `ORDER BY` é erro de posição de cláusula (Malformado), não de dialeto.

## 4. Possíveis falsos negativos do corretor (Resultado diferente)

Nenhum. Nos 8 casos de Resultado diferente o erro do modelo é real e não há SQL equivalente ao gabarito:

- E-25, E-30: contam pedidos ou clientes em vez de lojas distintas; E-25 ainda tem armadilha de NULL no `NOT IN`.
- E-26: cálculo sem relação com recompra de clientes.
- E-27, E-31: `person_id IS NOT NULL` não equivale a pessoa física (inclui contatos de loja), então os números diferem.
- E-28: junção errada entre endereço e estado.
- E-29: sem filtro de categoria, com MAX em vez de um por vendedor.
- E-32: `stg_vendor` é fornecedor, não vendedor; retorna 0 linhas.
