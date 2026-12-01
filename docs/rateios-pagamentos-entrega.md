# Pagamentos sucessivos de rateio

Implementado, validado e publicado em produção/avaliação na **v67**, com 74 fontes
idênticas por bytes/SHA-256 ao commit `6093b05`, conferidas por clone independente.
Ver [publicação](rateios-pagamentos-publicacao.json) e
[verificação](rateios-pagamentos-verificacao-v67.json). Migração
`20261201135409_rateios_v20_multiple_payments` aplicada à base vigente sem
reescrever registros financeiros. Homologação de uso pendente.

O botão **Novo pagamento** fica disponível por pessoa, mesmo havendo uma ponta
antiga a completar, saldo zerado ou crédito. Abre um acerto novo, com valor
positivo editável e data atual editável. A sugestão considera o saldo do recorte;
o pagamento pode ser parcial, integral ou excedente, que gera crédito. Pagamentos
reais distintos podem ter o mesmo valor/data. Não há limite de quantidade nem
consumo automático de um acerto antigo para registrar um pagamento novo.

Cada pagamento reduz o saldo uma vez. Confirmar o recebimento vincula a outra
ponta ao mesmo ID, sem repetir o abatimento. Reenvio após perda de resposta usa
a mesma operação e não cria outro lançamento. As fórmulas de leitura existentes
continuam compondo partes e acertos ativos por mês ou histórico, seguindo o filtro
global e as datas persistidas. Não há alocação de pagamentos despesa por despesa.

As pendências antigas ficam em uma seção própria, com valor, data, indicação de
fora do período e ação **Completar este pagamento**. Esse formulário identifica
o acerto anterior e conserva seu valor vinculado ao recebimento original. O botão
novo nunca é substituído pela confirmação de uma pendência. O fluxo de confirmação
do credor continua priorizando o mesmo acerto para impedir receita duplicada.

A intenção explícita de novo pagamento é enviada como booleano `newPayment`,
validado no controller e no banco. Somente `settle`, lado pagador e ID novo podem
usar a intenção. Nesse caminho, o banco aceita pagamento de mesmo valor de uma
pendência e não impõe teto pelo saldo da dívida. Recebimentos avulsos e clientes
antigos preservam as proteções de duplicidade. Permissões das contas, datas,
centavos positivos, versão, replay e confirmação por ID permanecem vigentes.

A migração altera três trechos de uma função existente, comparados por definição
após aplicar. Verifica hashes integrais das tabelas financeiras na mesma transação
e preserva ACL, SECURITY INVOKER e search_path. Advisors de segurança mantiveram
a situação anterior. Não cria pagamentos reais nem completa pendências históricas.

Verificação: 78 casos de integração PostgreSQL/Apps Script fictícios; 108 de
interface nas nove combinações de computador/tablet/smartphone e Claro/Escuro/Sépia;
regressões de Rateios (63), filtros (41), disponível (19) e totais (21); oito bundles
com 14 scripts aprovados. Os cenários incluem seis pagamentos sucessivos, valores
e datas iguais, quitação/excedente, confirmação sem novo abatimento, mês/histórico,
saída existente, concorrência/replay, permissão e erro após gravação antes da resposta.

Ver os registros de verificação e publicação para a versão definitiva. Homologação
autenticada de uso fica separada da publicação. Auditorias reais permanecem privadas.
