import json, base64, subprocess, os, wave, time, numpy as np, soundfile as sf

BASE = os.environ.get("GTTS_BASE", "/tmp/gtts") + "/gtts22"
SCR = os.environ.get("GTTS_BASE", "/tmp/gtts")
URL = "https://generativelanguage.googleapis.com/v1beta/models/gemini-2.5-flash-preview-tts:generateContent"
SR = 24000
# cap 22 — vozes escolhidas pela autora em 09/12 (Casandra Autonoe, Meridiana Callirrhoe, Matias Puck, Joseph Orus); antes: Meridiana (Aoede), Joseph (Orus, escolha da autora), Matias (Zephyr; Sadachbia saiu homem adulto, 60–135 Hz); Casandra ao vivo (Pulcherrima)
V = {"N": "Vindemiatrix", "AU": "Leda", "EL": "Gacrux", "RAJ": "Algieba",
     "JOSH": "Zubenelgenubi", "DYLAN": "Achird",
     "HELLE": "Achernar", "LARSEN": "Kore",
     "DAHL": "Callirrhoe", "MIK": "Sulafat", "FRED": "Autonoe", "LOV": "Laomedeia", "CAS": "Autonoe", "SOL": "Despina", "ING": "Aoede", "CR1": "Erinome", "CR2": "Callirrhoe", "CR3": "Zephyr", "JOSHW": "Zubenelgenubi", "NM": "Vindemiatrix", "ERIK": "Iapetus", "HJ": "Puck", "LYK": "Zephyr", "VIB": "Laomedeia", "LUN": "Sulafat", "MER": "Callirrhoe", "JOSEPH": "Orus", "MAT": "Puck"}
NARR_AF = "asetrate=24000*0.88,aresample=24000,atempo=1.1364"  # narradora grave

def tts(slug, voice, text, tries=4):
    body = {"contents": [{"parts": [{"text": text}]}],
            "generationConfig": {"responseModalities": ["AUDIO"],
                "speechConfig": {"voiceConfig": {"prebuiltVoiceConfig": {"voiceName": voice}}}}}
    reqf = f"{BASE}/{slug}.req"; outf = f"{BASE}/{slug}.json"
    json.dump(body, open(reqf, "w"))
    for t in range(tries):
        try:
            subprocess.run(["curl", "-sS", "--retry", "3", "-X", "POST", URL+("?key="+os.environ["GKEY"] if os.environ.get("GKEY") else ""),
                            "-H", "Content-Type: application/json",
                            "-d", "@" + reqf, "-o", outf], check=True, timeout=180)
        except subprocess.SubprocessError:
            if t < tries - 1: time.sleep(5); continue
            print("CURL FALHOU", slug); return None
        try:
            d = json.load(open(outf))
        except json.JSONDecodeError:  # o curl --retry às vezes junta duas respostas no mesmo arquivo
            raw = open(outf).read(); d = {"error": raw[:300]}
            if "RESOURCE_EXHAUSTED" in raw or '"code": 429' in raw:
                print("FALHOU", slug, "429 cota esgotada"); return None
        try:
            pcm = base64.b64decode(d["candidates"][0]["content"]["parts"][0]["inlineData"]["data"])
            return np.frombuffer(pcm, dtype=np.int16).astype(np.float32) / 32768.0
        except Exception:
            if "RESOURCE_EXHAUSTED" not in json.dumps(d) and not text.startswith('"'):
                text = '"' + text + '"'
                body["contents"][0]["parts"][0]["text"] = text
                json.dump(body, open(reqf, "w"))
            if t < tries - 1:
                time.sleep(20 if "RESOURCE_EXHAUSTED" in json.dumps(d) else 4); continue
            print("FALHOU", slug, json.dumps(d)[:160]); return None

def apply_af(a, slug, af):
    sf.write(f"{BASE}/{slug}_raw.wav", a, SR)
    subprocess.run(["ffmpeg","-y","-i",f"{BASE}/{slug}_raw.wav","-af",af,
                    f"{BASE}/{slug}_p.wav","-loglevel","error"],check=True)
    b,_ = sf.read(f"{BASE}/{slug}_p.wav", dtype="float32")
    return b.mean(axis=1) if b.ndim>1 else b

def load(p):
    b,_ = sf.read(p, dtype="float32"); return b.mean(axis=1) if b.ndim>1 else b

def sil(sec): return np.zeros(int(sec*SR), dtype=np.float32)

