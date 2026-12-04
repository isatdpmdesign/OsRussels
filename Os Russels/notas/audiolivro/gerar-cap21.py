import json, base64, subprocess, os, wave, time, numpy as np, soundfile as sf

BASE = os.environ.get("GTTS_BASE", "/tmp/gtts") + "/gtts21"
SCR = os.environ.get("GTTS_BASE", "/tmp/gtts")
URL = "https://generativelanguage.googleapis.com/v1beta/models/gemini-2.5-flash-preview-tts:generateContent"
SR = 24000
# NOVAS vozes: Josh (Achird, jovem/caloroso), Dylan (Zubenelgenubi, casual/seco) — a AUDITAR com a autora
V = {"N": "Vindemiatrix", "AU": "Leda", "EL": "Gacrux", "RAJ": "Algieba",
     "JOSH": "Zubenelgenubi", "DYLAN": "Achird",
     "HELLE": "Achernar", "LARSEN": "Kore",
     "DAHL": "Callirrhoe", "MIK": "Sulafat", "FRED": "Autonoe", "LOV": "Laomedeia", "CAS": "Pulcherrima", "SOL": "Despina", "ING": "Aoede", "CR1": "Erinome", "CR2": "Callirrhoe", "CR3": "Zephyr", "JOSHW": "Zubenelgenubi", "NM": "Vindemiatrix", "ERIK": "Iapetus", "HJ": "Puck", "LYK": "Zephyr", "VIB": "Laomedeia", "LUN": "Sulafat"}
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
SEG = [
 ('a001', 'N', 'Você está ouvindo O Afilhado. Uma produção Romance no Bolso. Capítulo vinte e um: A viagem.', 1.2),
 ('a002', 'N', 'Este capítulo volta aos olhos de Aurora. No capítulo anterior, na madrugada depois do primeiro beijo, ela e Josh fizeram um pacto de amizade na cozinha. E, horas depois, escondido atrás de uma estante da bibliotéca, Josh ouviu o padrinho decidir que Aurora e a prima Vibêke iam passar duas semanas em Sorô, na fazenda da mãe dele. Aurora ainda não sabe de nada.', 1.0),
 ('a003', 'N', 'Aurora estava conjugando o verbo francês amar quando Helle, a criada, bateu na porta da sala de costura.', 0.25),
 ('a004', 'HELLE', 'Senhorita Aurora. O senhor pediu pra senhorita ir ao escritório.', 0.3),
 ('a005', 'N', 'Fru Dahl, a professora de francês, ergueu os olhos do bordado. Era uma manhã de quinta-feira em agosto, o calor lá fora começava a apertar contra os vidros, e Aurora estava sentada com o livro de gramática francesa aberto no colo, esforçando-se honestamente em conjugar o verbo amar sem deixar a própria voz tropeçar na primeira pessoa.', 0.25),
 ('a006', 'DAHL', 'Diga com voz de senhora educada e paciente: Pode ir, Aurora. Quando voltar, continuamos no condicional.', 0.3),
 ('a007', 'N', 'Aurora levantou-se. Alisou a saia devagar e saiu da sala de costura. Atravessou o corredor. Sabia, antes de chegar à porta do escritório, que alguma coisa estava acontecendo, porque o pai dela não a chamava ao escritório no meio de uma aula a não ser que fosse alguma coisa. Bateu. Entrou.', 0.3),
 ('a008', 'N', 'Ráge, o pai, estava sentado na escrivaninha grande, com os óculos de leitura na ponta do nariz. Eleonora, a mãe, estava em pé ao lado da janela, com as mãos cruzadas na altura da cintura, e Aurora soube, antes de qualquer um dos dois falar, que essa não era uma das conversas em que a mãe entrava no escritório por acaso.', 0.25),
 ('a009', 'RAJ', 'Senta, querida.', 0.3),
 ('a010', 'N', 'Aurora sentou na poltrona em frente ao pai. Pôs as mãos no colo. Esperou.', 0.25),
 ('a011', 'RAJ', 'Casandra Rássel. Você se lembra dela? A mãe do Josh.', 0.2),
 ('a012', 'AU', BR + 'Lembro, sim.', 0.2),
 ('a013', 'RAJ', 'Casandra sempre disse que receberia você em Sorô quando a temporada acabasse. Eu resolvi aceitar o convite agora. Pra você e pra Vibêke. Duas semanas na propriedade dela. Depois da temporada inteira na cidade, você merece um pouco de ar do campo. E a Vibêke, já que está hospedada aqui, pode ir junto conhecer a Zelândia rural.', 0.3),
 ('a014', 'N', 'Aurora não disse nada de imediato. Por fora, o rosto dela continuou o mesmo. As mãos no colo continuaram quietas. O queixo continuou no ângulo de sempre, levemente inclinado, da menina que aprendeu desde cedo a receber notícia sem dar a quem entrega o privilégio de ver o efeito. Por dentro, a notícia caiu como uma pedra num poço fundo. Primeiro o som curto da queda, depois o eco indo e voltando nas paredes, e Aurora teve que prender a primeira pergunta entre os dentes pra ela não escapar antes da hora.', 0.4),
 ('a015', 'N', 'A casa do Josh. Eram as únicas palavras que tinham subido nela, e tinham subido com uma força que a pegou desprevenida.', 0.3),
 ('a016', 'AU', AI + 'Quando?', 0.2),
 ('a017', 'N', 'perguntou ela. A voz saiu como ela queria que saísse: morna, sem entusiasmo, sem recusa.', 0.2),
 ('a018', 'RAJ', 'Segunda de manhã. Vocês ficam até o domingo da semana seguinte.', 0.2),
 ('a019', 'AU', AI + 'E quem nos acompanha?', 0.2),
 ('a020', 'RAJ', 'O Josh. É a propriedade da mãe dele, ele conhece o caminho, e a Casandra é amiga antiga minha. Faz sentido.', 0.3),
 ('a021', 'N', 'Aurora assentiu uma vez. Devagar.', 0.2),
 ('a022', 'AU', AI + 'A Vibêke já sabe?', 0.2),
 ('a023', 'RAJ', 'Não. Vou falar com ela depois. Quis falar com você primeiro, porque você é a anfitriã.', 0.3),
 ('a024', 'N', 'Aurora perguntou, e ela mesma percebeu, no meio da pergunta, que tinha saído com aquele tom que era praticamente uma forma educada de dizer: eu não acredito em coincidência.', 0.2),
 ('a025', 'AU', AI + 'Tem motivo especial pro convite? A Casandra já fez esse tipo de convite antes?', 0.3),
 ('a026', 'RAJ', 'A Casandra é educada, Aurôra. Quer retribuir a hospedagem do Josh aqui na Brédigueide recebendo a minha filha em Sorô. Eu não vejo por que não aceitar. Um pouco de ar do campo depois da temporada faz bem. A Vibêke é do campo, mas não conhece a Zelândia rural, pode ir junto com você. Você não vai pro campo desde que eu te levei a Hélsingor, com seis anos. Encare como um passeio que eu, seu pai, resolvi te proporcionar.', 0.3),
 ('a027', 'N', 'Eleonora não disse nada. Continuou ao lado da janela, com as mãos cruzadas, calada, com os olhos no rosto da filha o tempo todo. Aurora sustentou o olhar do pai mais um instante. Não pra desafiar. Pra registrar.', 0.25),
 ('a028', 'AU', BR + 'Está bem, papai. Obrigada. Vou começar a separar as malas.', 0.2),
 ('a029', 'RAJ', 'Boa menina.', 0.3),
 ('a030', 'N', 'Aurora levantou-se. Foi até a porta. E, ao chegar à porta, virou meio grau a cabeça pra trás e encontrou os olhos da mãe. Foi meio segundo, talvez menos. Eleonora ergueu uma sobrancelha. Só isso. Aurora reconheceu o gesto porque tinha sido criada com ele: era a sobrancelha que a mãe levantava quando estava desconfiada de alguma coisa que não ia dizer agora, mas que estava anotando para depois. Aurora não devolveu nenhum sinal. Saiu.', 0.3),
 ('a031', 'N', 'Atravessou o corredor de volta com o passo controlado. Subiu pro quarto com a mesma calma. Fechou a porta. Encostou nela. E foi só ali, com as costas na porta e o quarto vazio em volta, que ela deixou a frase que tinha prendido entre os dentes finalmente subir até a boca, sem levantar a voz, só para ela mesma:', 0.3),
 ('a032', 'AU', AI + 'Catorze dias.', 0.3),
 ('a033', 'N', 'Disse mais uma vez, devagar, como quem prova a palavra.', 0.2),
 ('a034', 'AU', AI + 'Catorze dias inteiros na casa do Josh.', 0.3),
 ('a035', 'N', 'Depois soltou um riso curto pelo nariz.', 0.1),
 ('a035g', 'SFX', 'sfx/trim_aurora_riso_nariz_cap21.wav', 0.3),
 ('a035b', 'N', 'Sem alegria nenhuma, porque o riso era a única reação humana possível pra uma notícia que era ótima e era horrível, e que não tinha o decoro de escolher uma das duas.', 1.1),
 ('a036', 'N', 'Vibêke, a prima de Víborg, entrou no quarto vinte minutos depois sem bater. Com os olhos brilhando e a respiração curta de quem subiu a escada correndo. O pai devia ter acabado de contar a ela: Aurora viu a notícia no rosto inteiro da prima.', 0.25),
 ('a037', 'VIB', VB + 'Aurôra, é sério isso? A gente vai mesmo pra Sorô?', 0.2),
 ('a038', 'AU', BR + 'Sim, é sério.', 0.2),
 ('a039', 'VIB', VB + 'Sério, sério?', 0.2),
 ('a040', 'AU', BR + 'Sério, Vibêke.', 0.3),
 ('a041', 'N', 'Vibêke deu um pulinho. Literalmente um pulinho, Aurora viu os dois pés saírem do chão e voltarem, num gesto que numa moça de quase vinte anos seria considerado infantil em qualquer sala respeitável de Copenhague, mas que em Vibêke era, simplesmente, Vibêke.', 0.25),
 ('a042', 'VIB', VB + 'Mas duas semanas? Numa fazenda de verdade? Com vacas?', 0.2),
 ('a043', 'AU', BR + 'Com vacas, eu suponho.', 0.2),
 ('a044', 'VIB', VB + 'E o Josh vai junto?', 0.2),
 ('a045', 'AU', BR + 'O Josh vai junto.', 0.2),
 ('a046', 'VIB', VB + 'E a gente vai cavalgar? Eu posso cavalgar?', 0.2),
 ('a047', 'AU', BR + 'Vibêke, eu não sei se a Casandra cavalga. Você vai ter que perguntar quando a gente chegar.', 0.2),
 ('a048', 'VIB', VB + 'Eu vou perguntar antes.', 0.2),
 ('a049', 'N', 'disse Vibêke, e foi exatamente o tipo de coisa que ela diria.', 0.2),
 ('a050', 'VIB', VB + 'Eu vou perguntar pro Josh hoje no jantar. O Josh sabe se a mãe dele cavalga.', 0.25),
 ('a051', 'AU', BR + 'Vibêke. Você acha que pode esperar até o jantar pra começar a planejar isso tudo? Eu ainda não tirei as malas do baú.', 0.2),
 ('a052', 'VIB', VB + 'Eu te ajudo!', 0.3),
 ('a053', 'N', 'Vibêke já estava abrindo o guarda-roupa de Aurora. Já estava tirando vestidos. Já estava fazendo a pergunta que viria em três segundos.', 0.2),
 ('a054', 'VIB', VB + 'Quantos vestidos a gente leva? Quatro? Seis? A Casandra vai querer que a gente vista vestido de festa em alguma noite? Eles fazem festa lá?', 0.25),
 ('a055', 'N', 'Vibêke parou, com um vestido amarelo na mão.', 0.2),
 ('a056', 'VIB', VB + 'Aurôra. Você não está animada.', 0.2),
 ('a057', 'AU', BR + 'Eu estou animada.', 0.2),
 ('a058', 'VIB', VB + 'Você não parece.', 0.2),
 ('a059', 'AU', BR + 'Eu nunca pareço, Vibêke.', 0.2),
 ('a060', 'VIB', VB + 'É verdade.', 0.3),
 ('a061', 'N', 'Vibêke voltou ao guarda-roupa. Aurora ficou em pé no meio do quarto, com a prima conversando consigo mesma sobre vestidos ao fundo, e pensou, não pôde não pensar, com ironia, que cinco meses atrás, em março, quando o pai tinha anunciado no café que o filho da Casandra Rássel vinha morar com eles, ela tinha imaginado um rapaz do campo, de modos grosseiros, que ia tropeçar nos talheres da casa. Tinha imaginado, com aquela certeza de menina cortês de Copenhague, que ela mesma teria que ensinar o rapaz a se portar entre porcelanas.', 0.2),
 ('a062', 'N', 'E agora era ela que ia precisar aprender a falar com vacas, e talvez, até mesmo, com macieiras. Sorriu discretamente ao se lembrar de Josh contando que Meridiana, a irmã dele, conversava com as árvores.', 1.1),
 ('a063', 'N', 'No jantar, Josh apareceu como sempre nos últimos cinco meses: no horário, com uma camisa de gola alta perfeitamente alinhada pelo ferro e o pequeno broche bordado pela mãe na lapela. Sentou-se no lugar dele, em frente a Aurora. Cumprimentou e a tratou da mesma forma que em qualquer outro jantar, com cortesia e quase nenhuma interação. Tudo saía exatamente calibrado, como se o beijo da madrugada e a conversa da cozinha não tivessem acontecido. Aurora reconheceu o esforço, porque conhecia Josh: era o trabalho de alguém forçando a fachada justamente porque tudo tinha mudado.', 0.25),
 ('a064', 'N', 'Ninguém desconfiou de nada, porque Josh manteve as aparências, e Vibêke ajudou sem saber que estava ajudando, perguntando sobre absolutamente tudo o que pudesse passar pela cabeça dela, e desviando assim a atenção de todos. Como tinha avisado, virou-se pro Josh com a primeira da noite: se a Casandra cavalgava. Às vezes, sim, ele respondeu, mais por necessidade do que por prazer. Se tinha cachorro. Dois: o Gorm, velho, e a Liv, jovem e mordedora. Vaca? Catorze. Ovelha? Não, mas tinha cabra, três. E pernilongo? Josh demorou meio segundo a responder essa.', 0.25),
 ('a065', 'JOSH', JHS + 'Vibêke, eu não quero te assustar antes da viagem. Mas tem pernilongo, sim.', 0.2),
 ('a066', 'VIB', VB + 'Muito, Josh?', 0.2),
 ('a067', 'JOSH', JHS + 'A Zelândia rural em agosto é o que ela é.', 0.2),
 ('a068', 'VIB', VB + 'E o que ela é?', 0.2),
 ('a069', 'JOSH', JHS + 'A Zelândia rural em agosto, Vibêke.', 0.3),
 ('a070', 'N', 'Ráge escondeu um sorriso atrás do guardanapo. Eleonora ergueu meio milímetro o canto da boca, o que, pra Eleonora, era a versão dela de uma risada. Aurora, do outro lado da mesa, levantou os olhos do prato pela primeira vez na noite e encontrou os olhos do Josh por um segundo inteiro. Josh sustentou. Não disfarçou. Aurora voltou pro prato. E não foi por timidez. Foi porque, se ela tivesse continuado olhando, o resto da mesa ia perceber que ela tinha esquecido como mastigar.', 1.1),
 ('a071', 'N', 'A sexta-feira passou em malas, em listas, e em Vibêke querendo experimentar três vestidos diferentes pra ver qual era o de chegada. Aurora encontrou Josh duas vezes naquele dia. Uma vez no corredor do andar de cima, quando ele saía do quarto leste com um livro debaixo do braço. Os dois se cruzaram, trocaram um bom dia educado, seguiram. Foi um cruzamento como qualquer outro dos cento e cinquenta dias anteriores. Foi também o mais longo da semana, porque os dois levaram meio segundo a mais do que de costume pra passar um pelo outro, e Aurora sentiu o ar entre eles encolher um centímetro.', 0.3),
 ('a072', 'N', 'A segunda vez foi no jardim, no fim da tarde, quando Aurora desceu pra cortar uma rosa pra Vibêke. A prima tinha decidido, por motivos próprios, que precisava de uma rosa no quarto antes de viajar; Vibêke decidia coisas assim. Josh estava sentado no banco de madeira sob a pérgola de glicínias do jardim, com o livro de botânica aberto no colo e o pé descalço apoiado no banco. Não a viu chegar. Aurora parou na soleira da porta dos fundos. Considerou voltar pra cima. Não voltou.', 0.25),
 ('a073', 'AU', AI + 'Josh.', 0.3),
 ('a074', 'N', 'Ele ergueu os olhos do livro. Não se levantou. Não enrijeceu. Apenas a olhou.', 0.2),
 ('a075', 'JOSH', 'CLIP:josh_aurora', 0.3),
 ('a076', 'AU', AI + 'Vou cortar uma rosa pra Vibêke.', 0.2),
 ('a077', 'JOSH', 'Quer que eu te ajude?', 0.2),
 ('a078', 'AU', AI + 'Não. Eu já cortei mais rosa neste jardim do que você comeu pão.', 0.2),
 ('a079', 'N', 'Aurora chegou perto da roseira. Tirou a tesoura de poda do bolso do avental.', 0.2),
 ('a080', 'AU', AI + 'Mas pode ficar.', 0.3),
 ('a081', 'N', 'Josh não se mexeu. Aurora não olhou pra ele enquanto cortava. Demorou no corte mais do que precisava. Levantou-se com a rosa na mão, virou-se, e descobriu que Josh tinha fechado o livro e estava olhando pra ela com a expressão de quem tinha esquecido o livro.', 0.2),
 ('a082', 'AU', AI + 'O que foi?', 0.2),
 ('a083', 'JOSH', 'Nada. Você fica diferente nessa hora do dia.', 0.2),
 ('a084', 'AU', AI + 'Diferente como?', 0.2),
 ('a085', 'JOSH', 'O pôr do sol deixa a sua pele mais dourada.', 0.3),
 ('a086', 'N', 'Ele inclinou meio grau a cabeça e abriu um sorriso pequeno. Olhou pra ela com uma abertura que Aurora não tinha visto nele nos cinco meses anteriores ao beijo. Era a primeira vez que Josh a admirava sem disfarçar. Aurora corou. Não foi o rubor que ela tinha aprendido a controlar nos salões. Foi um calor que subiu pelos pés, atravessou a barriga, parou num ponto abaixo do quadril que ela nunca tinha sentido se acender daquele jeito, e voltou pela coluna até a nuca. Aurora não sabia o nome daquilo. Sabia que era novo. Sabia, principalmente, que não tinha como esconder.', 0.25),
 ('a087', 'N', 'Josh percebeu. Subiu meio milímetro o lado esquerdo do lábio, sem desviar os olhos. Era admiração e era desejo contido, juntos, e ela não soube, no segundo seguinte, se aquilo a fazia querer chegar mais perto ou recuar dois passos. Mudou de assunto, porque era a única coisa que se podia fazer com aquele momento parado entre os dois.', 0.2),
 ('a088', 'AU', AI + 'Você ia me dar uma prévia da fazenda. Eu já sei das vacas. Já sei dos pernilongos. O que mais eu preciso saber?', 0.3),
 ('a089', 'N', 'Josh pensou um instante. Um sorriso esperto subiu pelo canto da boca dele. Estreitou os olhos, de um jeito que falava de uma coisa e se referia a outra.', 0.2),
 ('a090', 'JOSH', 'Calor.', 0.4),
 ('a091', 'N', 'Calor. A palavra ficou tamborilando na cabeça dela antes de a ficha cair. Calor era exatamente o que ela tinha sentido dois minutos antes. E calor era o que ela ia sentir por Josh todas as vezes que olhasse pra ele e se lembrasse do beijo da madrugada. Ele continuou, no tom de quem comenta um fato:', 0.2),
 ('a092', 'JOSH', 'A Zelândia rural em agosto faz um calor que a Brédigueide não faz. A casa é de pedra, então o miolo dela é fresco. Mas o lado de fora é honesto. Você vai suar.', 0.3),
 ('a093', 'N', 'Suar. A conversa estava ambígua demais. E Aurora sabia disso, porque os anos lendo os romances ardentes que Hér Mêler, o livreiro, guardava na prateleira de baixo não a tinham deixado inocente. Pelo contrário, tinham deixado informada demais. Naquele momento, ela desejava não ser. Porque o que Josh dizia soava literal, e a cabeça dela traduzia cada palavra pelo avesso. Respondeu, em desafio:', 0.2),
 ('a094', 'AU', AI + 'Eu suo na Brédigueide no verão também.', 0.2),
 ('a095', 'JOSH', 'Você sua na Brédigueide como quem está educadamente desconfortável. Você vai suar em Sorô como quem está em Sorô. E o calor que vai sentir lá não tem como esconder.', 0.3),
 ('a096', 'N', 'Josh passou a mão pelo cabelo, devagar. Aurora ergueu uma sobrancelha. Foi um gesto herdado da mãe.', 0.2),
 ('a097', 'AU', AI + 'Continue, Josh.', 0.2),
 ('a098', 'JOSH', 'Terra. Em toda parte. A propriedade tem caminho de cascalho perto da casa, mas dali pra frente é terra. Terra seca em agosto. Terra que entra na bainha do vestido na primeira meia hora. Terra que entra no sapato na primeira hora. Terra que vai pra cama com você na primeira noite, se você não tomar cuidado de bater bem a roupa antes de deitar. Você vai descobrir uma intimidade com a terra que vai te surpreender.', 0.3),
 ('a099', 'N', 'Vai pra cama com você na primeira noite. Josh estava falando de terra. Mas tudo o que passava na cabeça dela era Josh indo pra cama com ela na primeira noite. Ela tentou soar irônica:', 0.2),
 ('a100', 'AU', AI + 'Que delícia.', 0.3),
 ('a101', 'N', 'Mas a frase saiu mais sincera do que ela queria. Porque, embora estivesse falando da terra, pensava em Josh. E Josh sabia que ela pensava. Ele continuou, num tom mais divertido agora:', 0.2),
 ('a102', 'JOSH', 'Vaca. Eu sei que você já sabe das vacas. Mas eu acho que você não sabe do cheiro das vacas. Vaca tem cheiro. Vaca em quantidade tem cheiro em quantidade. O cheiro entra no curral, sai do curral, atravessa o terreiro, e se o vento vier do lado certo, entra também pela janela. Você vai acordar de manhã com cheiro de vaca em algum nível.', 0.2),
 ('a103', 'AU', AI + 'Josh! Para com isso.', 0.2),
 ('a104', 'N', 'Ele prendeu os lábios, segurando o riso.', 0.2),
 ('a105', 'JOSH', 'Sim? O que foi?', 0.2),
 ('a106', 'AU', AI + 'Você está fazendo isso de propósito.', 0.2),
 ('a107', 'JOSH', 'Estou fazendo o quê?', 0.2),
 ('a108', 'AU', AI + 'Está tentando me desestimular. Está achando que eu vou desistir e dizer pro papai que mudei de ideia.', 0.3),
 ('a109', 'N', 'O canto da boca dele subiu meio centímetro outra vez, daquele jeito de sorriso torto que Aurora tinha aprendido a reconhecer sem olhar de frente.', 0.2),
 ('a110', 'JOSH', 'Aurôra, eu sei que você não muda de ideia. Eu estou te informando.', 0.2),
 ('a111', 'AU', AI + 'Certo. Continue informando.', 0.2),
 ('a112', 'JOSH', 'Pernilongo. Os pernilongos da Zelândia rural em agosto têm a especialidade de fazer um zumbido que entra no ouvido três segundos antes da picada, e que continua zumbindo na cabeça da pessoa por mais cinco minutos depois. Eu cresci com eles. Você não. Você vai querer matar todos. Não vai conseguir. Vão te picar pelo menos uma vez por dia, e vão te picar nos lugares mais ridículos possíveis, porque é assim que pernilongo do campo opera.', 0.2),
 ('a113', 'AU', AI + 'Você está me preparando pra guerra.', 0.2),
 ('a114', 'JOSH', 'Estou te preparando pro fim de agosto e o começo de setembro.', 0.4),
 ('a115', 'N', 'Aurora olhou pra ele com a rosa na mão. A luz do fim da tarde batia de lado no jardim, e o cabelo loiro-ruivo de Josh estava recebendo aquela cor de cobre que ele recebia quando o sol caía. Aurora pensou, sem querer pensar, que, se continuasse parada ali mais meio minuto, ia esquecer pra que tinha descido ao jardim. Do andar de cima, Vibêke gritou:', 0.2),
 ('a116', 'VIB', VB + 'Aurôra! Você morreu?', 0.3),
 ('a117', 'N', 'Aurora fechou os olhos por meio segundo. E gritou de volta:', 0.2),
 ('a118', 'AU', BR + 'Estou subindo!', 0.3),
 ('a119', 'N', 'Josh riu pelo nariz.', 0.1),
 ('a119g', 'SFX', 'sfx/trim_josh_riso_nariz_cap21.wav', 0.3),
 ('a119b', 'N', 'Aurora virou-se pra ir, e, antes de cruzar a soleira, virou meio grau a cabeça por cima do ombro e olhou pra ele uma última vez. Josh estava com o livro de botânica fechado no colo. Não tinha aberto desde que ela chegara. E olhava pra ela como se ela tivesse alguma coisa que ele ainda não tinha resolvido.', 0.3),
 ('a120', 'N', 'Aurora subiu. Entregou a rosa pra Vibêke. Ouviu a prima perguntar se o vestido azul-marinho fazia a cintura dela parecer menor que o verde-musgo. Disse que sim, sem prestar muita atenção. Sentou na poltrona do quarto e olhou pra parede. A casa do Josh. A frase voltou inteira, do mesmo jeito que tinha subido no escritório do pai, e desta vez Aurora não tentou prender. Deixou subir. Deixou a frase ocupar o quarto, junto com o cheiro doce da rosa fresca, junto com a voz da Vibêke decidindo que sim, o azul-marinho ia ser o de chegada.', 0.3),
 ('a121', 'N', 'A casa do Josh significava o seguinte. Aurora ia entrar, pela primeira vez, no território em que ele era o filho da casa, não o hóspede. Onde Casandra era a mãe dele, não uma figura de carta. Onde os irmãos, Joseph, Dylan e Matias, e a irmã, Meridiana, iam ver os dois juntos pela primeira vez, e podiam ler o que quisessem se Aurora deixasse algo escapar. Significava que ela ia conhecer o Josh inteiro, o Josh que tinha mãe, irmãos, casa, infância, lugar, e não só o Josh educado da Brédigueide.', 0.2),
 ('a122', 'N', 'Significava, principalmente, que Aurora ia ter catorze dias dentro da vida dele, sem o filtro dos pais, sem a proteção dos cômodos conhecidos da própria casa, sem o roteiro social que cinco meses na Brédigueide tinham desenhado pra ela. Ia ter que improvisar a contenção. E a contenção, Aurora sabia, era a coisa que ela menos vinha conseguindo desde a madrugada do beijo.', 1.1),
 ('a123', 'N', 'O domingo passou como passam os domingos antes de viagens: devagar e depressa ao mesmo tempo, num ritmo que parecia ter sido inventado pra atrapalhar. A segunda-feira chegou às quatro e meia da manhã pra Aurora, com Helle batendo na porta do quarto com a água quente da bacia. Aurora levantou. Lavou o rosto. Vestiu o vestido azul-marinho de viagem que a mãe tinha mandado costurar dois anos antes, pra uma viagem que nunca aconteceu. Pôs as botas. Pôs a capa. Desceu.', 0.25),
 ('a124', 'N', 'A casa toda estava acordada. Os baús estavam no hall. Fru Larsen, a cozinheira, estava na cozinha com café e pão. Vibêke estava na soleira da sala de estar, de capa nova, e a capa era, Aurora reparou, mais elegante do que qualquer capa que Vibêke tinha quando chegou da Jutelândia, o que significava que Eleonora tinha mandado fazer uma pra ela durante a temporada, e Vibêke estava estreando. Ráge estava no escritório. Eleonora estava no hall, vestida como se vestia pras coisas importantes: sem ostentação, com a precisão de quem não precisa provar nada.', 0.25),
 ('a125', 'N', 'Josh apareceu na escada às cinco em ponto, com a mala de couro debaixo do braço esquerdo, a mesma mala com que tinha chegado em março, Aurora reconheceu, e o casaco de viagem dobrado no braço direito. Bom dia, disseram um ao outro.', 0.3),
 ('a126', 'N', 'Aurora pegou o café. Bebeu. Vibêke bebeu o dela em três goles e perguntou se podia comer o pão na carruagem. Helle disse que sim. Eleonora disse que ela ia engasgar. Vibêke disse que não. Aurora ouviu a troca sem registrar, porque o que ela estava registrando era o som da carruagem entrando no portão dos fundos. Era hora.', 0.3),
 ('a127', 'N', 'Os baús foram colocados. Vibêke entrou na carruagem primeiro, falando com o cocheiro sobre alguma coisa que ela achava importante. Josh ajudou Aurora a subir, oferecendo a mão, e foi um gesto que durou exatamente o que tinha que durar, três segundos, talvez. Mas Aurora sentiu, na palma da mão dele, o calo áspero que já tinha sentido na madrugada do beijo, e teve que se concentrar pra não fechar a mão na dele. Soltou. Sentou no banco do fundo, do lado da Vibêke.', 0.25),
 ('a128', 'N', 'Josh subiu por último. Sentou no banco da frente, sozinho, de costas pra direção do movimento. De frente pra Aurora. A perna dele tocou de leve a perna dela quando ele se ajeitou. Aurora puxou meio centímetro a saia, sem olhar pra baixo. Josh recolheu o joelho meio centímetro. Nem ele nem ela comentou. Vibêke já estava no meio de uma história sobre a égua predileta dela em Víborg. A porta da carruagem fechou.', 0.3),
 ('a129', 'N', 'E foi nesse instante, Aurora ia entender depois, que ela percebeu uma coisa que ainda não tinha tido tempo de processar. Já tinha dividido carruagem com Josh várias vezes nos cinco meses anteriores: pro chá da senhora Mikkelsen, pros bailes da temporada, pra cada compromisso social que a Brédigueide exigia. Mas sempre com os pais no banco da frente. Sempre dentro de Copenhague. Sempre por meia hora, no máximo. E sempre lado a lado, com os quarenta centímetros de banco entre os dois que ela tinha aprendido a medir sem olhar. Nunca os dois por oito horas de estrada, com a única acompanhante dormindo no ombro dela. Nunca frente a frente.', 0.4),
 ('a130', 'N', 'Eles iam ter oito horas.', 1.1),
 ('a131', 'N', 'Antes de a carruagem sair, no entanto, Eleonora se aproximou da janela do lado de Aurora.', 0.2),
 ('a132', 'EL', ELP + 'Querida...', 0.2),
 ('a133', 'N', 'Aurora se inclinou na direção da mãe.', 0.2),
 ('a134', 'AU', AI + 'Sim, mamãe.', 0.3),
 ('a135', 'N', 'Eleonora pôs a mão na grade da janela. Não tocou na filha. Olhou pra ela com a calma de sempre, e disse, sem levantar a voz, só para Aurora ouvir:', 0.2),
 ('a136', 'EL', ELP + 'Cuida da Vibêke. Você é mais ajuizada do que ela.', 0.2),
 ('a137', 'AU', AI + 'Cuido, mamãe.', 0.2),
 ('a138', 'EL', ELP + 'E, Aurôra...', 0.2),
 ('a139', 'AU', AI + 'Sim, senhora.', 0.2),
 ('a140', 'EL', ELP + 'Não faz nada que eu não tenha te ensinado. Na casa dos Rássel, na frente da Casandra, na frente dos irmãos do Josh, na frente do próprio Josh, você é a minha filha. E a minha filha sabe se portar.', 0.4),
 ('a141', 'N', 'Eleonora não acrescentou nada. Tirou a mão da grade, recuou um passo e ficou na soleira da casa, com as mãos cruzadas na altura da cintura, com a postura de sempre. Aurora ficou um segundo olhando pra mãe pela janela da carruagem. Não respondeu: a mãe não tinha pedido resposta. Tinha pedido obediência. E Aurora entendeu cada uma das palavras. A mãe sabia, ou desconfiava o suficiente pra dar o aviso. E o aviso era um só: em Sorô, Aurora não podia deixar acontecer nada. Nada entre ela e Josh, nada que Casandra desconfiasse, nada que os irmãos dele notassem. Era isso que a mãe estava mandando: não se deixar levar.', 0.3),
 ('a142', 'N', 'A carruagem se mexeu. Aurora encostou a cabeça no espaldar e fechou os olhos por meio segundo. Quando abriu, a Brédigueide estava começando a passar do lado de fora da janela.', 1.1),
 ('a143', 'N', 'A primeira hora foi quase só Vibêke. Ela falou da égua, do irmão mais novo em Víborg, oito anos, que mente em tudo, mas mente bonito, da mãe, Karoline, das duas casas da família, da diferença entre o pão de Víborg e o pão da Brédigueide, e o de Víborg ganhava, na opinião dela. Falou pra Aurora, falou pro Josh, falou pra janela quando os dois ficavam quietos demais. Aurora ouviu sem interromper, com a meia atenção de quem está deixando a outra metade ocupada em outra coisa. A outra coisa era o homem sentado em frente a ela.', 0.25),
 ('a144', 'N', 'Josh não falou muito. Quando Vibêke fazia uma pergunta direta, respondia, breve, com a cortesia de sempre. Quando ela falava sem perguntar, ele ouvia, com aquela atenção honesta que Aurora tinha catalogado ao longo de cinco meses: uma atenção que não fingia interesse e não fingia falta de interesse, que simplesmente estava ali, recebendo. Josh olhou pela janela várias vezes. Olhou pra Vibêke quando ela perguntou. Olhou pra Aurora muitas.', 0.3),
 ('a145', 'N', 'Aurora se permitiu olhar de volta. Foi uma decisão pequena, tomada no fim da primeira hora: simplesmente parou de fingir que não estava olhando. Os olhos dela encontraram os de Josh e ficaram. Josh sustentou. Não foi cortesia. Não foi encenação pra ninguém, Vibêke estava entretida com a janela. Foi um olhar.', 0.25),
 ('a146', 'N', 'Aurora catalogou o que tinha pra catalogar na luz fraca da carruagem em movimento. O cílio loiro-ruivo que escurecia perto da raiz. A unha do polegar direito, cortada tão curta que a ponta ainda estava em carne viva. O jeito que o verde do olho dele ficava mais claro quando o sol entrava pela cortina. O veio reto que descia pela lateral do antebraço até o pulso. A mão larga aberta no joelho, com o nó dos dedos marcado pelo arranhão antigo da pérgola, de maio.', 0.25),
 ('a147', 'N', 'Quando a carruagem passou pelo portão oeste de Copenhague, o mesmo portão pelo qual ele tinha entrado em março, Josh virou a cabeça meio grau pra olhar o portão por dentro, como quem reconhece uma porta que entrou um dia e nunca teve oportunidade de olhar de volta. Aurora viu. Depois do portão, Josh devolveu os olhos pra dentro da carruagem e encontrou os dela de novo. Dessa vez, nenhum dos dois mediu o tempo.', 1.1),
 ('a148', 'N', 'A estrada saiu da cidade e virou cascalho. Aurora notou pelo som primeiro. A carruagem tremia diferente. Mais lenta, mais aberta, mais demorada em cada solavanco. Os ruídos da cidade sumiram em camadas. Primeiro sumiu a voz mais distante. Depois, o badalar do sino da igrêja. Depois, o rumor de fundo que Aurora nem tinha registrado como rumor até ele sumir. O que ficou foi o som da carruagem rangendo no cascalho, o som dos cascos, e o som dos pássaros. Não os corvos da cidade. Outros pássaros, mais soltos, com aquela urgência de pássaro que tem o céu inteiro pra ocupar. Aurora descobriu, ali, que tinha esquecido como soava a Dinamarca fora de Copenhague.', 0.3),
 ('a149', 'N', 'Vibêke, na metade da segunda hora, dormiu. Foi de repente, do jeito que jovens de dezenove anos dormem: uma frase começada e não terminada, a cabeça caindo de leve pro lado, e pronto. Encostou no ombro de Aurora. Aurora deixou. E aí ficaram só Aurora e Josh. A carruagem rangia. O cascalho corria. Lá fora, os campos de centeio começavam a aparecer, dourados, mexendo no vento.', 0.3),
 ('a150', 'N', 'Foi nesse momento que Josh esticou meio centímetro a perna no chão da carruagem. Aurora viu o que ele estava fazendo, e não viu, porque ninguém esticaria a perna assim se quisesse só esticar a perna. O pé dele deslizou pra frente sem decidir, do jeito que se move uma coisa quando a pessoa não quer assinar o movimento. O pé de Josh encostou no pé de Aurora. Aurora não tirou o pé. Josh esperou um segundo. Depois entendeu que ela não ia tirar. Aí ele também não tirou. Ficaram assim.', 0.3),
 ('a151', 'N', 'Foi um toque pequeno, uma bota dele encostada no canto de uma botinha fina, no chão escuro de uma carruagem que ia rangendo no cascalho, e foi exatamente do tamanho da única coragem que cabia nos dois entre Copenhague e Sorô, com Vibêke dormindo no ombro da Aurora. Aurora olhou pra Josh. Josh olhou pra Aurora. Ele perguntou, cuidando pra não acordar a prima:', 0.2),
 ('a152', 'JOSH', 'Você está bem?', 0.2),
 ('a153', 'AU', AI + 'Estou.', 0.2),
 ('a154', 'JOSH', 'Tem certeza?', 0.2),
 ('a155', 'AU', AI + 'Tenho.', 0.3),
 ('a156', 'N', 'Josh assentiu. Não acreditou. Aurora viu que ele não acreditou pela maneira como desviou os olhos meio segundo depois e depois voltou pra ela, como quem confere uma segunda vez. A frase saiu da boca dela antes que a cabeça aprovasse, e Aurora reconheceu, com aquela honestidade que ela só tinha consigo mesma, que tinha aprendido essa coragem específica recentemente, na madrugada de quinta.', 0.2),
 ('a157', 'AU', AI + 'Tem alguma coisa que você queria me perguntar, Josh?', 0.3),
 ('a158', 'N', 'Ele pensou um instante.', 0.2),
 ('a159', 'JOSH', 'Não. Tem várias. Mas nenhuma pra fazer aqui dentro de uma carruagem, com a Vibêke dormindo no seu ombro.', 0.2),
 ('a160', 'AU', AI + 'Justo.', 0.2),
 ('a161', 'JOSH', 'Sim. Justo.', 0.4),
 ('a162', 'N', 'Ficaram em silêncio. O silêncio caiu fácil. Aurora encostou a cabeça no espaldar, sem deslocar Vibêke, e olhou pra fora. A paisagem continuava mudando: agora era mais campo do que cidade, mais centeio do que tijolo, mais céu do que telhado. Aurora pensou que, cinco meses antes, Josh tinha feito esse mesmo trajeto na direção contrária, com o irmão Dylan ao lado, numa carruagem velha. Que ele tinha visto a paisagem mudar do campo pra cidade naquele dia, e que ela estava vendo agora a cidade virar campo. Era a mesma estrada, os mesmos campos de centeio, o mesmo cascalho. Só que ela estava entrando, e ele estava voltando. Os dois indo na mesma direção pela primeira vez.', 0.3),
 ('a163', 'N', 'Aurora não disse nada disso. Olhou pela janela. Sentiu o ombro dormente, com Vibêke encostada nele. E entendeu, sem querer entender ainda, que a frase da mãe, você é a minha filha, não tinha sido um pedido pra Aurora se lembrar de quem ela era. Tinha sido um aviso. A mãe sabia. Não sabia o quê, exatamente, mas sabia o suficiente pra ter posto a mão na grade da janela e dito aquela frase exata no último segundo antes da partida.', 0.4),
 ('a164', 'N', 'Sorô ficava a oito horas de cascalho. Aurora tinha cada uma.', 1.2),
 ('a165', 'N', 'Você acaba de ouvir o capítulo vinte e um de O Afilhado, uma produção Romance no Bolso. Continue ouvindo no capítulo vinte e dois.', 0.5),
]

def _falas_de_bloco():
    import importlib.util
    sp = importlib.util.spec_from_file_location("b19", os.path.join(os.path.dirname(os.path.abspath(__file__)), "blocos21.py"))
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
            # aqui (perde o contexto emocional). Rodar blocos21.py para o bloco correspondente primeiro.
            print("FALTA BLOCO para", slug, "— rode blocos21.py antes de continuar"); break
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
    sf.write(f"{SCR}/cap21-completo.wav", mix, SR)
    subprocess.run(["ffmpeg","-y","-i",f"{SCR}/cap21-completo.wav","-af",
        "loudnorm=I=-16:TP=-1.5:LRA=11","-ar","44100","-codec:a","libmp3lame","-b:a","192k",
        f"{SCR}/cap21-completo.mp3","-loglevel","error"],check=True)
    print("TOTAL", f"{len(mix)/SR:.1f}s")
