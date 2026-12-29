# Karaoke-Lourenço

App de karaoke simples para festas de família.

## O que o projeto faz

Você tem um HD cheio de arquivos `.mp4` (vídeos com a letra das músicas) e quer um site onde:

- se pesquise uma música pelo **nome** ou pelo **nome do cantor**;
- apareça a lista de resultados;
- dê para abrir/reproduzir o vídeo com a letra na tela.

Ideal para colocar na TV da festa e todo mundo escolher a próxima música.

---

## Divisão de trabalho

| Quem | Foco |
|------|------|
| **Seu parceiro** | Front-end e funcionalidades do MVP (tela de busca, lista de resultados, player/reprodução) |
| **Você** | Arquitetura, banco de dados, manutenção do site e integração back-end |

Este README é escrito principalmente para o **parceiro front-end**. Tudo que envolve banco e arquitetura fica sob sua responsabilidade — só alinhem as interfaces (API/arquivos) antes de começar a codar.

---

## Escopo do MVP (primeira versão entregável)

> Especificação completa (RF, RNF, regras da fila e contrato JSON/API) em [`docs/requisitos.md`](docs/requisitos.md).

1. **Mesma tela com busca + fila única**
   - Input de texto para digitar nome da música ou do cantor.
   - Botão "Buscar" (ou busca ao digitar).
   - Selecionar uma música nos resultados adiciona ela à **fila única** (pode repetir a mesma música).
   - A fila permite **arrastar e soltar** para reordenar livremente.
   - Cada música na fila tem um **botão de três pontinhos (`⋮`)** com: **Colocar na frente (`#1`)**, **Tocar agora** ou **Deletar da fila**.

2. **Lista de resultados**
   - Cada item mostra: nome da música, cantor e uma miniatura/capa (se houver).
   - Clicar no item adiciona à fila.

3. **Player de vídeo em tela cheia**
   - Ao confirmar a próxima (`Enter`/clique) ou escolher **"Tocar agora"**, a música **sai da fila** e abre em tela cheia (tela limpa enquanto toca).
   - Ao apertar **`Espaço`**, a música pausa e aparecem a **barra de progresso** (estilo YouTube/Spotify, para voltar/avançar no tempo que quiser) e os botões **Recomeçar** (volta para `0:00` e **fica pausada**), **Pular** e **Sair**.
   - Ao terminar, pular ou sair, volta para a tela de busca/fila e **espera confirmação** para iniciar a próxima `#1`.

4. **Catálogo de músicas**
   - Os vídeos `.mp4` ficam em um HD/pasta local (Windows e macOS).
   - O back-end (seu lado) extrai música e cantor do nome do arquivo e expõe o catálogo para o front consumir.

---

## Stack sugerido para o front (MVP)

Como é um front simples, recomendo algo leve e rápido de entregar:

- **HTML + CSS + JavaScript vanilla** (sem framework), ou
- **React/Vue leve** se o parceiro já tiver familiaridade.

Não é necessário banco no front, autenticação, cadastro de usuário ou painel administrativo nesta versão.

---

## Como começar (para o parceiro)

1. Clone este repositório.
2. Crie a pasta `front/` (ou `web/`) na raiz do projeto.
3. Dentro dela, crie:
   - `index.html` — tela de busca + lista de resultados
   - `player.html` (ou a mesma página com uma seção de player) — reprodução do vídeo
   - `style.css` — estilos simples
   - `app.js` — lógica de busca e chamada à API
4. Abra o `index.html` diretamente no navegador (arquivo estático) para testar enquanto o back-end não está pronto.

> O back-end/API ainda está sendo definido por você (arquitetura + BD). Enquanto isso, o parceiro pode trabalhar com um **mock** (JSON estático) de músicas para desenvolver a tela.

---

## Estrutura de pastas proposta (raiz do repo)

```
karaoke-Lourenco/
├── README.md
├── front/                # <-- código do parceiro (HTML/CSS/JS)
│   ├── index.html
│   ├── player.html
│   ├── style.css
│   └── app.js
├── backend/              # <-- sua parte (arquitetura, BD, API)
│   ├── api/              # endpoints que o front consome
│   └── db/               # banco de dados / catálogo de músicas
├── videos/               # (ou caminho do HD) arquivos .mp4 com as letras
└── docs/                 # decisões de arquitetura, esquema do BD, etc.
```

---

## Integração front ↔ back (pontos de contato)

Para vocês conseguirem trabalhar em paralelo, definam cedo:

