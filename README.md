<p align="center"><img src="assets/logo_horizontal.png" alt="Clínica Julhy" width="420"></p>

# Clínica Julhy

Projeto da disciplina **Estrutura de Dados** (Fatec Rio Claro) — tema: clínica veterinária.
Aplicativo desktop em Python que gerencia o ciclo completo de um atendimento: chegada do
animal, espera por um consultório, diagnóstico, medicamentos e procedimentos, alta,
fechamento do prontuário e pagamento.

O nome e o logotipo homenageiam a Julhy, a cachorrinha do autor.

Autor: Fernando José Manesco

## Como executar

Requisito: Python 3.10 ou mais novo. Não há dependências externas — a interface usa
Tkinter e o banco usa SQLite, ambos da biblioteca padrão.

```
python main.py            # abre o aplicativo (no Windows, também: iniciar.bat)
python simulacao.py       # simulação de um atendimento completo, no terminal
python -m unittest discover -s testes     # 33 testes automatizados
```

Na primeira execução o sistema cria `dados/clinica.db` com dados de exemplo (tutores,
animais e estoque, incluindo um lote vencido e um produto abaixo do mínimo). Para voltar
ao estado inicial, feche o programa e apague esse arquivo.

## Como usar o app

![Tela inicial](docs/telas/inicio.png)

O menu lateral segue a ordem do atendimento. Um atendimento completo passa por estas telas:

| Passo | Tela | O que fazer |
|---|---|---|
| Cadastro | **Tutores e animais** | Cadastre o tutor (nome, CPF, telefone), selecione-o e cadastre os animais. A busca aceita o CPF sozinho ou o CPF com o nome do animal. |
| 1. Chegada | **Atendimento** | Escolha tutor e animal, escreva a queixa, marque "Emergência" se for o caso e clique em "Registrar chegada". O animal entra na fila correspondente. |
| 2. Chamada | **Atendimento** | "Chamar próximo animal e abrir prontuário" ocupa um consultório livre e abre o prontuário, já com a consulta incluída. |
| 3. Diagnóstico | **Prontuários**, aba Diagnóstico | Selecione um item da árvore e clique em "Marcar como Alterado". Os sistemas acima dele também ficam marcados. |
| 4. Itens | **Prontuários**, aba Medicamentos e procedimentos | Inclua medicamentos (a baixa no estoque é imediata, pelo lote mais antigo) e procedimentos. É possível remover um item ou desfazer a última inclusão. |
| 5. Alta e pagamento | **Prontuários** | "Dar alta ao animal" libera o consultório e mostra quem é o próximo. Depois, "Fechar prontuário e receber pagamento" pede quem pagou, a forma (PIX, cartão ou dinheiro) e as parcelas. |
| Conferência | **Pagamentos e consumo** | Pagamentos recebidos, consumo por tutor e animal, e a conferência entre o valor pago em medicamentos e o valor baixado do estoque. |

A tela **Estoque** mostra os produtos, a fila de lotes de cada um e os alertas de estoque
mínimo. Nela se registra a compra de um lote, o ajuste de inventário e o descarte de lotes
vencidos. Na tela **Início**, o botão "Simular um atendimento completo" executa os cinco
passos em uma clínica separada, sem alterar os dados.

| Sala de espera e consultórios | Árvore de diagnóstico |
|---|---|
| ![Atendimento](docs/telas/atendimento.png) | ![Diagnóstico](docs/telas/diagnostico.png) |

| Medicamentos e procedimentos | Estoque e lotes |
|---|---|
| ![Prontuário](docs/telas/prontuario.png) | ![Estoque](docs/telas/estoque.png) |

As imagens acima foram capturadas em Linux; no Windows a fonte é a Segoe UI.

## Organização do código

As estruturas de dados genéricas ficam de um lado e as regras da clínica do outro:

| Pasta | Responsabilidade |
|---|---|
| `estruturas/` | Estruturas genéricas, com nós próprios: `ListaEncadeada`, `Fila`, `Pilha`, `Arvore` (N-ária). Não conhecem a clínica. |
| `clinica/` | Regras de negócio. Cada módulo usa as estruturas acima. `sistema.py` (classe `Clinica`) conduz o ciclo do atendimento. |
| `persistencia/` | `Banco` (SQLite): só grava e recarrega o estado. Nenhuma regra é resolvida por SQL. |
| `interface/` | Telas Tkinter. Só exibem dados e chamam a `Clinica`. |
| `testes/` | Testes das estruturas, das regras e da persistência. |
| `assets/`, `ferramentas/` | Logotipo, foto e o script que os gera. |

