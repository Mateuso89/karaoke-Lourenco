# Requisitos e Especificação da Fila — Karaoke-Lourenço

Documento consolidado do MVP, com foco no fluxo de **fila única**, separação entre **Requisitos Funcionais (RF)** e **Não Funcionais (RNF)** e contrato de integração `front/` ↔ `backend/`.

---

## 1. Contexto e ambiente

- **Objetivo:** app de karaokê simples para festas de família.
- **Ambiente:** notebook conectado a um HD externo cheio de arquivos `.mp4` (já com a letra na tela).
- **Sistemas operacionais alvo:** Windows e macOS.
- **Distribuição:** aplicativo instalado de forma simples; se não compensar, hospedado como web local.
- **Metadados:** música (`titulo`) e cantor (`cantor`) extraídos do **nome do arquivo** (padrão real do HD ainda pendente de inspeção).
- **Tela única:** a mesma tela mostra a **busca** e a **fila**; ao iniciar uma música, o player abre em **tela cheia** na mesma aplicação.

---

## 2. Regras fechadas da fila

1. **Fila única:** existe apenas uma fila principal com todas as músicas selecionadas.
2. **Reordenação por arrastar e soltar:** o usuário pode **arrastar qualquer música** na fila para mudar a ordem livremente.
3. **Duplicadas permitidas:** a mesma música pode entrar na fila quantas vezes forem selecionadas. Por isso, **cada entrada na fila tem um `itemId` próprio**, independente de `musicaId`.
4. **Menu de três pontinhos (`⋮`) em cada item da fila:** oferece três ações diretas:
   - **Colocar na frente (`#1`):** move o item para a primeira posição da fila e aguarda confirmação para tocar.
   - **Tocar agora:** remove o item da fila imediatamente e inicia o vídeo em tela cheia.
   - **Deletar da fila:** remove o item pendente da fila.
5. **Saída da fila ao tocar:** sempre que uma música começa a tocar (seja a `#1` por `Enter`/clique ou via *"Tocar agora"*), ela **sai da fila**.
6. **Aguardar confirmação entre músicas:** quando a música **termina**, ou quando alguém aperta **Pular** ou **Sair**, o app volta para a tela de busca/fila destacando a próxima (`#1`) e **espera alguém confirmar (`Enter` ou clique)** para começar — nunca emenda automaticamente.
7. **Recomeçar deixa pausada em `0:00`:** *Recomeçar* volta o vídeo atual para `0:00` e **pausa**, sem recolocar a música na fila. *Sair* e *Pular* também encerram a execução atual sem recolocá-la na fila.

### Ciclo de vida de um item

```text
Catálogo (busca)
   │  selecionar → entra no fim da fila
   ▼
Na Fila (#1, #2, #3...)
   ├── arrastar e soltar → reordena livremente
   └── menu (⋮) → "Colocar na frente (#1)" | "Tocar agora" | "Deletar da fila"
   │
   │  "Tocar agora" ou confirmar próxima #1 (Enter / clique)
   ▼
Tocando Agora (tela cheia limpa)  ──► [removido da fila]
   ├── Espaço → pausa e exibe as barras:
   │      ├── barra de progresso (arrastar/clicar para avançar ou voltar no tempo)
   │      └── botões: Recomeçar (volta para 0:00 pausada) | Pular | Sair | Retomar
   └── Fim do vídeo / Pular / Sair
          ▼
     Volta para Busca + Fila e AGUARDA confirmação para a próxima #1
```

---

## 3. Requisitos Funcionais (RF)

### Catálogo e Busca
- **RF-01 — Indexação local:** ler arquivos `.mp4` da pasta/HD configurado e extrair `titulo` e `cantor` a partir do nome do arquivo.
- **RF-02 — Busca:** pesquisar por **nome da música** ou **nome do cantor**, exibindo a lista de resultados na tela principal.
- **RF-03 — Seleção para a fila:** selecionar uma música nos resultados adiciona uma nova entrada ao **fim da fila única** (permitindo repetição).

### Fila
- **RF-04 — Visualização da fila:** exibir todas as músicas na fila na mesma tela da busca, destacando claramente qual é a próxima (`#1`).
- **RF-05 — Arrastar e soltar na fila:** permitir arrastar qualquer música na fila para reposicioná-la livremente.
- **RF-06 — Menu de três pontinhos (`⋮`) em cada item:** abrir as opções **Colocar na frente (`#1`)**, **Tocar agora** e **Deletar da fila**.
- **RF-07 — Remoção da fila:** *Deletar da fila* (no menu `⋮`) remove o item pendente sem quebrar a ordem dos demais.
- **RF-08 — Iniciar próxima música:** botão e tecla **`Enter`** para confirmar e iniciar a música `#1` da fila (removendo-a da fila ao iniciar).
- **RF-09 — Interrupção imediata:** escolher *"Tocar agora"* no menu `⋮` remove esse item da fila e o reproduz imediatamente (se já houver música tocando, substitui a atual).

