# Trabalho 04 — Controle de estoque

Atividade de Desenvolvimento de Sistemas do SENAI. O programa usa Python, Tkinter e um arquivo JSON para controlar os produtos de uma pequena empresa. Funciona offline.

## Como abrir

Com Python 3.8 ou superior e Tkinter instalados, abra o terminal na pasta `Controle_de_estoque` e execute:

```sh
python controle_estoque.py
```

No Windows, também funciona com `py controle_estoque.py`. Para conferir se o Tkinter está instalado, execute `python -m tkinter`.

## Usando o sistema

1. Em **Novo produto**, informe código, nome, quantidade inicial, estoque mínimo e preço unitário. O preço aceita vírgula ou ponto. Cada código identifica um único produto.
2. Selecione uma linha para **Alterar** nome, mínimo ou preço. Use **Entrada** e **Saída** para mudar o saldo, informando a quantidade e a data. Uma saída só é registrada se houver unidades suficientes.
3. Pesquise por parte do **Nome** ou pelo **Código** completo. Marque **Somente estoque baixo** para ver os produtos cuja quantidade é menor ou igual ao mínimo.
4. Abra **Histórico** para consultar cada movimentação e o saldo logo depois dela. Em **Relatório**, confira o total de unidades, o valor do estoque e quais produtos precisam de reposição.
5. Para remover o cadastro, selecione o produto e clique em **Excluir**. O histórico continua mostrando o nome e o código usados em cada movimentação.

### Exemplo para testar

Cadastre o produto **101 – Teclado USB** com 10 unidades, mínimo de 5 e preço de R$ 79,90. Registre uma saída de 5. O teclado deve aparecer na consulta de estoque baixo, pois chegou exatamente ao mínimo. Uma nova saída de 6 deve ser recusada. Registre uma entrada de 2 e abra o histórico para ver os saldos 5 e 7. Feche e abra o programa para conferir o saldo final.

## Arquivos

- `controle_estoque.py` contém as telas e os comandos dos botões.
- `estoque.py` contém as validações, o cálculo do saldo e a leitura e gravação em JSON.
- `estoque.json` é criado na pasta do programa ao salvar pela primeira vez. Guarda os produtos e as movimentações. O preço é armazenado em centavos inteiros para preservar o valor exato.

Cada operação é gravada primeiro em um arquivo temporário e depois substitui o JSON principal. Se o sistema avisar que outra janela mudou os dados, clique em **Atualizar** antes de repetir a operação. Se uma interrupção deixar um `estoque.json.tmp`, feche todas as janelas, faça uma cópia dos arquivos existentes e confira o temporário antes de removê-lo.
