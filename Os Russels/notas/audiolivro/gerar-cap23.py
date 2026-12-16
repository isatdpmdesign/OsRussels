import json, base64, subprocess, os, wave, time, numpy as np, soundfile as sf

BASE = os.environ.get("GTTS_BASE", "/tmp/gtts") + "/gtts23"
SCR = os.environ.get("GTTS_BASE", "/tmp/gtts")
URL = "https://generativelanguage.googleapis.com/v1beta/models/gemini-2.5-flash-preview-tts:generateContent"
SR = 24000
# cap 23 — mesmas vozes do cap 22. cap 22 — vozes escolhidas pela autora em 09/12 (Casandra Autonoe, Meridiana Callirrhoe, Matias Puck, Joseph Orus); antes: Meridiana (Aoede), Joseph (Orus, escolha da autora), Matias (Zephyr; Sadachbia saiu homem adulto, 60–135 Hz); Casandra ao vivo (Pulcherrima)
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
 ('g001', 'N', 'Você está ouvindo O Afilhado. Uma produção Romance no Bolso. Capítulo vinte e três: Os dias.', 1.2),
 ('g002', 'N', 'Este capítulo continua nos olhos de Aurora. No capítulo anterior, ela e a prima Vibêke chegaram à fazenda da família de Josh, em Sorô, e conheceram a mãe dele, Casandra, e os irmãos: Joseph, o mais velho; Meridiana; Dylan; e Matias, o caçula. Na primeira noite, no pomar, Josh disse que tinha uma pergunta que não conseguia fazer. E encostou o polegar no canto da boca dela.', 1.0),
 ('g003', 'N', 'Aurora acordou no segundo dia antes do sol, do jeito que sempre acordava, e por um instante não soube onde estava. O teto era baixo. A janela estava do lado errado. Não tinha o cheiro de cera de móveis da Brédigueide, nem o rumor distante de carruagem na pedra. Tinha um cheiro de maçã que entrava pela fresta, o som de um galo que cantava com uma convicção que beirava a ofensa pessoal, e a respiração da Vibêke do outro lado da cama, lenta, com a boca meio aberta. Aurora ficou deitada um tempo, ouvindo a casa do Josh acordar. Depois levantou. Vestiu o vestido mais simples que tinha trazido, e que ainda era chique demais pra fazenda; Aurora ia descobrir isso ao longo da semana. Desceu a escada com cuidado, decorando de novo os degraus que rangiam, e chegou na cozinha esperando encontrá-la vazia. Casandra já estava lá. Estava de costas, com as mãos na massa, num movimento que Aurora reconheceu sem nunca ter feito: empurrar, dobrar, virar, empurrar de novo, o corpo todo entrando no gesto pelo ombro. A luz da janela ainda era cinza. Tinha uma vela acesa na mesa, e o cheiro de fermento subindo morno do barro. Casandra falou sem se virar. E não era pergunta.', 0.25),
 ('g008', 'CAS', CASP + 'Não consegue dormir até tarde.', 0.25),
 ('g009', 'AU', BR + 'Nunca consigo.', 0.25),
 ('g010', 'CAS', CASP + 'Igual ao meu filho. Ele acorda antes do sol desde criança. Eu dizia que ele tinha medo de perder alguma coisa se dormisse demais. Senta aí, menina. Tem café no fogão.', 0.3),
 ('g011', 'N', 'Aurora pôs o café numa caneca de barro com uma lasca na borda. Ali todas as canecas tinham lasca. E Aurora entendeu, com uma ternura que a pegou desprevenida, por que Josh, na Brédigueide, pegava sempre a caneca de borda lascada: era a que mais parecia com a casa dele. Sentou. Bebeu. Olhou Casandra trabalhar a massa. E perguntou:', 0.25),
 ('g012', 'AU', BR + 'A senhora me ensina, dona Casandra?', 0.3),
 ('g013', 'N', 'Casandra parou. Virou meio rosto. Olhou pra Aurora com aquela atenção que Josh tinha herdado dela inteira, a de quem mede uma pessoa sem hostilidade, só pra decidir o que fazer em seguida.', 0.25),
 ('g014', 'CAS', CASP + 'Você quer aprender a fazer pão, menina?', 0.25),
 ('g015', 'AU', BR + 'Quero, sim.', 0.25),
 ('g016', 'CAS', CASP + 'Lava a mão, então. E tira esse anel, que massa entra embaixo e fica.', 0.3),
 ('g017', 'N', 'Aurora tirou o anel. Lavou a mão na bacia. E pela primeira vez na vida enfiou os dez dedos numa massa de pão. A massa era quente, e grudava, e tinha vida própria, e resistia. Casandra ficou do lado dela:', 0.25),
 ('g018', 'CAS', CASP + 'Mais firme. Sem medo. A massa não quebra, menina. Tá com dó dela, é?', 0.3),
 ('g019', 'N', 'E Aurora, que tinha passado a vida inteira aprendendo a tocar as coisas com a ponta dos dedos pra não estragar, aprendeu naquela cozinha que tinha coisa no mundo que pedia a mão inteira. Quando o pão entrou no forno, Aurora tinha farinha até o cotovelo, e uma satisfação no peito que ela não sabia explicar. Casandra avaliou o trabalho.', 0.25),
 ('g020', 'CAS', CASP + 'Você tem mão boa. Não tem medo de sujar. A maioria das moças que eu já vi tem.', 0.25),
 ('g022', 'AU', BR + 'Eu cuido de roseiras. Em casa. Eram do meu irmão. Eu boto a mão na terra desde os doze anos.', 0.3),
 ('g023', 'N', 'Aurora limpou a mão no avental que Casandra tinha emprestado. Casandra não perguntou do irmão. Só assentiu, devagar, e voltou a enfarinhar a mesa. E Aurora reconheceu aquele jeito, porque Josh tinha descrito a mãe dele exatamente assim, naquela madrugada na cozinha, em Copenhague: ela leva tudo pra dentro, pra não pôr nos outros.', 1.1),
 ('g024', 'N', 'O pomar, de manhã, era da Meridiana, a irmã do Josh. Aurora descobriu isso no terceiro dia, quando seguiu Meridiana entre as fileiras, com uma cesta no braço, e aprendeu a diferença entre a maçã que se colhe e a maçã que se deixa mais uma semana. Meridiana ensinava com o corpo, como a mãe: pegava a maçã na palma, levantava de leve, e se a maçã soltava do galho só com aquele gesto, estava pronta. Se resistia, ficava.', 0.25),
 ('g025', 'MER', MERP + 'A árvore te avisa. É só não ter pressa.', 0.35),
 ('g026', 'N', 'No fundo do pomar, perto de um tanque de água parada, tinha uma macieira mais velha que as outras. O tronco era torto, rachado de um lado, escorado num galho que ela mesma tinha deixado crescer até o chão, como quem apoia o cotovelo na mesa. Meridiana parou diante dela.', 0.25),
 ('g027', 'MER', MERP + 'Essa aqui é a minha Berta.', 0.3),
 ('g029', 'AU', BR + 'E você conversa com ela.', 0.25),
 ('g031', 'MER', MERP + 'Falo. Desde os sete anos. O Josh acha que eu sou meio doida, mas nunca me mandou parar. A Berta guarda as coisas. Tudo que aconteceu debaixo dela ficou, de algum jeito, dentro dela. Eu acredito nisso. Você não precisa acreditar.', 0.3),
 ('g034', 'N', 'Meridiana tinha a mão no tronco rachado, do jeito que se põe a mão no ombro de um velho conhecido. Aurora pensou no banco da pérgola da Brédigueide. No verniz que Josh tinha passado. Nas roseiras que o irmão dela, Árav, tinha plantado, e que ela podava, e que sobreviveram ao homem que as plantou. Pensou que talvez ela acreditasse na Berta mais do que tinha coragem de dizer.', 0.25),
 ('g035', 'AU', AI + 'Eu tenho um banco. Em casa. Debaixo de uma pérgola de glicínias. O meu irmão mandou fazer. Ele morreu, mas o banco continua lá. E quando eu sento nele, é como se uma parte dele...', 0.3),
 ('g036', 'N', 'Aurora parou. Não tinha planejado dizer aquilo. Não dizia aquilo nem pra Ingrid, a melhor amiga. Meridiana completou, baixo:', 0.2),
 ('g037', 'MER', MERP + 'Continuasse sentada ali do seu lado.', 0.3),
 ('g038', 'AU', AI + 'É. Era isso.', 0.3),
 ('g039', 'N', 'Meridiana não olhou pra Aurora. Continuou com a mão na Berta, dando à amiga nova o presente de não a encarar enquanto ela se desmontava um pouco.', 0.2),
 ('g040', 'MER', MERP + 'Então você já sabe. Não precisava nem que eu explicasse.', 0.3),
 ('g041', 'N', 'E Aurora, ali, no fundo de um pomar a oito horas da casa dela, entendeu que tinha feito uma amiga. A primeira, em muito tempo, que ela não precisou treinar pra ter.', 1.1),
 ('g042', 'N', 'À tarde, Aurora trabalhava. Não porque alguém pedisse. Ninguém pediu. Mas tinha sempre alguma coisa pra fazer naquela casa, e Aurora descobriu que preferia o canteiro de ervas e a panela de geleia de maçã à sala de visitas, onde teria que sentar de costas retas e fazer conversa de salão, que nem existia ali. Aprendeu a separar o alecrim do tomilho. Aprendeu que geleia de maçã queima embaixo se você não mexer, e que mexer geleia por uma hora deixa o braço doendo de um jeito honesto. Sujou três vestidos. Quebrou uma unha. Pegou sol no nariz. Vibêke fazia companhia. Vibêke não trabalhava. Sentava na soleira da cozinha com as pernas pra fora, comia as maçãs que deviam virar geleia, e falava. Falava do Láuritz, o rapaz de quem gostava. Falava de Víborg. Falava da égua. Perguntava à Casandra se na Zelândia também tinha aquele tipo de aranha, à Meridiana se as cabras tinham nome, e a ninguém em particular se alguém achava que ia chover. Era inútil de uma maneira tão alegre e tão sem maldade que ninguém tinha coragem de mandar ela trabalhar. No quarto dia, enquanto Aurora mexia a geleia, Vibêke disse, com a boca cheia de maçã:', 0.2),
 ('g045', 'VIB', VB + 'Aurora. Você está feliz aqui.', 0.3),
 ('g047', 'AU', BR + 'Por que você está dizendo isso?', 0.25),
 ('g048', 'VIB', VB + 'Porque você está! Na Brédigueide você não ficava assim. Aqui você está com o nariz queimado de sol, com a unha quebrada, e mesmo assim sorri o dia inteiro. Eu acho bom. Só isso. Eu acho bom.', 0.3),
 ('g051', 'N', 'Vibêke deu de ombros, do jeito dela, sem perceber que tinha acertado em cheio. E Aurora voltou pra geleia, pra não ter que responder com o rosto.', 1.1),
 ('g052', 'N', 'Foi nesses dias que Aurora viu Josh inteiro. Não o Josh do pomar à noite, contido, segurando uma frase. Josh comum. Josh na casa dele, no meio dos irmãos, sem ninguém pra impressionar. Viu Josh com Matias, num fim de tarde, sentados no degrau do celeiro, com um arreio velho no colo dos dois. Josh ensinava o irmão a passar a tira de couro por uma fivela emperrada. E Matias, treze anos, loiríssimo, com uns olhos azuis quase cinza que pareciam grandes demais pra cara dele, fazia pergunta atrás de pergunta. Sobre o couro, sobre Copenhague, sobre se Aurora sabia mesmo ler em francês, sobre o que acontece com a alma da gente quando a gente morre. Josh respondia todas. Não pulava nenhuma. Não fazia voz de adulto explicando coisa pra criança. Aurora, passando pelo terreiro com a cesta, ouviu só um pedaço:', 0.3),
 ('g054', 'JOSH', P1 + 'Eu não sei, Matias. Ninguém sabe. Mas eu acho que, se a gente cuidou bem das pessoas enquanto elas estavam aqui, a parte que fica é boa. E se a gente cuidou mal, fica o arrependimento de não ter feito mais.', 0.35),
 ('g055', 'N', 'Matias ficou quieto, pensando. Aurora seguiu andando, pra não ser vista, e passou o resto do dia pensando no irmão que Josh era: atento, presente, sem pressa pra pergunta nenhuma. Viu Josh com Dylan, e foi completamente diferente. No celeiro, os dois. Aurora nem soube como começou, mas quando chegou pra pendurar um pano de prato na corda do quintal, já estava em pé de guerra: Dylan tinha dito alguma coisa, Josh tinha devolvido, e Dylan tinha jogado uma maçã podre que acertou Josh no ombro. E Josh, o Josh educado da Brédigueide, do casaco preto e da gola alta, que pedia licença pra pegar o sal, pegou um punhado de palha e enfiou na gola da camisa do irmão. E os dois rolaram no chão do celeiro rindo feito dois moleques, levantando poeira, xingando baixo pra Casandra não ouvir. Aurora ficou parada, com o pano de prato na mão. Nunca tinha visto Josh rir alto. Não sabia que ele ria assim, com o corpo todo, com os dentes à mostra, com a guarda no chão. Dylan ganhou: era mais magro, e escapava de qualquer agarrão. Josh aceitou a derrota com um palavrão e uma gargalhada. E quando os dois passaram por Aurora pra ir lavar a poeira na bacia, Dylan, sem parar de andar, disse:', 0.25),
 ('g058', 'DYLAN', DYP + 'Tá olhando o quê, pequena? Nunca viu homem perder?', 0.25),
 ('g059', 'AU', BR + 'Nunca vi o Josh rolando no chão.', 0.3),
 ('g060', 'N', 'Dylan parou. Olhou pra ela. Olhou pro Josh. Abriu um sorriso seco, o mesmo sorriso do pai, Ênrik.', 0.2),
 ('g061', 'DYLAN', DYP + 'Então você ainda vai ver bastante coisa nova por aqui.', 0.25),
 ('g062', 'N', 'E seguiu. Aurora entendeu, pelo jeito que Josh ficou vermelho do lado dela, que Dylan não estava falando de luta nenhuma. Estava falando dela e do Josh. E viu Josh com Joseph. Essa foi a que mais ficou nela. Foi no quinto dia, no fim da tarde, da janela do quarto da Meridiana, enquanto Aurora guardava um vestido. Lá embaixo, na cerca do pasto norte, Josh e Joseph conversavam. Aurora não ouvia nada. Mas via. Joseph, ruivo, mais alto, mais quadrado, falava devagar, com gestos curtos, apoiado na cerca. Josh ouvia. E o que Aurora viu foi o ombro do Josh. O ombro do Josh estava do jeito de quem é o irmão mais novo. Não o ombro reto do hóspede da Brédigueide. Não o ombro alto de cinco meses se contendo numa casa que não era a dele. Era um ombro que recebia. Um ombro de filho do meio que, ao lado do mais velho, podia voltar a ser o do meio, e descansar de ser sozinho. Joseph falou um tempo. Depois pôs a mão no ombro do Josh, uma vez, e apertou, e largou. E Aurora teve que sentar na cama, porque alguma coisa no peito dela apertou junto. Aurora não sabia o que Joseph tinha dito. Mas, pelo ombro do Josh, soube que o irmão estava do lado dele.', 1.1),
 ('g066', 'N', 'Casandra contou do marido, Ênrik, no sexto dia. Foi de novo na cozinha, de novo na massa do pão, com Vibêke dormindo a sesta, Meridiana no pomar e os homens no campo. Só as duas. Casandra falava enquanto trabalhava, sem olhar pra Aurora, do jeito que aquela casa tinha de entregar as coisas mais íntimas com as mãos ocupadas em outra coisa.', 0.25),
 ('g067', 'CAS', CASP + 'O Ênrik me pediu em casamento três vezes. Eu disse não duas.', 0.25),
 ('g069', 'AU', BR + 'Por que a senhora disse não?', 0.25),
 ('g070', 'CAS', CASP + 'Porque ele era pobre e teimoso, tinha as mãos rachadas e não sabia uma palavra de francês, e o meu pai queria me casar com um homem de Sorô que tinha sobrenome e uma casa de dois andares. E porque eu tinha medo. Eu era nova, mais nova do que você é hoje, e eu sabia, do jeito que a gente sabe as coisas nessa idade sem ter palavra pra elas, que se eu dissesse sim pro Ênrik a minha vida ia ser difícil. Trabalho. Terra. Filho atrás de filho. Pouco dinheiro. E eu estava certa. Foi tudo isso.', 0.25),
 ('g071', 'AU', AI + 'Mas a senhora disse sim.', 0.25),
 ('g072', 'CAS', CASP + 'Na terceira vez.', 0.2),
 ('g073', 'N', 'Casandra parou. Pôs as duas mãos enfarinhadas na borda da mesa e ficou um instante olhando a massa. E Aurora viu, pela primeira vez desde que chegou, Casandra parar de se ocupar.', 0.25),
 ('g074', 'CAS', CASP + 'Eu disse sim porque, numa tarde de outubro, eu vi o Ênrik consertando o telhado da casa do meu pai. Não da casa dele. Da casa do meu pai, que tinha dito não pra ele duas vezes. Ele subiu lá e consertou porque tinha visto que ia entrar chuva no inverno, e que ninguém mais ia subir. Não pediu nada. Não falou nada. Só consertou, desceu e foi embora. E eu, da janela, olhando aquele homem descer do telhado da casa de quem não o queria, eu entendi que eu ia passar o resto da vida procurando esse tipo de homem em todo lugar, e nunca mais achando. Porque só tinha um. E ele estava ali, descendo a escada, indo embora porque eu tinha mandado.', 0.35),
 ('g076', 'N', 'Aurora não respirava. Casandra abriu um sorriso pequeno, pra dentro, um sorriso de quem já passou dos quarenta lembrando da mocidade.', 0.2),
 ('g077', 'CAS', CASP + 'Eu corri atrás dele descalça. A minha mãe gritou. Eu não liguei. Aquele foi o único dia da minha vida em que eu não liguei pro que os outros achavam. E eu não me arrependo nem de um segundo. Vinte e seis anos de casamento, cinco filhos, a febre que levou ele cedo demais. Difícil, foi. Mas, menina, eu vivi. Eu vivi de verdade. A maioria das pessoas não vive. A maioria só se comporta.', 0.3),
 ('g078', 'N', 'Casandra voltou pra massa. E depois, sem mudar o tom, como se fosse a coisa mais natural do mundo, disse:', 0.2),
 ('g079', 'CAS', CASP + 'Você parece feliz aqui, menina. E aqui você é bem-vinda. Não estou insinuando nada. Só estou dizendo o que eu vi.', 0.3),
 ('g080', 'N', 'Aurora abriu a boca. Não saiu nada. Casandra não esperava resposta. Já estava pondo o segundo pão no forno. Naquele mesmo sexto dia, no fim da tarde, Aurora ouviu uma conversa que não devia ter ouvido. Foi sem querer. Aurora tinha descido pra devolver uma tesoura de poda na cozinha. A janela da cozinha dava pro quintal, e estava aberta. Aurora ia entrar quando ouviu a voz da Casandra lá dentro, baixa, e a voz do Josh, mais baixa ainda. Alguma coisa no tom dos dois fez Aurora parar antes da porta. Ela devia ter ido embora. Sabia que devia. Ficou.', 0.3),
 ('g083', 'CAS', 'Diga com voz de mulher de cinquenta anos, mãe de fazenda do interior, calorosa, falando baixo e com firmeza com o filho: Eu escrevo pra você toda noite faz cinco meses, Josh. Cinco meses. Você acha que eu não leio as suas cartas? Eu leio cada linha. E eu vou te dizer o que eu vi, porque eu sou sua mãe, e eu não vou fingir que não vi. Nos dois primeiros meses, você escrevia da cidade, do Ráge, dos estudos, da casa grande. E aí, em algum lugar do terceiro mês, começou a aparecer um nome. Devagar. Uma vez por carta. Depois duas. E teve uma carta, lá pra agosto, que chegou diferente de todas as outras.', 0.4),
 ('g084', 'N', 'Silêncio. Josh perguntou, e a voz dele estava rouca:', 0.2),
 ('g085', 'JOSH', P1 + 'Diferente como, mãe?', 0.3),
 ('g086', 'CAS', 'Diga com voz de mulher de cinquenta anos, mãe de fazenda do interior, calorosa, falando baixo e com firmeza com o filho: Sem risco. Você risca, Josh. Você sempre riscou. Desde menino, quando você escreve uma coisa que é verdade demais, você risca, e escreve por cima uma coisa mais segura. As suas cartas vêm cheias de frase riscada, que eu seguro contra a luz pra ler o que você riscou. Porque o que você risca é sempre o que importa. E teve uma carta, em agosto, que veio sem um risco. A letra inteira limpa. Pela primeira vez, você escreveu uma coisa que era verdade demais e teve coragem de deixar sem risco. E essa coisa tinha o nome dela.', 0.35),
 ('g087', 'N', 'Aurora pôs a mão na parede. A voz de Casandra ficou mais doce do que Aurora tinha ouvido em seis dias.', 0.2),
 ('g088', 'CAS', 'Diga com voz de mulher de cinquenta anos, mãe de fazenda do interior, com sotaque do interior puxando o R, falando baixo e com ternura, em voz normal, sem sussurrar: Me conta, filho. Eu sou sua mãe. Me conta.', 0.35),
 ('g089', 'N', 'E Josh contou. Aurora não ouviu tudo. Ouviu pedaços, a voz dele subindo e descendo, quebrando numa parte, firmando em outra. Ouviu: eu não consigo parar. Ouviu: desde as primeiras semanas. Ouviu: eu fiz a conta de todos os jeitos, mãe, e não fecha, porque ela é tudo, e eu não tenho nada que preste pra oferecer. Ouviu: o Ráge confia em mim. Ouviu: eu vou embora do jeito que eu cheguei, com a mão vazia, e ela vai casar com um homem da cidade, e eu vou ter que sorrir no casamento. Ouviu a voz do Josh fazer uma coisa que Aurora nunca tinha ouvido um homem fazer, que foi se quebrar inteira no meio de uma frase, e não conseguir terminar. E ouviu outra voz.', 0.25),
 ('g091', 'JOSEPH', JSP + 'Você não vai magoar o Ráge sendo o homem que você é, Josh.', 0.25),
 ('g092', 'N', 'Joseph. Aurora não tinha ouvido Joseph chegar. Ele devia ter vindo pegar água, e ficado. A voz dele era baixa, grave, e dizia cada palavra como quem assina embaixo.', 0.2),
 ('g093', 'JOSEPH', JSP + 'Isso eu te garanto. Eu te conheço a vida inteira. Você não tem um osso desonesto no corpo. Se essa moça é pra ser sua, vai ser do jeito limpo. E se não for, você vai sofrer feito um cão, mas vai sair de cabeça erguida. Não tem outro jeito em você. Eu invejo isso, irmão. Eu nunca consegui ser assim.', 0.35),
 ('g094', 'N', 'Silêncio de novo. E então Casandra falou. E Aurora ia carregar o que Casandra falou pelo resto daquela semana, e por muitas semanas depois.', 0.25),
 ('g095', 'CAS', 'Diga com voz de mulher de cinquenta anos, mãe do interior, séria e amorosa, falando com o filho: Filho. Olha pra mim. Eu sei o que é isso. Você acha que eu não sei? Eu corri descalça atrás do seu pai, com a minha mãe gritando na varanda. Eu sei exatamente o que é querer uma pessoa que o mundo inteiro diz que não é pra você. Eu vivi isso. E eu vou te dizer a única coisa que eu aprendi na vida que presta pra esse assunto. Não desrespeita a menina, nunca, em nada. Mas também não se castiga fingindo que não sente. Essas duas coisas cabem juntas, Josh. Dá pra ser homem direito e viver a paixão. Não são opostos. Quem te disse que são opostos, te mentiu.', 0.3),
 ('g097', 'JOSH', P1 + 'E a desigualdade, mãe? E o Ráge? E o dinheiro?', 0.3),
 ('g098', 'N', 'Casandra respondeu com uma certeza tão lisa que Aurora acreditou nela, do outro lado da parede.', 0.2),
 ('g099', 'CAS', 'Diga com voz de mulher de cinquenta anos, mãe do interior, firme e segura, falando baixo com o filho: Isso a gente resolve. Tem mais coisa em jogo do que você sabe, filho. Quando você chegar em Copenhague, antes de entregar aquela carta ao Ráge, você lê. Tá me ouvindo? Você abre, e lê. Eu não vou te contar agora o que tem nela. Porque se eu contar, você vai passar a viagem inteira fazendo conta na cabeça, e não vai viver esses dias que você tem aqui com ela. Mas você lê antes de entregar. Promete pra sua mãe.', 0.3),
 ('g100', 'JOSH', P1 + 'Eu prometo, mãe.', 0.3),
 ('g101', 'N', 'E Casandra, mais baixo, tão baixo que Aurora teve que segurar a respiração pra ouvir:', 0.2),
 ('g102', 'CAS', 'Diga com voz de mulher de cinquenta anos, mãe de fazenda do interior, com sotaque do interior puxando o R, falando baixo e com ternura, em voz normal, sem sussurrar: E enquanto você está aqui, na minha casa, na minha terra, debaixo do meu teto, você tem licença. Tá me ouvindo? Eu te dou licença. Não pra desonrar ninguém. Pra viver. Olha pra ela como ela merece ser olhada. Deixa de ser tão duro com você mesmo, por um dia que seja. O resto, a gente organiza depois.', 0.4),
 ('g103', 'N', 'Aurora saiu de fininho, antes de ser vista. Subiu pro quarto com a tesoura de poda ainda na mão, esquecida de devolver. Sentou na cama da Meridiana. E ficou um tempo longo no escuro que ia chegando, com o coração batendo num lugar do peito que ela não sabia que tinha, montando na cabeça o que tinha ouvido. Que Josh estava perdidamente apaixonado por ela. Que vinha desde as primeiras semanas. Que ele se quebrava por dentro segurando isso. Que a mãe dele acabara de dar a ele uma licença que Aurora não tinha entendido inteira, mas que ia entender no dia seguinte. Aurora não dormiu cedo.', 1.2),
 ('g105', 'N', 'A cabra-cega foi ideia do Matias. Foi no sétimo dia, uma tarde de domingo, com o trabalho parado e o calor frouxo de fim de agosto. Matias apareceu com uma tira de pano velho na mão, e a determinação de quem decidiu que a tarde inteira ia ser dedicada àquilo. Não houve quem o demovesse. Em pouco tempo estavam todos no terreiro, entre a casa e o celeiro: Casandra, Meridiana, Vibêke, Joseph, Dylan, Matias, Josh e Aurora. Até ali, tinha sido só farra. Matias foi o primeiro vendado, e errou todo mundo de um jeito tão espetacular que dava pra desconfiar que ele errava de propósito, pra prolongar a própria vez. Agarrou um poste de cerca e perguntou, solene, se era o Dylan. Agarrou Vibêke e adivinhou na hora, porque Vibêke ria antes de ser tocada. Depois foi Dylan vendado, e Dylan pegou Vibêke de novo e fingiu que não sabia quem era, só pra ela protestar. Vibêke protestou com gosto, Casandra riu com a mão na boca, e até Joseph, sério, ruivo, homem da casa, deu uma gargalhada curta quando Dylan tropeçou no próprio pé.', 0.3),
 ('g107', 'N', 'Era uma casa inteira brincando. Aurora, no meio daquilo, ria sem se vigiar, e nem percebeu o momento em que parou de ser uma visita olhando uma família, e virou alguém da família. Aí chegou a vez dela. Vibêke amarrou a venda nos olhos de Aurora com um nó exagerado e três avisos pra não espiar. O mundo de Aurora ficou escuro e cheio de som: o riso longe do Matias, o galo, que insistia em cantar mesmo longe da madrugada, o vento na palha do celeiro, os passos no terreiro batido. As regras eram simples. Alguém ia parar na frente dela, em silêncio. Ela tinha que descobrir quem era só pelo toque. Aurora ouviu o cochicho. Ouviu Casandra dizer alguma coisa baixa, que ela não pegou. Ouviu um riso abafado da Meridiana. Ouviu passos se aproximando, parando na frente dela, e o silêncio de alguém grande ficando parado. Aurora estendeu a mão.', 0.3),
 ('g110', 'N', 'Tocou um peito. Camisa de linho, morna de sol. O peito subia e descia mais rápido do que devia, pra quem estava só parado num jogo. Aurora subiu a mão. Ombro. Um ombro largo, firme, que ela já tinha olhado de relance mil vezes em cinco meses. O ombro estava rígido. A pessoa estava rígida inteira, parada, sem ajudar e sem fugir. Aurora soube no segundo em que tocou o ombro. Não disse. Subiu a mão pelo pescoço. Sentiu o calor da pele, a pulsação rápida na lateral da garganta. Chegou no maxilar, e ali parou, porque aquele ela conhecia: tinha decorado o ângulo daquele queixo no baile dos Lúndgren, da janela leste. Mas nunca tinha podido tocar com calma, à luz do dia. Agora tocava. Era o queixo do Josh, com a barba de um dia raspando de leve a ponta dos dedos dela. E Aurora sentiu o osso se mover, de leve, quando ele apertou os dentes.', 0.3),
 ('g112', 'N', 'Ela sabia que devia falar que era o Josh. Mas o jogo acabaria na hora em que ela falasse. Então, não falou. Subiu a mão pela bochecha. Pela têmpora. O cabelo desgrenhado, loiro quase ruivo, encostou nas costas da mão dela. Aurora desceu de novo, devagar, devagar demais pra um jogo, e os dedos dela encontraram a boca do Josh. E Aurora lembrou. Lembrou da madrugada na sala de estar, em Copenhague. Da boca dele descendo pela clavícula dela. Lembrou do polegar dele encostado na boca dela, no pomar, na primeira noite. E ali, de olhos vendados, no meio do terreiro, com a família inteira em volta fingindo que aquilo era um jogo, Aurora passou o dedo de leve pelo lábio de baixo do Josh, e reconheceu. Reconheceu os lábios que tinham encostado nos dela naquela madrugada. A forma exata deles. O calor exato.', 0.35),
 ('g114', 'N', 'O arrepio subiu pelo braço dela inteiro. Aurora sentiu a própria pele se eriçar, do pulso ao ombro, sentiu o pescoço arrepiar, e não teve como esconder, porque o braço dela estava esticado à vista de todo mundo. Aurora soube que tinham visto. Soube que Josh tinha visto, porque ela ouviu, de olhos vendados, a respiração dele falhar, e o peito dele subir mais alto, mais fundo, uma vez. Aurora podia ter falado. Não falou. Deixou o dedo no lábio dele mais um segundo do que qualquer jogo do mundo permitiria, porque a verdade, a verdade que ela ia admitir só pra si mesma muito depois, era que ela não queria parar de tocar. Mais um segundo. E então disse, baixo:', 0.3),
 ('g116', 'AU', 'TAKE', 0.5),
 ('g117', 'N', 'A venda saiu. Foi o próprio Josh quem tirou, com a mão dele, e os dedos dele encostaram na têmpora dela ao desamarrar o nó. Aurora segurou a respiração até ele soltar. A luz da tarde voltou de uma vez. O rosto do Josh estava a um palmo do dela. E ele estava vermelho. E ela estava vermelha. E os dois sabiam. A voz do Dylan rasgou o silêncio, com a pontaria de quem fareja um clima e decide explodir antes que fique constrangedor:', 0.2),
 ('g119', 'DYLAN', DYP + 'Ah, foi fácil. É só ir pelo cheiro. O Josh é fedorento, dá pra achar de olho fechado a três metros. Não tem mérito nenhum.', 0.3),
 ('g120', 'N', 'Vibêke riu. Matias bateu palma. Meridiana riu pelo nariz, com os olhos espertos indo do irmão pra Aurora, e voltando. Casandra sorriu, um sorriso pequeno, satisfeito, de quem armou exatamente aquilo e está vendo dar certo. Mas todo mundo tinha visto. Por meio minuto, o terreiro inteiro ficou com aquele clima denso de quando uma coisa verdadeira escapa no meio de uma brincadeira, e não dá mais pra fingir que não escapou. Joseph foi o único que não falou nada. Só virou o rosto pra olhar o pasto, com as mãos no bolso, dando aos dois o presente de não olhar. Depois Vibêke gritou que era a vez dela de ser vendada, e o jogo recomeçou, e o clima se desfez como se desfaz neblina. Mas não se desfez dentro de Aurora.', 1.1),
 ('g122', 'N', 'Aurora se afastou quando o jogo virou pra outra ponta do terreiro. Não fugiu. Só foi andando, devagar, pra trás do celeiro, em direção à faixa de árvores velhas que crescia ao longo da cerca do pasto norte, onde a propriedade ficava mais escura e mais reservada. Não olhou pra trás. Não precisou. Ouviu os passos do Josh atrás dela antes de chegar nas árvores. Aurora parou debaixo de um carvalho velho, de costas pra ele, olhando o pasto que ia dourando no fim da tarde. Ouviu os passos pararem a um metro. Ouviu a respiração dele.', 0.25),
 ('g124', 'JOSH', 'CLIP:josh_aurora', 0.4),
 ('g125', 'N', 'Ela virou. Josh estava ali, no meio das árvores, longe de qualquer ouvido da casa, com o sol baixo passando entre as folhas e caindo em pedaços na cara dele. Não estava contido. Não estava com a mandíbula travada. Estava olhando pra ela do jeito que tinha olhado na mesa do jantar do primeiro dia, embasbacado, sem disfarce. Mas agora sem nada que o segurasse, porque a mãe dele tinha dado a ele uma licença que Aurora tinha ouvido do outro lado de uma parede, sem ele saber. Aurora não disse nada. Não tinha o que dizer. Tinha treze anos de cortesia treinada, e nenhuma palavra que servisse pra aquele instante. Foi Josh quem andou o metro. A mão dele subiu pra nuca dela, por baixo do cabelo, do jeito que tinha subido na madrugada da sala de estar. A outra mão encontrou a cintura. As costas de Aurora encostaram no tronco do carvalho. E Josh a beijou. Não o quase do celeiro de Cristiánshaun. Não a contenção da sala de estar. Não o cuidado do polegar no pomar. Beijou de boca inteira, com a fome de um homem que tinha passado cinco meses e uma vida segurando, e que tinha acabado de receber licença pra parar de segurar.', 0.3),
 ('g128', 'N', 'Aurora quis ver. Manteve os olhos abertos no primeiro segundo, gravando o rosto dele tão perto, os cílios baixos, a sobrancelha franzida. Depois não conseguiu mais. Deixou as pálpebras caírem. Fechou a mão na camisa dele, no linho morno de sol, e puxou. E o beijo virou outra coisa. Uma coisa que decidia. Uma coisa que respondia, de uma vez por todas, as perguntas que ele não tinha tido coragem de fazer no pomar. A resposta era sim. A resposta sempre tinha sido sim. Josh tirou a boca da dela só pra respirar, e encostou a testa na testa dela. Ficaram assim, ofegantes, no escuro que ia chegando entre as árvores. Ele começou, baixo, e dessa vez a frase ia sair inteira. Aurora sentiu que ia. Sentiu que ele ia finalmente dizer.', 0.2),
 ('g131', 'JOSH', 'TAKE', 0.15),
 ('g132', 'N', 'Mas lá do terreiro veio o grito do Matias, longe, com a paciência zero de um menino de treze anos com fome, chamando os dois pelo nome: a mãe estava chamando pro jantar! Josh fechou os olhos. Soltou um riso curto pelo nariz, derrotado, com a testa ainda na dela.', 0.2),
 ('g134', 'JOSH', P1 + 'A gente fugiu da brincadeira.', 0.3),
 ('g135', 'AU', 'TAKE', 0.5),
 ('g136', 'N', 'Voltaram pra casa separados, com um tempo entre os dois, Aurora primeiro e Josh depois, do jeito que os dois já tinham aprendido a se mover num mundo que ainda não podia vê-los juntos. Mas faltava menos de uma semana pra esse mundo cobrar deles tudo de uma vez. Aurora ainda não sabia disso. Naquela noite, ela só sabia do gosto da boca do Josh, e da licença que Casandra tinha dado a ele sem saber que Aurora estava ouvindo. Casandra recebeu Aurora na porta da cozinha com uma travessa nas mãos, olhou pra ela um segundo a mais do que precisava, e entregou a travessa pra ela levar à mesa. Tinha no rosto o mesmo sorriso pequeno de quem viu o telhado ser consertado, e sabe exatamente o que vem depois.', 1.2),
 ('g138', 'N', 'Você acaba de ouvir o capítulo vinte e três de O Afilhado, uma produção Romance no Bolso. Continue ouvindo no capítulo vinte e quatro.', 0.5),
]


