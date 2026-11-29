# Cartões próprios, data e edição na célula

Implementado, validado e publicado em produção/avaliação na **v66**. Os 74 fontes
são idênticos por bytes/SHA-256 ao commit `eb37175`, conferidos por clone
independente da versão imutável. Ver [publicação](cartoes-edicao-inline-publicacao.json)
e [verificação](cartoes-edicao-inline-verificacao-v66.json). Migração
`20261129003757_cartoes_v19_own_scope_month` aplicada à base vigente, sem alterar
os registros existentes e preservando ACL, SECURITY INVOKER e search_path.

## Cartões

O titular consulta o conjunto titular/adicionais. O adicional consulta somente os
cartões associados ao próprio usuário, inclusive histórico de cartão inativo.
Ter cadastrado uma compra ou recorrência em cartão alheio não concede consulta
a esse cartão. A restrição é feita no banco, em grupos acessíveis, lançamentos,
contagem de cartões, detalhe e previsão; os totais, snapshots e ocorrências seguem
a mesma regra. Pagamentos e limites globais continuam privados do titular.
A permissão de o adicional pagar usando contas acessíveis foi preservada.

O filtro global permanece soberano. Sem Saldo anterior, o valor é o da competência
selecionada. Com Saldo anterior, o rótulo explicita o acumulado e uma informação
separada mostra as compras do mês selecionado, no mesmo escopo autorizado.
Não apresentar o acumulado como se fosse apenas uma fatura mensal.

## Datas

O campo visível aceita digitação DD/MM/AAAA, oito dígitos ou ISO; a exibição é
DD/MM/AAAA e a gravação continua ISO. O calendário nativo fica acessível ao lado,
inclusive em iframe, sem depender de showPicker entre origens. O mesmo componente
atende cadastro, edição completa, célula e acertos operados em Lançamentos.
Datas inexistentes, dias/meses zero, datas incompletas e anos fora do intervalo
são rejeitados sem envio; anos bissextos são validados. O servidor preserva sua
validação independente. Datas futuras mantêm a regra de lançamento pendente.

## Edição rápida

Duplo clique substitui somente o conteúdo da célula pelo campo correspondente.
Enter/F2 no campo oferece o mesmo acesso pelo teclado. Clique simples não abre
painel; o botão Editar ao final da linha abre diretamente o formulário completo.
Durante a edição, os ícones ao final da mesma linha permitem salvar, cancelar,
excluir com confirmação e abrir edição completa. Participações somente consultáveis
mantêm as permissões e a categoria pessoal; não ganham gravação de dados alheios.

Enter salva, Esc cancela e o foco retorna ao campo após salvar. Falhas de validação
ou concorrência preservam a digitação. Trocar de operação exige salvar/cancelar;
não abrir outro editor com um campo pendente. Categoria pessoal continua isolada,
conjuntos alteram apenas a ocorrência e os rateios preservam aprovações e soma exata.
Excluir usa a rotina existente, com confirmação e alcance do conjunto. Há layouts
próprios para tabela e smartphone, nos três temas.

## Verificação

Validação: 48 verificações de integração, 162 de edição na célula/data e 90 de
Cartões nos nove pares dispositivo/tema; regressões de Rateios (63), filtros (41),
disponibilidade (19), totais (21), centavos de parcelas (207) e parte zero no
smartphone escuro (16), além do gateway de Cartões e oito bundles de sintaxe.
Testes locais usam PostgreSQL e DTOs fictícios. O teste de integração confere
compras próprias criadas por outra pessoa, compras/recorrências alheias criadas
pelo adicional, grupo privado, histórico, previsão, centavos e permissões. A
interface cobre teclado, clique/duplo clique, data/calendário, validação, concorrência,
confirmação de exclusão e edição completa, nos três dispositivos/temas. O seletor
da regressão de parte zero foi ajustado para o novo botão direto, sem alterar a regra.

Ver os registros de verificação e publicação para evidências e versão definitiva.
Homologação autenticada de uso permanece separada. Auditorias reais ficam privadas.
