import json, base64, subprocess, os, wave, time, numpy as np, soundfile as sf

BASE = os.environ.get("GTTS_BASE", "/tmp/gtts") + "/gtts25"
SCR = os.environ.get("GTTS_BASE", "/tmp/gtts")
URL = "https://generativelanguage.googleapis.com/v1beta/models/gemini-2.5-flash-preview-tts:generateContent"
SR = 24000
# cap 25 — mesmas vozes do cap 24. cap 24 — mesmas vozes dos caps 22–23. cap 22 — vozes escolhidas pela autora em 09/12 (Casandra Autonoe, Meridiana Callirrhoe, Matias Puck, Joseph Orus); antes: Meridiana (Aoede), Joseph (Orus, escolha da autora), Matias (Zephyr; Sadachbia saiu homem adulto, 60–135 Hz); Casandra ao vivo (Pulcherrima)
V = {"N": "Vindemiatrix", "AU": "Leda", "EL": "Gacrux", "RAJ": "Algieba",
     "JOSH": "Zubenelgenubi", "DYLAN": "Achird",
     "HELLE": "Achernar", "LARSEN": "Kore",
     "DAHL": "Callirrhoe", "MIK": "Sulafat", "FRED": "Autonoe", "LOV": "Laomedeia", "CAS": "Autonoe", "SOL": "Despina", "ING": "Aoede", "CR1": "Erinome", "CR2": "Callirrhoe", "CR3": "Zephyr", "JOSHW": "Zubenelgenubi", "NM": "Vindemiatrix", "ERIK": "Iapetus", "HJ": "Puck", "LYK": "Zephyr", "VIB": "Laomedeia", "LUN": "Sulafat", "MER": "Callirrhoe", "JOSEPH": "Orus", "MAT": "Puck", "AUS": "Leda", "JOSHS": "Zubenelgenubi"}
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
MERD = "Diga em português do Brasil, com voz de moça de vinte anos do interior, doce e carinhosa: "
MERF = "Diga em português do Brasil, com voz de moça de vinte anos do interior, assustada e firme, com a voz tremendo: "
VBM = "Diga em português do Brasil, com sotaque brasileiro, emburrada, fazendo manha: "
VBS = "Diga em português do Brasil, com sotaque brasileiro, falando devagar, ainda assustada, em voz normal: "
CASF = "Diga com voz de mulher de cinquenta anos, mãe de fazenda do interior, firme e rápida, dando ordens sem gritar, com sotaque do interior puxando o R: "
JR = "Diga com voz de homem jovem, grave, rouca e cansada, sem fôlego: "
JAP = "Diga com voz de homem jovem, grave, apavorado, desesperado, ofegante, com medo de ter perdido a mulher que ama, a voz quebrando: "
JD = "Diga com voz de homem jovem, grave, firme e decidido, sem hesitar, protetor: "
JG = "Diga com voz de homem adulto, grave e baixa, voz de peito, devagar, sério e emocionado, terno, com o desejo contido: "
AUB = "Diga em português do Brasil, com sotaque brasileiro, voz de moça de dezoito anos, bem baixinho, quase num sussurro, contida, tímida e decidida, um pedido íntimo: "
AUT = "Diga em português do Brasil, com sotaque brasileiro, voz de moça de dezoito anos, tossindo, sem fôlego, fraca: "
AUN = "Diga em português do Brasil, com sotaque brasileiro, voz de moça de dezoito anos, de noite, no escuro do quarto, em voz baixa mas falando normal, sem sussurrar: "
VBN = "Diga em português do Brasil, com sotaque brasileiro, voz de moça, de noite, cúmplice e carinhosa, em voz baixa mas falando normal, sem sussurrar: "
VBG = "Diga em português do Brasil, com sotaque brasileiro, voz de moça, de noite, séria, confessando um segredo, em voz baixa mas falando normal, sem sussurrar: "
VBR = "Diga em português do Brasil, com sotaque brasileiro, brincalhona, mandona e animada: "
AUF = "Diga em português do Brasil, com sotaque brasileiro, voz de moça de dezoito anos, em tom baixo e íntimo, com a voz falada, nunca sussurrada: "
VBF = "Diga em português do Brasil, com sotaque brasileiro, voz de moça, em tom baixo e íntimo, carinhosa, com a voz falada, nunca sussurrada: "
RAJP = "Diga com voz de homem de cinquenta anos, grave, sério e contido, de quem tem uma notícia difícil pra dar: "
SEG = [
 ('k001', 'N', 'Você está ouvindo O Afilhado. Uma produção Romance no Bolso. Capítulo vinte e cinco: A volta.', 1.2),
 ('k002', 'N', 'Este capítulo continua nos olhos de Aurora, na fazenda da família de Josh, em Sorô. No capítulo anterior, Aurora caiu no lago da fazenda e Josh a tirou da água. À noite, no quarto, os dois quase foram longe demais, e pararam: Josh quer falar com o pai dela antes. Agora falta pouco pra volta a Copenhague.', 1.0),
 ('k003', 'N', 'Faltavam treze horas pra carruagem partir quando Vibêke começou a falar. Aurora estava deitada do lado da janela, no quarto da Meridiana, com o cobertor de retalhos até o queixo. Não estava dormindo. Duas noites antes, tinha caído no lago e tinha sido tirada da água pelo Josh. E à noite, com a febre já baixando, ele tinha entrado naquele mesmo quarto com uma xícara de chá. Desde então, o corpo dela se recusava a gastar em sono qualquer hora que ainda restasse em Sorô. Vibêke estava deitada de barriga pra cima, do outro lado da cama. Respirava manso, sem o ronco leve de quando pegava no sono. Aurora conhecia aquela respiração. Vibêke estava acordada, e pensando.', 0.4),
 ('k004', 'VIB', VBN + 'Aurôra?', 0.25),
 ('k005', 'AU', AUN + 'Vibêke?', 0.3),
 ('k006', 'VIB', VBN + 'Eu sei.', 0.3),
 ('k007', 'AU', AUN + 'Sabe o quê?', 0.3),
 ('k008', 'VIB', VBN + 'Sobre você e o Josh.', 0.3),
 ('k009', 'N', 'Aurora abriu os olhos pro teto escuro.', 0.2),
 ('k010', 'AU', AUN + 'Como?', 0.3),
 ('k011', 'N', 'Vibêke virou o rosto no travesseiro.', 0.2),
 ('k012', 'VIB', VBN + 'Aurora. Eu sou idiota pra muita coisa, mas não pra isso. Eu sei desde o primeiro jantar aqui em Sorô. Talvez desde o primeiro jantar de que eu participei na casa dos seus pais, na Brédigueide, com vocês quatro à mesa. Eu vi como você não olhava pra ele. E vi os olhares de vocês se trombarem, e os dois desviarem rápido, toda vez. Ninguém evita tanto olhar pra uma pessoa sem motivo.', 0.3),
 ('k013', 'N', 'E Aurora perguntou:', 0.15),
 ('k014', 'AU', AUN + 'Por que você nunca falou nada?', 0.3),
 ('k015', 'VIB', VBN + 'Porque não era assunto meu.', 0.2),
 ('k016', 'N', 'Vibêke pegou a mão dela por baixo da manta. A mão da prima estava quente.', 0.2),
 ('k017', 'VIB', VBF + 'Mas hoje eu vou te contar uma coisa. Na tarde em que você caiu no lago, quando ficou de cama, a Casandra me mandou levar o seu chá. Eu peguei a xícara, subi a escada e, no patamar, cruzei com o Josh. Entreguei a xícara pra ele e disse: leva você, eu esqueci uma coisa lá embaixo.', 0.3),
 ('k018', 'N', 'Aurora virou o rosto pra ela. E Vibêke continuou:', 0.2),
 ('k019', 'VIB', VBN + 'Eu não tinha esquecido nada. Voltei pra cozinha, fiquei conversando com a Casandra sobre pão e queijo de cabra, e só subi quando achei que o Josh já tinha tido tempo.', 0.3),
 ('k020', 'N', 'Aurora disse:', 0.15),
 ('k021', 'AU', AUN + 'Ele só me levou o chá.', 0.3),
 ('k022', 'N', 'Vibêke ergueu uma sobrancelha, que Aurora viu mesmo no escuro.', 0.2),
 ('k023', 'VIB', VBN + 'Ah, é? Que bom. Então eu não fiz nada de errado.', 0.3),
 ('k024', 'N', 'Aurora riu pelo nariz, o riso curto de quem foi pega.', 0.2),
 ('k025', 'AU', AUN + 'Por que você fez isso?', 0.4),
 ('k026', 'N', 'Vibêke demorou a responder. Quando respondeu, a voz tinha baixado. Aurora ainda não tinha ouvido aquela voz na prima.', 0.2),
 ('k027', 'VIB', VBF + 'Porque eu sei o que é. Eu sei o que é uma vontade que toma conta da cabeça e faz a gente esquecer tudo o que aprendeu de pequena. Eu vivi isso.', 0.3),
 ('k028', 'N', 'Aurora perguntou baixinho:', 0.15),
 ('k029', 'AU', AUN + 'Com o Láuritz?', 0.3),
 ('k030', 'VIB', VBG + 'Na colheita do outono passado. Ele estava ajudando a família dele com o trigo, perto das terras do meu pai, e eu levei pão e queijo pros homens. Ele me acompanhou na volta, e a gente conversou sozinho pela primeira vez. E eu soube naquele dia, antes de qualquer beijo, que, se eu não ficasse com ele, ia passar a vida procurando um pedaço dele em todo mundo.', 0.3),
 ('k031', 'N', 'Vibêke respirou.', 0.2),
 ('k032', 'VIB', VBF + 'Depois disso, ele foi na minha casa duas vezes por semana, até a primavera. E nem sempre a gente só conversou, Aurora. Eu deixei. Eu quis. Por isso eu tenho certeza. Eu vou casar com o Láuritz, mesmo que ele demore três anos pra pedir, mesmo que a mamãe tente me fazer querer casar com outro rapaz.', 0.3),
 ('k033', 'N', 'Aurora disse:', 0.15),
 ('k034', 'AU', AUF + 'Você nunca me contou.', 0.3),
 ('k035', 'VIB', VBF + 'Não tinha motivo. Hoje eu tive.', 0.2),
 ('k036', 'N', 'Vibêke apertou a mão dela.', 0.2),
 ('k037', 'VIB', VBF + 'Eu te contei pra você saber que eu sei do que estou falando. Vive isso, Aurora. O que aconteceu naquele quarto, e o que vier em Copenhague. Olha em volta: as moças da sua idade casam com quem o pai escolhe, com quem tem terra, com quem tem nome. Quase ninguém casa com quem ama. E gostar de alguém que gosta de você de volta, do mesmo tamanho, é a coisa mais rara que existe. O Érik é apaixonado por você, e você não sente nada quando ele diz o seu nome. Você tem na mão essa coisa rara com o Josh. Não solta.', 0.4),
 ('k038', 'N', 'Ficaram um tempo caladas, de mão dada por baixo da manta. O cheiro de maçã madura entrava pela janela, como tinha entrado todas as noites. Até que Aurora chamou:', 0.2),
 ('k039', 'AU', AUN + 'Vibêke.', 0.2),
 ('k040', 'VIB', VBN + 'Hum.', 0.2),
 ('k041', 'AU', AUF + 'Obrigada.', 0.3),
 ('k042', 'VIB', VBF + 'Por favor. Não diz isso. Eu vou ter que pular fora dessa cama se você for sentimental comigo.', 0.3),
 ('k043', 'N', 'Aurora riu de novo. E Vibêke disse:', 0.15),
 ('k044', 'VIB', VBF + 'Dorme.', 0.4),
 ('k045', 'N', 'Aurora demorou a dormir. Vibêke sabia. Casandra sabia: tinha dado licença ao Josh debaixo do teto dela. E, pelas piadas do Dylan, ele sabia também. Estava cada vez mais difícil esconder, porque todo mundo em volta estava vendo o que ela e Josh tinham. Dormiu tarde, sabendo que não era mais um segredo só dos dois.', 1.2),
 ('k046', 'N', 'No café da última manhã, ninguém falou muito. Casandra fez o pão sozinha. Matias mexia a colher no leite, sem beber. Dylan não fez nenhuma piada. Joseph comeu como sempre, calado como os outros. Do outro lado da mesa, Josh olhou pra Aurora com a cara aberta que ele tinha em Sorô. Ela sabia que, em duas horas, ele ia guardar aquela cara de novo, junto com a camisa de gola alta e a cortesia de hóspede da Brédigueide. Casandra se levantou primeiro.', 0.2),
 ('k047', 'CAS', CASP + 'Josh, vem cá um instante. Quero falar com você no quarto.', 0.4),
 ('k048', 'N', 'Ficaram lá dentro uns cinco minutos. Pela porta fechada, Aurora ouviu a voz baixa da Casandra e, de vez em quando, a do Josh. Não entendeu nenhuma palavra. Quando ele saiu, tinha a cara de quem tinha recebido uma ordem da mãe e não tinha discutido.', 1.2),
 ('k049', 'N', 'As despedidas foram no terreiro. Casandra entregou a ela um embrulho de pano azul-claro.', 0.2),
 ('k050', 'CAS', CASP + 'Bordei ontem à noite. Eu só faço isso pra quem entra nessa casa e fica querido.', 0.3),
 ('k051', 'N', 'Era um lenço branco, com as iniciais A, S, bordadas no canto, em fio azul-escuro. A de Aurora, S de Svensson. As letras tinham o mesmo desenho do J, R, de Josh Rássel, que Josh carregava na mala desde março. Aurora não conseguiu dizer nada. Casandra beijou a testa dela, e soltou. Meridiana trouxe um vaso de barro com uma muda de macieira de três folhas.', 0.2),
 ('k052', 'MER', MERD + 'É filha da Berta. Pra plantar na Brédigueide. Macieira é igual gente: se a terra trata direito, ela aceita morar onde for.', 0.2),
 ('k053', 'N', 'Aurora respondeu:', 0.15),
 ('k054', 'AU', AI + 'Vou plantar do lado das roseiras.', 0.2),
 ('k055', 'MER', MERD + 'Eu sei. Já tinha imaginado lá.', 0.4),
 ('k056', 'N', 'Matias trouxe um livro pequeno, de couro escurecido, da coleção do pai. Na primeira página, na letra larga do Hênrik, estava escrito: Pra Casandra, no Natal de mil oitocentos e doze. E, assinado, só um H.', 0.2),
 ('k057', 'AU', AI + 'Matias, esse livro é da sua mãe.', 0.2),
 ('k058', 'MAT', MTP + 'Ela disse que eu podia dar.', 0.2),
 ('k059', 'N', 'Ele encolheu os ombros.', 0.15),
 ('k060', 'MAT', MTP + 'Disse que poesia é pra quem lê. E a minha mãe não lê poesia.', 0.3),
 ('k061', 'N', 'Aurora se abaixou e beijou a testa dele. Matias ficou vermelho até a raiz do cabelo. Joseph não trouxe presente. Apertou a mão dela um pouco mais do que tinha apertado na chegada.', 0.2),
 ('k062', 'JOSEPH', JSP + 'Quando você voltar, eu te mostro o pasto norte direito.', 0.2),
 ('k063', 'AU', AI + 'Eu volto.', 0.3),
 ('k064', 'N', 'Dylan veio por último.', 0.2),
 ('k065', 'DYLAN', DYP + 'Eu não trouxe nada, porque sou um péssimo irmão.', 0.2),
 ('k066', 'AU', AI + 'Eu não sou sua irmã, Dylan.', 0.2),
 ('k067', 'DYLAN', DYP + 'Ainda.', 0.2),
 ('k068', 'N', 'Deu um beijo seco na bochecha dela.', 0.15),
 ('k069', 'DYLAN', DYP + 'Volta, hein. Eu já me acostumei com você.', 0.3),
 ('k070', 'N', 'Aurora pediu à Meridiana:', 0.15),
 ('k071', 'AU', AI + 'Cuida da Berta.', 0.2),
 ('k072', 'MER', MERD + 'Eu cuido.', 1.2),
 ('k073', 'N', 'Josh subiu por último e sentou de costas pro caminho, de frente pra ela e pra Vibêke. Casandra veio até a janela da carruagem. Olhou pra Aurora, depois pro filho.', 0.2),
 ('k074', 'CAS', CASP + 'Volta, menina.', 0.2),
 ('k075', 'N', 'Depois, pro filho:', 0.15),
 ('k076', 'CAS', CASP + 'E você não esquece o que eu te disse.', 0.2),
 ('k077', 'JOSHS', P1 + 'Não esqueço, mãe.', 0.4),
 ('k078', 'N', 'A carruagem andou. Meridiana correu ao lado até a curva. Joseph ficou no fundo do terreiro, de mãos nas costas, e inclinou a cabeça. Casandra ficou parada na soleira, com as mãos no avental, mandando o filho embora pela segunda vez na vida. Depois, o pomar tampou a casa.', 1.2),
 ('k079', 'N', 'Vibêke esperou a primeira curva.', 0.2),
 ('k080', 'VIB', VBR + 'Aurora, eu preciso desse banco inteiro. Vou dormir a viagem toda, e não consigo dormir sentada. Vai pro outro.', 0.2),
 ('k081', 'AU', AI + 'Vibêke.', 0.2),
 ('k082', 'VIB', VBR + 'Pelo amor de Deus, Aurora. Vai pro outro banco.', 0.3),
 ('k083', 'N', 'Josh não disse nada, mas também não ajudou a recusar. Aurora atravessou e sentou do lado dele. O banco não era feito pra um rapaz de um metro e oitenta e cinco, com ombro de quem racha lenha, e mais uma moça do lado. O ombro dela encostou no dele. A coxa dela encostou na dele. Vibêke esticou as pernas no banco da frente, sorriu satisfeita e fechou os olhos. A carruagem rangia. Os campos de centeio passavam pela janela. A mão de Aurora desceu pro banco, entre os dois. A de Josh, que estava aberta em cima do joelho, desceu também e encontrou a dela. Os dedos dele entraram nos dela, devagar. O polegar começou a ir e voltar nas costas da mão dela, um centímetro pra lá, um centímetro pra cá. Aurora encostou a cabeça no ombro dele. Josh soltou o ar de uma vez, e o ombro desceu um pouco, pra ela caber. Ela dormiu assim.', 1.2),
 ('k084', 'N', 'Acordou com um solavanco. Sentiu o ombro quente debaixo da bochecha, a mão dele ainda fechada na dela, a respiração lenta dele. Josh tinha dormido também. E sentiu que alguém olhava. Vibêke estava acordada, apoiada no cotovelo, olhando pros dois sabe-se lá desde quando. Quando viu que Aurora tinha acordado, abriu a boca num ó enorme e sem som, tampou a boca com as duas mãos, e bateu três palmas mudas no ar. Depois pôs as mãos no peito e apontou pros dois. Aurora apertou os lábios pra não rir e acordar o Josh. Pensou em soltar a mão dele antes que ele acordasse. Vibêke viu o pensamento passar pelo rosto dela, e balançou a cabeça, como quem dizia: não solta. Depois deitou de novo e fingiu que dormia. Ninguém ia contar à Eleonora nem ao pai de Aurora que a filha deles tinha entrado em Copenhague de mão dada com o afilhado do pai. Vibêke tinha decidido isso sem dizer uma palavra.', 1.2),
 ('k085', 'N', 'Josh acordou quando a carruagem trocou o cascalho pelo calçamento da cidade. Soltou a mão dela sem pressa, e cada um foi pro seu canto do banco. Vibêke acordou logo depois, reclamando do pescoço e jurando que tinha dormido a viagem inteira. A carruagem entrou na Brédigueide no fim da tarde. Aurora viu o tijolo vermelho, a aldrava de leão. E viu o pai e a mãe esperando na soleira. Pela cara dos dois, soube na hora que alguma coisa tinha acontecido enquanto ela estava fora. O pai estava com as mãos cruzadas nas costas e o queixo baixo, como ficava quando tinha uma notícia ruim pra dar. A mãe tinha olheiras, e não tinha escondido com pó. Isso não era da Eleonora. Ela sempre escondia qualquer traço de cansaço: pra Eleonora, uma senhora com cara de cansada era falta de etiqueta. Josh desceu e deu a mão pra ela descer. Aurora pisou na pedra fria da Brédigueide com a muda no colo, o lenço no bolso e o livro do Hênrik debaixo do braço.', 0.2),
 ('k086', 'AU', AI + 'Papai.', 0.2),
 ('k087', 'RAJ', RAJP + 'Filha.', 0.2),
 ('k088', 'N', 'O pai a abraçou demorado. Quando soltou, disse sem rodeio:', 0.15),
 ('k089', 'RAJ', RAJP + 'A gente precisa conversar, Aurôra. Depois do jantar, no escritório.', 0.2),
 ('k090', 'AU', AI + 'Tá bom, papai.', 0.3),
 ('k091', 'N', 'E Aurora sentiu a porcelana voltando. A moça que tinha rido pelo nariz na cozinha da Casandra, e sujado a saia no canteiro de ervas, sumiu em três segundos de soleira. O queixo subiu sozinho pro ângulo de sempre, e a boca se fechou, como ela tinha sido ensinada a fechar quando o pai tinha uma notícia difícil. Atrás dela, Josh ficou parado. Aurora não precisou virar pra saber que ele tinha visto a cara do pai dela, e tinha entendido, talvez antes dela, que a notícia era pros dois. Ela subiu os degraus e entrou. A casa tinha o mesmo cheiro. O tapete do hall era o mesmo. O décimo segundo degrau ia ranger quando ela passasse. Tudo estava no lugar. Só ela tinha voltado diferente.', 1.0),
 ('k092', 'N', 'Você acaba de ouvir o capítulo vinte e cinco de O Afilhado, uma produção Romance no Bolso. Continue ouvindo no capítulo vinte e seis.', 0.5),
]
ACEL = {}

