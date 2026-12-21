"""Cap 24: gera os diálogos Josh/Aurora em blocos contínuos (multi-speaker) e recorta
cada fala de volta para o seu {slug}.seg.wav, que o gerar-cap19.py costura com a narração.

Uso:  python3 blocos19.py [BLOCO ...] [--recortar] [--takes N]
      --recortar  só recorta de novo um bloco já gerado (custo zero)
      --takes N   gera N takes de cada bloco (blocoN.t1.wav ...) para a autora escolher;
                  o take 1 é o que entra no capítulo até ela escolher outro.
"""
import json, base64, subprocess, os, sys, re, difflib, unicodedata, time
import numpy as np, soundfile as sf

import importlib.util
_spec = importlib.util.spec_from_file_location("cap24", os.path.join(os.path.dirname(os.path.abspath(__file__)), "gerar-cap24.py"))
G = importlib.util.module_from_spec(_spec); _spec.loader.exec_module(G)

BASE = os.environ.get("GTTS_BASE", "/tmp/gtts") + "/gtts24"
OUT = BASE + "/blocos"; os.makedirs(OUT, exist_ok=True)
URL = "https://generativelanguage.googleapis.com/v1beta/models/gemini-2.5-flash-preview-tts:generateContent"
SR = 24000
VOZ = {"Josh": "Zubenelgenubi", "Aurora": "Leda", "Raj": "Algieba"}
NOME = {"JOSH": "Josh", "AU": "Aurora", "RAJ": "Raj"}
FORA_DO_BLOCO = {"RAJ"}  # (autora, 21/11) no bloco, falas do Raj saíram na voz do Josh: Raj fica fala por fala

# bloco: (primeira fala, última fala, direção de cena daquele momento)
GERAL = ("Leia em português do Brasil, com sotaque brasileiro, como uma cena de audiolivro de romance de época, "
         "interpretada por um ator e uma atriz, com naturalidade, como conversa de verdade, sem ler, em ritmo calmo, com pausas entre as falas. "
         "Os dois conversam em volume normal, médio, no mesmo nível um do outro: não sussurram, não cochicham, não falam alto. "
         "Josh tem vinte e um anos: voz de homem jovem, masculina, grave e aveludada, voz de peito, a mesma do começo ao fim, "
         "nunca fina, nunca fanha, nunca feminina, nunca mais velho; nunca animado, nunca recitando frases; "
         "as reticências são hesitações de verdade. ")
AU = "Aurora tem dezoito anos: voz suave, sem nenhuma infantilidade. "

