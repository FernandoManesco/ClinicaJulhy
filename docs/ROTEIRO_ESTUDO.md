# Roteiro de estudo — Clínica Julhy

Guia para dominar o código antes da apresentação: ordem de leitura, o que cada classe
faz, as complexidades, perguntas prováveis e um roteiro para o vídeo.

## 1. Ordem de leitura (cerca de 1 hora)

| # | Arquivo | O que observar |
|---|---|---|
| 1 | `estruturas/no.py` | O nó: `valor` + `proximo`. Base de lista, fila e pilha. |
| 2 | `estruturas/lista.py` | Ponteiros `_inicio` e `_fim`; `remover` religa o anterior ao próximo. |
| 3 | `estruturas/fila.py` | `enfileirar` no fim, `desenfileirar` na frente; `girar` e `recolocar_na_frente`. |
| 4 | `estruturas/pilha.py` | Só o `_topo`: `empilhar` cria um nó apontando para o topo antigo. |
| 5 | `estruturas/arvore.py` | `NoArvore.filhos` é uma `ListaEncadeada`; `pre_ordem` é recursiva. |
| 6 | `clinica/cadastro.py` | Combinação 3: lista dentro de lista. |
| 7 | `clinica/atendimento.py` | Combinação 1: duas filas em `SalaDeEspera`. |
| 8 | `clinica/diagnostico.py` | Árvore pré-definida e `marcar` com subida pelos ancestrais. |
| 9 | `clinica/estoque.py` | Combinação 2: `baixar`, `estornar`, `descartar_vencidos`. |
| 10 | `clinica/prontuario.py` | Duas listas + árvore + pilha no mesmo objeto. |
| 11 | `clinica/pagamento.py`, `clinica/consumo.py` | Listas simples; `conferir`. |
| 12 | `clinica/sistema.py` | Classe `Clinica`: os 5 passos do atendimento, em ordem. |
| 13 | `persistencia/banco.py` | `salvar` percorre as estruturas; `carregar` reinsere. |
| 14 | `interface/app.py` | `executar`: roda a ação, grava e atualiza a tela. |

Dica: rode `python simulacao.py` com `clinica/simulacao.py` aberto ao lado. Cada linha
impressa corresponde a uma chamada da classe `Clinica`.

## 2. Estruturas genéricas, método por método

### ListaEncadeada

| Método | Custo | Como funciona |
|---|---|---|
| `inserir_fim(valor)` | O(1) | Liga o novo nó depois de `_fim` e move `_fim`. Lista vazia: `_inicio` e `_fim` apontam para o mesmo nó. |
| `inserir_inicio(valor)` | O(1) | O novo nó aponta para o antigo `_inicio`. |
| `buscar(criterio)` | O(n) | Anda nó a nó; devolve o primeiro valor em que `criterio(valor)` é verdadeiro. |
| `remover(criterio)` | O(n) | Anda guardando o nó `anterior`; ao achar, faz `anterior.proximo = atual.proximo`. Casos especiais: remover o primeiro (move `_inicio`) e o último (move `_fim`). |
| `obter(indice)` | O(n) | Anda `indice` passos. |
| `filtrar(criterio)` | O(n) | Monta uma nova lista com os aprovados. |
| `tamanho()` | O(1) | Contador atualizado em cada inserção e remoção. |
| `__iter__` | O(n) | Gerador que permite `for valor in lista`. |

Por que `criterio` é uma função: a lista é genérica e não sabe o que é CPF ou código. Quem
chama diz o que procura, por exemplo `lambda tutor: tutor.cpf == cpf`.

### Fila

| Método | Custo | Como funciona |
|---|---|---|
| `enfileirar(valor)` | O(1) | Novo nó depois de `_fim`. |
| `desenfileirar()` | O(1) | Retira `_frente`; se esvaziou, zera `_fim`. Fila vazia: `IndexError`. |
| `frente()` | O(1) | Espia sem retirar. |
| `girar()` | O(1) | Tira da frente e põe no fim. |
| `recolocar_na_frente(valor)` | O(n) | Enfileira e gira os outros `n - 1`: o valor termina na frente. |

Girar a fila `n` vezes passa por todos e devolve a ordem original. É assim que
`descartar_vencidos` e `ajustar_quantidade` retiram um lote do meio usando só operações
de fila.

### Pilha

