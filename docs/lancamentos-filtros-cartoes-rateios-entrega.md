# Lançamentos: cartão por portador e participante do rateio

Implementado, validado e publicado na v63 em produção e avaliação. Os 74 arquivos
da versão imutável foram baixados e conferidos por bytes/SHA-256 com o commit
e6f739d. Ver o registro de publicação. Não houve migração nem gravação financeira.

A base anterior reunia as compras na conta contábil da fatura e não oferecia
filtros para instrumento/portador nem participante do rateio. Compras autorizadas
do adicional, sem participação em rateio, também eram ocultadas na lista geral
e apareciam somente no contexto da fatura. A reprodução automatizada da v62
confirmou as três limitações.

O filtro **Conta / fatura** preserva o recorte pela conta contábil, inclusive todas
as contas registradas, contas vazias e Investimento. O novo **Cartão / portador**
seleciona o instrumento específico, distinguindo titular/adicional e portador
quando essa informação está autorizada. Selecionar um cartão usa a competência
persistida da fatura, com mês/histórico conforme Saldo anterior; sem esse filtro,
a lista geral conserva a data de ocorrência. Nenhuma compra é duplicada ou tem
sua competência reclassificada.

O novo **Rateado com** encontra receitas/despesas compartilhadas com a pessoa
selecionada, incluindo o responsável financeiro e as liquidações vinculadas.
Combina com natureza, conta/fatura, cartão, categoria, situação e modalidade.
Não rateados limpa o participante incompatível. As opções dependem dos movimentos
autorizados do recorte e dos demais filtros. Visões salvas preservam os novos
campos. Um novo cadastro aproveita o cartão físico selecionado quando o usuário
tem permissão de gravar nele.

O resultado da barra global segue os mesmos filtros da tabela. Filtrar por uma
pessoa não fraciona o valor de caixa do lançamento nem atribui à conta uma dívida
agregada. Na seção de Rateios, o participante também recorta os saldos por pessoa,
os acertos e as aprovações exibidos; as decisões integrais e os metadados internos
que evitam duplicidade permanecem preservados. Acertos seguem agregados por pessoa
no período, sem alocação automática por despesa/cartão.

O adicional consulta suas compras autorizadas na lista geral com identificação
explícita da fatura do titular e sem saída da própria conta. Isso não cria dívida,
nem nova despesa bancária, nem amplia o acesso às compras de outros cartões. A
participação pessoal em rateio aparece uma vez. As observações de consulta são
habilitadas somente para Lançamentos/contextos; o Painel mantém suas projeções
financeiras anteriores.

Validação: 41 regras sobre os DTOs/regras reais; 153 verificações em nove combinações
de dispositivo/tema, para titular e adicional, usando as views, store e barra global
reais com dados fictícios; 40 regressões de disponibilidade/totais; 18 da distribuição
manual no smartphone; sintaxe de sete bundles. As verificações cobrem competência,
histórico, privacidade, liquidação vinculada à fatura, filtros dependentes, visões
salvas, consulta sem caixa duplicado e preservação da distribuição manual.
Auditorias reais permanecem exclusivamente fora do Git.