# bloco: (primeira fala, última fala, direção de cena daquele momento)
FAIXAS = {
 "L1": ("h035", "h040", "Dentro de um lago, logo depois de um quase afogamento. " + AU + "Ele acabou de tirá-la da água: está ofegante, "
        "assustado de verdade, a voz rouca e gasta, chamando por ela. Ela tosse, sem fôlego, responde fraco, quase sem voz."),
 "L2": ("h053", "h062", "Fim de tarde, ele carrega a moça nos braços por um caminho no mato, de volta pra casa. " + AU + "Ela treme de frio "
        "e de susto. Ele fala curto, preocupado, contido. Ela fala devagar, sincera, ainda frágil; na última fala confessa que pensou "
        "no beijo dos dois e que ele seria o último."),
 "Q1": ("h087", "h097", "Fim de tarde, num quarto de fazenda; ela está na cama, se recuperando de um susto, e ele traz um chá. " + AU +
        "Ele está preocupado e sem jeito. Ela tenta aliviar com humor leve: 'Tô viva' sai como piada. Ele responde com uma bronca "
        "carinhosa ('Ah, Aurora...'), sério. Ela então responde sincera, tranquilizando."),
 "Q2": ("h099", "h110", "Fim de tarde, no quarto. " + AU + "Ela, terna e decidida, pede que ele escute o coração dela. Ele resiste, "
        "lembrando que combinaram ser só amigos; ela rebate, teimosa, no mesmo tom. 'Josh!' é ela rebatendo o 'Aurora' dele. "
        "Depois ela agradece, com a voz embargada de alívio, e diz que ele já pode levantar."),
 "Q3": ("h112", "h126", "Fim de tarde, no quarto; ele está com o rosto encostado no peito dela. " + AU + "Ele fala devagar, com emoção "
        "contida, à beira de se declarar, e interrompe a frase no meio. Ela hesita antes de perguntar 'Por quê?'. O 'Tudo bem' dela "
        "sai com uma pontinha de tristeza. Depois, ele confessa o medo de ter perdido ela; ela pede o beijo, curta e firme."),
 "Q4": ("h128", "h148", "Fim de tarde, no quarto, os dois se beijando. " + AU + "Ele tenta lembrar que a mãe está lá embaixo, dividido "
        "entre desejo e juízo, a voz grave e carregada; o 'Aurora... a gente não pode' sai manso, contido, quase um pedido. Ela responde curto, decidida, sem medo. Tensão crescente, contida, "
        "respirações entre as falas."),
 "Q5": ("h150", "h156", "Fim de tarde, no quarto; tensão máxima entre os dois. " + AU + "Ele pede pra ela parar, rouco, quase implorando, "
        "sem fôlego. Ela, ofegante, não quer parar. No fim, ela cede, baixinho, em protesto, a contragosto."),
 "Q6": ("h159", "h181", "Fim de tarde, no quarto, depois de pararem. " + AU + "Ele começa com desejo contido ('Deus do céu'), e fala sério e sincero sobre esperar e conversar com o "
        "pai dela; os dois ainda ofegantes, emocionados. Quando ela fala em casar, ele pergunta se ela sabe o que está dizendo: com amor e espanto, não como recusa. Quando ela diz que vai casar com ele, sai com uma clareza calma e firme. "
        "Ele responde emocionado, segurando o choro."),
}

_PREF = re.compile(r"^Diga[^:]*:\s*")
def _limpa(t): return _PREF.sub("", t).strip()

def montar():
    ordem = [s[0] for s in G.SEG]
    por = {s[0]: s for s in G.SEG}
    blocos = {}
    for bid, (a, b, direc) in FAIXAS.items():
        # corta no take colado e em pedaços de no máximo 8 falas (autora, 19/11: bloco longo
        # faz o Josh derivar para voz de moça)
        pedacos = [[]]
        for sl in ordem[ordem.index(a):ordem.index(b) + 1]:
            _, vk, t, _ = por[sl]
            if t.startswith("CLIP:"):
                pedacos.append([])
            elif vk in NOME:
                pedacos[-1].append((sl, NOME[vk], _limpa(t)))
        finais = []
        for pc in pedacos:
            if not pc: continue
            atual = []
            for ln in pc:
                if atual and (len(atual) >= 7 or sum(len(t) for _, _, t in atual) + len(ln[2]) > 750):
                    finais.append(atual); atual = []
                atual.append(ln)
            if atual: finais.append(atual)
        # o modo de diálogo exige dois falantes: bloco de um falante só se junta ao vizinho
        i = 0
        while i < len(finais):
            if len({f for _, f, _ in finais[i]}) < 2 and len(finais) > 1:
                j = i - 1 if i > 0 else i + 1
                a_, b_ = sorted((i, j))
                finais[a_:b_ + 1] = [finais[a_] + finais[b_]]
                i = 0; continue
            i += 1
        for i, pc in enumerate(finais):
            blocos[bid if len(finais) == 1 else f"{bid}.{i + 1}"] = (direc, pc)
    return blocos

BLOCOS = montar()