Nenhuma estrutura nativa do Python (`list`, `dict`, `deque`...) guarda dados do problema.
As nativas aparecem só onde uma biblioteca exige: valores de um `Combobox`, linhas
devolvidas pelo SQLite e tuplas de constantes.

## Estrutura usada em cada requisito

| Requisito | Estrutura | Onde |
|---|---|---|
| Tutores e animais | Lista de tutores, cada um com uma Lista de animais | `clinica/cadastro.py` |
| Espera com prioridade | Fila de emergência + Fila normal | `clinica/atendimento.py` |
| Consultórios (quantidade limitada) | Lista | `clinica/atendimento.py` |
| Árvore de sistemas do animal | Árvore N-ária; os filhos de cada nó ficam em uma Lista | `estruturas/arvore.py`, `clinica/diagnostico.py` |
| Estoque | Lista de produtos, cada um com uma Fila de lotes | `clinica/estoque.py` |
| Prontuário | Lista de medicamentos, Lista de procedimentos, Árvore de diagnóstico e Pilha de inclusões | `clinica/prontuario.py` |
| Pagamentos | Lista | `clinica/pagamento.py` |
| Consumo por tutor e animal | Lista de registros | `clinica/consumo.py` |

## Combinações de estruturas

### 1. Fila + Fila — atendimento com prioridade para emergências

- **Classes:** `SalaDeEspera` (em `clinica/atendimento.py`), composta por duas `Fila`
  (`emergencias` e `normais`).
- **Métodos:** `SalaDeEspera.registrar_chegada`, `SalaDeEspera.proximo`,
  `SalaDeEspera.chamar_proximo`; `Fila.enfileirar`, `Fila.desenfileirar`, `Fila.frente`.
  Quem dispara: `Clinica.registrar_chegada`, `Clinica.chamar_proximo` e `Clinica.dar_alta`.
- **O que acontece:** a chegada entra no fim da fila do seu tipo. A chamada retira da fila
  de emergência; se ela estiver vazia, da fila normal. Dentro de cada fila vale a ordem de
  chegada. Quando a alta libera um consultório, `dar_alta` devolve o próximo indicado.
- **Por que é adequada:** entrada e chamada custam O(1), e a regra de prioridade fica em um
  único `if`.
- **Desvantagem de uma única estrutura:** com uma só fila, a emergência teria de ser
  inserida no meio — depois das emergências anteriores e antes dos casos normais. Isso
  exige percorrer a fila (O(n)) e deixa de ser uma fila: passa a ser uma lista ordenada,
  com a regra de prioridade espalhada pela inserção.

### 2. Lista de produtos, cada um com uma Fila de lotes — estoque

- **Classes:** `Estoque` (tem a `ListaEncadeada` de `Produto`), `Produto` (tem a `Fila` de
  `Lote`), `Baixa`, `Movimento` (em `clinica/estoque.py`).
- **Métodos:** `Estoque.buscar_produto`, `Estoque.entrada_lote`, `Estoque.baixar`,
  `Estoque.estornar`, `Estoque.descartar_vencidos`, `Estoque.ajustar_quantidade`,
  `Estoque.alertas`; `ListaEncadeada.buscar`; `Fila.enfileirar`, `Fila.frente`,
  `Fila.desenfileirar`, `Fila.recolocar_na_frente`.
- **O que acontece:** a baixa percorre a lista até o produto (O(p)) e consome a fila a
  partir do lote mais antigo, passando para o seguinte quando um lote se esgota. Cada lote
  tocado gera uma `Baixa`, que guarda o preço daquele lote. Lotes vencidos são retirados
  dando uma volta completa na fila (sai da frente; se ainda vale, volta para o fim) e
  registrados como perda.
- **Por que é adequada:** produtos são consultados por código e não têm ordem de saída
  (lista); lotes de um mesmo produto saem na ordem em que foram comprados (fila). Cada
  estrutura representa exatamente o comportamento do que guarda.
- **Desvantagem de uma única estrutura:** uma lista única com todos os lotes de todos os
  produtos obrigaria toda baixa a varrer lotes de outros produtos para achar o mais antigo
  do produto pedido, e o total em estoque de um produto exigiria percorrer o estoque
  inteiro. Dados do produto (nome, mínimo) ficariam repetidos em cada lote.

### 3. Lista de tutores, cada um com uma Lista de animais — cadastro

- **Classes:** `CadastroTutores`, `Tutor` (tem a `ListaEncadeada` de `Animal`), em
  `clinica/cadastro.py`.
- **Métodos:** `CadastroTutores.cadastrar_tutor`, `buscar_tutor`, `remover_tutor`,
  `cadastrar_animal`, `buscar_animal`, `remover_animal`; `ListaEncadeada.inserir_fim`,
  `buscar`, `remover`.