MEM_AF = "highpass=f=240,lowpass=f=3200,aecho=0.8:0.6:55:0.3,volume=0.72"
J = "Diga com voz masculina grave e firme, de um homem de vinte e um anos: "
BR = "Diga em português do Brasil, com sotaque brasileiro: "
AI = "Diga em português do Brasil, com sotaque brasileiro, num tom sincero e contido, sem animação: "
ELP = "Diga com voz de senhora madura, grave e contida: "
JHS = "Diga com voz de rapaz de vinte e um anos, grave e calma, com humor seco: "
JCP = "Diga com voz de rapaz de vinte e um anos, grave e calma, lendo baixinho uma carta para a mãe: "
VB = "Diga em português do Brasil, com sotaque brasileiro, com alegria espontânea: "
P1 = "Diga com voz de homem jovem, grave, baixa e aveludada, calma, sem animação: "
INT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "ref-josh-aurora-intenso.wav")
CASP = "Diga com voz de mulher de cinquenta anos, mãe de fazenda do interior, calorosa, firme e direta, com sotaque do interior, puxando o R: "
MERP = "Diga em português do Brasil, com voz de moça de vinte anos do interior, espontânea e moleca: "
JSP = "Diga com voz de homem de vinte e quatro anos, grave, sério e cortês: "
MTP = "Diga com voz de menino de treze anos, garoto, voz de moleque que ainda não engrossou, curioso e direto: "
DYP = "Diga com voz de rapaz de dezenove anos, com humor seco e preguiçoso: "
SEG = [
 ('f001', 'N', 'Você está ouvindo O Afilhado. Uma produção Romance no Bolso. Capítulo vinte e dois: A fazenda.', 1.2),
 ('f002', 'N', 'Este capítulo continua nos olhos de Aurora. No capítulo anterior, ela e a prima Vibêke partiram de Copenhague com Josh, numa carruagem, para passar duas semanas em Sorô, na fazenda da família dele. Foram oito horas de estrada. A Vibêke dormiu no ombro de Aurora quase o caminho inteiro, e, no chão da carruagem, a bota de Josh encostou na botinha dela. Nenhum dos dois tirou o pé.', 1.0),
 ('f003', 'N', 'Aurora reconheceu pela mudança do som que estavam chegando. O cascalho que vinha rolando sob a carruagem havia oito horas começou a ralear, depois ficou irregular, depois cedeu lugar à terra batida. O ruído da roda virou um som mais surdo, mais quente. Os pássaros se aproximaram. O cheiro mudou, também: a poeira clara da estrada principal deu lugar a outra coisa, mais funda, com palha, com fumaça leve de fogão a lenha lá longe, com maçã madura que Aurora ainda não enxergava, mas que já reconhecia pelo nariz.', 0.25),
 ('f004', 'N', 'Vibêke, que tinha dormido cinco das oito horas no ombro de Aurora, acabou de acordar com os cabelos do lado esquerdo achatados, como se tivessem sido prensados a ferro. Sentou-se mais reta. Espreitou pela janela, e disse, com voz de menina diante de presente:', 0.25),
 ('f005', 'VIB', VB + 'Aurora. Aurora, olha!', 0.3),
 ('f006', 'N', 'Aurora olhou. A casa apareceu numa curva. Pedra na metade de baixo, madeira escurecida na metade de cima, telhado de palha como Josh tinha descrito, três vezes reconstruído pelo pai dele, Henrik, com as próprias mãos, antes da febre. O celeiro à esquerda, mais largo do que Aurora imaginara. À direita, começando logo depois da casa, a primeira fileira de macieiras: árvores velhas, tortas, carregadas. O pomar continuava pra dentro do horizonte, e Aurora não conseguiu ver onde acabava.', 0.25),
 ('f007', 'N', 'A carruagem parou.', 0.4),
 ('f008', 'N', 'Josh tinha viajado as oito horas inteiras de frente pra Aurora, sozinho no banco oposto, de costas pra direção do movimento, e os dois tinham trocado olhares quase a viagem inteira. Aurora tinha catalogado o que tinha pra catalogar na luz fraca da carruagem: o cílio loiro-ruivo que escurecia perto da raiz; a unha do polegar cortada tão curta na partida que a ponta ainda estava em carne viva; o jeito que os olhos dele ficavam mais verdes quando o sol entrava pela cortina; a mão larga aberta no joelho, com o nó dos dedos ainda marcado por um arranhão antigo da pérgola de maio.', 0.25),
 ('f009', 'N', 'Josh tinha olhado de volta sem disfarçar. Quando Vibêke dormiu, Josh esticou meio centímetro a perna e deixou a bota encostar no canto da botinha fina de Aurora, sem querer. Ou sem querer querer. Aurora não tirou o pé. Josh não tirou o dele. Seguiram assim, a bota e a botinha encostadas, pelas seis horas seguintes. Mas agora, com a carruagem parada e o ar quente entrando pela janela, e Vibêke já de pé tentando alcançar a porta antes do cocheiro, Josh olhou pra Aurora. Calmo. Tinha chegado em casa. E disse:', 0.25),
 ('f010', 'JOSH', P1 + 'Eu desço primeiro. Eu te dou a mão.', 0.3),
 ('f011', 'N', 'Aurora assentiu com a cabeça.', 0.3),
 ('f012', 'N', 'Josh abriu a porta. Pisou no chão de Sorô e desviou de um buraco que estava ali fazia décadas. Conhecia o caminho. Estendeu a mão pra Vibêke; Vibêke pulou pra fora sem precisar de mão e foi conversar com o cocheiro. Josh esperou. Esperou Aurora descer pelo estribo até onde ele estava e então, com uma firmeza nova, pegou a mão dela.', 0.25),
 ('f013', 'N', 'Era a mesma mão. Aurora reconheceu na palma. Mas o aperto era outro. Na Brédigueide, todas as vezes, no salão dos Frederiksen, no degrau da pérgola, na partida daquela manhã, o aperto tinha sido o de um hóspede recebendo uma anfitriã. Cortesia precisa, sem reivindicação. Aqui era outra coisa. Aqui o aperto dizia bem-vinda. Dizia entra. Dizia isto também é meu, e eu estou te recebendo. Aurora pisou na terra dos Rássel com a mão de Josh fechada na sua, e por um segundo, um segundo que não devia ter durado o que durou, deixou os dedos esquecerem que tinham que soltar.', 0.25),
 ('f014', 'N', 'Josh soltou primeiro. Deu um passo à frente. E Casandra, a mãe dele, apareceu na soleira.', 1.0),
 ('f015', 'N', 'Não era a Casandra que Aurora tinha desenhado na cabeça depois daquela madrugada na cozinha, quando Josh tinha falado da mãe com a caneca girando entre as duas mãos: uma mulher reservada, que levava tudo pra dentro pra não pôr nos outros, que falava pouco, porque bastava um olhar dela e a casa inteira entendia. A Casandra real era menor. Mãos vermelhas, de quem tinha acabado de fazer alguma coisa. Sopa? Massa de pão? Aurora não saberia. Cabelos castanhos presos com um lenço azul-claro lavado mil vezes. Um avental que tinha sido novo um dia.', 0.25),
 ('f016', 'N', 'Casandra desceu os dois degraus do alpendre. Cinco meses em cada um.', 0.25),
 ('f017', 'N', 'Foi rápido, foi o que dura entre uma respiração e outra, mas Aurora viu: Casandra colocou as duas mãos no rosto do filho e olhou. Sem dizer nada. Cinco meses de saudade caindo de uma vez do peito dela, pelos olhos, pro rosto do Josh. Casandra não chorou. A respiração falhou de leve, e foi a coisa mais íntima que Aurora tinha visto entre mãe e filho na vida toda. Casandra disse, com a voz baixa:', 0.25),
 ('f018', 'CAS', CASP + 'Chegou. Deixa eu olhar pra você.', 0.3),
 ('f019', 'N', 'Josh deixou. Não disse nada. Depois a mãe puxou o filho pra um abraço que durou exatamente o que ela precisou que durasse, com a mão espalmada nas costas dele, e Aurora pensou que aquela mão era a mão que tinha escrito cartas toda semana pra essa casa não esquecer que o filho do meio estava em Copenhague.', 0.25),
 ('f020', 'N', 'Casandra soltou. Limpou os olhos sem ter chorado. Virou pra Aurora e pegou a mão dela com as duas mãos. As mãos eram vermelhas e quentes.', 0.25),
 ('f021', 'CAS', CASP + 'Senhorita Svensson. Esta casa é sua enquanto você quiser. Não tem cerimônia comigo. Eu não sei fazer cerimônia.', 0.3),
 ('f022', 'N', 'Era sem floreio. Aurora reconheceu Josh ali: a hospitalidade dos Rássel não tinha verniz. Era essa. Disse obrigada com a única voz que coube. Casandra repetiu, com a mesma sinceridade, com Vibêke. E Vibêke abraçou Casandra antes que Casandra abraçasse Vibêke, porque era assim que Vibêke chegava em qualquer lugar.', 0.25),
 ('f023', 'N', 'Foi nesse momento que Aurora ouviu a corrida. Vinha do pomar. Passos rápidos na terra, alguém respirando alto. Uma moça loira, de cabelo preso meio caindo, vestido bege, cesta de maçãs no braço, e descalça. Aurora soube na hora quem era, porque Josh tinha contado. Meridiana, a irmã, de vinte anos. Ela gritou de longe:', 0.25),
 ('f024', 'MER', MERP + 'Josh! Josh, você chegou!', 0.3),
 ('f025', 'N', 'Josh já estava sorrindo. O sorriso torto. O que o irmão Dylan tinha apelidado de cara de idiota satisfeito. Aurora tinha visto aquele sorriso na cozinha de madrugada, na bibliotéca, na pérgola. Mas nunca o tinha visto inteiro. Nunca pra outra pessoa, sem freio nenhum.', 0.25),
 ('f026', 'N', 'Meridiana derrubou a cesta. Algumas maçãs rolaram pela terra. Pulou no irmão, como se tivesse seis anos no corpo, e não vinte, e Josh, que era um homem alto, de ombro largo, pegou a irmã no ar e girou.', 0.4),
 ('f027', 'N', 'E foi aí que Aurora viu. Talvez três segundos. Quatro. Viu o linho da camisa de Josh esticar nas costas dele quando o braço apertou Meridiana contra o peito. Viu o desenho do músculo da omoplata aparecer e desaparecer sob o tecido com o giro. Viu a linha do braço, a linha que carregava a irmã no ar como se ela pesasse o mesmo que a cesta de maçãs, e era a linha de um corpo que Aurora tinha visto uma vez só na vida: a tarde de maio em que Josh tinha escorado a pérgola do jardim sozinho, segurando uma viga rachada que cedia debaixo das glicínias. A tarde em que Aurora tinha descido o jardim com a desculpa de verificar a pérgola, que ela não estava verificando coisa nenhuma. Aquela tarde tinha sido a primeira vez. Esta era a segunda.', 0.25),
 ('f028', 'N', 'Nas manhãs da cozinha, Josh estava sentado, com a caneca, com o livro. Aurora conhecia Josh sentado. Mas Josh em movimento, segurando, erguendo, carregando, era outro Josh. Um Josh de quem ela tinha tido uma fagulha em maio, e que Copenhague tinha enfiado de novo num casaco de gola alta antes que ela pudesse entender. Aqui o casaco não estava. Aqui era linho fino, simples, amassado da viagem, e o linho não tinha mentido.', 0.3),
 ('f029', 'N', 'Aurora desviou o olhar. Tarde demais.', 0.4),
 ('f030', 'N', 'Meridiana, que ajeitava o vestido depois que Josh a tinha posto no chão, ofegando de tanto rir e tanto correr, tinha visto. Não estava olhando pro irmão. Estava olhando pra Aurora. Tinha visto Aurora ver. Meridiana sorriu. Não falou nada. Ergueu as sobrancelhas pra Aurora, de leve, e voltou a ajeitar o vestido, como se não tivesse visto coisa nenhuma.', 0.25),
 ('f031', 'N', 'Meridiana se aproximou e estendeu a mão, suja de terra. Não tirou a terra. Tinha os olhos verdes, o mesmo verde dos olhos de Josh, só que mais claros.', 0.25),
 ('f032', 'MER', MERP + 'Você deve ser a Aurora. O Josh escreveu sobre você.', 0.3),
 ('f033', 'N', 'Aurora aceitou a mão suja. Não soube como devolver a frase. Apertou. Disse oi. Por dentro, o desmoronamento. Ele escreveu sobre ela. Toda semana? Algumas? Que palavras? Que tipo de frase? Aurora não perguntou. Meridiana fez a mesma coisa com Vibêke. Vibêke abraçou.', 0.25),
 ('f034', 'N', 'Atrás de Meridiana, na sombra da porta da casa, alguém saía agora pra varanda. Mais alto que Josh, mais quadrado nos ombros, ruivo de verdade, cabelo e barba puxados pra cobre, olhos azuis. Aurora soube antes do nome. Joseph, o irmão mais velho, cumprimentou com uma reverência curta, bem-ensinada:', 0.25),
 ('f035', 'JOSEPH', JSP + 'Senhorita Svensson. Bem-vinda.', 0.25),
 ('f036', 'N', 'E pra Vibêke, no mesmo tom:', 0.2),
 ('f037', 'JOSEPH', JSP + 'Senhorita Biérgue. Bem-vinda também.', 0.3),
 ('f038', 'N', 'A voz era mais baixa que a de Josh. Mais grave. Joseph não sorria, mas o que tinha no lugar do sorriso não era frieza. Era a seriedade do irmão mais velho que tinha segurado a casa sozinho nos quatro anos desde a morte do pai. Joseph olhou pra Aurora exatamente o tempo necessário pra cortesia, e o que Aurora viu nesse tempo foi o homem que Josh tinha descrito naquela cozinha: o que trabalha do escuro ao escuro, porque parar significa pensar, e pensar significa sentir. Aurora devolveu a reverência. Cortesia exata, do jeito que ela tinha sido treinada na Brédigueide. Joseph assentiu. Era tudo que Joseph ia fazer ali.', 0.4),
 ('f039', 'N', 'A pergunta seguinte veio do lado oposto do alpendre:', 0.2),
 ('f040', 'SFX', 'sfx/matias_cap22_f040.wav', 0.3),
 ('f041', 'N', 'Aurora virou. Tinha um menino no canto do alpendre. Magro, descalço também, loiríssimo, quase branco no sol, com olhos azuis tão claros que de longe pareciam cinza, e que olhavam Aurora sem nenhum filtro entre o pensamento e a boca. Treze anos. Aurora não precisou do Josh pra fazer a apresentação. Era Matias, o caçula.', 0.25),
 ('f042', 'AU', BR + 'Olá, Matias.', 0.3),
 ('f043', 'N', 'Matias inclinou meio centímetro a cabeça. Uma cortesia atrasada, feita pela metade.', 0.2),
 ('f044', 'SFX', 'sfx/matias_cap22_f044.wav', 0.25),
 ('f045', 'AU', BR + 'De poesia?', 0.25),
 ('f046', 'SFX', 'sfx/matias_cap22_f046.wav', 0.3),
 ('f047', 'N', 'Aurora riu. Foi pelo nariz, foi curto, foi a primeira risada do dia, e veio antes que ela tivesse tempo de decidir se era educado rir.', 0.25),
 ('f048', 'AU', BR + 'Gosto, sim. Eu adoraria ver.', 0.25),
 ('f049', 'SFX', 'sfx/matias_cap22_f049.wav', 0.25),
 ('f050', 'N', 'Casandra respondeu baixo, atrás de Aurora:', 0.2),
 ('f051', 'CAS', CASP + 'Vamos deixar a Aurora desfazer a mala antes, Matias.', 0.3),
 ('f052', 'N', 'Matias respirou. Aceitou. Voltou pro canto do alpendre.', 0.4),
 ('f053', 'N', 'E foi só então que Aurora reparou que tinha mais uma pessoa. Sentado no canto oposto da varanda, encostado num pilar, com uma faca pequena na mão e uma pera quase descascada. Cabelos loiros mais escuros, mais bagunçados, mais compridos. Olhos verdes também. Mas alguma coisa no jeito de olhar era do pai, porque Josh tinha descrito o riso seco do irmão como o riso do Henrik, e Aurora viu o esboço daquele riso antes mesmo dele dizer qualquer coisa. Era Dylan, o irmão de dezenove anos.', 0.25),
 ('f054', 'N', 'Dylan acabou de descascar a pera. Mordeu. Olhou Aurora de cima a baixo. Não como Erik a teria olhado num salão da Brédigueide, com aquele cálculo de pretendente medindo dote, sobrenome e altura. Sem cálculo. Dylan estava só olhando. E disse, mastigando:', 0.25),
 ('f055', 'DYLAN', DYP + 'Então essa é a famosa Aurora Svensson de Copenhague. Não imaginei tão pequena.', 0.3),
 ('f056', 'N', 'Josh interveio, em tom de aviso:', 0.2),
 ('f057', 'JOSH', JHS + 'Dylan. Olha os modos.', 0.3),
 ('f058', 'N', 'Dylan ergueu os ombros, sem soltar a faca nem a pera.', 0.2),
 ('f059', 'DYLAN', DYP + 'O que foi. Ela é pequena mesmo, ora. Não estou dizendo nada de mal.', 0.25),
 ('f060', 'N', 'E disse pra Aurora:', 0.2),
 ('f061', 'DYLAN', DYP + 'Seja bem-vinda à fazenda.', 0.3),
 ('f062', 'N', 'Aurora sentiu a porcelana da Brédigueide subir sozinha. Cortesia afiada. Não levantou a voz. Não levantou o queixo. Sorriu o sorriso que Madame Solberg teria aprovado em qualquer alpendre.', 0.25),
 ('f063', 'AU', BR + 'Obrigada. E você deve ser o Dylan. O Josh me avisou.', 0.3),
 ('f064', 'N', 'Dylan parou de mastigar por meio segundo. Aurora reconheceu o segundo. Dylan não tinha esperado a devolução. Engoliu a pera. Riu, o riso seco do Henrik, curto e baixo, sem mostrar dente, e apontou a faca na direção do Josh.', 0.25),
 ('f065', 'DYLAN', DYP + 'Avisou o quê?', 0.25),
 ('f066', 'N', 'Josh respondeu, seco:', 0.2),
 ('f067', 'JOSH', JHS + 'Tudo, Dylan. Avisei tudo.', 0.3),
 ('f068', 'N', 'Dylan voltou a descascar a pera. Pra ele o assunto tinha terminado, e o próximo já estava começando.', 0.2),
 ('f069', 'DYLAN', DYP + 'Sacanagem. Quem ganhou o nosso jogo, a Aurora ou eu?', 0.3),
 ('f070', 'N', 'Meridiana respondeu sem hesitar, do lado da cesta caída:', 0.2),
 ('f071', 'MER', MERP + 'Foi a Aurora, é claro.', 0.25),
 ('f072', 'DYLAN', DYP + 'Você está enviesada.', 0.25),
 ('f073', 'MER', MERP + 'Estou mesmo. Não tem como defender o Dylan.', 0.3),
 ('f074', 'N', 'Aurora não riu, mas algo subiu no peito dela que não era riso e que estava perto. Olhou pra Josh do outro lado do alpendre. Ele estava de pé, com a mão apoiada no parapeito, de olhos fechados. Não mais que meio segundo, e Aurora ia perder se piscasse. Mas não piscou. Josh não estava reagindo ao Dylan. Estava se contendo de reagir, porque qualquer reação maior entregaria, pra mãe, pra Meridiana e talvez até pro Joseph, que Aurora importava pra ele exatamente o que ele importava pra ela.', 0.25),
 ('f075', 'N', 'Casandra estava do lado do parapeito. Aurora não precisou virar pra saber que ela tinha visto o filho fechar os olhos. Casandra limpou as mãos no avental, devagar, e deu as ordens da casa:', 0.2),
 ('f076', 'CAS', CASP + 'Joseph, ajuda com os baús. Meridiana, leva a Aurora e a Vibêke pro quarto. Dylan, larga essa pera e tira a carruagem.', 0.3),
 ('f077', 'N', 'A casa entrou em movimento.', 1.0),
 ('f078', 'N', 'O quarto de Meridiana era pequeno e limpo. Cama de casal com colcha de retalhos. Janela única que dava pro pomar. Uma escrivaninha simples com um caderno aberto, uma caneta, dois ramos secos de alguma planta pendurados no batente. Não tinha lustre. Não tinha cortina grossa. Não tinha o cheiro de cera de móveis da Brédigueide. Meridiana falou, da porta:', 0.25),
 ('f079', 'MER', MERP + 'Vou dormir com a mamãe. Vocês duas ficam aqui. A cama é grande. Eu uso essa escrivaninha de manhã, mas eu pego o caderno daqui a pouco e levo pro meu quarto novo. Fica à vontade, Aurora. Eu volto em meia hora pra chamar pro jantar.', 0.3),
 ('f080', 'N', 'Saiu. Aurora ficou de pé no meio do quarto. Vibêke já estava abrindo o baú, e segurou um vestido azul-claro contra o próprio corpo, diante do espelho simples preso na parede.', 0.2),
 ('f081', 'VIB', VB + 'Aurora, esse pra hoje?', 0.25),
 ('f082', 'N', 'Aurora respondeu sem olhar:', 0.2),
 ('f083', 'AU', BR + 'Esse mesmo.', 0.3),
 ('f084', 'N', 'E foi até a janela. O pomar começava ali, a três metros do beiral. As macieiras seguiam em fileiras irregulares, e Aurora não viu onde acabavam. Mais ao fundo, num corredor de árvores, ela viu dois homens de costas. Joseph e Josh. Joseph falava devagar, com gestos curtos. Josh ouvia. Aurora não conseguia escutar nada, mas viu uma coisa que valia mais do que escutar: viu o ombro de Josh. O ombro de Josh estava relaxado.', 0.25),
 ('f085', 'N', 'Aurora nunca tinha medido o quanto aquele ombro tinha estado tenso na Brédigueide. Não tinha tido referência. Mas viu agora que, durante cinco meses inteiros, ele tinha passado com aquele ombro um centímetro mais alto do que precisava. Cinco meses de cuidado: o cuidado de hóspede com a casa do padrinho, o cuidado de afilhado com os modos que não eram dele de origem, o cuidado de não dar passo errado numa rotina que não era a sua. E, Aurora sabia agora, o cuidado de não olhar mais do que devia pra ela. O Josh do pomar era um Josh sem aquele esforço todo nas costas.', 0.25),
 ('f086', 'N', 'Aurora respirou fundo pela primeira vez no dia. Era terra, palha quente, maçã madura, fumaça leve do fogão a lenha. E mais alguma coisa que ela reconheceu sem saber que reconhecia: uma coisa que tinha estado no cheiro de Josh durante cinco meses, atrás do tabaco, atrás do sabão de Copenhague, e que Aurora nunca tinha sabido nomear. Era este cheiro. Era de onde ele vinha. Esta era a casa do Josh.', 1.0),
 ('f087', 'N', 'Na sala de jantar não tinha toalha bordada. Tinha uma toalha de linho cru, com uma mancha de azeite no canto que ninguém tinha se importado em esconder. A mesa era de madeira bruta, com marcas de faca antigas. Nove cadeiras. Uma estava na cabeceira. E a cabeceira estava vazia.', 0.25),
 ('f088', 'N', 'Aurora não precisou perguntar. Viu Casandra atravessar a sala com uma travessa de batatas, o vapor subindo em duas colunas finas, pousar a travessa no centro da mesa e, antes de sentar na cadeira ao lado, passar a mão devagar pelo encosto vazio da cabeceira. Não foi um gesto pra ser visto. Era um gesto feito todo dia, do mesmo jeito, e que tinha gasto o desenho da palma da mão dela na madeira escurecida. A cadeira do Henrik.', 0.25),
 ('f089', 'N', 'Aurora reconheceu o gesto pelo avesso. Era o gesto que a mãe dela, Eleonora, não fazia com a cadeira do Aarav, o irmão que Aurora tinha perdido.', 0.25),
 ('f090', 'N', 'Josh estava do outro lado da mesa, olhando pra Aurora exatamente no momento em que ela reconheceu. Aurora viu Josh perceber que ela viu. Ele sustentou o olhar pelo tempo que era seguro sustentar, com a casa inteira em volta. Depois desceu os olhos pro prato. Casandra organizou a mesa:', 0.2),
 ('f091', 'CAS', CASP + 'Senta, senta. Vibêke aqui do meu lado. Aurora ali, na frente do Josh. Matias entre o Josh e o Dylan. Joseph do meu outro lado. Meridiana de frente pra mim.', 0.3),
 ('f092', 'N', 'Sentaram. Aurora ficou de frente pra Josh, como na Brédigueide. Com a diferença de que aqui não tinha o pai dela presidindo a cabeceira, não tinha porcelana, não tinha cinco talheres de prata por pessoa, não tinha Eleonora à direita do marido medindo cada respiração. Tinha uma travessa de batata, um pão grande de casca grossa, uma terrina de sopa de cevada com cebolinha, uma jarra de água, um queijo que Aurora não soube nomear, e seis Rássels que começaram a falar todos ao mesmo tempo no momento em que Casandra encostou as costas na cadeira. Dylan começou, e a mãe respondeu do outro lado da mesa:', 0.3),
 ('f093', 'DYLAN', DYP + 'Mãe, a Liv mordeu o saco de ração de novo.', 0.2),
 ('f094', 'CAS', CASP + 'Era de se esperar, Dylan. Eu te avisei pra pôr no alto.', 0.2),
 ('f095', 'DYLAN', DYP + 'Eu pus no alto.', 0.2),
 ('f096', 'CAS', CASP + 'Não pôs, não.', 0.2),
 ('f097', 'DYLAN', DYP + 'Pus no alto, sim, mãe.', 0.2),
 ('f098', 'CAS', CASP + 'Dylan, se você pôs no alto, como é que a Liv mordeu?', 0.2),
 ('f099', 'DYLAN', DYP + 'Ela pulou.', 0.2),
 ('f100', 'CAS', CASP + 'A Liv não pula, Dylan.', 0.2),
 ('f101', 'DYLAN', DYP + 'Ela pulou, sim.', 0.2),
 ('f102', 'CAS', CASP + 'Pulou nada, Dylan.', 0.3),
 ('f103', 'N', 'Matias rachou de rir, com a colher de sopa no meio da boca, e a sopa fez aquele caminho de quase-engasgo que as crianças fazem quando riem sem terminar de engolir. Joseph estendeu a mão sem comentar e bateu duas vezes nas costas do irmão. Matias engoliu. Continuou rindo.', 0.25),
 ('f104', 'N', 'Aurora ficou três segundos sem comer, pra absorver. Não era só o falar mastigando. Era o fato de que ninguém esperava o outro acabar a frase. Ninguém cortava com decoro: cortava porque tinha alguma coisa pra dizer agora, e a coisa não esperava. Casandra não tentou organizar o trânsito da conversa. Ria pelo nariz enquanto Vibêke contava à Meridiana uma história sobre Viborg, que Meridiana ouvia de olhos arregalados, sem largar a colher.', 0.25),
 ('f105', 'N', 'Josh fez uma careta pra Meridiana com o garfo na boca. Meridiana riu de boca cheia e devolveu uma careta com o pão na bochecha. Aurora viu cinco meses virarem zero em três segundos. Matias tentou copiar a careta da irmã e errou. E Dylan, do meio da mesa, olhou pra Aurora:', 0.2),
 ('f106', 'DYLAN', DYP + 'Aurora. Como é que vocês comem na Brédigueide?', 0.25),
 ('f107', 'AU', BR + 'De boca fechada.', 0.3),
 ('f108', 'N', 'A sala caiu na risada. Até Joseph deixou o canto da boca subir meio milímetro. Dylan não se ofendeu:', 0.2),
 ('f109', 'DYLAN', DYP + 'Bom, então fica difícil pra você aqui.', 0.25),
 ('f110', 'AU', BR + 'Eu me adapto, Dylan.', 0.3),
 ('f111', 'N', 'Casandra estendeu a mão sem virar a cabeça e deu um cascudo de leve na nuca do Dylan, do jeito que devia fazer desde que o Dylan tinha aprendido a falar. Dylan reclamou. Ninguém deu atenção.', 0.25),
 ('f112', 'N', 'A travessa de batatas, depois de duas voltas pela mesa, ficou com uma única batata no centro. Matias estendeu a mão. Dylan estendeu a mão. Os dois esbarraram no garfo um do outro. Joseph estendeu o próprio garfo, espetou a batata, partiu em duas com a precisão de quem fazia isso desde que a Meridiana nasceu, e pôs as duas metades nos pratos dos dois irmãos. Sem palavra. Voltou pra sopa dele.', 0.25),
 ('f113', 'N', 'Matias riu. Dylan reclamou que a metade dele era menor. Era: Joseph tinha cortado de propósito. Dylan disse que ia se vingar. Alguém chutou alguém debaixo da mesa, e Matias deu um pulinho discreto e fitou Dylan com indignação.', 0.3),
 ('f114', 'N', 'Aurora não tinha palavra na cabeça pra como se sentia. Depois encontrou uma. A palavra era descansar. Aurora descansou.', 0.4),
 ('f115', 'N', 'Em algum momento, ela percebeu que ria. Não a risada de salão. Risada de verdade. Pelo nariz, pela boca, com o ombro pulando uma vez. Olhou pra Josh por reflexo, do jeito que se olha quando se ri sem decidir, e Josh estava olhando pra ela.', 0.25),
 ('f116', 'N', 'Olhando como ele não tinha olhado nenhuma vez na Brédigueide. Sem disfarce. Sem cortesia. Tinha a colher parada no meio do caminho, com a sopa esfriando dentro dela, e tinha esquecido de mastigar. Olhava pra Aurora como uma coisa que ele não esperava ver e que acabou de ver. Aurora rindo. Aurora leve. E Aurora viu Josh ver. E soube que aquela versão dela, a que ria pelo nariz e pela boca na mesa de uma fazenda da Zelândia, era a versão que Josh queria pra si.', 0.25),
 ('f117', 'N', 'Aurora segurou o olhar um segundo a mais do que devia. E percebeu que, se segurasse mais um, a mesa inteira ia ver o que ela estava vendo: o Josh com a colher parada no ar e a cara de bobo de quem tinha esquecido onde estava. Então, pra disfarçar, baixou os olhos pro prato e se virou pra Casandra, com a voz firme, no automático de uma vida de treino:', 0.2),
 ('f118', 'AU', BR + 'A senhora me ensina essa sopa de cevada antes de eu ir embora?', 0.3),
 ('f119', 'N', 'Casandra disse que ensinava, sim, era só acordar cedo, e a mesa voltou a falar toda ao mesmo tempo. Ninguém reparou em mais nada. Só Meridiana, que sorriu pro próprio prato.', 1.0),
 ('f120', 'N', 'Quando o jantar acabou, Vibêke subiu pra ajudar Meridiana a levar as coisas da escrivaninha pro quarto novo, e Casandra foi pra cozinha com Joseph organizar a manhã seguinte. Aurora pediu licença pra tomar um ar antes de dormir. Casandra disse:', 0.2),
 ('f121', 'CAS', CASP + 'Vai. Tem um caminho de pedra que sai da porta dos fundos. Segue ele, que ele te leva pro meio do pomar. Não passa do pomar.', 0.3),
 ('f122', 'N', 'Aurora prometeu. Casandra apertou o ombro dela antes que ela saísse. Apertou e soltou. Aurora respirou diferente no caminho da porta. Saiu.', 0.4),
 ('f123', 'N', 'O pomar à noite era outra criatura. As macieiras viravam recortes escuros contra o céu azul-marinho, sem detalhe por dentro, só contorno. A lua estava quase cheia. O cheiro era mais forte, porque maçã se anuncia mais de noite, quando o ar esfria. E algum bicho pequeno passou correndo na grama, atrás da fileira do meio, sem aparecer.', 0.25),
 ('f124', 'N', 'Aurora seguiu o caminho de pedra até o meio do pomar. Encontrou uma macieira maior do que as outras, mais velha, com o tronco torto. Não tinha banco. Sentou no chão, na grama. A terra era fria, e o tecido do vestido absorveu a frieza no mesmo segundo. Aurora não se levantou. Ficou três segundos de olhos abertos no escuro. Depois fechou os olhos.', 0.4),
 ('f125', 'N', 'Ouviu Josh chegar antes de ver. Sabia que era ele pelo compasso do andar. Tinha gravado aqueles passos ao longo de cinco meses, ouvindo Josh atravessar a Brédigueide; o ritmo dele era diferente do ritmo do pai dela, diferente do da Réle, a criada, diferente do de qualquer um na casa. Mas estes passos vinham descalços. Aurora percebeu pelo som que faltava, o da bota.', 0.25),
 ('f126', 'N', 'Abriu os olhos. Josh estava a três passos. Descalço. As calças dobradas até abaixo do joelho. A camisa do jantar aberta nos dois primeiros botões. O cabelo desgrenhado pelo vento da carruagem e pela mão da mãe mais cedo. Aurora reparou que o lobo da orelha esquerda dele tinha uma marca pequena, uma cicatriz fininha, que ela nunca tinha visto em cinco meses, porque em Copenhague o cabelo dele era sempre arrumado pra trás. Josh perguntou, baixo:', 0.2),
 ('f127', 'JOSH', P1 + 'Posso sentar aqui?', 0.3),
 ('f128', 'N', 'Aurora assentiu com a cabeça.', 0.25),
 ('f129', 'N', 'Josh sentou no chão ao lado dela. Não colado: uns trinta centímetros entre o ombro dele e o dela, do jeito que dois conhecidos do campo se sentariam debaixo de uma árvore. Os dois de frente pra fileira de macieiras. Aurora estava de botinhas finas de salão, que não eram pra grama, e que ela ia tirar amanhã, decidiu antes mesmo de saber que tinha decidido. A barra da saia tinha subido meio palmo no movimento de sentar, e ela sentiu a grama na panturrilha por um segundo.', 0.25),
 ('f130', 'N', 'Olhou de lado e reparou no pé descalço dele, esticado na grama. O calcanhar tinha terra. O peito do pé tinha um pêlo loiro fino, quase ruivo, que pegava a lua. A panturrilha aparecia por causa das calças dobradas. E Aurora pensou, com a clareza desonesta de quem já estava cansada demais pra mentir pra si mesma depois de oito horas de cascalho, que aquela panturrilha de Josh, naquele exato escuro azulado, era a coisa mais bonita que ela tinha visto na vida.', 0.25),
 ('f131', 'N', 'Aurora engoliu. Josh disse:', 0.2),
 ('f132', 'JOSH', P1 + 'Você está mais à vontade aqui.', 0.3),
 ('f133', 'N', 'Aurora pensou três segundos antes de responder. Não pensou no que ia dizer. Pensou se ia dizer.', 0.25),
 ('f134', 'AU', AI + 'É a sua família. A sua mãe me apertou a mão com as duas mãos dela e falou comigo como se já me conhecesse há anos. O Joseph cortou a batata no meio pros seus irmãos, sem comentar. O Matias perguntou se eu gosto de poesia. O Dylan disse que eu era pequena, sem medo de me ofender, e, de fato, não ofendeu.', 0.3),
 ('f135', 'N', 'Aurora parou. Encarou o escuro do pomar por meio segundo pra organizar a frase que vinha depois, e baixou a voz:', 0.2),
 ('f136', 'AU', AI + 'Mas não é só a sua família, Josh. É o que a sua família não faz. Em Copenhague eu tenho que ser polida o tempo todo. Qualquer movimento meu fora do padrão entra como prova de alguma coisa, e eu nunca consigo decidir do quê. Eu entro num salão e os olhos não chegam em mim como a filha do Ráge Svensson da Brédigueide. Chegam em mim como a moça que ninguém sabe encaixar. A pele errada. O olho errado. Os cabelos errados. A altura errada. Cortês todo mundo é. Mas cortesia é distância, Josh. Eu aprendi isso aos onze anos. Cortesia é o jeito que se trata quem entra num lugar sem caber direito nele. E a vida inteira eu fui tratada com cortesia.', 0.3),
 ('f137', 'N', 'Aurora respirou.', 0.2),
 ('f138', 'AU', AI + 'Aqui não. Aqui ninguém me olhou como peça difícil de classificar. A sua mãe me apertou a mão como aperta a mão de qualquer um. O Joseph me cumprimentou com a cortesia normal de um homem que recebe uma dama na casa dele, e não com a cortesia escolhida de quem está medindo o que pode dizer. O Matias me perguntou se eu gostava de poesia sem rodear o que queria saber. E o Dylan, Josh. O Dylan foi a primeira pessoa na vida que me disse uma coisa sobre o meu corpo sem rodear o que estava de verdade pensando. Eu sou pequena. Pra ele, eu sou pequena. Não sou exótica, não sou interessante, não sou difícil de descrever. Eu sou pequena. Foi a coisa mais comum do mundo. E foi a coisa mais nova que já me disseram.', 0.3),
 ('f139', 'N', 'Aurora parou de novo.', 0.2),
 ('f140', 'AU', AI + 'Eles são exatamente como são. Nenhum deles montou nada na minha frente. Eu não sabia que existia gente assim.', 0.3),
 ('f141', 'N', 'Josh ficou três segundos sem responder. Aurora viu o lado direito da maçã do rosto dele se mover, o lado que rachava primeiro quando o sorriso era de verdade.', 0.2),
 ('f142', 'JOSH', 'Existe. Tem essa fazenda inteira de gente assim.', 0.3),
 ('f143', 'N', 'Aurora esperou. Sabia que ele ia continuar.', 0.2),
 ('f144', 'JOSH', 'E tem em Copenhague também. Só que escondem.', 0.25),
 ('f145', 'AU', AI + 'Por quê, Josh?', 0.25),
 ('f146', 'N', 'Josh demorou um segundo.', 0.2),
 ('f147', 'JOSH', P1 + 'Porque quem não julga, no meio de uma cidade que julga, é olhado de lado. Quem te trata com naturalidade vira a próxima pessoa a ser estranhada nos salões. Demonstrar apoio à diferença, em Copenhague, é virar diferente. E a maioria das pessoas decentes que existem ali já aprendeu, ao longo da vida, a se proteger. Não vão te atacar. Mas também não vão se posicionar a seu favor em voz alta, porque o preço é alto demais. Então ficam caladas. Achando que calar é meio caminho do bem.', 0.4),
 ('f148', 'JOSH', P1 + 'E não é. Calar é metade do mal, dividida com a metade da boa consciência.', 0.3),
 ('f149', 'N', 'Aurora não tinha pensado nesses termos antes. Recebeu a frase devagar. Josh continuou, e a voz dele saiu mais quieta:', 0.2),
 ('f150', 'JOSH', P1 + 'E o seu pai, Aurôra. Acho que ele virou amigo do meu pai por isso.', 0.3),
 ('f151', 'N', 'Aurora levantou meio rosto. Josh estava de perfil pra ela, com os olhos fixos no escuro do pomar, como se pela primeira vez estivesse constatando aquilo.', 0.2),
 ('f152', 'JOSH', P1 + 'O seu pai chegou na Dinamarca com catorze anos. Carregou a origem dele como coisa a explicar pelo resto da vida em Copenhague. Mesmo casando com a filha do barão Biérgue, mesmo construindo a fortuna que construiu, em todo salão que ele entra, ele entra primeiro como indiano e depois como Ráge. Nunca os dois juntos sem ser nessa ordem.', 0.3),
 ('f153', 'N', 'Josh fez uma pausa.', 0.2),
 ('f154', 'JOSH', P1 + 'A minha mãe me contou, quando eu tinha uns nove ou dez anos, que a primeira vez que o seu pai apareceu na fazenda da gente, o meu pai estava no curral. Ele tinha vindo a Sorô por causa de uma sociedade comercial com uns conhecidos. A minha mãe não lembra exatamente. Eu não estava lá, óbvio. Não tinha nem nascido. Mas o meu pai recebeu o seu como recebia qualquer um que chegava na cozinha: ofereceu café, mandou sentar, perguntou da viagem. Não perguntou da origem. Não fez observação sobre cor de pele. Não comentou o sotaque. Tratou o seu pai como o homem que tinha entrado na sala dele, e ponto.', 0.3),
 ('f155', 'N', 'Josh respirou fundo.', 0.2),
 ('f156', 'JOSH', P1 + 'Eu acho que foi ali, Aurôra. Eu acho que naquela cozinha, com o meu pai oferecendo café sem ter feito uma única pergunta de origem, o seu pai encontrou, pela primeira vez em vinte anos de Dinamarca, um lugar onde ele podia ser ele mesmo sem ter que se justificar antes. E que por isso a amizade dos dois durou três décadas. Que por isso a minha mãe escreveu pra ele, que já era meu padrinho, dizendo que o afilhado estava precisando de estudo. E que por isso eu estou hoje em Copenhague.', 0.4),
 ('f157', 'N', 'Aurora ficou um tempo sem dizer nada. A frase entrou nela completa, como entra uma frase verdadeira: sem precisar de prova. Aurora não sabia exatamente como o pai e Henrik tinham se conhecido, não sabia o que o pai tinha sentido naquela primeira cozinha de Sorô. Mas a frase era verdadeira. E essa verdade descansou nela como descansa uma coisa que estava precisando descansar havia muito tempo. Quando falou, foi baixo.', 0.2),
 ('f158', 'AU', AI + 'Eu nunca tinha pensado assim do meu pai.', 0.3),
 ('f159', 'N', 'Josh esperou, em silêncio.', 0.2),
 ('f160', 'AU', AI + 'A minha mãe nunca pensou. Ninguém pensou. Em algum momento, todo mundo em Copenhague esqueceu que o meu pai chegou nesse país aos catorze anos, sozinho. Eu acho que eu também tinha esquecido. E hoje, com você falando, é como se o meu pai voltasse a ter origem. Não do jeito que é coisa a explicar. Do jeito que é história dele. Coisa boa.', 0.3),
 ('f161', 'N', 'Aurora olhou pra grama entre os joelhos. Respirou.', 0.2),
 ('f162', 'AU', AI + 'E o que vocês fazem aqui, Josh, eu nunca tinha visto. Vocês tratam quem chega como vocês mesmos. Não com cortesia. Sem cortesia. Cortesia é distância, como eu te disse. E ninguém pôs distância em mim hoje, em segundo nenhum do dia inteiro.', 0.3),
 ('f163', 'N', 'Silêncio. Aurora viu o pomo de adão do Josh se mexer. Viu o pulso da têmpora dele bater mais rápido. Sabia que ele tinha ouvido. Aurora respirou. A frase seguinte saiu sozinha. Não tinha sido planejada.', 0.2),
 ('f164', 'AU', AI + 'Eu queria caber em mais algum lugar do mundo, Josh, do jeito que eu cabi aqui hoje.', 0.5),
 ('f165', 'N', 'Silêncio. Aurora ouviu Josh respirar fundo. Era uma respiração que ela tinha aprendido a reconhecer: a inspiração mais funda do que o costume, a que Josh dava antes de dizer uma coisa difícil.', 0.3),
 ('f166', 'JOSH', 'CLIP:josh_aurora', 0.3),
 ('f167', 'AU', AI + 'Oi, Josh.', 0.3),
 ('f168', 'JOSH', 'Eu...', 0.2),
 ('f169', 'N', 'Josh parou no meio da palavra. Aurora virou meio rosto pra olhar ele de lado. Josh continuava com os olhos fixos no escuro do pomar. A mandíbula travada.', 0.2),
 ('f170', 'JOSH', 'Não. Esquece.', 0.25),
 ('f171', 'AU', AI + 'Não o quê?', 0.25),
 ('f172', 'JOSH', 'Não é hora.', 0.25),
 ('f173', 'AU', AI + 'Hora pra quê? Fala. Você já começou.', 0.3),
 ('f174', 'N', 'Aurora ouviu, na própria voz, uma firmeza que ela não soube de onde tinha vindo. Foi a primeira vez na vida que ela insistia em alguma coisa com Josh sem cobrir a insistência com cortesia. Josh demorou mais um momento. Aurora não interrompeu o demorar. Por fim, ele disse, mais baixo do que tinha estado a noite inteira:', 0.2),
 ('f175', 'JOSH', 'Se eu falar, eu vou ter que ouvir uma resposta de você. E você só tem duas possíveis, Aurôra. Uma me destrói de um jeito. A outra me destrói por inteiro. Eu não consigo escolher qual é a pior. E enquanto eu não conseguir escolher, eu não consigo perguntar.', 0.3),
 ('f176', 'N', 'Aurora ficou imóvel.', 0.2),
 ('f177', 'AU', AI + 'Que tipo de pergunta?', 0.3),
 ('f178', 'N', 'Josh balançou a cabeça uma vez, como quem se rende a uma coisa que tinha planejado não fazer.', 0.2),
 ('f179', 'JOSH', 'É uma pergunta sobre você caber aqui. Sobre você querer caber aqui. Sobre o que eu faço com a minha vida inteira se a sua resposta for sim. Sobre o que eu faço com a minha vida inteira se a sua resposta for não.', 0.3),
 ('f180', 'N', 'Josh respirou fundo.', 0.2),
 ('f181', 'JOSH', 'Mas tem outras coisas, Aurôra, que vêm com essa pergunta. Coisas que eu sei e que você ainda não calculou.', 0.25),
 ('f182', 'AU', AI + 'Quais coisas?', 0.3),
 ('f183', 'N', 'Josh demorou a responder. Olhou pras macieiras. Voltou.', 0.2),
 ('f184', 'JOSH', P1 + 'Eu sei o que você tem na Brédigueide: vestido pago por modista, seda francesa, bailes de temporada, casa em rua boa, cinco talheres de prata por pessoa. Aqui na fazenda, você ia ter o que a minha mãe tem, que é uma vida boa, Aurôra, é a vida que é, mas é menos do que você tem hoje no padrão do mundo. Eu não tenho como te dar de volta o que eu te tirar.', 0.3),
 ('f185', 'N', 'Aurora respirou de leve. Não interrompeu.', 0.2),
 ('f186', 'JOSH', P1 + 'E você é jovem, Aurôra.', 0.3),
 ('f187', 'N', 'Aurora ficou olhando pra ele.', 0.2),
 ('f188', 'JOSH', P1 + 'Você nunca se apaixonou antes. Você não sabe ainda se o que você sente comigo é a paixão da sua vida, ou se é a primeira coisa que parece paixão. Eu tenho uns dois anos e meio a mais que você. Eu sei que tem diferença. Eu sei exatamente o que eu estou sentindo, mas você não. Você pode descobrir daqui a dois anos, três, que o que você tem hoje passou. E aí já não vai dar pra desfazer.', 0.5),
 ('f189', 'N', 'Uma pausa longa.', 0.3),
 ('f190', 'JOSH', P1 + 'Por isso eu não pergunto. Porque o sim me destrói pelo caminho de te ver perder o que você tinha. E o não, Aurôra... o não eu já não sei se sobrevivo. Eu não consigo perguntar.', 0.4),
 ('f191', 'N', 'Aurora ouviu inteiro sem interromper. Não chorou. Não desviou o olhar. Abriu a boca. Não saiu palavra. Fechou a boca. E entendeu. Não tudo, não em frase fechada, mas o suficiente.', 0.25),
 ('f192', 'N', 'Entendeu que Josh estava perguntando se ela viveria ali. Nesta fazenda. Com Casandra fazendo pão de madrugada, com Meridiana recolhendo ovo antes do sol, com Dylan dizendo que ela era pequena e nada mais. Com Matias mostrando a poesia do pai. Sem porcelana, sem lustre, sem cinco talheres de prata por pessoa, sem Eleonora medindo cada respiração. A vida inteira que Josh podia oferecer, que era essa, porque ele não tinha outra pra dar.', 0.25),
 ('f193', 'N', 'E entendeu por que Josh não tinha feito a pergunta. Não era medo da resposta. Era certeza. A certeza que ele tinha formado em cinco meses do outro lado da mesa da Brédigueide, de casaco preto e gola alta com o bordado da mãe na lapela, de que Aurora merecia coisa melhor do que ele podia oferecer, no padrão do mundo dela. E a certeza, também, que ele acabara de dizer em voz alta: que ela era jovem demais pra uma decisão sem volta.', 0.25),
 ('f194', 'N', 'E entendeu, ali na grama do pomar, com o pé descalço dele a um centímetro da mão dela e a fazenda inteira escura em volta dos dois, que ela cabia. Que tinha desabotoado um casaco que nem sabia estar usando. Que tinha cabido na sopa de cevada, na batata partida ao meio pelo Joseph, na risada do Matias, na zoeira do Dylan, no abraço da Casandra com as duas mãos vermelhas, no silêncio limpo entre Meridiana e ela. Que aquela palavra que tinha encontrado no meio do jantar, descansar, significava, no fundo, ser ela mesma sem ser corrigida. Sem ser medida. Ninguém ali a tinha julgado, em nenhum segundo do dia inteiro.', 0.25),
 ('f195', 'N', 'E entendeu, por último, uma coisa que Josh tinha errado. Aurora sabia o que sentia. Sabia distinguir. Tinha dezoito anos e meio, e tinha aprendido, nos últimos cinco meses olhando Josh atravessar a casa do pai dela, que o que estava sentindo não era primeira coisa nenhuma. Era a única coisa. Não disse isso em voz alta. Não cabia. Mas guardou, dentro, na frase mais limpa que já tinha guardado na vida: eu sei. Você está errado nessa parte. Eu sei.', 0.3),
 ('f196', 'N', 'Aurora não pôs nada disso em palavra. Só sentiu. Desceu pelo peito como uma coisa boa que ela não tinha pedido pra carregar. E disse:', 0.2),
 ('f197', 'AU', AI + 'Bom, se você não pode perguntar, eu não posso responder. Mas saiba que eu tenho certeza de tudo que sinto, e de tudo que quero.', 0.5),
 ('f198', 'N', 'Silêncio.', 0.3),
 ('f199', 'N', 'Aurora encostou a mão direita na grama, na altura do quadril. A mão dela ficou a um centímetro da mão de Josh, também repousada no chão. Não tocou. Quase. Josh olhou pra mão dela. A distância encolheu. Aurora não tinha decidido. Josh não tinha decidido. Encolheu.', 0.25),
 ('f200', 'N', 'Aurora pensou, porque era impossível não pensar debaixo daquela macieira velha, que a contenção era a coisa que ela menos vinha conseguindo desde a madrugada do beijo. Tinha pensado isso no escritório do pai, na semana anterior. Tinha pensado na carruagem. Estava pensando agora. E pensamentos eram como água, que contorna os obstáculos até chegar onde deseja: pediam licença pra serem testados até que alguém os cumprisse.', 0.3),
 ('f201', 'N', 'Josh inclinou o tronco um centímetro à frente. Aurora não recuou. Josh levou a mão à face dela.', 0.25),
 ('f202', 'N', 'Era a mão de trabalho. Mão larga, calo de machado na borda da palma, o nó dos dedos com a cicatriz de um arranhão antigo, que Aurora tinha visto no jardim em maio também. O calor da palma encostou na bochecha de Aurora antes do dedo. Aurora sentiu a pele do rosto inteiro arrepiar, e o arrepio desceu pelo pescoço, e chegou na cintura, onde a outra mão dele estava prestes a tocar. A outra mão estava parada, aberta no joelho dele. Mas Aurora sentiu, mesmo sem ela estar ali, o lugar onde ia estar.', 0.3),
 ('f203', 'N', 'O polegar de Josh encostou no canto da boca de Aurora. Aurora fechou os olhos.', 1.2),
 ('f204', 'N', 'Uma voz veio do alpendre. Meridiana. Familiar, não invasiva, sem pressa. Mas vinha.', 0.2),
 ('f205', 'MER', MERP + 'Aurora? A mamãe ia te perguntar uma coisa antes de você dormir.', 0.4),
 ('f206', 'N', 'Josh recuou. Não correu. Recuou antes de Aurora abrir os olhos, e quando ela abriu, ele estava cinco centímetros mais longe. Não fingiu que não tinha estado perto. Não pediu desculpa. Olhou pra Aurora os três segundos honestos que precisava olhar.', 0.2),
 ('f207', 'JOSH', P1 + 'Vai. Eu fico mais um minuto aqui.', 0.3),
 ('f208', 'N', 'Aurora se levantou. Sacudiu a saia. Não olhou pra trás.', 0.3),
 ('f209', 'N', 'Voltou pela trilha de pedra. Encontrou Meridiana no alpendre, com uma vela na mão e nenhum recado urgente nos olhos. Casandra queria saber se Aurora preferia ovo ou pão no café da manhã. Meridiana ia recolher os ovos do galinheiro antes do sol; o pão, Casandra fazia ela mesma de madrugada, e era bom saber pra acertar o tamanho. Aurora respondeu pão. Subiu.', 0.25),
 ('f210', 'N', 'Vibêke já estava dormindo, com a boca meio aberta, do jeito que Vibêke dormia, com o cabelo do lado esquerdo achatado de novo. Aurora deitou no lado da janela sem se trocar inteira: só o vestido grosso saiu; ficou com a anágua. Puxou o cobertor de retalhos até o ombro.', 0.25),
 ('f211', 'N', 'Pelas tábuas do telhado entrava o cheiro de maçã. Aurora pensou que tinha catorze dias inteiros pela frente. Treze, agora. O polegar dele ainda estava no canto da boca dela.', 0.4),
 ('f212', 'N', 'Treze dias, e ela já estava sem ar.', 1.2),
 ('f213', 'N', 'Você acaba de ouvir o capítulo vinte e dois de O Afilhado, uma produção Romance no Bolso. Continue ouvindo no capítulo vinte e três.', 0.5),
]