def gera(bid, sufixo=""):
    direc, linhas = BLOCOS[bid]
    texto = GERAL + direc + "\n\n" + "\n".join(f"{f}: {t}" for _, f, t in linhas)
    body = {"contents": [{"parts": [{"text": texto}]}], "generationConfig": {"responseModalities": ["AUDIO"],
            "speechConfig": {"multiSpeakerVoiceConfig": {"speakerVoiceConfigs": [
                {"speaker": f, "voiceConfig": {"prebuiltVoiceConfig": {"voiceName": VOZ[f]}}} for f in sorted({f for _, f, _ in linhas})]}}}}
    req = f"{OUT}/{bid}{sufixo}.req"; js = f"{OUT}/{bid}{sufixo}.json"; json.dump(body, open(req, "w"))
    k = os.environ.get("GKEY"); u = URL + ("?key=" + k if k else "")
    for t in range(2):
        subprocess.run(["curl", "-sS", "-X", "POST", u, "-H", "Content-Type: application/json", "-d", "@" + req, "-o", js], timeout=300)
        d = json.load(open(js))
        try:
            pcm = base64.b64decode(d["candidates"][0]["content"]["parts"][0]["inlineData"]["data"])
            a = np.frombuffer(pcm, dtype=np.int16).astype(np.float32) / 32768
            chars = sum(len(t) for _, _, t in linhas)
            if len(a) / SR > chars / 6 + 8:  # o modelo "embalou" (cap 19, S3.3 saiu com 8 min): refaz
                print("LONGO DEMAIS", bid, round(len(a) / SR), "s para", chars, "caracteres"); continue
            sf.write(f"{OUT}/{bid}{sufixo}.wav", a, SR); return a
        except Exception:
            dump = json.dumps(d)
            print("falhou", bid, dump[:200])
            if "RESOURCE_EXHAUSTED" in dump: print("COTA_ESGOTADA"); sys.exit(3)
            time.sleep(10)
    return None

LIMITE_JOSH_HZ = 120
PISO_JOSH_HZ = 85  # abaixo disso ele soa grosso, mais velho (cap 19, 'Não. Não consegui.')  # o Josh fica por volta de 100 Hz; acima de 130 já soa feminino

def f0(a, sr=SR):
    fr = []; n = 2048
    for i in range(0, len(a) - n, 1024):
        x = a[i:i + n]
        if np.sqrt((x ** 2).mean()) < 0.03: continue
        c = np.correlate(x, x, "full")[n - 1:]; lo, hi = sr // 350, sr // 60
        fr.append(sr / (lo + np.argmax(c[lo:hi])))
    return int(np.median(fr)) if fr else 0

def ouvir(a):
    global _m
    from faster_whisper import WhisperModel
    if _m is None: _m = WhisperModel("small", device="cpu", compute_type="int8")
    a16 = np.interp(np.arange(0, len(a), SR / 16000), np.arange(len(a)), a).astype(np.float32)
    return " ".join(x.text for x in _m.transcribe(a16, language="pt")[0])

_enc = None
REF_JOSH = None
LIMITE_TIMBRE = 0.86  # semelhança com as falas do Josh aprovadas pela autora (cap 20: mãe, Berta, Matias, Casandra...)

def timbre(a):
    """Semelhança (0–1) do timbre desta fala com o Josh aprovado."""
    global _enc, REF_JOSH
    from resemblyzer import VoiceEncoder, preprocess_wav
    if _enc is None:
        _enc = VoiceEncoder("cpu", verbose=False)
        REF_JOSH = np.load(os.path.join(os.path.dirname(os.path.abspath(__file__)), "ref-josh-timbre.npy"))
    a16 = np.interp(np.arange(0, len(a), SR / 16000), np.arange(len(a)), a).astype(np.float32)
    return float(_enc.embed_utterance(preprocess_wav(a16, 16000)) @ REF_JOSH)

def bate_texto(t, a):
    """Proporção do texto que a transcrição confirma (pega trecho inventado, duplicado ou cortado)."""
    h = norm(ouvir(a)); e = norm(t)
    r = difflib.SequenceMatcher(None, e, h, autojunk=False).ratio()
    return r

def norm(t):
    t = unicodedata.normalize("NFKD", t.lower()); t = "".join(c for c in t if not unicodedata.combining(c))
    return re.sub(r"[^a-z0-9 ]", " ", t).split()

