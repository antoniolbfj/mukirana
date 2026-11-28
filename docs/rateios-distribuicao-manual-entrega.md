# Rateio com distribuição manual

Implementado, validado e publicado na versão 62 em produção e avaliação. A
autenticação do clasp foi restabelecida pelo usuário. Os 74 arquivos da versão
imutável foram baixados e comparados por bytes/SHA-256 com o commit 34a79b2.
Ver o registro de publicação. Não houve migração nem alteração financeira.

O formulário preserva o valor digitado para cada participante. O preenchimento
padrão é por valores, sem sugerir automaticamente metade para cada pessoa. Alterar
o total, adicionar/remover participantes ou editar outra parte não redistribui as
partes existentes. Participantes adicionados ficam com a parte em branco.

O resumo informa o total distribuído e quanto falta ou excede o total da despesa.
Por exemplo, para R$ 100, partes de R$ 70 e R$ 20 mostram que faltam R$ 10. Partes
de R$ 70 e R$ 40 mostram um excesso de R$ 10. A soma incorreta é impedida antes de
qualquer pedido de gravação. Cada participante selecionado mantém a exigência
vigente de uma parte positiva; permissões, aprovações e regras financeiras são
preservadas.

Percentuais também são independentes e devem somar 100%. A tela informa a
porcentagem pendente/excedente e o equivalente monetário. Com 100% distribuídos,
somente os centavos indivisíveis são ajustados de forma determinística, sem mudar
os percentuais digitados. O botão Igual distribui o total apenas quando acionado
expressamente; os valores resultantes continuam editáveis.

A atualização ocorre durante a digitação, sem recriar os campos ou perder o foco.
Isso também elimina a perda do primeiro clique para trocar Valores/Percentuais.
Rascunhos conservam a distribuição incompleta e a diferença a distribuir.
Lançamentos existentes abrem em Valores com as partes persistidas preservadas.

Somente Lancamentos_Novo_Client.html mudou no runtime. Os demais 73 arquivos,
controllers, cálculos de saldo, SQL e regras de aprovação/acerto são idênticos à
base v61. Foram executados 18 cenários em cada uma das nove combinações de
computador/tablet/smartphone e Claro/Escuro/Sépia: 162 verificações. O navegador usa
o template e os eventos reais, com dados fictícios em memória e captura dos
pedidos, sem gravação em banco. A sintaxe de sete bundles renderizados também
passou. Ver tests/rateios-v16-manual-browser.py e o registro de verificação.

A homologação de uso pelo usuário permanece separada da publicação.