def _falas_de_bloco():
    import importlib.util
    sp = importlib.util.spec_from_file_location("b19", os.path.join(os.path.dirname(os.path.abspath(__file__)), "blocos22.py"))
    b = importlib.util.module_from_spec(sp); sp.loader.exec_module(b)
    return {sl for _, (_, L) in b.BLOCOS.items() for sl, f, _ in L if f != "Raj"}  # Raj fala por fala (autora, 21/11)

if __name__ == "__main__":
    _P = _falas_de_bloco()
    os.makedirs(BASE, exist_ok=True)
    parts = []
    for slug, vk, text, gap in SEG:
        seg_f = f"{BASE}/{slug}.seg.wav"; pf = f"{BASE}/{slug}_p.wav"
        if text.startswith("CLIP:"):
            ref = INT if text[5:] == "josh_aurora_intenso" else os.path.join(os.path.dirname(INT), "josh_aurora.wav")
            subprocess.run(["ffmpeg","-y","-i",ref,"-ac","1","-ar",str(SR),seg_f,"-loglevel","error"],check=True)
        if vk == "SFX" and not os.path.exists(seg_f):
            # som gravado (riso, pigarro) gerado fora do pipeline de TTS: só converte pro padrão do capítulo
            ref = os.path.join(os.path.dirname(os.path.abspath(__file__)), text)
            subprocess.run(["ffmpeg","-y","-i",ref,"-ac","1","-ar",str(SR),seg_f,"-loglevel","error"],check=True)
        if os.path.exists(seg_f):
            a = load(seg_f); src="cache"
            if slug in _P:  # fala de bloco: o diálogo contínuo sai depressa demais (autora, 19/11)
                a = apply_af(a, slug + "_lento", "silenceremove=stop_periods=-1:stop_duration=0.45:stop_threshold=-40dB:stop_silence=0.4,atempo=0.92")
        elif vk == "N" and os.path.exists(pf):
            a = load(pf); src="cache_p"
        elif slug in _P:
            # fala pertence a um diálogo contínuo e ainda não foi gerada em bloco: NUNCA gerar solo
            # aqui (perde o contexto emocional). Rodar blocos22.py para o bloco correspondente primeiro.
            print("FALTA BLOCO para", slug, "— rode blocos22.py antes de continuar"); break
        else:
            a = tts(slug, V[vk], text)
            if a is None: print("ABORT em", slug); break
            if vk == "N": a = apply_af(a, slug, NARR_AF)
            elif vk == "NM": a = apply_af(a, slug, NARR_AF + "," + MEM_AF)
            sf.write(seg_f, a, SR); src="novo"; time.sleep(2)
        parts.append(a)
        if gap>0: parts.append(sil(gap))
        print("ok", slug, src, f"{len(a)/SR:.1f}s")
    mix = np.concatenate(parts)
    pk = float(np.max(np.abs(mix)) or 1.0)
    if pk>0.97: mix *= 0.97/pk
    sf.write(f"{SCR}/cap22-completo.wav", mix, SR)
    subprocess.run(["ffmpeg","-y","-i",f"{SCR}/cap22-completo.wav","-af",
        "loudnorm=I=-16:TP=-1.5:LRA=11","-ar","44100","-codec:a","libmp3lame","-b:a","192k",
        f"{SCR}/cap22-completo.mp3","-loglevel","error"],check=True)
    print("TOTAL", f"{len(mix)/SR:.1f}s")
