---
name: humanizador
description: Último passe contra "cara de IA" em prosa de ficção em português. Use em todo capítulo novo ou reescrito, depois da revisao-voz e antes da revisao-de-linha, e sempre que a autora disser que um trecho "parece IA". Caça os padrões de escrita de modelo que a revisao-voz não cobre (inflação de significado, vocabulário de IA, clichê de romance traduzido, fala de chatbot, ritmo uniforme) e aplica as regras da autora em decisoes-editoriais.md. Não reescreve a cena: troca a frase.
---

# Humanizador — tirar a cara de IA

Adaptado para ficção em português a partir da skill *humanizer* (blader),
que por sua vez se baseia na lista "Signs of AI writing" da Wikipedia.
O original é para não ficção em inglês; aqui ficou só o que vale para
romance, mais o que a autora já flagrou no livro.

**Divisão de trabalho com a `revisao-voz`:** ela cuida dos dez tiques
estruturais (antítese, trio, travessão, aforismo de fechamento, ecolalia,
emoção substantivada...) e de puxar a prosa para `perfil/voz.md`. Este
passe vem depois e caça o resto. Não repita o trabalho dela.

## Antes de começar

1. Rode o lint, que pega o que é verificável por máquina (inclusive as
   cotas de tiques do `livro.yaml`):
   `python3 .claude/tools/lint.py --projeto "Os Russels" --capitulo NN`
2. Leia a tabela de `notas/decisoes-editoriais.md`. **Decisão da autora
   anula qualquer instrução desta skill.**

---

## PARTE 1 — Tiques que a autora flagrou (lei)

Os do livro ativo estão em `livro.yaml → revisao.tiques` (o lint conta) e em `decisoes-editoriais.md`. Dois exemplos do tipo, flagrados pela autora de Os Russels ouvindo o audiolivro, com cota zero:

| Tique | Exemplo | O que fazer |
|---|---|---|
| **"Não era nada grande" / "não era coisa grande" / "não foi grande"** | *"Não foi grande. Não foi dramática. Foi pequena."* | Corte a negação e mostre a coisa pequena direto: *"Foi um gesto de nada: ele afastou a cadeira."* |
| **"Disse em voz alta" / "falou em voz alta"** | *"— Duas semanas — disse em voz alta."* | Quase sempre sobra: travessão já é voz. Corte, ou diga a quem/como: *"disse pra porta fechada"*. "Ler em voz alta" um livro continua valendo. |

Regras de decisoes-editoriais.md que costumam entrar neste passe (em Os Russels):

- **Frase-fórmula de IA proibida:** *"isso não é X, é Y, e quem paga é você"*.
  A autora escreveria por extenso, como gente fala.
- **Declaração de intenção no lugar de emoção:** *"eu vou fazer isso, eu
  não posso fazer aquilo, eu sei, eu vi"*. A necessidade aparece no meio
  da frase, com hesitação e reação de corpo.
- **Nem pingue-pongue nem monólogo explicativo.**
- **Argumento dito como gente fala**, com as palavras de quem vive aquilo.
- **Protagonista menos monossílabo** em momento de sentimento.
- **Detalhe pequeno não vira tratado:** uma linha, não um parágrafo.

---

## PARTE 2 — Padrões de IA em prosa de ficção

### 1. Inflação de significado
A frase anuncia que o momento é importante em vez de deixar o leitor sentir.
*"Algo mudou entre eles naquele instante, algo que nenhum dos dois saberia
nomear."* · *"Era o começo de tudo."* · *"Ela entendeu que nada seria como antes."*
**Antídoto:** corte a frase. Se a cena não segura sozinha, o problema é a cena.

### 2. Vocabulário de IA
Palavras que modelo usa muito mais que gente: *tapeçaria, intrincado, um
testemunho de, ecoar (abstrato), pulsar, vibrante, dança de (luz, sombras),
mosaico, sinfonia de, mergulhar em, navegar (sentimentos), crucial,
profundamente, genuinamente, inegavelmente, palpável, eletricidade no ar*.
**Antídoto:** a palavra comum. "Eco" de som, sim; "ecoar" de sentimento, não.

### 3. Clichê de romance traduzido
O repertório de romance traduzido que o modelo aprendeu:
*soltou o ar que não sabia que estava prendendo · o tempo parou · o mundo
desapareceu · cada fibra do seu ser · uma onda de calor · um misto de X e Y ·
o coração martelava · borboletas no estômago · um arrepio percorreu a espinha ·
os olhos escureceram de desejo · algo dentro dela se partiu*.
**Antídoto:** a reação física específica desta personagem, nesta cena.
Cada POV sente com o repertório dele (ver `perfil/voz.md` e a bíblia):
a moça da cidade não sente como o rapaz do campo.

