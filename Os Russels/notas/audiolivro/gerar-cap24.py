import json, base64, subprocess, os, wave, time, numpy as np, soundfile as sf

BASE = os.environ.get("GTTS_BASE", "/tmp/gtts") + "/gtts24"
SCR = os.environ.get("GTTS_BASE", "/tmp/gtts")
URL = "https://generativelanguage.googleapis.com/v1beta/models/gemini-2.5-flash-preview-tts:generateContent"
SR = 24000
# cap 24 — mesmas vozes dos caps 22–23. cap 22 — vozes escolhidas pela autora em 09/12 (Casandra Autonoe, Meridiana Callirrhoe, Matias Puck, Joseph Orus); antes: Meridiana (Aoede), Joseph (Orus, escolha da autora), Matias (Zephyr; Sadachbia saiu homem adulto, 60–135 Hz); Casandra ao vivo (Pulcherrima)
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
SEG = [
 ('h001', 'N', 'Você está ouvindo O Afilhado. Uma produção Romance no Bolso. Capítulo vinte e quatro: O lago.', 1.2),
 ('h002', 'N', 'Este capítulo continua nos olhos de Aurora, na fazenda da família de Josh, em Sorô. No capítulo anterior, Casandra, a mãe dele, deu ao filho uma espécie de licença: ele podia sentir o que sentia por Aurora sem se odiar por isso. E, no fim da tarde da cabra-cega, debaixo de um carvalho velho atrás do celeiro, Josh e Aurora se beijaram.', 1.0),
 ('h003', 'N', 'A primeira semana já tinha ido embora quando Aurora deu por isso. Foi numa manhã de quarta. Aurora estava na cozinha com Casandra, terminando uma fornada de pão de leite, e ouviu Meridiana, a irmã do Josh, rir alto em algum cômodo lá em cima. Aurora parou com a mão na massa. Por um instante, aquele riso entrou nela como se fosse de alguém da casa. Não de visita. De casa. Foi quando Aurora soube que a primeira semana já tinha passado. Sete dias em Sorô, e ela já media as horas pelos sons da casa: o riso da Meridiana, as idas da Casandra ao forno, o Joseph, o irmão mais velho, batendo a bota no batente antes de entrar, o cheiro de cebola refogada que anunciava o almoço uma hora antes. Já sabia que Dylan reclamava da Liv, a cachorra, todo dia depois do desjejum. Que Matias, o caçula, lia em voz alta quando achava que ninguém escutava. Que Josh entrava no curral às seis da manhã e só saía às oito. E agora havia também o beijo. O beijo debaixo do carvalho velho, atrás do celeiro. Aurora não falava dele com ninguém. Mas ele ia com ela pra todo canto: pra cozinha, pro pomar, pra cama, à noite.', 0.8),
 ('h004', 'N', 'Os três dias seguintes ao jogo tinham sido uma tormenta. Josh aparecia. Aurora aparecia. Eles se cruzavam no corredor, no fundo do pomar, e os dois sabiam, sem nunca terem combinado nada, que não iam desonrar a casa da Casandra. Tocar, agora, era uma coisa que tinha que ser racionada, como sal num inverno difícil. Houve uma manhã de quinta, no degrau do alpendre, em que Meridiana saiu três segundos pra pegar uma cesta lá fora. E nesses três segundos Josh deu três passos rápidos na direção da Aurora. Os dois ficaram a meio palmo um do outro, o rosto dela erguido pro dele, a mão dele já no ar, pronta pra encostar. E Meridiana voltou. Josh recuou dois passos. Aurora respirou. Pra Meridiana, nada tinha acontecido. Pros dois, tinha. Houve o almoço em que ele entregou a jarra de água pra ela, e os dedos dele passaram pelos dela meio segundo a mais do que o necessário.', 0.5),
 ('h005', 'N', 'E houve uma noite em que Aurora desceu pra beber água e encontrou Josh sentado no chão da cozinha, de costas na parede, com um livro fechado no colo. Ele não estava lendo. Estava esperando. Não disse o quê, mas Aurora sabia: na Brédigueide ela andava pela casa de madrugada tanto quanto ele, e Josh tinha descido torcendo pra encontrar ela ali. Talvez quisesse isso mais do que tinha coragem de admitir pra ele mesmo. Os dois se olharam. Depois se olharam de novo. Ele sorriu pequeno, de canto, e ela sorriu de volta, do mesmo jeito contido. Aurora ficou tão desconcertada que esqueceu a água e subiu de novo, com a boca seca e a sede esquecida. A licença que Casandra tinha dado ao Josh não era licença pra atravessar a linha. Era licença pra sentir sem se odiar por sentir. E Aurora descobriu que aquilo era uma tortura nova, mais cansativa do que segurar. Porque agora Josh já não estava segurando. Estava só esperando.', 1.2),
 ('h006', 'N', 'Foi nesse estado, no décimo primeiro dia em Sorô, que Meridiana convidou Aurora pra ver o lago. No fim do almoço, perguntou se ela já conhecia o lago da fazenda. Aurora disse que não.', 0.25),
 ('h008', 'MER', MERP + 'A gente vai depois. Eu te levo.', 0.3),
 ('h009', 'N', 'Vibêke, a prima de Aurora, estava sentada no degrau da cozinha, tomando sol como um gato. E anunciou:', 0.2),
 ('h010', 'VIB', VB + 'Eu também vou!', 0.25),
 ('h012', 'MER', MERP + 'Não vai não. Tem pedra solta naquele caminho. Um passo em falso e você cai direto na água, e a água lá é funda e fria.', 0.25),
 ('h013', 'VIB', VBM + 'Eu não dou passo em falso.', 0.2),
 ('h014', 'MER', MERP + 'Você deu ontem no terreiro.', 0.2),
 ('h015', 'VIB', VBM + 'Foi um acidente.', 0.2),
 ('h016', 'MER', MERP + 'Você tropeça até em chão liso, Vibêke. No terreiro, acidente é joelho ralado. No lago, é afogamento. Eu não vou correr esse risco.', 0.3),
 ('h017', 'N', 'Vibêke fez bico. Mas não era o bico de sempre, o bico de um minuto e meio. Era o bico de quem tinha ficado magoada de verdade. Aurora reconheceu. E Meridiana também, porque Meridiana lia gente como lia macieira. Olhou pra Vibêke por dois segundos e respondeu, com a voz mais doce:', 0.2),
 ('h018', 'MER', MERD + 'Numa próxima eu te levo, prima. Quando a gente conseguir descer em grupo. Josh, Joseph. Aí, se cair, tem braço pra te tirar. Combinado?', 0.4),
 ('h021', 'N', 'Vibêke abriu o rosto inteiro de uma vez, e disse que sim. Combinado. Mas Aurora percebeu: Meridiana tinha chamado Vibêke de prima, sem ser parente dela. Não era parente de nenhuma das duas: Josh era afilhado do pai de Aurora, e era só isso que ligava as famílias. Mas Meridiana tinha dito prima do jeito mais natural do mundo, como se, em onze dias, as duas moças de Copenhague tivessem entrado pra família dela sem pedir licença. E Aurora sentiu que, de algum jeito, tinham entrado mesmo. Saíram depois das duas da tarde, quando o calor de fim de agosto começava a afrouxar. Meridiana na frente, Aurora atrás. O caminho descia pelo lado norte da propriedade, atrás do pomar, passava por um mato alto de florzinhas brancas, que Meridiana chamou de cardo-de-maria sem nem virar a cabeça, e depois entrava numa parte de sombra fechada, onde o chão era de musgo úmido e o ar ficou de repente muito mais fresco.', 0.25),
 ('h022', 'MER', MERP + 'Quase chegando. Cuidado com as raízes.', 0.3),
 ('h023', 'N', 'E, depois das raízes, depois de uma curva fechada, depois de um último arbusto, o lago apareceu. Não era grande. Os lagos de Sorô, Aurora ia descobrir depois, eram quase todos pequenos: espelhos de água deixados pela última era do gelo, espalhados pela paisagem como moedas que alguém derrubou e ninguém recolheu. Aquele ficava num declive entre duas elevações da fazenda, cercado de bétulas, com a água tão escura que parecia preta no centro e verde-musgo nas bordas. Tinha uns vinte metros de largura. Talvez trinta. Aurora não sabia avaliar distância em água parada.', 0.3),
 ('h024', 'MER', MERP + 'A gente brincava aqui quando criança. Josh nadava daqui até aquela pedra do outro lado. Dylan se afogou três vezes, foi salvo três vezes, e nunca aprendeu a lição.', 0.25),
 ('h025', 'N', 'Aurora riu, e quis saber se Meridiana também entrava na água.', 0.2),
 ('h027', 'MER', MERP + 'Eu fico na borda. Eu gosto do lago visto de fora. Entrar nele, nunca gostei.', 0.3),
 ('h028', 'N', 'Aurora entendeu na hora. Tinha gente que adorava entrar, e gente que adorava olhar. Aurora era das que adoravam olhar, como Meridiana. Em Copenhague, o canal passava perto da Brédigueide, e ela nunca tinha sequer pensado em entrar nele. Olhar bastava. Meridiana se sentou numa pedra chata na borda, tirou os sapatos e afundou os pés na água. Aurora se aproximou da margem. O chão era de pedras lisas e barro escuro. A água, vista de perto, era mais clara do que parecia de longe. Aurora viu o próprio reflexo, com os cabelos soltos nos ombros. Na Brédigueide, Aurora nunca andava de cabelo solto: pra Eleonora, a mãe dela, cabelo solto durante o dia era falta de modos. Mas ali, na fazenda do Josh, em algum momento daqueles onze dias, ela tinha deixado de prender, e descoberto como era leve andar sem fita e sem grampo. E, por trás do reflexo, viu o fundo: areia, folhas marrons, algumas pedrinhas. Não devia ter um palmo de profundidade. Mas era só ali, na beirada. Um pouco adiante, do lado de uma pedra grande, o fundo sumia de repente, e a água passava de clara a preta, como se alguém tivesse cortado o lago com uma faca. Aurora se agachou. Pôs a mão na água. Estava fria, mais fria do que ela esperava em agosto. Meridiana avisou, sem olhar:', 0.2),
 ('h029', 'MER', MERP + 'Cuidado com a pedra grande, aí à direita. Ela parece firme, e é a mais escorregadia daqui. E do lado dela o lago fica fundo de uma vez.', 0.3),
 ('h030', 'N', 'Aurora não tinha pisado na pedra grande. Estava agachada, à esquerda. Mas, pra ver o fundo do outro lado, ia precisar dar dois passos pra direita. Não pensou. Deu os dois passos. Pisou na pedra grande. A pedra estava coberta de um limo verde-escuro tão fino que a vista não pegava, mas que a sola do sapato pegava, sim. Aurora estava com a botinha fina de salão. No pomar, dez noites antes, tinha jurado que ia trocar por um calçado de fazenda no dia seguinte. Jurou, esqueceu, e calçou a mesma botinha todo dia desde então. Agora o pé direito fugiu de baixo dela, com a velocidade exata com que escapam as coisas que não se pode segurar. Os braços abriram. O corpo foi pra frente. A última coisa que Aurora viu foi Meridiana de pé, com a boca abrindo num grito que ainda não tinha tido tempo de sair. E o lago a engoliu.', 1.5),
 ('h031', 'N', 'Foi rápido. Aurora ia descobrir, depois, que tinha sido rápido. Mas, no segundo em que o lago se fechou em cima dela, o tempo dobrou. A água era escura. Mais escura do que parecia da borda. Aurora abriu os olhos e viu uma luz longe, lá em cima, que era o sol. E quanto mais ela tentava subir, mais a luz ficava longe. O vestido era o problema. Aurora entendeu isso no primeiro segundo. A barra tinha pegado água na hora, a água tinha entrado pelo tecido como vento enchendo uma vela, e o vestido inteiro tinha virado um saco encharcado que puxava pra baixo. Aurora chutou. Chutou de novo. Bateu os braços. A botinha esquerda já tinha saído com a queda, e ela sentiu a água gelada nos dedos do pé. A direita ainda estava ali, e Aurora pensou, porque é impossível não pensar, mesmo se afogando, que tinha sido aquela botinha a começar tudo. A luz em cima. Aurora chutou pra cima. A cabeça encontrou ar por dois segundos. Ela puxou o ar com a garganta inteira, ouviu a voz da Meridiana gritando, muito longe, como se ela estivesse do outro lado do lago e não a três metros, e quis chamar, mas o lago fechou em cima dela de novo. E dessa vez ela desceu mais fundo.', 0.4),
 ('h034', 'N', 'Ali, o lago tinha quase dois metros e meio. Era o ponto mais fundo. Aurora tocou o fundo com o pé que ainda tinha bota e empurrou pra cima com toda a força que sobrou. Chegou no ar de novo, e ouviu Meridiana gritando pelo Josh, Josh, Josh, aqui! E desceu mais uma vez, antes de conseguir puxar o ar. No fundo do lago, com a perna pesada e o pulmão queimando, Aurora pensou duas coisas. A primeira foi a mãe dela. Viu Eleonora no cravo, de tarde, tocando Bach, e pensou: ela não vai saber como contar isso pro papai. A segunda foi Josh. Viu Josh debaixo do carvalho velho, atrás do celeiro, quatro dias antes, com as costas dela contra o tronco e a boca dele na boca dela. E pensou: era esse o beijo que eu ia levar. Era o último que eu ia ter. E então a água em cima dela se rasgou. Uma corrente veio de cima, e duas mãos enormes encontraram a cintura dela por baixo do vestido encharcado e puxaram pra cima, com uma força bruta que Aurora nunca tinha sentido sair de um corpo humano. A cabeça dela saiu da água, e Aurora tossiu água com tanta força que o peito inteiro se contraiu. E ouviu Josh, perto da orelha dela, puxando o ar com desespero, a respiração dele mais alta que a água.', 0.3),
 ('h037', 'JOSHS', 'TAKE', 0.3),  # take h037_t2: 'Olha pra mim! Olha pra mim, Aurôra! Olha aqui!', 0.3),
 ('h036', 'AUS', AUT + 'Tô... Tô.', 0.2),
 ('h038', 'N', 'Aurora olhou. Josh estava com a água até o peito, segurando Aurora por debaixo dos braços, a cabeça dela apoiada no ombro dele. Tinha pulado de roupa e tudo. A camisa branca tinha colado no peito, no ombro e na barriga dele, e, por baixo do tecido encharcado, Aurora viu o desenho do corpo dele em movimento na água. O peito subindo e descendo, ofegante. A linha do ombro descendo pras costas. A veia do braço esticada enquanto ele segurava ela. Viu tudo isso em três segundos, com a água escorrendo nos olhos e o pulmão ainda queimando. E, ainda assim, viu. E viu o rosto dele. Aurora nunca ia esquecer aquele rosto. Era um Josh assustado de verdade. Sobrancelha franzida, os olhos verdes quase pretos de medo, a boca aberta puxando ar. Aquele Josh acabava de descobrir, no corpo, o que era quase perder Aurora. Ela viu o medo no rosto dele e soube, no centro do peito: ele me ama. Não era novidade. Aurora já sabia. Mas uma coisa era saber. Outra era ver, ali, a um palmo do rosto dela, o medo de um homem que, durante vinte segundos, tinha achado que ela estava morta. Josh falou, com a voz rouca, gasta:', 0.2),
 ('h039', 'JOSHS', JR + 'Eu te tirei daqui. Tá tudo bem.', 0.2),
 ('h042', 'N', 'Aurora balançou a cabeça, que sim. Josh foi até a borda com Aurora nos braços, sem soltar. A água desceu da cintura dele pro quadril, depois pro joelho. Quando ficou raso, ele subiu na grama e deitou Aurora devagar. A botinha direita tinha ficado em algum lugar do fundo. Mais tarde, à noite, Aurora ia sentir pena dela por uns dois segundos. Meridiana estava ajoelhada ali, descalça, com as duas mãos na boca. As mãos só saíram da boca quando Aurora tossiu mais água, e disse que estava bem.', 0.25),
 ('h045', 'MER', MERF + 'Você está bem nada. Vamos pra casa. Agora.', 0.2),
 ('h046', 'JOSH', JR + 'Eu carrego ela.', 0.2),
 ('h047', 'MER', MERF + 'Você nada. Já fez o suficiente.', 0.2),
 ('h048', 'JOSH', JD + 'Eu carrego, Meridiana!', 0.2),
 ('h049', 'MER', MERF + 'Josh, você está pior do que ela. Olha só pra você.', 0.3),
 ('h050', 'N', 'Aurora ergueu o pescoço o suficiente pra olhar pra ele. Josh estava com a roupa colada no corpo inteiro, tremendo. Não de frio; Aurora sabia que não era de frio. O cabelo grudado na testa, escuro de molhado, e os olhos ainda no rosto dela, como se tivesse medo de que, se desviasse o olhar, ela voltasse pro lago. Aurora viu Josh trêmulo, ofegante, encharcado. E a parte dela que quase tinha morrido meio minuto antes registrou, com uma clareza de que ela ia se envergonhar depois, que ele estava bonito. Aurora fechou os olhos pra não pensar nisso. Não era a hora. Josh repetiu, decidido:', 0.2),
 ('h051', 'JOSH', JD + 'Eu carrego. Deixa que eu levo.', 0.4),
 ('h052', 'N', 'Meridiana cedeu. Josh pegou Aurora nos braços, com o vestido encharcado puxando pra baixo, e subiu o caminho de volta. Meridiana foi na frente, abrindo passagem no mato. Aurora começou a tremer depois do mato alto, quando o sol bateu nela de novo. O tremor veio das pernas, subiu pelo quadril, pela barriga, e, quando chegou no peito, o queixo dela bateu no ombro do Josh sem querer.', 0.2),
 ('h053', 'JOSH', 'Tá com frio?', 0.2),
 ('h054', 'AU', 'Tô.', 0.2),
 ('h055', 'JOSH', 'A gente tá quase chegando.', 0.3),
 ('h056', 'N', 'Aurora ficou um tempo sem responder. O queixo dele estava a um palmo do rosto dela. Ela via a barba do dia contra a luz do fim de tarde, via o tendão do pescoço dele esticado com o peso do vestido encharcado. Pensou que faltava um minuto de caminho até a casa, e que podia dizer o que quisesse nesse minuto. Ele ia ter que ouvir.', 0.2),
 ('h057', 'AU', 'Josh.', 0.2),
 ('h058', 'JOSH', 'Hum?', 0.2),
 ('h059', 'AU', 'Eu pensei em você. Lá embaixo. Antes de você chegar.', 0.5),
 ('h061', 'JOSH', 'Pensou o quê?', 0.2),
 ('h062', 'AU', 'Pensei no nosso beijo. Aquele debaixo do carvalho, atrás do celeiro. E pensei que ele ia ser o último.', 0.4),
 ('h063', 'N', 'Josh apertou o passo. Aurora viu a mandíbula dele apertar. Lá na frente, sem olhar pra trás, Meridiana avisou que tinham chegado. E a casa apareceu na curva. Casandra estava no terreiro com um cesto. Levantou a cabeça quando viu Josh atravessando o pomar com Aurora nos braços, e o cesto caiu no chão sem que ela pensasse em soltar. Atravessou o terreiro em sete passos. Não fez pergunta. Não gritou. Só organizou. Vibêke apareceu na porta da cozinha, com cara de quem tinha ouvido o corre-corre. Joseph, o irmão mais velho, veio do estábulo. Dylan apareceu do nada, do jeito que Dylan sempre aparecia quando alguma coisa importante estava acontecendo. Matias ficou parado na soleira, sem saber pra onde olhar.', 0.2),
 ('h068', 'CAS', CASF + 'Pra dentro. Pra dentro agora. Joseph, acende a lareira lá em cima, no quarto da Meridiana, onde ela dorme. Agora. Dylan, põe água quente na bacia, e busca outra muda de pano no armário do fundo. Vibêke, sai da frente, menina. Matias, fica fora do quarto. Aurora, escuta a sua tia: você vai vestir uma roupa seca em três minutos e vai pra cama. Josh, leva ela pro quarto. Não fica.', 0.3),
 ('h069', 'N', 'Tudo aconteceu na velocidade do que Casandra ia mandando. Joseph subiu. Dylan correu pra cozinha. Josh subiu com Aurora pela escada e deitou ela na cama da Meridiana com um cuidado redobrado, como se Aurora tivesse virado louça. Antes de sair, com Casandra mandando ele embora com o olhar, Aurora viu o rosto dele uma última vez. E Aurora conhecia aquele rosto. Era a primeira das três paredes que Josh tinha contado pra ela, numa madrugada, na sala de estar da Brédigueide: a lealdade ao Ráge, o pai dela. Ráge tinha confiado a filha a ele. E a filha do Ráge tinha quase morrido afogada enquanto estava aos cuidados dele. Aurora viu a parede subir de novo. Não muito. Mas o suficiente pra ela ver. Casandra fechou a porta. Vibêke ajudou a tirar a roupa molhada de Aurora. Meridiana voltou correndo com uma camisola limpa e duas mantas de lã. Vibêke, que Aurora não esperava que fosse tão prática, foi calma e firme, enxugando os cabelos dela com uma toalha branca. Aurora não disse nada. Cooperou. Os dentes batiam. Quando ficou deitada, com duas mantas e um cobertor de retalhos por cima, Casandra encostou as costas da mão no rosto dela.', 0.25),
 ('h070', 'CAS', CASP + 'Febre baixa. Vai subir um pouco antes de descer. Vibêke, você fica com ela. Eu vou fazer chá de tília e mel. Não deixa ela dormir antes de tomar.', 0.3),
 ('h073', 'N', 'Vibêke concordou com a cabeça. Meridiana se aproximou e apertou a mão de Aurora.', 0.2),
 ('h074', 'MER', MERD + 'O susto já passou. Você tá aqui. Tá inteira.', 0.2),
 ('h075', 'AU', AI + 'Tô. Graças a você e ao Josh.', 0.3),
 ('h076', 'N', 'Meridiana saiu com Casandra. A porta fechou. Aurora ficou na cama, com Vibêke do lado. Foi Vibêke quem falou primeiro, baixinho:', 0.2),
 ('h077', 'VIB', VBS + 'Você quase morreu.', 0.2),
 ('h078', 'AU', AI + 'Eu sei.', 0.2),
 ('h078n', 'N', 'E Vibêke, ainda impressionada:', 0.15),
 ('h079', 'VIB', VBS + 'Eu nunca tinha visto o Josh daquele jeito.', 0.2),
 ('h079n', 'N', 'Aurora concordou:', 0.15),
 ('h080', 'AU', AI + 'Eu também não.', 0.3),
 ('h081', 'N', 'Vibêke ficou um instante calada, olhando pra Aurora com uma cara nova, que Aurora não soube classificar. Não era preocupação. Não era curiosidade. Era uma terceira coisa, que Aurora ia ter tempo de entender depois. Então Vibêke se levantou:', 0.2),
 ('h082', 'VIB', VBS + 'Eu vou descer e buscar o seu chá. A Casandra já deve ter terminado. Fica acordada, tá?', 0.2),
 ('h082n', 'N', 'E Aurora, cansada, respondeu:', 0.15),
 ('h083', 'AU', AI + 'Tá.', 0.4),
 ('h086', 'N', 'E saiu. A porta fechou. Aurora ficou sozinha no quarto. A xícara de chá chegou quinze minutos depois. Não com Vibêke. Com Josh. Aurora estava sentada na cama, com o cobertor de retalhos puxado até a cintura e a camisola branca de algodão da Meridiana fechada até o pescoço. O cabelo ainda estava úmido nas pontas, numa trança frouxa por cima de um ombro, pra não molhar o travesseiro. Estava com mais frio do que febre agora. A febre tinha subido e descido, como Casandra disse que ia acontecer. Os passos chegaram na escada. Por um instante, Aurora achou estranho Vibêke subir com um andar tão diferente do dela. No segundo seguinte, corrigiu: não era Vibêke. Eram os passos do Josh. Mas sem a firmeza de sempre. Passos cuidadosos, lentos, de quem subia com uma xícara cheia na mão e não queria derramar. Bateu. Duas vezes. Curto.', 0.2),
 ('h087', 'AU', 'Entra.', 0.3),
 ('h088', 'N', 'A porta abriu. Josh tinha trocado de roupa: agora usava uma camisa branca de linho seco, com as mangas dobradas até o cotovelo, e o cabelo, ainda úmido, penteado pra trás com a mão. A xícara fumegava na mão direita. Josh fechou a porta atrás de si. Os dois se olharam um segundo.', 0.2),
 ('h089', 'JOSH', 'Trouxe o seu chá.', 0.2),
 ('h090', 'AU', 'Obrigada.', 0.3),
 ('h091', 'N', 'Josh pôs a xícara na mesinha ao lado da cama, perto da vela. Não sentou. Ficou de pé, olhando pra ela.', 0.2),
 ('h092', 'JOSH', 'Como você tá?', 0.2),
 ('h093', 'AU', 'Tô viva.', 0.2),
 ('h094', 'JOSH', 'Ah, Aurôra...', 0.2),
 ('h095', 'AU', 'Tô bem, Josh. Sério. A febre já passou. A Casandra disse que amanhã eu acordo nova.', 0.2),
 ('h096', 'JOSH', 'Tem certeza?', 0.2),
 ('h097', 'AU', 'Tenho.', 0.3),
 ('h098', 'N', 'Josh sentou na beira da cama. Não colado. Uns vinte centímetros entre os dois. Olhou pra mão dela, em cima do cobertor. E ela viu a mão dele se mover um pouquinho na direção da dela, e parar.', 0.2),
 ('h099', 'AU', 'Você pode pegar.', 0.3),
 ('h100', 'N', 'Josh olhou pra ela. Pegou. Os dedos dele entrelaçaram nos dela, com o cuidado de quem segurava uma coisa que já tinha quase sumido uma vez naquele dia. A mão dela ainda estava fria. A dele, muito quente.', 0.2),
 ('h101', 'AU', 'Josh... Encosta o ouvido aqui.', 0.2),
 ('h102', 'N', 'Aurora pôs a mão livre no próprio peito, por cima da camisola. Josh ficou parado. E ela soube no que ele estava pensando: na manhã na cozinha da Brédigueide, em Copenhague, depois do primeiro beijo, quando os dois tinham combinado ser só amigos.', 0.2),
 ('h103', 'JOSH', 'Aurôra... a gente é amigo. Lembra? A gente combinou, na cozinha da Brédigueide, antes do café da manhã.', 0.2),
 ('h104', 'AU', 'Encosta o ouvido. Amigos cuidam uns dos outros. Eu quero que você ouça que o coração tá funcionando.', 0.2),
 ('h105', 'JOSH', 'Aurôra.', 0.2),
 ('h106', 'AU', 'Josh!', 0.4),
 ('h107', 'N', 'Josh ficou três segundos sem se mexer. Aurora viu os olhos dele descerem pra mão dela, e desviarem pro lado, como se ele precisasse olhar pra outra coisa pra ter coragem. Depois Josh se inclinou. Não soltou a mão dela. Abaixou a cabeça e encostou o ouvido no peito dela. Aurora pôs a mão na cabeça dele, no cabelo ainda úmido, e segurou ele ali. O rosto dele estava quente contra o tecido fino da camisola. O coração de Aurora tinha disparado antes mesmo dele encostar, e ela sabia que ele estava ouvindo. E não tentou fingir. Josh ficou assim cinco segundos. Dez. Aurora viu o ombro dele descer, na primeira vez que ele soltava o ar desde que tinha entrado no quarto.', 0.2),
 ('h108', 'AU', 'Tá batendo. Viu? Eu tô bem. Tô viva, graças a você. Obrigada.', 0.3),
 ('h109', 'N', 'Josh não respondeu. Ficou num silêncio de quem não sabia o que dizer, sentindo o peito de Aurora subir e descer debaixo do rosto dele.', 0.2),
 ('h110', 'AU', 'Agora você já pode levantar.', 0.4),
 ('h111', 'N', 'Josh não levantou. Aurora não tirou a mão da cabeça dele. O quarto ficou em silêncio. Só a vela e a respiração dos dois. Lá embaixo, a casa fazia o barulho de fim de tarde: um prato batendo na pia, a Liv latindo uma vez, longe. Josh falou, com a bochecha ainda no peito dela:', 0.2),
 ('h112', 'JOSH', 'Você disse que eu podia levantar.', 0.2),
 ('h113', 'AU', 'Disse.', 0.2),
 ('h114', 'JOSH', 'Mas eu não quero levantar, Aurôra.', 0.3),
 ('h115', 'AU', 'Não quer?... Por quê?', 0.3),
 ('h116', 'JOSH', 'Porque ouvir o seu coração batendo me faz perceber que você é...', 0.5),
 ('h117', 'N', 'Josh parou no meio da frase. Não terminou. E Aurora soube o que vinha depois. Soube pelo jeito como ele prendeu o ar. Ele ia se declarar. E, se ele se declarasse, ali, naquela cama, alguma coisa ia rachar. O combinado da cozinha da Brédigueide, de serem só amigos, um combinado que nenhum dos dois cumpria, ia se desfazer de vez, e nada entre eles ia voltar a ser como antes. Aurora queria e não queria ouvir. Queria, porque já sabia o que ia responder. Não queria, porque ainda estavam debaixo do teto da Casandra, e, depois daquela frase, nenhum dos dois ia conseguir fingir mais nada. Aurora ficou olhando os fios loiros no alto da cabeça dele, sem saber o que dizer. Até que ele disse, por fim:', 0.2),
 ('h118', 'JOSH', 'Vou levantar.', 0.3),
 ('h119', 'AU', 'Tudo bem.', 0.3),
 ('h120', 'N', 'A voz dela saiu mais triste do que ela queria. Josh levantou. Não muito. Só o bastante pro rosto dele ficar a vinte centímetros do dela. Aurora viu de perto, mais uma vez, o que já tinha visto nas outras vezes em que tinham ficado assim, boca perto de boca: o cílio loiro, quase ruivo, o lado direito da boca que subia primeiro, a marca pequena no lóbulo da orelha. Mas viu também duas coisas novas. Uma marca vermelha no canto do queixo dele, de onde o cabelo dela tinha esfregado enquanto ele a carregava. E um resto do medo que ela tinha visto no rosto dele, no lago: a sobrancelha ainda franzida, os olhos ainda assustados, como se uma parte do Josh continuasse na água, puxando ela pra fora.', 0.2),
 ('h121', 'AU', 'Você ainda está com a cara de susto do lago.', 0.2),
 ('h122', 'JOSH', 'Eu não consigo tirar.', 0.2),
 ('h123', 'AU', 'Por quê?', 0.2),
 ('h124', 'JOSH', 'Eu achei que você não estava respirando, Aurôra. Achei que ia te perder.', 0.4),
 ('h125', 'N', 'Aurora levou a mão ao rosto dele, encostou a palma na bochecha quente, e disse:', 0.15),
 ('h126', 'AUS', AUB + 'Me beija.', 0.4),
 ('h127', 'N', 'Josh hesitou um instante. Não mais. Beijou. Não foi como o beijo da madrugada, na sala de estar da Brédigueide, nem como o do carvalho, atrás do celeiro. Esse era o beijo de quem tinha quase perdido a outra pessoa naquela mesma tarde, e ainda trazia o susto no corpo inteiro. Aurora puxou Josh mais perto, uma mão na nuca dele. Josh se inclinou, apoiou a mão no colchão, ao lado dela, e os dois continuaram se beijando assim: Aurora sentada na cama, Josh debruçado sobre ela, o cobertor de retalhos ainda entre os dois. Aurora puxou o cobertor pro lado. Josh percebeu, parou por um momento, e disse, com a boca quase na dela:', 0.2),
 ('h128', 'JOSH', 'Aurôra.', 0.2),
 ('h129', 'AU', 'Eu sei.', 0.2),
 ('h130', 'JOSH', 'A minha mãe está lá embaixo.', 0.2),
 ('h131', 'AU', 'Eu sei.', 0.2),
 ('h132', 'JOSH', 'A Vibêke vai voltar.', 0.2),
 ('h133', 'AU', 'Eu não sei. Eu acho que não tão cedo.', 0.3),
 ('h135', 'JOSH', 'Você acha?', 0.2),
 ('h136', 'AU', 'Ela me olhou de um jeito antes de descer.', 0.4),
 ('h137', 'N', 'Josh entendeu sem precisar de mais nada.', 0.2),
 ('h138', 'JOSHS', JG + 'Aurôra... a gente não pode.', 0.4),
 ('h139', 'N', 'Josh se abaixou de novo. O cobertor estava de lado agora, e entre os dois só havia a camisola fina de algodão. Josh apoiou o joelho no colchão. Aurora não tinha planejado o que ia fazer, mas o corpo dela decidiu sem consultar a cabeça: pôs a mão no peito de Josh e empurrou. De leve. Josh se deixou empurrar e caiu de costas no colchão. E Aurora foi junto: passou uma perna por cima dele e ficou sentada sobre ele, de frente, um joelho de cada lado do quadril dele, com a camisola branca caindo pelos lados e as pontas úmidas do cabelo roçando o pescoço dele. Josh olhou pra ela, deitado, de baixo pra cima. A respiração dele tinha mudado por inteiro.', 0.3),
 ('h140', 'JOSH', 'CLIP:ref-josh-aurora-afobado', 0.2),
 ('h141', 'AU', 'Tá tudo bem.', 0.2),
 ('h142', 'JOSH', 'Não tá. Olha como a gente está.', 0.2),
 ('h143', 'AU', 'Eu sei.', 0.2),
 ('h144', 'JOSH', 'A gente vai ter que parar.', 0.2),
 ('h145', 'AU', 'Eu sei.', 0.2),
 ('h146', 'JOSH', 'Então.', 0.3),
 ('h148', 'AU', 'Então. Antes de parar.', 0.4),
 ('h149', 'N', 'Ela abaixou o corpo até a boca dela ficar perto da dele, e beijou de novo. Mais fundo dessa vez. Aurora sentiu a mão de Josh subir pelas costas dela, por baixo da camisola, devagar, parando em cada vértebra, como se ele estivesse decorando o caminho pra quando ela não estivesse mais ali. A outra mão ficou na nuca dela. E foi nesse momento que Aurora descobriu, pelo corpo, uma coisa que ainda não sabia nomear. Ela se ajeitou em cima dele, sem pensar, e o quadril dela encostou no dele, só com a camisola dela e a calça dele entre os dois. E alguma coisa se acendeu dentro dela, embaixo da barriga, uma coisa que Aurora nunca tinha sentido na vida. Foi uma onda. Aurora arqueou o pescoço pra trás sem decidir. Soltou um som pequeno, surpreso, que ouviu como se viesse de outra pessoa. E se mexeu de novo, sem decidir, e a onda voltou. Josh sentiu. E Aurora viu, nos olhos dele, que ele tinha sentido também, e que estava brigando com ele mesmo, e perdendo a briga.', 0.2),
 ('h150', 'JOSH', 'Aurôra... Aurôra, para.', 0.2),
 ('h151', 'AU', 'Eu não quero parar.', 0.2),
 ('h152', 'AU', 'Mais uma vez. Só mais uma.', 0.4),
 ('h153', 'N', 'Aurora se mexeu uma terceira vez. A onda foi mais forte. Josh fechou os olhos com força. As mãos dele apertaram a cintura dela com força demais; no dia seguinte, Aurora ia descobrir uma marca roxa ali, e ia guardar aquilo em segredo. E Josh disse, de olhos ainda fechados:', 0.2),
 ('h154', 'JOSH', 'Se você fizer isso de novo, Aurôra, eu não vou conseguir parar.', 0.5),
 ('h155', 'N', 'Aurora parou. Ficou em cima dele, ofegante, a respiração saindo direto na bochecha dele. Os dois respiravam alto. Ela sentia a mão de Josh tremer na cintura dela. Aurora sabia que ia querer aquilo de novo. Que ia querer mais. Tinham sido três segundos, os dois vestidos, e mesmo assim alguma coisa tinha acordado dentro dela, e não ia voltar a dormir. Baixinho, em protesto, ela disse:', 0.2),
 ('h156', 'AU', 'Tá. Eu paro... Eu paro, Josh.', 0.4),
 ('h158', 'N', 'Josh abriu os olhos. Aurora viu duas coisas neles ao mesmo tempo: ele estava agradecido pela decisão dela. E queria que ela não tivesse decidido. Aurora saiu de cima dele. Sentou no colchão, ao lado, e puxou a camisola até o joelho. Josh continuou deitado mais um instante, apoiado nos cotovelos, olhando o teto, com o peito subindo e descendo fora do ritmo.', 0.2),
 ('h159', 'JOSHS', JG + 'Deus do céu, Aurôra... Você não sabe o que faz comigo. Mas eu não posso ir adiante. E não é porque a gente está na casa da minha mãe. É porque eu preciso falar com o seu pai antes. Você entende?', 0.2),
 ('h162', 'AU', 'Eu entendo, Josh.', 0.2),
 ('h165', 'JOSHS', JG + 'E eu não sei se eu vou conseguir esperar até lá.', 0.4),
 ('h166', 'AU', 'Eu também não.', 0.3),
 ('h168', 'AU', 'A gente vai pra Copenhague em três dias.', 0.2),
 ('h169', 'JOSH', 'Eu sei.', 0.2),
 ('h170', 'AU', 'Três dias.', 0.2),
 ('h171', 'JOSH', 'Sim, eu sei.', 0.4),
 ('h172', 'N', 'Josh levantou da cama. Pegou a xícara, com o chá já quase frio, e estendeu pra ela. Disse pra ela tomar o chá e dormir. Ele ia descer. Aurora pegou a xícara. As mãos dela tremiam. Não de frio.', 0.3),
 ('h175', 'AU', 'Josh... Eu vou casar com você.', 0.5),
 ('h176', 'N', 'Aurora não tinha planejado dizer isso. A frase saiu sozinha, com a clareza de uma coisa que ela já tinha decidido lá dentro, sem avisar a cabeça. Josh ficou imóvel. Olhou pra ela.', 0.2),
 ('h177', 'JOSH', 'Aurôra... você sabe o que está dizendo? Sabe o quanto isso vai custar?', 0.3),
 ('h178', 'AU', 'Eu não sei como, e eu não sei quando, e eu não sei o que a gente vai ter que enfrentar. Mas eu vou casar com você, Josh. Isso é a única coisa que eu sei agora.', 0.4),
 ('h179', 'N', 'Josh baixou a cabeça por um segundo. Quando ergueu de novo, Aurora viu lágrimas na borda dos olhos dele. Não chegavam a cair. Mas estavam ali.', 0.2),
 ('h180', 'JOSH', 'Eu vou trabalhar pra isso. Eu te dou a minha palavra.', 0.2),
 ('h181', 'AU', 'Eu sei que vai.', 0.6),
 ('h182', 'N', 'Josh saiu do quarto sem dizer mais nada. Fechou a porta atrás de si. Aurora ficou na cama, com a xícara morna entre as mãos, por um tempo que não mediu. Bebeu o chá num gole. Pôs a xícara de volta na mesa. Soprou a vela. O quarto ficou no escuro azul da janela. Aurora deitou de lado. Encostou a mão no lugar do colchão onde Josh tinha deitado, cinco minutos antes. Ainda estava quente. Antes de fechar os olhos, pensou em duas coisas. A primeira foi o lago. O pulmão queimando, a luz lá em cima cada vez mais longe, e o pensamento no beijo debaixo do carvalho. Se tivesse morrido ali, pelo menos teria morrido sabendo o que sentia por ele. Sabendo que era amor. E, se tivesse direito a uma última certeza antes de se afogar, era essa que ela teria pedido.', 0.6),
 ('h183', 'N', 'A segunda foi o que tinha acabado de acontecer naquele quarto. O corpo dele junto do dela, só o tecido entre os dois. Os olhos dele fechados com força quando pediu pra ela parar. De todas as coisas que ela tinha aprendido na vida, francês, etiqueta, cortesia afiada, os livros lidos escondido, nenhuma tinha sido tão difícil quanto a lição daquela tarde: querer Josh com o corpo inteiro e, mesmo assim, parar. Em três dias estariam de volta a Copenhague. Lá não ia ter o teto da Casandra. Ia ter o teto do pai dela, e a conversa que Josh devia ao Ráge. Aurora não sabia o que viria depois dessa conversa. Só sabia que não queria mais aprender a parar. Aurora dormiu profundo. A febre já tinha ido embora. O cheiro de maçã madura entrava pela janela do quarto da Meridiana, como vinha entrando todas as noites, havia onze dias. Onze dias em Sorô já tinham ido embora. Faltavam três.', 1.5),
 ('h184', 'N', 'Você acaba de ouvir o capítulo vinte e quatro de O Afilhado, uma produção Romance no Bolso. Continue ouvindo no capítulo vinte e cinco.', 0.5),
]


