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

1. **Tela inicial com campo de busca**
   - Input de texto para digitar nome da música ou do cantor.
   - Botão "Buscar" (ou busca ao digitar).

2. **Lista de resultados**
   - Cada item mostra: nome da música, cantor e uma miniatura/capa (se houver).
   - Clicar no item abre/reproduz o vídeo.

3. **Player de vídeo simples**
   - Reproduz o `.mp4` selecionado com a letra na tela.
   - Controles básicos: play/pause, volume, tela cheia.

4. **Catálogo de músicas**
   - Os vídeos `.mp4` ficam em um HD/pasta local.
   - O back-end (seu lado) expõe a lista de músicas disponíveis para o front consumir.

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
| Lista de músicas | `GET /musicas` → JSON com `id`, `titulo`, `cantor`, `caminho_video` ou `url` |
| Detalhes de uma música | `GET /musicas/:id` |
| Busca por texto | `GET /musicas?q=termo` → filtra por título ou cantor |
| URL do vídeo | endereço direto do `.mp4` (local ou servido pelo back-end) |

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