def _falas_de_bloco():
    return set()  # cap 25: sem diálogo em bloco (Aurora/Vibêke solo, com atribuição na narração)
    import importlib.util
    sp = importlib.util.spec_from_file_location("b24", os.path.join(os.path.dirname(os.path.abspath(__file__)), "blocos24.py"))
    b = importlib.util.module_from_spec(sp); sp.loader.exec_module(b)
    return {sl for _, (_, L) in b.BLOCOS.items() for sl, f, _ in L}

if __name__ == "__main__":
    _P = _falas_de_bloco()
    os.makedirs(BASE, exist_ok=True)
    parts = []
    for slug, vk, text, gap in SEG:
        seg_f = f"{BASE}/{slug}.seg.wav"; pf = f"{BASE}/{slug}_p.wav"
        if text.startswith("CLIP:"):
            nome = text[5:]
            ref = INT if nome == "josh_aurora_intenso" else os.path.join(os.path.dirname(INT), (nome if nome != "josh_aurora" else "josh_aurora") + ".wav")
            subprocess.run(["ffmpeg","-y","-i",ref,"-ac","1","-ar",str(SR),seg_f,"-loglevel","error"],check=True)
        if vk == "SFX" and not os.path.exists(seg_f):
            # som gravado (riso, pigarro) gerado fora do pipeline de TTS: só converte pro padrão do capítulo
            ref = os.path.join(os.path.dirname(os.path.abspath(__file__)), text)
            subprocess.run(["ffmpeg","-y","-i",ref,"-ac","1","-ar",str(SR),seg_f,"-loglevel","error"],check=True)
        if text == 'TAKE' and not os.path.exists(seg_f):
            print('FALTA TAKE', slug); break
        if os.path.exists(seg_f):
            a = load(seg_f); src="cache"
            if slug in ACEL:  # tom certo mas lento demais (autora, 22/12): acelera sem mudar o tom
                a = apply_af(a, slug + "_acel", f"silenceremove=stop_periods=-1:stop_duration=0.35:stop_threshold=-40dB:stop_silence=0.3,atempo={ACEL[slug]}")
            if slug in _P:  # fala de bloco: o diálogo contínuo sai depressa demais (autora, 19/11)
                a = apply_af(a, slug + "_lento", "silenceremove=stop_periods=-1:stop_duration=0.45:stop_threshold=-40dB:stop_silence=0.4,atempo=0.92")
        elif vk == "N" and os.path.exists(pf):
            a = load(pf); src="cache_p"
        elif slug in _P:
            # fala pertence a um diálogo contínuo e ainda não foi gerada em bloco: NUNCA gerar solo
            # aqui (perde o contexto emocional). Rodar blocos24.py para o bloco correspondente primeiro.
            print("FALTA BLOCO para", slug, "— rode blocos24.py antes de continuar"); break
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
    sf.write(f"{SCR}/cap25-completo.wav", mix, SR)
    subprocess.run(["ffmpeg","-y","-i",f"{SCR}/cap25-completo.wav","-af",
        "loudnorm=I=-16:TP=-1.5:LRA=11","-ar","44100","-codec:a","libmp3lame","-b:a","192k",
        f"{SCR}/cap25-completo.mp3","-loglevel","error"],check=True)
    print("TOTAL", f"{len(mix)/SR:.1f}s")




# Cap 25, 1ª geração (29/12). A cota acabou em k085; o resto saiu com a chave nova.
# Refeitos: k004 k005 k006 k015 k035 k044 (falas noturnas sussurradas, yin 93–108 Hz → AUN/VBN sem sussurro),
#   k029 k053 k059 ("deu de ombros" → "encolheu os ombros") k068 k074 k087.
# 30/12 (autora): cochicho só até k015; de k017 a k044 voz baixa falada (AUF/VBF), conferida por pyin (vozeado ≥ 0,6).
