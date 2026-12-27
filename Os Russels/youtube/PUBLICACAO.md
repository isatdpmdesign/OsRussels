# Publicação no YouTube — O Afilhado

Canal: Romance no bolso. Playlist **O Afilhado** (podcast): `PLMzOeRZnDZOg`.

## Fluxo por capítulo
1. Prompt da imagem → a autora gera no Higgsfield e devolve.
2. `gerar-video.py` (vídeo 1080p) + `gerar-thumb.py` (miniatura 1280×720) + `textos/capNN.md`.
3. MP4 e miniatura vão para `youtube/videos/` e `youtube/miniaturas/`; o link raw do GitHub é a mídia do Metricool.
4. Metricool `createScheduledPost` (marca isa.fabricadelps, blogId 7677720, rede youtube; não é para crianças; categoria ENTERTAINMENT; isAiGeneratedContent true, porque a imagem e a voz são geradas por IA).
5. Depois de publicado: Windsor `add_video_to_playlist` (conector youtube, conta 112008) com a playlist acima.

## Palavras-chave de busca (a partir do cap 25)
Fonte: Pesquisa do YouTube, 29/11 a 26/12/2026, dados trazidos pela Isadora (876 visualizações vindas da busca).
Termos (visualizações): novelas turcas 57 · novelas turcas em portugues 51 · audiobook 31 · audiolivro romance 29 · audiobook romance 18 · iracema 17 · romance de época 10 · audiobook romance em portugues 9 · audiolivro romance de epoca 9 · audiolivros completos 9 · filmes de epoca romanticos 9 · audiolivros 8.

- **Título:** `Audiolivro de romance de época | O Afilhado – Capítulo N: Título | Audiobook em português` (máx. 100 caracteres; se passar, cortar "em português"). Manter `Capítulo N: Título |`, que os scripts do Spotify leem.
- **Descrição:** a sinopse continua abrindo. Trocar a linha "Romance de época com slow burn…" por "Audiobook de romance de época em português, com slow burn e tensão contida, no estilo Bridgerton."
- **Tags:** acrescentar audiobook, audiobook romance, audiobook romance em português, audiolivro romance de época, audiolivros.
- **Não usar** "novelas turcas", "iracema" nem "filme": não é o que o vídeo entrega (metadado enganoso) e quem vem por aí quase não assiste.
- **"Completo"** só num vídeo com o livro inteiro, não em capítulo avulso.

## Estado
- Caps 1–3: a autora subiu manualmente.
- Cap 4: publicado 21/11 — https://www.youtube.com/watch?v=DE9zqrxmdx4 (na playlist)
- Cap 5: publicado 21/11 — https://www.youtube.com/watch?v=z0fiYUIBIgg (na playlist)
- Cap 6: publicado 21/11 — https://www.youtube.com/watch?v=D0l_NUrR-IA (na playlist)
- Cap 7: publicado 21/11 — https://www.youtube.com/watch?v=HAcKwL9mHpA (na playlist)
- Cap 8: 1ª versão (M3RXG9f_NfM) saiu sem capa → privada; republicado 25/11 19:50 com gancho
- Cap 8: ss1DIMYhfIM · Cap 9: muw4a7SU_6c · Cap 10: McVvD7y96Uk · Cap 11: 3konzpa2UHY (publicados 25/11, na playlist)
- Cap 12: aldbo9u78No · Cap 13: 586NIT-K_oU · Cap 14: 5T0KUMzqTMw · Cap 15: Cg1SLziDDio · Cap 16: NjMvka52OXA (publicados 25–26/11, na playlist)
- Cap 20: e7aXCcbWlMo (publicado 04/12, na playlist; CRF 33 por ser longo)
- Cap 21: QsGjh6LgJ6E (publicado 05/12, na playlist)
- Cap 22: Sn0bhPuEuTA (publicado 10/12; reencodado CRF 37 p/ caber nos 100 MB)
- Cap 23 – Os dias: https://www.youtube.com/watch?v=oyVALRruc6Y (16/12, 20h, agendado via Metricool; na playlist)
- Cap 24 – O lago: https://www.youtube.com/watch?v=6VqnOq0GB_o (publicado 22/12, 20h, via Metricool; na playlist; CRF 33)
- Caps 17, 18, 19: FALHARAM no Metricool ("You have reached your Metricool account limit"). Vídeos prontos em videos/; republicar quando o limite renovar ou subir à mão no Studio.
- A partir do cap 8: gancho final (narradora + tela "A seguir", 20 s). Tela final clicável do YouTube: a autora configura no Studio (importar de vídeo).
- Próximo: cap 12. Ritmo de publicação: a definir.

## Imagens no Higgsfield (Claude gera direto)
Modelo `nano_banana_pro`, 4:3, ~2 créditos. Elementos travados (`<<<id>>>` no prompt):
- Josh rosto oficial `07fcd21e-caf9-455a-b304-813544cd7bf0` · Josh-jardim `e515bff3-…` · Josh_cidade `cbcad873-…` · Josh-noite `5815d835-…` · Josh-festa `cc8e489a-…`
- Aurora: vestido-amarelo `3d4a2dfb-…` · camisola `a09de102-…` · baile `73ed125e-…` · vestido-azul `822cb596-…` · vestido-bordô `0f48bed4-…` · meio-luto `2d72509b-…`
- Raj `4d6094ff-…` · Eleonora `2a0e54f4-…` · Cassandra `bb5a228c-…` · Erik Mortensen `380f5cc5-…`
- Ambientes: Jardim-em-junho `7e840311-…` · Cozinha-Svensson-6h `dbc203b3-…` · Quarto-leste `126847f2-…` · Sala de música dos Holst `5e8749a0-…` · Celeiro em festa `807f7b1e-…` · Depósito com luar `de36eda5-…`
(IDs completos: elements_search no Higgsfield.)