_m = None
def recorta(bid, a):
    global _m
    from faster_whisper import WhisperModel
    if _m is None: _m = WhisperModel("small", device="cpu", compute_type="int8")
    _, linhas = BLOCOS[bid]
    a16 = np.interp(np.arange(0, len(a), SR / 16000), np.arange(len(a)), a).astype(np.float32)  # whisper quer 16 kHz
    segs, _ = _m.transcribe(a16, language="pt", beam_size=5, word_timestamps=True)
    hyp = [(x, w.start, w.end) for s in segs for w in s.words for x in norm(w.word)]
    exp = [(x, i) for i, (_, _, t) in enumerate(linhas) for x in norm(t)]
    sm = difflib.SequenceMatcher(None, [x for x, _ in exp], [x for x, _, _ in hyp], autojunk=False)
    first = {}; last = {}
    for blk in sm.get_matching_blocks():
        for k in range(blk.size):
            li = exp[blk.a + k][1]; _, s, e = hyp[blk.b + k]
            first.setdefault(li, s); last[li] = e
    n = len(linhas); cuts = [0.0]
    for i in range(1, n):
        if i not in first or (i - 1) not in last:
            print("ALINHAMENTO FALHOU", bid, linhas[i][0]); return False
        cuts.append((last[i - 1] + first[i]) / 2)
    cuts.append(len(a) / SR)
    os.makedirs(f"{BASE}/anteriores", exist_ok=True)
    for i, (slug, _, _) in enumerate(linhas):
        if os.path.exists(f"{BASE}/{slug}.seg.wav") and not os.path.exists(f"{BASE}/anteriores/{slug}.seg.wav"):
            os.replace(f"{BASE}/{slug}.seg.wav", f"{BASE}/anteriores/{slug}.seg.wav")
        sf.write(f"{BASE}/{slug}.seg.wav", a[int(cuts[i] * SR):int(cuts[i + 1] * SR)], SR)
    print("ok", bid, [round(float(c), 1) for c in cuts])
    return True

if __name__ == "__main__":
    args = sys.argv[1:]
    takes = int(args[args.index("--takes") + 1]) if "--takes" in args else 1
    so_recorte = "--recortar" in args
    alvo = [k for x in args for k in BLOCOS if k == x or k.startswith(x + ".")] or list(BLOCOS)
    for bid in alvo:
        if so_recorte:
            a = sf.read(f"{OUT}/{bid}.wav", dtype="float32")[0]
        else:
            a = None
            falhou = False
            for t in range(1, takes + 1):
                x = gera(bid, f".t{t}" if takes > 1 else "")
                if x is None: print("FALHOU, pulando bloco", bid); falhou = True; break
                if a is None: a = x
            if falhou: continue  # segue pros próximos blocos em vez de matar o processo inteiro
            if takes > 1: sf.write(f"{OUT}/{bid}.wav", a, SR)
        if not recorta(bid, a) or so_recorte: continue
        for tent in range(1):  # cap 24, 1ª passada: só confere e imprime; cota curta, refaz à mão depois da escuta
            prob = []
            for sl, f, t in BLOCOS[bid][1]:
                x = sf.read(f"{BASE}/{sl}.seg.wav", dtype="float32")[0]
                if bate_texto(t, x) < 0.6: prob.append((sl, "texto não bate: " + ouvir(x)[:50]))
                if f == "Aurora":  # falante trocado: a fala da Aurora saiu na voz do Josh
                    hz = f0(x)
                    if 0 < hz < 150: prob.append((sl, f"Aurora com {hz} Hz"))
                    continue
                if f != "Josh": continue  # Raj e outros não passam pela régua do Josh
                hz = f0(x)
                if hz > LIMITE_JOSH_HZ or 0 < hz < PISO_JOSH_HZ: prob.append((sl, f"{hz} Hz"))
                try: tb = timbre(x)
                except ImportError: tb = 1.0  # resemblyzer ausente neste contêiner: só Hz + escuta
                # fala curta (menos de 2,5 s) dá semelhança baixa mesmo quando está certa: régua mais branda
                dur = len(x) / SR
                lim = LIMITE_TIMBRE if dur >= 2.5 else 0.70
                # fala de menos de 1,5 s ("Amigos.", "Sou.", "Nada.") não tem voz suficiente para medir timbre
                if dur >= 1.5 and tb < lim: prob.append((sl, f"timbre {tb:.2f}"))
                if "Aurôra" in t and "aurora" not in norm(ouvir(x)): prob.append((sl, "nome: " + ouvir(x)[:40]))
            if not prob: break
            if tent == 0: print("CONFERIR NA ESCUTA", bid, prob); break
            print("REFAZENDO", bid, prob)
            a = gera(bid)
            if a is None or not recorta(bid, a): break