def _falas_de_bloco():
    return set()  # cap 23: sem diálogo contínuo Josh+Aurora longo; falas solo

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
        if text == 'TAKE' and not os.path.exists(seg_f):
            print('FALTA TAKE', slug); break
        if os.path.exists(seg_f):
            a = load(seg_f); src="cache"
            if slug in _P:  # fala de bloco: o diálogo contínuo sai depressa demais (autora, 19/11)
                a = apply_af(a, slug + "_lento", "silenceremove=stop_periods=-1:stop_duration=0.45:stop_threshold=-40dB:stop_silence=0.4,atempo=0.92")
        elif vk == "N" and os.path.exists(pf):
            a = load(pf); src="cache_p"
        elif slug in _P:
            # fala pertence a um diálogo contínuo e ainda não foi gerada em bloco: NUNCA gerar solo
            # aqui (perde o contexto emocional). Rodar blocos23.py para o bloco correspondente primeiro.
            print("FALTA BLOCO para", slug, "— rode blocos23.py antes de continuar"); break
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
    sf.write(f"{SCR}/cap23-completo.wav", mix, SR)
    subprocess.run(["ffmpeg","-y","-i",f"{SCR}/cap23-completo.wav","-af",
        "loudnorm=I=-16:TP=-1.5:LRA=11","-ar","44100","-codec:a","libmp3lame","-b:a","192k",
        f"{SCR}/cap23-completo.mp3","-loglevel","error"],check=True)
    print("TOTAL", f"{len(mix)/SR:.1f}s")

# Takes escolhidos pela autora (16/12), gravados direto no .seg.wav:
#   g116 AU  "É o Josh. Eu sei que é você."  (AI)  — take 6b
#   g131 JOSH "Ei... Aurora."  (P1)  — o "Ei" na frente evita o "Oraurora"
#   g135 AU  "É, mas achamos uma melhor."  ("…num tom sincero e contido, com um risinho curto no final:") — take 5d