| O que o front precisa | O que o back (você) disponibiliza |
|-----------------------|-----------------------------------|
| Lista de músicas | `GET /musicas` → JSON com `id`, `titulo`, `cantor`, `video` |
| Detalhes de uma música | `GET /musicas/:id` |
| Busca por texto | `GET /musicas?q=termo` → filtra por título ou cantor |
| Fila única (ler / adicionar / reordenar / frente / tocar / remover / encerrar) | `GET /fila`, `POST /fila`, `PATCH /fila/ordem`, `POST /fila/:itemId/frente`, `POST /fila/tocar`, `DELETE /fila/:itemId`, `POST /fila/encerrar` (detalhes em [`docs/requisitos.md`](docs/requisitos.md)) |
| URL do vídeo | endereço direto do `.mp4` com suporte a `Range` HTTP (para a barra de progresso/seek funcionar bem) |

Formato de exemplo (sugestão, podem ajustar):

```json
[
  { "id": 1, "titulo": "Aquele Abraço", "cantor": "Gilberto Gil", "video": "/videos/gil.mp4" },
  { "id": 2, "titulo": "Construção", "cantor": "Chico Buarque", "video": "/videos/chico.mp4" }
]
```

---

## Regras básicas de colaboração

- Cada um trabalha na sua pasta (`front/` para o parceiro, `backend/` para você).
- Antes de mudar algo que afete o outro (ex: nome de campo no JSON, estrutura de pastas de vídeo), avise no grupo.
- Commits descritivos: `feat: tela de busca`, `fix: filtro por cantor`, etc.
- Não commite arquivos grandes de vídeo (`.mp4`) no repositório. Eles ficam no HD/local e só o caminho/URL fica no banco.

---

## Próximos passos

1. **Parceiro:** criar o `front/index.html` com campo de busca e lista estática (mock).
2. **Você:** definir esquema do banco e expor o endpoint de listagem de músicas.
3. **Juntos:** conectar o front ao back e testar a reprodução de um `.mp4` real.

---

Pronto para começar? Se quiser, ajuste o stack ou a estrutura acima e commite este README no repositório.

### Demonstrações para Mac e Windows

No macOS com Go, Python 3.9+ e ferramentas de linha de comando do Xcode, coloque o vídeo de teste em `media/01002.mp4`. Use o projeto Go extraído da entrega `6f85704` como argumento.

```sh
CGO_ENABLED=0 python3 tools/gerar_apps.py /caminho/para/projeto-go
```

Em `dist/demo`, cada ZIP contém o aplicativo, três entradas de teste com o mesmo vídeo, o catálogo e os recursos de pontuação. Extraia a pasta completa e abra Karaoke.app (Mac Intel ou Apple Silicon) ou Karaoke.exe (Windows x64). A interface abre no navegador padrão. A assinatura do Mac é local. Use `--saida` com uma pasta vazia para uma nova compilação. Mantenha a demonstração separada do acervo real.

### Aplicativos com acervo real

No Mac, use o mesmo projeto Go da demonstração e instale PyMuPDF 1.26.5 no ambiente Python. Execute na raiz do repositório com o caminho da pasta HDOKE montada.

```sh
CGO_ENABLED=0 python3 tools/gerar_apps.py /caminho/para/projeto-go --hd /Volumes/HDKaraoke/HDOKE
```

A pasta de saída `dist/VideokeLourenco` reúne `Karaoke.app`, `Karaoke.exe`, `media` e `dados`. Coloque a pasta VideokeLourenco inteira dentro de HDOKE, ao lado de Musicas. Abra o aplicativo pelo HD ou pelo compartilhamento que mostra ambas as pastas. O compartilhamento restrito à pasta de instalação serve apenas para transferir os quatro itens. As duas versões usam o mesmo banco SQLite e os mesmos sons e mascotes. O aplicativo abre no navegador padrão e busca no máximo 50 resultados por página.

O gerador lê os nomes e tamanhos dos MP4 em Musicas. Preserva zeros iniciais e a extensão original. Usa as quatro colunas do PDF Ordem cantor 34B e 11D, completa textos cortados com a planilha 34D e usa o BD.ini para resolver ambiguidades ou preencher ausências. O CSV em dados aponta divergências entre títulos para conferência. Nenhum vídeo é copiado. Se o acervo mudar, gere em uma nova pasta vazia com `--saida` e confira o catálogo antes de substituir o anterior.

### Sugestões

Em Todas, uma busca vazia de resultados permite confirmar a sugestão. Enter foca a opção e outro Enter confirma. O arquivo dados/sugestoes.csv exige acesso de escrita e soma pedidos equivalentes. Preserve esse arquivo ao atualizar o app. No HTML avulso a lista fica no navegador e pode ser baixada após sugerir.