ACEL = {'h159': 1.22, 'h165': 1.22}

def _falas_de_bloco():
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
    sf.write(f"{SCR}/cap24-completo.wav", mix, SR)
    subprocess.run(["ffmpeg","-y","-i",f"{SCR}/cap24-completo.wav","-af",
        "loudnorm=I=-16:TP=-1.5:LRA=11","-ar","44100","-codec:a","libmp3lame","-b:a","192k",
        f"{SCR}/cap24-completo.mp3","-loglevel","error"],check=True)
    print("TOTAL", f"{len(mix)/SR:.1f}s")


# Cap 24, 1ª geração (20/12). Recortes feitos à mão nos blocos (custo zero):
#   Q6.1: o alinhamento falhou no "Diz" (whisper ouviu "Disso"); cortado pelas marcações:
#         h159 0–3.3 · h160 3.3–4.2 · h161 4.2–17.6 · h162 17.6–18.7 · h163 18.7–23.9 · h164 23.9–25.5 · h165 25.5–fim
#   Q3.1: o modelo inventou duas falas no fim; h119 ("Tudo bem") = 12.66–13.5 s
#   Q1.2: "Tenho." saiu repetido; h097 = 1.2–2.4 s
#   Q2: a 1ª geração parou no meio ("Brédigueide"); regerado inteiro.
# 21/12: refeitos h036/h040 (Aurora, fala por fala), h037 (Josh apavorado, take h037_t2; opção B = t4), h039 (t1); h035 saiu.
#   pode ter trocado de voz), h112 (Josh agudo), h163 e h171 ("Copenhague, Aurora" / "Eu sei, Aurora").