### Player (tela cheia)
- **RF-10 — Reprodução em tela cheia limpa:** tocar o `.mp4` selecionado com a letra visível na tela, sem barras cobrindo o vídeo enquanto toca.
- **RF-11 — Pausar e exibir barras com `Espaço`:** apertar **`Espaço`** pausa a música e mostra as barras de controle (**barra de progresso**, **Recomeçar**, **Pular** e **Sair**, além de retomar com `Espaço`/play).
- **RF-12 — Barra de progresso interativa (estilo YouTube/Spotify):** permitir clicar ou arrastar na linha do tempo da música para ir para qualquer ponto (avançar ou voltar no tempo), exibindo tempo atual e duração total.
- **RF-13 — Recomeçar (pausada em `0:00`):** reiniciar o vídeo atual para `0:00` e **deixar pausado** (mantendo as barras visíveis até retomar), sem recolocá-lo na fila.
- **RF-14 — Pular:** encerrar a música atual, voltar para a tela principal e **aguardar confirmação** para iniciar a próxima `#1`.
- **RF-15 — Sair da música:** fechar o player em tela cheia, voltar para a tela de busca/fila (preservando o restante da fila) e **aguardar confirmação** para a próxima.
- **RF-16 — Fim natural do vídeo:** ao acabar o `.mp4`, sair da tela cheia e voltar para a tela principal **aguardando confirmação** para a próxima `#1`.

---

## 4. Requisitos Não Funcionais (RNF)

- **RNF-01 — Compatibilidade:** rodar em **Windows e macOS** com o HD externo conectado.
- **RNF-02 — Operação offline (local-first):** não depender de internet para buscar, gerenciar a fila ou reproduzir `.mp4`.
- **RNF-03 — Facilidade de instalação/uso:** ser simples de abrir no dia da festa (app empacotado fácil ou servidor web local com inicialização direta).
- **RNF-04 — Persistência da fila:** manter a fila salva localmente (SQLite/arquivo no back-end; `localStorage` no mock do front) para sobreviver a `F5` ou fechamento acidental do navegador.
- **RNF-05 — Ação atômica ao consumir a fila:** duplo clique ou `Enter` repetido não pode remover/iniciar duas músicas ao mesmo tempo.
- **RNF-06 — Tolerância a falhas de arquivo:** se um `.mp4` da fila não existir ou o HD for desconectado, mostrar aviso claro sem travar a aplicação nem apagar o restante da fila.
- **RNF-07 — Sem bloqueio de mídia no repositório:** nunca commitar arquivos `.mp4` no Git; apenas metadados e caminhos relativos/URLs.
- **RNF-08 — Usabilidade de festa:** interface simples e legível à distância, controles grandes e feedback visual claro ao adicionar, mover para `#1`, remover ou aguardar confirmação da próxima música.

---

## 5. Contrato sugerido (`front/` ↔ `backend/`)

### Estrutura de dados da fila

```json
{
  "tocandoAgora": {
    "itemId": "q_101",
    "musicaId": 42,
    "titulo": "Evidências",
    "cantor": "Chitãozinho & Xororó",
    "video": "/videos/evidencias.mp4"
  },
  "fila": [
    {
      "itemId": "q_102",
      "musicaId": 7,
      "titulo": "Aquele Abraço",
      "cantor": "Gilberto Gil",
      "video": "/videos/gil.mp4",
      "posicao": 1,
      "adicionadaEm": "2026-12-28T21:20:00Z"
    },
    {
      "itemId": "q_103",
      "musicaId": 42,
      "titulo": "Evidências",
      "cantor": "Chitãozinho & Xororó",
      "video": "/videos/evidencias.mp4",
      "posicao": 2,
      "adicionadaEm": "2026-12-28T21:21:00Z"
    }
  ]
}
```

### Endpoints REST mínimos da fila

| Ação | Endpoint | Payload / Observação |
|------|----------|----------------------|
| Ler estado atual | `GET /fila` | Retorna `{ tocandoAgora, fila }` (ordenada por `posicao`) |
| Adicionar música | `POST /fila` | `{ musicaId, paraFrente?: false }` — cria novo `itemId` (permite repetição) |
| Reordenar fila | `PATCH /fila/ordem` | `{ itemIds: ["q_103", "q_102"] }` — grava nova ordem completa |
| Colocar na frente | `POST /fila/:itemId/frente` | Move `itemId` para `posicao = 1` |
| Tocar próxima (`#1`) ou específica | `POST /fila/tocar` | `{}` consome `#1`; `{ itemId }` consome o item escolhido (remove da fila e define `tocandoAgora`) |
| Remover da fila | `DELETE /fila/:itemId` | Remove o item pendente |
| Encerrar música atual | `POST /fila/encerrar` | Limpa `tocandoAgora` (fim do vídeo, *Pular* ou *Sair*); **não** inicia próxima |

> **Para o mock do front:** o parceiro pode reproduzir exatamente esse estado em memória + `localStorage` usando os mesmos campos (`itemId`, `musicaId`, `titulo`, `cantor`, `video`, `posicao`) e depois trocar apenas as chamadas de persistência pelos endpoints acima.

---

## 6. Pendências para a próxima etapa

- Inspecionar uma amostra real de nomes de arquivo/pastas no HD para definir a regra de extração de `titulo` e `cantor` (e tratamento de acentos/códigos).
- Decidir a forma de entrega/empacotamento para **Windows e macOS** (app desktop simples vs servidor web local).
- Definir a stack do `backend/` (ex.: Node.js/TypeScript ou Python/FastAPI + SQLite) e o suporte a streaming com `Range` HTTP para os `.mp4` (necessário para a barra de progresso estilo YouTube/Spotify funcionar bem ao avançar/voltar).