- **O que acontece:** a busca de um animal percorre a lista de tutores até o CPF (O(n)) e,
  em seguida, a lista de animais daquele tutor (O(m)).
- **Por que é adequada:** a lista cresce sem limite pré-definido, e os animais ficam
  agrupados com o seu tutor: remover o tutor remove os animais dele de uma vez.
- **Desvantagem de uma única estrutura:** uma lista única de animais repetiria nome, CPF e
  telefone do tutor em cada animal; listar os animais de um tutor exigiria percorrer todos
  os animais da clínica; e trocar o telefone significaria alterar várias linhas.

### 4. Árvore + Lista — filhos de cada nó (extra)

- **Classes:** `NoArvore` e `Arvore` (`estruturas/arvore.py`); `ArvoreDiagnostico`
  (`clinica/diagnostico.py`).
- **Métodos:** `NoArvore.adicionar_filho`, `Arvore.pre_ordem`, `Arvore.buscar`,
  `ArvoreDiagnostico.exibir_indentado`, `ArvoreDiagnostico.marcar`.
- **Por que:** cada nó guarda os filhos em uma `ListaEncadeada`, o que permite de zero a N
  filhos. Com dois ponteiros fixos (esquerda/direita) a árvore seria binária, e um sistema
  com três órgãos não caberia.

### 5. Lista + Pilha — desfazer a última inclusão no prontuário (extra)

- **Classes:** `Prontuario` (`clinica/prontuario.py`).
- **Métodos:** `Prontuario.incluir_medicamento`, `incluir_procedimento`,
  `desempilhar_ultima_inclusao`, `reconstruir_pilha`; `Clinica.desfazer_ultima_inclusao`.
- **Por que:** os itens ficam em listas (ordem de inclusão, remoção de qualquer posição); a
  pilha lembra qual foi a inclusão mais recente em O(1). Só com as listas, seria preciso
  comparar as sequências das duas listas a cada "desfazer".

## Complexidades principais

| Operação | Custo | Motivo |
|---|---|---|
| `Fila.enfileirar` / `desenfileirar` | O(1) | ponteiros de frente e de fim |
| `Pilha.empilhar` / `desempilhar` | O(1) | só mexe no topo |
| `ListaEncadeada.inserir_fim` | O(1) | ponteiro de fim |
| `ListaEncadeada.buscar` / `remover` | O(n) | percurso sequencial |
| `Arvore.pre_ordem` | O(n) | visita cada nó uma vez |
| `SalaDeEspera.chamar_proximo` | O(1) | olha a frente de duas filas |
| `CadastroTutores.buscar_animal` | O(n + m) | tutores, depois animais do tutor |
| `Estoque.baixar` | O(p + l) | produtos, depois lotes consumidos |
| `Estoque.descartar_vencidos` | O(total de lotes) | uma volta em cada fila |
| `ArvoreDiagnostico.marcar` | O(n) | busca do nó + subida pelos ancestrais |

## Regras implementadas

- **Atendimento:** emergências passam na frente, respeitando a chegada entre si; não há
  chamada sem consultório livre; a alta libera o consultório e indica o próximo.
- **Diagnóstico:** árvore pré-definida com 8 sistemas; só os itens finais têm código;
  marcar um item como Alterado marca também os sistemas acima dele.
- **Estoque:** saída sempre pelo lote mais antigo; lote vencido nunca é aplicado e vira
  perda; ajuste de inventário por lote; alerta abaixo do mínimo.
- **Prontuário:** itens entram e saem até o fechamento; remover um medicamento devolve a
  quantidade ao lote de origem; só fecha depois da alta.
- **Pagamento:** PIX, cartão (1 a 12 parcelas) ou dinheiro.
- **Consumo:** no fechamento, cada baixa de lote vira um registro com tutor, animal,
  produto, lote e valor; a tela de conferência compara o valor pago em medicamentos com o
  valor baixado do estoque.

## Banco de dados

O arquivo `dados/clinica.db` (SQLite) guarda o estado entre uma execução e outra. A cada
operação o sistema percorre as estruturas na ordem delas e regrava as tabelas; na
abertura, lê as linhas na ordem em que foram gravadas e reinsere nas estruturas. Ordem da
espera, lote mais antigo, buscas e totais são sempre resolvidos pelas estruturas próprias.

## Uso de IA

O projeto foi desenvolvido com apoio de IA (Claude, da Anthropic) na escrita do código, dos
testes e da documentação, sob direção e revisão do autor. Os commits gerados com esse apoio
estão identificados com `Co-Authored-By`.
