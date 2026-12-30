import json, base64, subprocess, os, wave, time, numpy as np, soundfile as sf

BASE = os.environ.get("GTTS_BASE", "/tmp/gtts") + "/gtts26"
SCR = os.environ.get("GTTS_BASE", "/tmp/gtts")
URL = "https://generativelanguage.googleapis.com/v1beta/models/gemini-2.5-flash-preview-tts:generateContent"
SR = 24000
# cap 26 — mesmas vozes do cap 25. cap 25 — mesmas vozes do cap 24. cap 24 — mesmas vozes dos caps 22–23. cap 22 — vozes escolhidas pela autora em 09/12 (Casandra Autonoe, Meridiana Callirrhoe, Matias Puck, Joseph Orus); antes: Meridiana (Aoede), Joseph (Orus, escolha da autora), Matias (Zephyr; Sadachbia saiu homem adulto, 60–135 Hz); Casandra ao vivo (Pulcherrima)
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
JP = "Diga com voz de homem adulto, grave e baixa, voz de peito, sério e nervoso, sincero, segurando a emoção, sem pressa: "
RAJS = "Diga com voz de homem de cinquenta anos, grave, cansado, sério e contido, falando como pai: "
RAJE = "Diga com voz de homem de cinquenta anos, grave, cansado, com os olhos molhados, a voz pesada de dor, sem chorar: "
SEG = [
 ('m001', 'N', 'Você está ouvindo O Afilhado. Uma produção Romance no Bolso. Capítulo vinte e seis: O pedido.', 1.2),
 ('m002', 'N', 'Este capítulo volta aos olhos de Josh. No capítulo anterior, Aurora, Josh e Vibêke voltaram de Sorô pra Copenhague. Na soleira da Brédigueide, o pai de Aurora esperava com cara de notícia ruim, e marcou uma conversa com a filha depois do jantar.', 1.0),
 ('m003', 'N', 'O padrinho mal olhou pro afilhado na soleira. Abraçou a filha, marcou com ela a conversa no escritório, e só então estendeu a mão pro Josh.', 0.2),
 ('m004', 'RAJ', RAJS + 'Bem-vindo de volta, meu rapaz.', 0.3),
 ('m005', 'N', 'Josh subiu a escada sabendo que alguma coisa tinha dado errado enquanto eles estavam em Sorô. O quarto leste estava como ele tinha deixado. A cama feita com o rigor da Helle, os livros do padrinho empilhados por ordem de tamanho. E, no canto direito da escrivaninha de mogno, a carta da mãe, lacrada, endereçada ao padrinho, naquela letra firme e um pouco torta que era a dela. Fazia cinco meses que a carta estava ali. Ele nunca tinha entregado. Desde a primeira semana, desconfiava que a mãe não tinha escrito aquilo pro padrinho coisa nenhuma, e sim pra ele: pra quando ele precisasse de coragem, e não tivesse ela por perto pra dar. Uma carta de mãe, guardada pra hora ruim. E, na cozinha de Sorô, com as mãos enfiadas na massa, ela tinha mandado: antes de entregar ao padrinho, você lê. Promete pra sua mãe. Ele tinha prometido.', 0.4),
 ('m006', 'N', 'Josh pegou a carta. Passou o polegar no lacre de cera vermelha, onde a mãe tinha apertado o dedo em vez de sinete, porque Casandra Rássel não tinha sinete e não fazia questão de ter. O lacre estava inteiro. Bastava um puxão. Não puxou. Porque ele sabia o que ia fazer antes de o jantar acabar, e sabia que tinha que fazer de mãos vazias. Se a carta tivesse o que ele achava que tinha, ele ia pedir com a força da mãe, e não com a dele. E o que ele ia pedir ao padrinho, homem nenhum pede com coragem emprestada. Pôs a carta de volta no canto da escrivaninha. Depois, pensou. Depois eu leio, mãe. Primeiro eu falo com ele. Lavou o rosto, trocou de camisa, e tentou arrumar o cabelo com a mão molhada. Um rapaz que rachava lenha desde os dez anos, preocupado com o cabelo, pra pedir uma moça em casamento.', 1.2),
 ('m007', 'N', 'O jantar foi o mais calado que ele já tinha visto naquela casa. O padrinho cortou a carne em pedaços pequenos demais e empurrou pra borda do prato. Eleonora comia devagar, tentando atrasar a hora. Aurora comia como porcelana, respondia à Vibêke nos lugares certos, e não olhou pro Josh nenhuma vez. Ela também tinha visto a cara do pai na soleira. Vibêke falava. Era a única pessoa ali em paz.', 0.25),
 ('m008', 'VIB', VB + 'E a Meridiana passou três dias conversando com a macieira velha, tia, é sério. A macieira chama Berta. Eu ri no começo, mas depois fui lá e dei bom dia pra Berta também, porque a Meridiana disse que era falta de educação não cumprimentar.', 0.3),
 ('m009', 'N', 'Ninguém riu. Vibêke olhou em volta, sem entender, e continuou um pouco mais baixo. Josh comeu o que conseguiu. Tudo o que tinha ensaiado na carruagem, com a cabeça da Aurora no ombro, sumia quando ele olhava pro padrinho na cabeceira. O padrinho pousou o guardanapo antes da sobremesa.', 0.2),
 ('m010', 'RAJ', RAJS + 'Aurôra, eu te espero no escritório quando você terminar.', 0.3),
 ('m011', 'N', 'Levantou. Josh levantou junto, e a cadeira arrastou alto no assoalho.', 0.2),
 ('m012', 'JOSHS', JP + 'Padrinho.', 0.3),
 ('m013', 'N', 'Todo mundo olhou. Vibêke com o garfo no ar. Eleonora com os olhos parados nele. Aurora, enfim, olhando pra ele, com a porcelana trincando no canto da boca. E Josh disse:', 0.2),
 ('m014', 'JOSHS', JP + 'Antes da Aurôra. Eu preciso falar com o senhor. É agora, padrinho. Depois eu não vou ter coragem.', 0.3),
 ('m015', 'N', 'O padrinho ficou parado, com a mão no encosto da cadeira. Olhou pro afilhado. Olhou pra mulher. Eleonora não disse nada, e foi esse nada que fez o padrinho assentir.', 0.2),
 ('m016', 'RAJ', RAJS + 'Vem.', 1.2),
 ('m017', 'N', 'O escritório cheirava a tabaco e a papel. O padrinho não sentou atrás da mesa. Ficou de pé, perto da janela, com as mãos atrás do corpo, e esperou. Josh tinha ensaiado começar pela parte boa. Começou pela verdade.', 0.25),
 ('m018', 'JOSHS', JP + 'O senhor me pediu uma coisa antes de eu levar as meninas pra Sorô. Pediu a minha palavra de que as duas voltavam do jeito que saíram.', 0.2),
 ('m019', 'N', 'Josh engoliu.', 0.15),
 ('m020', 'JOSHS', JP + 'A Aurôra voltou, padrinho. Ninguém tocou na honra dela, eu juro pela memória do meu pai. Mas eu não voltei do jeito que saí. E eu não vou ficar morando na sua casa, comendo na sua mesa, e fingindo que voltei.', 0.3),
 ('m021', 'N', 'O padrinho não se mexeu. E Josh disse:', 0.2),
 ('m022', 'JOSHS', JP + 'Eu amo a sua filha.', 0.4),
 ('m023', 'N', 'Pronto. Estava dito. E Josh continuou:', 0.2),
 ('m024', 'JOSHS', JP + 'Eu não tenho um tostão, o senhor sabe melhor do que ninguém. Tenho o que a minha mãe me deu, os meus livros e as minhas mãos. Mas eu vou trabalhar até o último dia da minha vida pra ela não sentir falta de nada. Eu faço a prova em outubro, eu estudo, eu trabalho de dia e estudo de noite se precisar, eu carrego saco no porto, se for o caso.', 0.3),
 ('m025', 'N', 'A voz falhou, e ele deixou falhar.', 0.2),
 ('m026', 'JOSHS', JP + 'E eu sei o que eu estou pedindo. Eu sei o que vão dizer. Que a herdeira dos Svensson casou com o afilhado pobre do pai, com o rapaz do campo que o pai trouxe pra dentro de casa. Que ela casou com quem foi criado quase como irmão. Eu sei que a reputação dela vai pra boca da cidade inteira, e que vai ter porta que não abre mais pra ela. Eu pensei em tudo isso, padrinho. Eu pensei mil vezes, e eu achei que era motivo pra eu ficar quieto. Mas quem tem que proteger a Aurôra disso é o marido dela. E eu quero ser esse homem. Eu vou ficar na frente dela em cada sala que tentar humilhar ela. Em todas.', 0.4),
 ('m027', 'N', 'O padrinho tirou os óculos. Ele sempre limpava os óculos antes de dizer uma coisa séria. Josh esperou.', 0.2),
 ('m028', 'RAJ', RAJS + 'Senta, Josh.', 0.2),
 ('m029', 'JOSHS', JP + 'Eu prefiro ficar de pé, padrinho.', 0.2),
 ('m030', 'RAJ', RAJS + 'Senta. Por favor.', 0.3),
 ('m031', 'N', 'Josh sentou na beira do sofá. O padrinho sentou na poltrona da frente, a mesma da manhã da biblioteca, e pôs os óculos de volta.', 0.2),
 ('m032', 'RAJ', RAJS + 'Você acha que eu não vi? Eu sou velho, meu filho, eu não sou cego. Eu vi você olhar pra ela no baile dos Frederiksen. Vi a Eleonora mudar os lugares da mesa do jantar, e fingi que não tinha visto.', 0.2),
 ('m033', 'N', 'O padrinho respirou.', 0.15),
 ('m034', 'RAJ', RAJS + 'E, se você está esperando eu falar de dinheiro, de nome, do que a cidade vai dizer... eu não vou. Eu nem consigo chegar nessa parte, Josh. A minha cabeça não chega até lá.', 0.25),
 ('m035', 'JOSHS', JP + 'Então...', 0.25),
 ('m036', 'RAJ', RAJS + 'A Aurôra já está prometida.', 0.4),
 ('m037', 'N', 'Josh ouviu, e não entendeu. Depois entendeu, e o estômago virou.', 0.2),
 ('m038', 'JOSHS', JP + 'Prometida a quem?', 0.3),
 ('m039', 'RAJ', RAJS + 'Ao Líndberg.', 0.4),
 ('m040', 'N', 'O nome caiu no escritório e ficou lá. E o padrinho continuou:', 0.2),
 ('m041', 'RAJ', RAJS + 'Você ouviu metade daquela história na biblioteca. Agora vai ouvir o resto, porque você pediu a mão da minha filha como homem, e merece resposta de homem.', 0.2),
 ('m042', 'N', 'Juntou as mãos entre os joelhos.', 0.15),
 ('m043', 'RAJ', RAJS + 'O navio do Ceilão. O mesmo em que o Aráve estava. A carga inteira foi comprada com dinheiro do Líndberg, em sociedade comigo. O navio afundou, a carga afundou, e o meu filho afundou junto. E o Líndberg, que nunca perdeu um filho na vida, foi o primeiro a bater nesta porta pra cobrar a parte dele. Dezoito mil e seiscentos rigsdáler.', 0.3),
 ('m044', 'N', 'Josh não tinha nem ideia de como era uma pilha de dezoito mil rigsdáler. Sabia que a fazenda inteira da mãe dele, com as vacas e a Berta, não chegava perto. E o padrinho disse:', 0.2),
 ('m045', 'RAJ', RAJS + 'Eu passei esses catorze dias tentando. Fui a todos os credores, a todos os sócios antigos, vendi o que dava pra vender sem a cidade perceber. Não fecha. Não chega à metade. E o Líndberg fez a oferta dele em julho, e eu apertei a mão dele quando vocês ainda estavam aqui. Ele perdoa a dívida inteira no dia em que casar com a Aurôra. E fica com um quarto do lucro da casa Svensson. Pra sempre. Enquanto houver casa.', 0.25),
 ('m046', 'JOSHS', JP + 'Isso é...', 0.2),
 ('m047', 'RAJ', RAJS + 'Eu sei o que é.', 0.2),
 ('m048', 'JOSHS', JP + 'Padrinho, o senhor não pode...', 0.2),
 ('m049', 'RAJ', RAJE + 'Eu posso o que eu tenho, Josh.', 0.2),
 ('m050', 'N', 'A voz do padrinho subiu uma vez, e desceu logo.', 0.15),
 ('m051', 'RAJ', RAJE + 'Se eu não pagar até outubro, ele toma a casa, toma os navios, me põe na prisão por dívida. Isso eu aguentava. Eu já perdi tudo uma vez na vida, eu aguentava perder de novo.', 0.2),
 ('m052', 'N', 'Olhou pro chão.', 0.15),
 ('m053', 'RAJ', RAJE + 'Mas, da última vez que ele veio cobrar, ele falou da Eleonora. Falou da Aurôra. Falou que Copenhague é uma cidade de rua estreita, e de muito acidente com carruagem. Falou isso tomando o meu conhaque, com a perna cruzada, sorrindo.', 0.3),
 ('m054', 'N', 'Josh sentiu o sangue subir pro rosto, e ficou de pé sem perceber.', 0.15),
 ('m055', 'RAJ', RAJS + 'Senta.', 0.2),
 ('m056', 'JOSHS', JD + 'Ele ameaçou a Aurôra, e o senhor vai entregar a Aurôra pra ele?', 0.3),
 ('m057', 'RAJ', RAJE + 'Eu vou entregar a Aurôra pra ele casada, com nome e com casa. Porque um homem não mata a própria mulher na frente da cidade, e mata a filha de um devedor numa rua escura, sem ninguém perguntar.', 0.2),
 ('m058', 'N', 'O padrinho ergueu os olhos, e estavam molhados.', 0.2),
 ('m059', 'RAJ', RAJE + 'Eu já enterrei um filho sem corpo, Josh. Eu não vou enterrar a outra.', 0.4),
 ('m060', 'N', 'Josh sentou de novo. As pernas tinham decidido por ele. E o padrinho disse, baixo:', 0.2),
 ('m061', 'RAJ', RAJE + 'Eu sinto muito, meu filho. Eu sinto muito de verdade. Se fosse outro tempo, se fosse outra conta... Você é o homem mais honesto que já sentou nesse sofá. Você acabou de me dizer a verdade, quando podia ter me roubado ela pelas costas. E eu vou ter que te dizer não. É isso. É não.', 0.4),
 ('m062', 'N', 'Josh quis dizer muita coisa. Quis dizer que fugia com ela essa noite, que ia pra Sorô, pra Jutlândia, pro fim do mundo. E viu que o padrinho sabia que ele queria dizer isso. E viu também que fugir era exatamente o que deixava Aurora numa rua escura, sem nome nenhum pra proteger. Então perguntou:', 0.2),
 ('m063', 'JOSHS', JP + 'Ela sabe?', 0.3),
 ('m064', 'RAJ', RAJS + 'Vai saber agora. Por mim.', 0.2),
 ('m065', 'N', 'O padrinho se levantou.', 0.15),
 ('m066', 'RAJ', RAJS + 'E eu te peço uma coisa, Josh, e peço como pediria a um filho. Não fala com ela hoje. Não sobe naquele corredor. Deixa ela ouvir isso do pai dela, inteiro, sem ninguém pra escolher no lugar dela. Me dá isso.', 0.3),
 ('m067', 'N', 'Era a segunda vez que o padrinho pedia a palavra dele. Josh pensou na primeira, no lago, na febre, no chá. E respondeu:', 0.2),
 ('m068', 'JOSHS', JP + 'O senhor tem.', 0.3),
 ('m069', 'N', 'E a voz saiu de alguém que ele não conhecia.', 1.2),
 ('m070', 'N', 'Aurora estava na escada. Tinha descido até o patamar e parado ali, com uma mão no corrimão, esperando a vez dela. Quando a porta do escritório abriu e Josh saiu, ela levantou o rosto, e ele viu o momento exato em que ela leu a cara dele. Ela não perguntou nada. Ele não disse nada. Passou por ela no degrau, tão perto que o braço dele roçou na manga do vestido dela, e o cheiro dela veio atrás dele até o alto da escada. O padrinho chamou da porta, com a voz mais cansada que Josh já tinha ouvido:', 0.2),
 ('m071', 'RAJ', 'TAKE', 0.3),  # 'Vem, filha.' recortado do take original: o 'Aurôra' saía 'Maurora'; a narração já diz que ele chamou,
 ('m072', 'N', 'Josh entrou no quarto leste e fechou a porta.', 1.2),
 ('m073', 'N', 'A carta continuava no canto da escrivaninha. Pra quando precisasse de coragem. A mãe tinha escrito aquilo em março, sem saber de Líndberg nem de navio nenhum. Coragem ele tinha tido: tinha pedido a moça, e dito a verdade inteira. E tinha ouvido não. Nenhuma carta de mãe pagava dezoito mil e seiscentos rigsdáler. Josh abriu a mala que ainda nem tinha desfeito. Afastou as camisas, o terno que a mãe tinha passado pra viagem, o livro de botânica, e enfiou a carta lá no fundo, embaixo de tudo. Fechou a mala. Empurrou pra debaixo da cama com o pé. Depois sentou no chão, com as costas na cama, porque não confiava em ficar em pé.', 0.4),
 ('m074', 'N', 'Lá embaixo, a porta do escritório ficou fechada um tempo longo. Abriu. Ele ouviu os passos da Aurora na escada, devagar, e ouviu o décimo segundo degrau ranger debaixo dela. Naquela noite, ela nem tentou pular. Ouviu a porta do quarto dela fechar. E depois ouviu Aurora chorar. Baixinho, de rosto enfiado no travesseiro, pra casa não ouvir. Chegava nele mesmo assim, atravessando o corredor e as duas portas.', 0.4),
 ('m075', 'N', 'Josh fechou as mãos com tanta força que as unhas entraram na palma. Ele estava a doze passos dela. Tinha contado em maio, sem querer, numa noite em que não conseguia dormir: doze passos de tábua, do quarto leste até a porta dela. Doze passos, quatro tábuas que rangiam, e uma palavra dada ao padrinho fazia menos de uma hora. Ele não atravessou. Ficou no chão, ouvindo, até o choro dela virar respiração, e a respiração virar sono. Foi a noite mais longa da vida dele. E ainda não era a pior.', 0.6),
 ('m076', 'N', 'Você acaba de ouvir o capítulo vinte e seis de O Afilhado, uma produção Romance no Bolso. Continue ouvindo no capítulo vinte e sete.', 0.5),
]
ACEL = {}

def _falas_de_bloco():
    return set()  # cap 26: sem bloco (Raj e Josh têm vozes próximas; atribuição na narração)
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
    sf.write(f"{SCR}/cap26-completo.wav", mix, SR)
    subprocess.run(["ffmpeg","-y","-i",f"{SCR}/cap26-completo.wav","-af",
        "loudnorm=I=-16:TP=-1.5:LRA=11","-ar","44100","-codec:a","libmp3lame","-b:a","192k",
        f"{SCR}/cap26-completo.mp3","-loglevel","error"],check=True)
    print("TOTAL", f"{len(mix)/SR:.1f}s")






# Cap 26, 1ª geração (30/12). m074 refeito (12º degrau range). Takes trocados: m039 'Ao Líndberg' (o 1º saiu com 227 Hz, voz de moça; v2 = 89 Hz),
#   m056 'Ele ameaçou a Aurôra' (v1; o 1º dizia 'Urora'), m071 recortado. A cota acabou antes de refazer m019 ('Josh engoliu').