### 4. Análise em gerúndio
A narração explica o gesto que acabou de mostrar:
*"Ele apertou a mão dela, deixando claro que não ia embora."* ·
*"Ela sorriu, revelando uma ternura que..."*
**Antídoto:** pare no gesto. O leitor entende.

### 5. Cópula evitada
*"A cozinha servia como refúgio"* · *"o banco funcionava como ponto de encontro"* ·
*"ela se via diante de"*.
**Antídoto:** "era". *"A cozinha era o lugar deles."*

### 6. Variação elegante
Trocar o nome por apelido descritivo pra não repetir: *"o rapaz do campo",
"a herdeira", "o jovem"* no lugar do nome do personagem.
**Antídoto:** repita o nome ou use "ele/ela". Apelido só quando é a
voz de alguém (a mãe dizendo "o afilhado").

### 7. Atenuação em excesso
*"de alguma forma", "talvez", "quase como se", "uma espécie de", "algo como",
"parecia que", "sem saber ao certo"* empilhados.
**Antídoto:** afirme. Um "talvez" por cena basta, e só onde a dúvida é da personagem.

### 8. Fechamento positivo genérico
Fim de capítulo ou cena que resume a moral: *"E, pela primeira vez em muito
tempo, ela sentiu esperança."*
**Antídoto:** termine numa imagem ou numa fala concreta. "Pela primeira vez"
tem cota no lint: o livro já tem dezenas.

### 9. Fala de chatbot na boca de personagem
Personagem que valida, resume ou organiza a conversa como assistente:
*"Entendo perfeitamente o que você sente." · "Faz todo sentido." ·
"Vamos por partes." · "Você tem toda razão em se sentir assim." ·
"O importante é que..."*
**Antídoto:** gente de 1830 não fala assim. Reação de corpo, ou a fala
torta que a pessoa diria de verdade.

### 10. Ritmo uniforme
Todo parágrafo com o mesmo tamanho, toda frase com a mesma cadência
(sujeito, verbo, complemento, vírgula, oração). É o sinal mais difícil de
ver e o mais fácil de **ouvir** no audiolivro.
**Antídoto:** quebre. Uma frase de três palavras. Um parágrafo de uma linha.
Uma fala interrompida. Leia o trecho em voz baixa: onde o narrador do
áudio respiraria sempre no mesmo lugar, mude.

### 11. Faixa falsa
*"Do jardim ao salão, da cozinha ao quarto, a casa inteira..."* ·
*"de manhã à noite"* usado como enfeite.
**Antídoto:** diga o lugar ou o momento que importa.

### 12. Detalhe genérico
*"o cheiro de flores", "a luz suave da tarde", "os sons da cidade"*.
**Antídoto:** o detalhe que só este lugar tem (o degrau que range, a
caneca com lasca), tirado da bíblia ou do próprio capítulo.

### 13. Encher linguiça
Parágrafo que diz a mesma coisa duas ou três vezes com palavras
diferentes; parêntese que explica o que a cena já mostrou; personagem
que fala sobre o que sente em vez de dizer o que precisa; fala que
anuncia um assunto e não chega nele ("eu prefiro fazer, fazer é mais
fácil": fazer o quê?); despedida em que cada personagem ganha um
parágrafo de análise.
**Antídoto:** cada parágrafo precisa mover a cena ou dizer algo novo.
Diga uma vez, com clareza, e siga. Não é resumir nem ficar seco: é
diálogo e explicação sem voltas. Contagem de palavras nunca é meta.
Se um bloco some e a cena não perde nada, ele sai.

---

## PARTE 3 — Como aplicar

1. Lint primeiro; resolva os tiques com cota estourada.
2. Leia o capítulo bloco por bloco, com a lista acima. Marque, não
   conserte ainda.
3. Conserte trocando **a frase**, nunca a cena. Se para tirar um padrão
   for preciso mudar o que acontece, pare e pergunte à autora.
4. Fala: leia como o ator do audiolivro leria. Se soa como e-mail, reescreva.
5. Releia o bloco inteiro depois de consertar: corte de tique costuma
   deixar buraco de ritmo.
6. Relate à autora só o que mudou de sentido ou de tom. Troca de palavra
   não precisa de relatório.

## Quando NÃO usar

- Em canon, ficha, bíblia ou notas: isso é documento, não prosa.
- Em citação verbatim de capítulo já aprovado e gravado em áudio, sem a
  autora pedir: o áudio já existe.
- Para "melhorar" a voz da autora. Se um trecho dela tem um padrão desta
  lista e ela escolheu assim, fica.