`empilhar`, `desempilhar` e `topo` são O(1): tudo acontece no `_topo`.

### Arvore (N-ária)

| Método | Custo | Como funciona |
|---|---|---|
| `NoArvore.adicionar_filho(valor)` | O(1) | Cria o nó, grava o `pai` e insere no fim da lista de filhos. |
| `pre_ordem()` | O(n) | `_visitar(no, nivel)`: registra o nó e chama a si mesma para cada filho com `nivel + 1`. Devolve pares (nível, nó). |
| `buscar(criterio)` | O(n) | Mesma ordem de visita; para no primeiro que atende. |
| `altura()` | O(n) | 1 + a maior altura entre os filhos; folha tem altura 0. |

Pré-ordem = "o nó primeiro, depois cada subárvore, da esquerda para a direita". Por isso a
exibição indentada sai na ordem natural de leitura: Animal, Sistema digestório, Boca,
Dentes...

## 3. Regras da clínica

### cadastro.py — `CadastroTutores`

- `cadastrar_tutor`: valida, garante CPF único com `buscar_tutor` (O(n)), insere no fim.
- `buscar_animal(cpf, nome)`: lista de tutores (O(n)), depois lista de animais (O(m)).
- `remover_tutor`: remove o nó do tutor; a lista de animais dele vai junto.
- A classe `Clinica` impede remover quem está na espera ou com prontuário aberto.

### atendimento.py — `SalaDeEspera` e `Consultorios`

- `registrar_chegada(ficha)`: O(1), escolhe a fila pelo campo `emergencia`.
- `proximo()`: O(1), frente da fila de emergência; se vazia, frente da normal.
- `chamar_proximo()`: O(1), mesma regra, retirando.
- `Consultorios.primeiro_livre()`: O(c) na lista de consultórios (são 3).

### diagnostico.py — `ArvoreDiagnostico`

- `_montar`: cria a árvore fixa (8 sistemas, 26 itens finais com código, 39 nós).
- `exibir_indentado`: percorre `pre_ordem()` e escreve dois espaços por nível.
- `marcar(nome_ou_codigo, estado)`: acha o nó (O(n)) e sobe pelos `pai`. Ao marcar
  Alterado, todos os ancestrais ficam Alterado. Ao voltar para Saudável, cada ancestral é
  recalculado: fica Alterado só se algum filho ainda estiver.
- Cada prontuário cria a sua própria `ArvoreDiagnostico`.

### estoque.py — `Estoque`

- `entrada_lote`: O(p + l). Recusa data de compra anterior à do último lote, o que mantém
  a fila em ordem cronológica.
- `baixar(codigo, quantidade)`: descarta vencidos, confere o total disponível e consome a
  frente da fila em um `while`. Cada lote tocado gera uma `Baixa` com o preço daquele
  lote. Lote zerado é desenfileirado.
- `estornar(baixas)`: devolve da baixa mais nova para a mais antiga. Se o lote ainda está
  na fila, soma a quantidade; se tinha se esgotado, é recriado e recolocado na frente.
- `descartar_vencidos`: uma volta em cada fila; vencido vira `Movimento` do tipo PERDA.
- `ajustar_quantidade`: define a quantidade de um lote; zerado, o lote sai da fila.
- `alertas()`: produtos com `quantidade_total() < minimo`.

### prontuario.py — `Prontuario` e `Prontuarios`

- `incluir_medicamento` / `incluir_procedimento`: inserem na lista e empilham em
  `inclusoes`. Cada item recebe uma `sequencia` crescente.
- `retirar_item(sequencia)`: procura nas duas listas.
- `desempilhar_ultima_inclusao`: desempilha até achar um item que ainda está no
  prontuário (itens removidos à mão são pulados).
- `reconstruir_pilha`: depois de recarregar do banco, intercala as duas listas por
  `sequencia` (como o merge de duas listas ordenadas), O(m + p).
- `Prontuarios`: lista de abertos e lista de fechados; `arquivar` move de uma para outra.

### sistema.py — `Clinica` (os 5 passos)

1. `registrar_chegada` — valida tutor e animal, cria a `FichaEspera`.
2. `chamar_proximo` — exige consultório livre, retira da espera, abre o prontuário e já
   inclui a consulta (normal ou de emergência).
