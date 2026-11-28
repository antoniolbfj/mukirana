# Rateio com parte zero

Implementado, validado e publicado em produção e avaliação na **versão 65**,
com 74 fontes idênticas por bytes/SHA-256 ao commit `c14f1c3`, conferidas por
clone independente da versão imutável. A migração
20261128020254_rateios_v18_zero_participation foi aplicada na base vigente.
Nenhum registro financeiro existente foi alterado. Ver [publicação](rateios-zero-publicacao.json)
e [verificações](rateios-zero-verificacao-v65.json). Homologação de uso pendente.

Uma pessoa pode pagar toda a despesa sem assumir parte do consumo. Exemplo
fictício: Pessoa A paga R$ 100 para Pessoa B. O rateio é A = R$ 0 / 0% e
B = R$ 100 / 100%. A saída bancária permanece uma despesa única de A; o rateio
gera direito de receber R$ 100 para A e obrigação de pagar R$ 100 para B. O consumo
por categoria é zero para A e R$ 100 para B. Os acertos parciais/totais abatem o
mesmo saldo uma vez; o aceite mantém a mesma liquidação.

A tela aceita zero em Valores e Percentuais. O zero informado é preservado na
edição, na troca de unidade e nos rascunhos. Campo em branco continua pendente:
a aplicação não o transforma silenciosamente em zero. A soma deve fechar o total
positivo da despesa, e os percentuais devem fechar 100%. Valores negativos,
malformados, total zero e divisões incompletas/excedentes continuam bloqueados.
A distribuição manual não recalcula as partes alheias; Igual continua explícito.

A validação foi ajustada também no servidor e na função de gravação do banco.
Persistem ao menos dois participantes distintos, presença do autor, contatos
permitidos, controle das contas/cartões, aprovações e proteção de acertos existentes.
A aprovação de uma participação integralmente zero não exige categoria de um custo
inexistente; se uma categoria for fornecida, seu acesso continua validado. Partes
positivas mantêm a classificação obrigatória.

Parcelamentos conservam a soma de cada parcela e o total de cada pessoa, permitindo
parte zero sem atribuir um centavo artificial a quem não assume custo. Recorrências
preservam a mesma divisão em cada ocorrência. Uma compra autorizada do adicional
com parte própria zero continua visível como consulta, sem nova saída financeira.

A migração altera somente três trechos das funções de gravação/aprovação existentes.
Ela verifica as definições esperadas, compara hashes integrais das tabelas financeiras
na mesma transação e preserva ACL, SECURITY INVOKER e search_path vazio. Após aplicar,
as definições remotas foram comparadas com as alterações pretendidas e os advisors
mantiveram a mesma situação anterior. Não há ampliação de permissões nem conversão
automática de históricos.

Validação: 66 verificações de integração Apps Script/PostgreSQL fictício; 144 de
interface nas nove combinações de dispositivo/tema; regressões de Rateios (63),
filtros (41), disponibilidade (19), totais (21) e distribuição manual (18). Os testes
cobrem aprovação, caixa/consumo, parcelas, recorrências, centavos, IDs estáveis,
liquidação sem duplicidade e rejeição de partes negativas/inválidas/não autorizadas.
Outras 207 comparações com um oráculo racional independente confirmam centavos
exatos até o limite monetário aceito. O servidor usa aritmética inteira segura
compatível com o runtime do Apps Script, sem produtos fora do limite exato.
A candidata v64 conserva os fontes da v63 e não foi promovida.
A verificação legada consulta explicitamente o histórico ao procurar um lançamento
de outro mês, tornando a regressão independente do mês corrente.

Os registros de publicação distinguem versão imutável, implantações e homologação.
Auditorias financeiras reais permanecem fora do Git.