3. `marcar_diagnostico` — delega à árvore do prontuário.
4. `adicionar_medicamento` (baixa imediata no estoque), `adicionar_procedimento`,
   `remover_item` e `desfazer_ultima_inclusao` (com estorno quando é medicamento).
5. `dar_alta` (libera o consultório e devolve o próximo indicado) e `fechar_prontuario`
   (exige alta; registra consumo e pagamento; arquiva).

### consumo.py — `ControleConsumo`

- `registrar_prontuario`: um `RegistroConsumo` por baixa de lote, com tutor e animal.
- `do_tutor`, `do_animal`: filtros O(n).
- `conferir(pagamentos)`: para cada pagamento, compara `valor_medicamentos` com a soma do
  consumo daquele prontuário.

## 4. Perguntas prováveis

**Por que duas filas e não uma fila com prioridade?**
Com duas filas, entrar e sair custa O(1) e a ordem de chegada dentro de cada grupo é
garantida pela própria fila. Em uma fila única, a emergência entraria no meio: O(n) para
achar a posição, e a estrutura deixaria de ser uma fila.

**Por que os lotes ficam em fila e os produtos em lista?**
Lote tem ordem de saída obrigatória (o mais antigo primeiro) — comportamento de fila.
Produto é localizado pelo código, em qualquer posição — comportamento de lista.

**A baixa acontece na inclusão ou no fechamento?**
Na inclusão (passo 4 do enunciado). O prontuário guarda as baixas de cada medicamento. No
fechamento, essas baixas viram os registros de consumo. Se o item sai antes do fechamento,
`estornar` devolve a quantidade ao lote de origem.

**Onde está a pilha?**
Em `Prontuario.inclusoes`. Cada inclusão é empilhada; "desfazer" desempilha a mais recente.

**Por que a árvore não é binária?**
Um sistema tem quantos órgãos precisar. Cada nó guarda os filhos em uma lista encadeada,
então aceita de zero a N.

**O banco de dados não substitui as estruturas?**
Não. O banco só guarda o estado. `salvar` percorre as estruturas e grava; `carregar` lê na
ordem gravada e reinsere. Nenhuma consulta SQL filtra, soma ou decide.

**Onde aparecem estruturas nativas do Python?**
Só onde uma biblioteca exige: valores de `Combobox`, linhas do SQLite e tuplas de
constantes (`FORMAS`, `TIPOS`). Nenhuma guarda dados do problema.

**Qual a complexidade de buscar um animal?**
O(n + m): n tutores até achar o CPF, depois m animais daquele tutor.

**E se a lista de tutores crescer muito?**
A busca O(n) fica lenta. O próximo passo seria uma tabela de dispersão ou uma árvore de
busca indexada por CPF — fora do escopo, que pede lista.

## 5. Roteiro do vídeo (8 cenas)

| Cena | Tela | O que mostrar | Narração (resumo) |
|---|---|---|---|
| 1 | Início | Logotipo, foto da Julhy, avisos de estoque baixo e lote vencido | Apresentação do projeto e do ciclo de atendimento. |
| 2 | VS Code, pasta `estruturas/` | `lista.py`, `fila.py`, `pilha.py`, `arvore.py` | Estruturas próprias, com nós; custos O(1) e O(n). |
| 3 | Tutores e animais | Cadastrar tutor e dois animais; buscar por CPF + nome | Combinação lista de tutores com lista de animais; busca O(n + m). |
| 4 | Atendimento | Quatro chegadas normais e uma emergência por último; chamar três | Combinação fila + fila; a emergência passa na frente. |
| 5 | Prontuários, aba Diagnóstico | Marcar Estômago e Fígado | Árvore N-ária em pré-ordem; a marcação sobe aos sistemas. |
| 6 | Prontuários, aba Medicamentos + Estoque | Incluir 10 de amoxicilina; ver os lotes; desfazer uma inclusão | Lista de produtos com fila de lotes; baixa pelo mais antigo; pilha. |
| 7 | Prontuários | Tentar fechar antes da alta; dar alta; pagar no cartão em 3x | Regra da alta; próximo indicado; pagamento. |
| 8 | Pagamentos e consumo | Abas Consumo e Conferência | Quem consumiu o quê; valor pago confere com a baixa de estoque. |

Para gravar com dados limpos: feche o programa, apague `dados/clinica.db` e abra de novo.
