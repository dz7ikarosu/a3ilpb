from __future__ import annotations

import argparse
import json
import socket
import threading
import webbrowser
from datetime import datetime
from http import HTTPStatus
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

TITLE = "Guardiao da Constituicao: Arena Constitucional"
import os
RANKING_FILE = Path(os.environ.get("RANKING_PATH", str(Path(__file__).with_name("a3ilpb_ranking.json"))))
LOCK = threading.Lock()
QUESTIONS_PER_LEVEL = 3
RANKING_LIMIT = 50

LEVELS = [
    {"id": 1, "name": "Teoria Constitucional", "base": 12, "time": 40},
    {"id": 2, "name": "Direitos Individuais", "base": 14, "time": 38},
    {"id": 3, "name": "Remedios Constitucionais", "base": 16, "time": 36},
    {"id": 4, "name": "Direitos Sociais", "base": 18, "time": 34},
    {"id": 5, "name": "Casos Praticos", "base": 22, "time": 42},
]

QUESTIONS = [
    # ─── NIVEL 1 ───────────────────────────────────────────────────────────────
    {
        "level": 1,
        "q": "O Art. 5, paragrafo 1, da Constituicao de 1988 estabelece que as normas definidoras dos direitos e garantias fundamentais possuem:",
        "o": ["Aplicacao imediata", "Aplicacao condicionada a lei complementar", "Aplicacao apenas subsidiaria", "Aplicacao restrita ao Judiciario"],
        "a": 0,
        "hint": "A Constituicao quis maximizar a eficacia dos direitos fundamentais.",
        "ref": "Art. 5, paragrafo 1",
        "note": "As normas definidoras dos direitos e garantias fundamentais tem aplicacao imediata.",
        "exp": "O dispositivo afasta a ideia de que direitos fundamentais dependem sempre de regulamentacao para produzir efeitos.",
    },
    {
        "level": 1,
        "q": "Tratados e convencoes internacionais sobre direitos humanos aprovados em cada Casa do Congresso, em dois turnos, por tres quintos dos votos, equivalem a:",
        "o": ["Lei ordinaria federal", "Lei complementar federal", "Emenda constitucional", "Decreto autonomo"],
        "a": 2,
        "hint": "A Constituicao criou um procedimento reforcado para certos tratados de direitos humanos.",
        "ref": "Art. 5, paragrafo 3",
        "note": "O texto constitucional equipara esses tratados a emendas constitucionais.",
        "exp": "Nao basta tratar de direitos humanos; o tratado precisa cumprir o rito qualificado previsto na propria Constituicao.",
    },
    {
        "level": 1,
        "q": "O Art. 5, paragrafo 2, indica que os direitos e garantias expressos na Constituicao:",
        "o": ["Formam rol taxativo e exaustivo", "Excluem direitos oriundos de tratados", "Nao excluem outros decorrentes do regime, dos principios e dos tratados adotados pelo Brasil", "Dependem de lei para serem reconhecidos"],
        "a": 2,
        "hint": "O sistema constitucional brasileiro e materialmente aberto.",
        "ref": "Art. 5, paragrafo 2",
        "note": "O rol de direitos fundamentais nao e fechado nem puramente enumerativo.",
        "exp": "A Constituicao admite direitos materialmente fundamentais fora do texto literal do caput e dos incisos do Art. 5.",
    },
    {
        "level": 1,
        "q": "Qual materia e protegida como clausula petrea pelo Art. 60, paragrafo 4?",
        "o": ["Direitos e garantias individuais", "Plano plurianual", "Competencia residual dos municipios", "Estrutura administrativa de ministerios"],
        "a": 0,
        "hint": "A resposta protege o nucleo duro do constitucionalismo liberal-democratico.",
        "ref": "Art. 60, paragrafo 4",
        "note": "Direitos e garantias individuais nao podem ser abolidos sequer por emenda.",
        "exp": "A Constituicao impede reformas que ataquem o nucleo essencial de direitos e garantias, protegendo a ordem constitucional contra autodestruicao.",
    },
    {
        "level": 1,
        "q": "A afirmacao de que todo poder emana do povo e por ele sera exercido diretamente ou por representantes eleitos traduz qual vetor constitucional?",
        "o": ["Soberania popular", "Separacao rigida de poderes", "Legalidade estrita tributaria", "Federalismo cooperativo"],
        "a": 0,
        "hint": "A regra conecta legitimidade do poder e democracia.",
        "ref": "Art. 1, paragrafo unico",
        "note": "A origem do poder politico e popular, e nao burocratica.",
        "exp": "O dispositivo funda o Estado Democratico de Direito em uma base de legitimidade popular.",
    },
    {
        "level": 1,
        "q": "No plano dogmatico, a afirmacao correta sobre direitos fundamentais e:",
        "o": ["Sao absolutos em qualquer colisao", "Tem eficacia apenas nas relacoes Estado-individuo", "Podem irradiar efeitos tambem nas relacoes privadas", "Valem apenas para brasileiros natos"],
        "a": 2,
        "hint": "Pense na eficacia horizontal dos direitos fundamentais.",
        "ref": "Art. 5 e teoria da eficacia horizontal",
        "note": "A protecao dos direitos fundamentais pode repercutir tambem em relacoes entre particulares.",
        "exp": "A leitura contemporanea da Constituicao reconhece que direitos fundamentais tambem condicionam relacoes privadas em maior ou menor grau.",
    },
    {
        "level": 1,
        "q": "A leitura contemporanea do principio da igualdade autoriza concluir que:",
        "o": ["A Constituicao so admite igualdade formal", "Tratamentos desiguais sao sempre inconstitucionais", "A igualdade pode justificar diferenciacoes normativas quando fundadas em criterio constitucionalmente legitimo", "A igualdade impede qualquer politica publica de inclusao"],
        "a": 2,
        "hint": "A igualdade material busca reduzir assimetrias injustificadas.",
        "ref": "Art. 5, caput",
        "note": "A igualdade constitucional nao se reduz a uniformidade cega.",
        "exp": "A isonomia constitucional permite diferenciacoes justificadas para promover equilibrio e impedir discriminacoes arbitrarias.",
    },
    {
        "level": 1,
        "q": "Segundo a doutrina e a jurisprudencia do STF, direitos fundamentais podem ser restringidos por lei desde que:",
        "o": ["A restricao seja total e definitiva", "Preservem o nucleo essencial e respeitem a proporcionalidade", "O Executivo concorde com a restricao", "A restricao abranja apenas estrangeiros"],
        "a": 1,
        "hint": "Ha um limite que nem o legislador pode ultrapassar.",
        "ref": "Art. 5 e teoria do nucleo essencial",
        "note": "A restricao legislativa de direito fundamental deve respeitar o nucleo essencial e o principio da proporcionalidade.",
        "exp": "O STF consagrou que leis que esvaziem por completo o conteudo de um direito fundamental sao inconstitucionais por violacao ao seu nucleo essencial.",
    },
    # ─── NIVEL 2 ───────────────────────────────────────────────────────────────
    {
        "level": 2,
        "q": "Qual afirmacao esta de acordo com a liberdade de manifestacao do pensamento na Constituicao de 1988?",
        "o": ["E livre, mas o anonimato e vedado", "Depende de licenca administrativa", "Admite censura previa em contexto politico sensivel", "So protege opinioes favoraveis a ordem constitucional"],
        "a": 0,
        "hint": "A Constituicao protege a liberdade, mas exige responsabilidade.",
        "ref": "Art. 5, IV",
        "note": "A manifestacao do pensamento e livre, vedado o anonimato.",
        "exp": "A vedacao ao anonimato busca permitir responsabilizacao posterior, sem abrir espaco para censura previa.",
    },
    {
        "level": 2,
        "q": "A dissolucao compulsoria de associacao civil somente pode ocorrer:",
        "o": ["Por ato do Poder Executivo em caso de interesse publico", "Por decisao judicial com transito em julgado", "Por deliberacao do Ministerio Publico", "Por decreto legislativo simples"],
        "a": 1,
        "hint": "A Constituicao protege fortemente a liberdade associativa.",
        "ref": "Art. 5, XIX",
        "note": "A dissolucao compulsoria depende de decisao judicial transitada em julgado.",
        "exp": "A ordem constitucional nao admite que o Executivo desconstitua associacoes por mera conveniencia politica ou administrativa.",
    },
    {
        "level": 2,
        "q": "Quanto a inviolabilidade de domicilio, a regra correta e:",
        "o": ["A ordem judicial autoriza ingresso forcado a qualquer hora", "A entrada e sempre livre em investigacao criminal", "A casa e asilo inviolavel, salvo flagrante, desastre, socorro, ou ordem judicial durante o dia", "A policia pode ingressar a noite com autorizacao verbal de delegado"],
        "a": 2,
        "hint": "A excecao da ordem judicial tem limitacao temporal expressa.",
        "ref": "Art. 5, XI",
        "note": "A ordem judicial nao autoriza, por si so, ingresso noturno.",
        "exp": "O texto constitucional foi preciso ao limitar a execucao de ordem judicial ao periodo diurno, salvo outras hipoteses constitucionais.",
    },
    {
        "level": 2,
        "q": "Sobre a extradicao de brasileiro, a alternativa correta e:",
        "o": ["Brasileiro nato pode ser extraditado por crime hediondo", "Brasileiro naturalizado nunca pode ser extraditado", "Brasileiro naturalizado pode ser extraditado por crime comum antes da naturalizacao ou por trafico de entorpecentes", "Todo brasileiro pode ser extraditado mediante tratado bilateral"],
        "a": 2,
        "hint": "A regra distingue brasileiro nato e naturalizado.",
        "ref": "Art. 5, LI",
        "note": "A Constituicao admite hipoteses restritas de extradicao do naturalizado.",
        "exp": "O nato nao e extraditado; o naturalizado pode ser, nas hipoteses expressamente descritas pelo texto constitucional.",
    },
    {
        "level": 2,
        "q": "Em relacao ao sigilo das comunicacoes, a Constituicao afirma que:",
        "o": ["Toda comunicacao pode ser interceptada por interesse publico generico", "As comunicacoes telefonicas podem ser interceptadas por ordem judicial, nas hipoteses e forma que a lei estabelecer", "Correspondencia pode ser aberta por qualquer autoridade policial", "Comunicacoes de dados nao possuem protecao constitucional"],
        "a": 1,
        "hint": "A Constituicao traz excecao especifica e controlada.",
        "ref": "Art. 5, XII",
        "note": "A interceptacao telefonica depende de ordem judicial e base legal.",
        "exp": "Nao existe autorizacao ampla e administrativa para afastar o sigilo; a excecao constitucional e estritamente regulada.",
    },
    {
        "level": 2,
        "q": "No tocante ao direito de resposta, a Constituicao assegura:",
        "o": ["Resposta apenas em esfera penal", "Resposta proporcional ao agravo, alem de indenizacao por dano material, moral ou a imagem", "Resposta apenas quando houver ordem judicial definitiva", "Resposta limitada a agentes publicos"],
        "a": 1,
        "hint": "A garantia nao exclui reparacao civil.",
        "ref": "Art. 5, V",
        "note": "O direito de resposta e autonomo em relacao a indenizacao.",
        "exp": "A Constituicao combina tutela de honra e imagem com a possibilidade de resposta proporcional ao agravo sofrido.",
    },
    {
        "level": 2,
        "q": "Quanto a liberdade de associacao, a alternativa correta e:",
        "o": ["A criacao de associacoes depende de autorizacao estatal", "E plena a liberdade de associacao para fins licitos, vedada a de carater paramilitar", "Associacoes podem ser dissolvidas por ato do prefeito", "A liberdade associativa nao alcanca entidades sindicais"],
        "a": 1,
        "hint": "A Constituicao dispensa autorizacao, mas nao tolera fins ilicitos ou carater paramilitar.",
        "ref": "Art. 5, XVII e XVIII",
        "note": "Associacoes licitas independem de autorizacao e o Estado nao pode interferir em seu funcionamento, salvo limites constitucionais.",
        "exp": "O texto constitucional protege a autonomia associativa, mas exclui fins ilicitos e estruturas paramilitares.",
    },
    {
        "level": 2,
        "q": "A liberdade de crenca e culto religioso na Constituicao implica:",
        "o": ["Apenas tolerancia passiva do Estado", "Livre exercicio dos cultos religiosos e protecao aos locais de culto e liturgias", "Financiamento obrigatorio de toda religiao pelo Estado", "Proibicao de simbolos religiosos em espacos publicos"],
        "a": 1,
        "hint": "A liberdade religiosa tem dimensao positiva e negativa.",
        "ref": "Art. 5, VI",
        "note": "O livre exercicio dos cultos religiosos e garantido, e o Estado deve proteger os locais de culto e suas liturgias.",
        "exp": "A Constituicao nao se limita a tolerar religiao; ela garante o exercicio ativo e protege os espacos de culto.",
    },
    # ─── NIVEL 3 ───────────────────────────────────────────────────────────────
    {
        "level": 3,
        "q": "No mandado de seguranca coletivo, possuem legitimidade ativa, entre outros:",
        "o": ["Apenas a Defensoria Publica e o Ministerio Publico", "Partido politico com representacao no Congresso e entidade associativa constituida ha pelo menos um ano, em defesa de seus membros", "Qualquer pessoa fisica em nome do povo", "Somente sindicatos de servidores publicos"],
        "a": 1,
        "hint": "A legitimidade coletiva tem rol constitucional especifico.",
        "ref": "Art. 5, LXX",
        "note": "A Constituicao legitima partido com representacao no Congresso, sindicato, entidade de classe e associacao nos termos constitucionais.",
        "exp": "O mandado de seguranca coletivo nao foi aberto a qualquer individuo, mas a sujeitos coletivos com representatividade definida.",
    },
    {
        "level": 3,
        "q": "A acao popular pode ser proposta por:",
        "o": ["Qualquer eleitor, na qualidade de cidadao", "Qualquer residente no territorio nacional", "Apenas o Ministerio Publico", "Apenas partido politico com representacao no Congresso"],
        "a": 0,
        "hint": "A acao popular e instrumento de cidadania ativa, nao mera legitimidade difusa aberta a todos indistintamente.",
        "ref": "Art. 5, LXXIII",
        "note": "A legitimidade exige cidadania, e nao simples residencia.",
        "exp": "A Constituicao atribui ao cidadao, e nao a qualquer pessoa, o poder de acionar a jurisdicao para combater ato lesivo ao patrimonio publico.",
    },
    {
        "level": 3,
        "q": "Quanto ao habeas corpus, e correto afirmar que:",
        "o": ["Serve para proteger patrimonio publico", "So pode ser impetrado por advogado regularmente inscrito", "Protege a liberdade de locomocao contra ilegalidade ou abuso de poder", "Exige custas processuais e deposito previo"],
        "a": 2,
        "hint": "Trata-se do remedio constitucional historicamente ligado ao ir e vir.",
        "ref": "Art. 5, LXVIII",
        "note": "O habeas corpus e gratuito e vocacionado a tutelar a liberdade de locomocao.",
        "exp": "Seu objeto e estrito: nao protege qualquer direito, mas especificamente a liberdade de locomocao ameacada ou violada.",
    },
    {
        "level": 3,
        "q": "O habeas data mostra-se adequado para:",
        "o": ["Assegurar acesso e retificacao de informacoes relativas ao impetrante constantes de registros publicos ou de carater publico", "Viabilizar direito constitucional travado por omissao legislativa", "Proteger liberdade de reuniao", "Anular ato lesivo ao meio ambiente"],
        "a": 0,
        "hint": "A tutela aqui e informacional e personalissima.",
        "ref": "Art. 5, LXXII",
        "note": "O foco do habeas data e o controle de dados pessoais em registros publicos.",
        "exp": "Nao se confunde com mandado de injuncao nem com tutela da liberdade de locomocao; seu objeto e a informacao pessoal.",
    },
    {
        "level": 3,
        "q": "O mandado de injuncao e cabivel quando a falta de norma regulamentadora torne inviavel:",
        "o": ["Apenas o exercicio do voto", "Direitos e liberdades constitucionais e prerrogativas inerentes a nacionalidade, soberania e cidadania", "Unicamente direitos patrimoniais privados", "Somente a atividade partidaria"],
        "a": 1,
        "hint": "A Constituicao delimita expressamente o campo do remedio.",
        "ref": "Art. 5, LXXI",
        "note": "A omissao normativa e o elemento central do mandado de injuncao.",
        "exp": "O instituto existe para enfrentar inercia normativa capaz de bloquear o exercicio efetivo de direitos constitucionais.",
    },
    {
        "level": 3,
        "q": "O direito de peticao aos Poderes Publicos em defesa de direitos ou contra ilegalidade ou abuso de poder e exercido:",
        "o": ["Mediante pagamento de taxa administrativa", "Independentemente do pagamento de taxas", "Apenas por advogado", "Somente perante o Poder Judiciario"],
        "a": 1,
        "hint": "A Constituicao trata essa garantia como franqueada ao administrado sem custo.",
        "ref": "Art. 5, XXXIV, a",
        "note": "O direito de peticao nao se condiciona ao recolhimento de taxas.",
        "exp": "A regra busca impedir barreiras economicas ao acesso do individuo aos Poderes Publicos para defesa de direitos.",
    },
    {
        "level": 3,
        "q": "Na acao popular, salvo comprovada ma-fe, o autor fica isento de:",
        "o": ["Custas judiciais e onus da sucumbencia", "Qualquer comparecimento processual", "Prova documental minima", "Capacidade processual"],
        "a": 0,
        "hint": "A Constituicao buscou incentivar a fiscalizacao cidada sem risco economico excessivo.",
        "ref": "Art. 5, LXXIII",
        "note": "A isencao e afastada em caso de ma-fe.",
        "exp": "A acao popular foi desenhada para permitir controle civico do patrimonio publico e da moralidade sem desestimular o cidadao por receio financeiro.",
    },
    # ─── NIVEL 4 ───────────────────────────────────────────────────────────────
    {
        "level": 4,
        "q": "A respeito da saude no texto constitucional, assinale a alternativa correta:",
        "o": ["A saude e servico facultativo do Estado", "A saude e direito de todos e dever do Estado, garantida mediante politicas sociais e economicas que visem a reducao do risco de doenca e ao acesso universal e igualitario", "A saude e direito apenas de contribuintes da seguridade social", "A saude publica depende de autorizacao legislativa anual para existir"],
        "a": 1,
        "hint": "A Constituicao vincula saude, risco e acesso universal.",
        "ref": "Art. 196",
        "note": "O direito a saude tem densidade normativa propria e nao e mera diretriz politica vazia.",
        "exp": "O texto constitucional define a saude como direito fundamental social dotado de exigibilidade e vinculado a acesso universal e igualitario.",
    },
    {
        "level": 4,
        "q": "Entre os direitos dos trabalhadores urbanos e rurais, a irredutibilidade do salario admite excecao:",
        "o": ["Por ato unilateral do empregador em crise financeira", "Por convencao ou acordo coletivo", "Por decreto do Poder Executivo", "Por regulamento interno da empresa"],
        "a": 1,
        "hint": "A flexibilizacao depende de negociacao coletiva constitucionalmente reconhecida.",
        "ref": "Art. 7, VI",
        "note": "A irredutibilidade salarial nao e absoluta, mas a excecao tem forma constitucionalmente delimitada.",
        "exp": "A Constituicao admite reducao salarial apenas dentro de arranjo coletivo, afastando imposicoes unilaterais do empregador ou do Estado.",
    },
    {
        "level": 4,
        "q": "Qual opcao corresponde a direito social expressamente previsto no Art. 6 apos evolucao do texto constitucional?",
        "o": ["Transporte", "Protecao cambial", "Intervencao administrativa", "Resgate bancario"],
        "a": 0,
        "hint": "Esse direito foi acrescido ao rol por emenda constitucional.",
        "ref": "Art. 6",
        "note": "O transporte integra o rol formal dos direitos sociais.",
        "exp": "O Art. 6 sofreu ampliacoes ao longo do tempo, e o transporte passou a ser expressamente reconhecido como direito social.",
    },
    {
        "level": 4,
        "q": "Constitui direito dos trabalhadores urbanos e rurais:",
        "o": ["Participacao obrigatoria nos lucros em qualquer percentual fixado por lei", "Fundo de garantia do tempo de servico", "Dispensa livre de descanso semanal remunerado", "Supressao do adicional noturno por contrato individual"],
        "a": 1,
        "hint": "O direito esta literalmente no Art. 7.",
        "ref": "Art. 7, III",
        "note": "O FGTS integra o rol de garantias constitucionais do trabalho.",
        "exp": "A Constituicao incorpora instrumentos de protecao social do trabalho, entre eles o FGTS.",
    },
    {
        "level": 4,
        "q": "A educacao, conforme a Constituicao, sera promovida e incentivada com a colaboracao da sociedade, visando:",
        "o": ["Apenas a capacitacao para o mercado financeiro", "Somente a alfabetizacao funcional", "O pleno desenvolvimento da pessoa, seu preparo para o exercicio da cidadania e sua qualificacao para o trabalho", "Exclusivamente a formacao tecnico-profissionalizante"],
        "a": 2,
        "hint": "A finalidade constitucional da educacao e ampla e formativa.",
        "ref": "Art. 205",
        "note": "Educacao e desenvolvimento humano, cidadania e trabalho aparecem articulados no texto constitucional.",
        "exp": "A Constituicao nao restringe a educacao a treinamento tecnico; ela a entende como instrumento de emancipacao e cidadania.",
    },
    {
        "level": 4,
        "q": "O seguro-desemprego, em caso de desemprego involuntario, figura no texto constitucional como:",
        "o": ["Favor administrativo eventual", "Direito dos trabalhadores urbanos e rurais", "Beneficio exclusivo de servidor estatutario", "Prestacao civil sem relevancia constitucional"],
        "a": 1,
        "hint": "A Constituicao trata a perda involuntaria do emprego como risco social merecedor de protecao.",
        "ref": "Art. 7, II",
        "note": "O seguro-desemprego e garantia constitucional do trabalhador.",
        "exp": "A previsao constitucional integra a rede minima de protecao contra vulnerabilidades associadas ao trabalho.",
    },
    {
        "level": 4,
        "q": "A protecao ao trabalho noturno na Constituicao se expressa, entre outros pontos, por:",
        "o": ["Remuneracao do trabalho noturno superior a do diurno", "Livre supressao de adicional por contrato individual", "Equiparacao obrigatoria entre noturno e diurno sem adicional", "Proibicao absoluta de trabalho noturno"],
        "a": 0,
        "hint": "A resposta esta no rol do Art. 7.",
        "ref": "Art. 7, IX",
        "note": "A Constituicao assegura remuneracao do trabalho noturno superior a do diurno.",
        "exp": "O adicional noturno traduz reconhecimento constitucional do maior desgaste social e biologico associado ao labor noturno.",
    },
    # ─── NIVEL 5 ───────────────────────────────────────────────────────────────
    {
        "level": 5,
        "q": "Uma autoridade municipal exige licenca previa para passeata pacifica, sem armas, em praca publica, ainda que os organizadores tenham apresentado aviso previo. A exigencia e:",
        "o": ["Constitucional, porque toda reuniao publica depende de autorizacao", "Inconstitucional, porque a liberdade de reuniao exige previo aviso, nao licenca", "Constitucional apenas se o tema da manifestacao for politico", "Constitucional apenas se a praca for bem publico municipal"],
        "a": 1,
        "hint": "O aviso organiza o espaco publico; a licenca converte liberdade em permissao estatal.",
        "ref": "Art. 5, XVI",
        "note": "A Constituicao exige previo aviso, nao autorizacao.",
        "exp": "Transformar reuniao pacifica em atividade dependente de licenca esvazia uma liberdade publica expressamente protegida.",
    },
    {
        "level": 5,
        "q": "Com ordem judicial valida, policiais ingressam as 23h na residencia de investigado apenas para cumprir busca domiciliar, sem flagrante, sem desastre e sem pedido de socorro. A medida e:",
        "o": ["Constitucional, porque a ordem judicial afasta qualquer limite horario", "Inconstitucional, porque a ordem judicial, por si so, legitima ingresso apenas durante o dia", "Constitucional, porque toda busca criminal dispensa as restricoes do Art. 5", "Constitucional, desde que haja investigacao de crime hediondo"],
        "a": 1,
        "hint": "A ordem judicial nao e cheque em branco para ingresso noturno.",
        "ref": "Art. 5, XI",
        "note": "Sem outra excecao constitucional, a ordem judicial se cumpre durante o dia.",
        "exp": "A garantia domiciliar estabelece limite expresso para o cumprimento de ordem judicial, preservando a intimidade domiciliar noturna.",
    },
    {
        "level": 5,
        "q": "Brasileiro naturalizado e acusado de comprovado envolvimento com trafico ilicito de entorpecentes apos a naturalizacao. Diante do texto constitucional, a extradicao:",
        "o": ["E vedada em qualquer hipotese apos a naturalizacao", "E possivel, porque a Constituicao admite extradicao do naturalizado por comprovado envolvimento com trafico ilicito de entorpecentes", "So seria possivel se o crime fosse politico", "Depende de previa cassacao da naturalizacao pelo Executivo"],
        "a": 1,
        "hint": "A regra do naturalizado tem duas hipoteses constitucionais especificas.",
        "ref": "Art. 5, LI",
        "note": "O trafico ilicito de entorpecentes aparece expressamente como excecao constitucional.",
        "exp": "O texto constitucional trata o naturalizado de forma distinta do nato e preve excecao expressa para trafico ilicito de entorpecentes.",
    },
    {
        "level": 5,
        "q": "Um servidor necessita de certidao em reparticao publica para defender direito proprio em processo administrativo. O orgao condiciona a emissao ao pagamento de taxa. A conduta do orgao e:",
        "o": ["Constitucional, porque toda certidao depende de taxa", "Inconstitucional, porque a obtencao de certidoes para defesa de direitos independe do pagamento de taxas", "Constitucional, desde que a taxa seja pequena", "Constitucional, se a reparticao tiver muita demanda"],
        "a": 1,
        "hint": "A garantia esta no mesmo inciso que trata do direito de peticao.",
        "ref": "Art. 5, XXXIV, b",
        "note": "A obtencao de certidoes em reparticoes publicas para defesa de direitos independe de taxas.",
        "exp": "A Constituicao retira obstaculos economicos do acesso a certidoes necessarias para defesa de direitos.",
    },
    {
        "level": 5,
        "q": "Uma associacao regularmente constituida ha cinco anos pretende impetrar mandado de seguranca coletivo em defesa de seus associados. A legitimidade ativa e:",
        "o": ["Inexistente, porque associacao nunca pode impetrar mandado de seguranca coletivo", "Existente, desde que atue em defesa de seus membros ou associados", "Existente apenas com autorizacao judicial previa", "Existente apenas se houver representacao no Congresso Nacional"],
        "a": 1,
        "hint": "Nao confunda legitimidade de associacao com a do partido politico.",
        "ref": "Art. 5, LXX",
        "note": "Associacao legalmente constituida e em funcionamento ha pelo menos um ano possui legitimidade, na forma constitucional.",
        "exp": "A Constituicao admite que a associacao, se preencher os requisitos, atue coletivamente na defesa de seus associados.",
    },
    {
        "level": 5,
        "q": "Grupo de servidores tem direito constitucional inviabilizado ha anos porque o legislador nao editou a norma regulamentadora indispensavel. A medida constitucional mais adequada e:",
        "o": ["Habeas data", "Mandado de injuncao", "Acao popular", "Habeas corpus"],
        "a": 1,
        "hint": "O foco aqui e a omissao normativa que bloqueia direito.",
        "ref": "Art. 5, LXXI",
        "note": "O mandado de injuncao foi concebido para enfrentar a omissao regulamentadora constitucionalmente relevante.",
        "exp": "Quando a falta de norma inviabiliza direito ou liberdade constitucional, o remedio adequado e o mandado de injuncao.",
    },
    {
        "level": 5,
        "q": "Autoridade policial determina abertura generalizada de correspondencia fisica de servidores para apuracao administrativa, sem ordem judicial. A medida e:",
        "o": ["Constitucional, por se tratar de servidores publicos", "Inconstitucional, porque viola a inviolabilidade da correspondencia", "Constitucional, desde que haja sindicancia interna", "Constitucional, se a correspondencia estiver no local de trabalho"],
        "a": 1,
        "hint": "A inviolabilidade da correspondencia nao desaparece por vinculacao funcional ao Estado.",
        "ref": "Art. 5, XII",
        "note": "A protecao constitucional do sigilo de correspondencia nao cede a controles administrativos genericos.",
        "exp": "A administracao nao pode afastar, por mera conveniencia investigativa, garantia constitucional de sigilo de correspondencia.",
    },
    # ── EXTRA NIVEL 1 ──
    {
        "level": 1,
        "q": "A dignidade da pessoa humana na Constituicao de 1988 esta posicionada como:",
        "o": ["Direito subjetivo passivel de ponderacao ordinaria", "Fundamento da Republica Federativa do Brasil", "Principio administrativo restrito ao funcionalismo publico", "Norma programatica sem eficacia juridica propria"],
        "a": 1,
        "hint": "Observe onde a Constituicao posiciona esse valor: no titulo sobre os fundamentos.",
        "ref": "Art. 1, III",
        "note": "A dignidade da pessoa humana e fundamento da Republica, com densidade normativa propria.",
        "exp": "Ao ser erigida como fundamento, a dignidade deixa de ser apenas diretriz e passa a condicionar toda a ordem juridica.",
    },
    {
        "level": 1,
        "q": "A leitura contemporanea do principio da igualdade autoriza concluir que:",
        "o": ["A Constituicao so admite igualdade formal", "Tratamentos desiguais sao sempre inconstitucionais", "A igualdade pode justificar diferenciacoes normativas quando fundadas em criterio constitucionalmente legitimo", "A igualdade impede qualquer politica publica de inclusao"],
        "a": 2,
        "hint": "A igualdade material busca reduzir assimetrias injustificadas.",
        "ref": "Art. 5, caput",
        "note": "A igualdade constitucional nao se reduz a uniformidade cega.",
        "exp": "A isonomia constitucional permite diferenciacoes justificadas para promover equilibrio e impedir discriminacoes arbitrarias.",
    },
    # ── EXTRA NIVEL 2 ──
    {
        "level": 2,
        "q": "Quanto a liberdade de associacao, a alternativa correta e:",
        "o": ["A criacao de associacoes depende de autorizacao estatal", "E plena a liberdade de associacao para fins licitos, vedada a de carater paramilitar", "Associacoes podem ser dissolvidas por ato do prefeito", "A liberdade associativa nao alcanca entidades sindicais"],
        "a": 1,
        "hint": "A Constituicao dispensa autorizacao, mas nao tolera fins ilicitos ou carater paramilitar.",
        "ref": "Art. 5, XVII e XVIII",
        "note": "Associacoes licitas independem de autorizacao e o Estado nao pode interferir em seu funcionamento, salvo limites constitucionais.",
        "exp": "O texto constitucional protege a autonomia associativa, mas exclui fins ilicitos e estruturas paramilitares.",
    },
    {
        "level": 2,
        "q": "O direito de propriedade na Constituicao de 1988 esta condicionado a:",
        "o": ["Uso exclusivo do titular, sem restricoes", "Atendimento de sua funcao social", "Autorizacao anual do Municipio", "Registro obrigatorio em cartorio para todos os bens"],
        "a": 1,
        "hint": "A Constituicao nao reconhece propriedade como direito absoluto e desvinculado de responsabilidade social.",
        "ref": "Art. 5, XXIII",
        "note": "A propriedade atendera sua funcao social.",
        "exp": "A funcao social e condicao intrinseca do exercicio do direito de propriedade, nao mera restricao externa.",
    },
    # ── EXTRA NIVEL 3 ──
    {
        "level": 3,
        "q": "Na acao popular, salvo comprovada ma-fe, o autor fica isento de:",
        "o": ["Custas judiciais e onus da sucumbencia", "Qualquer comparecimento processual", "Prova documental minima", "Capacidade processual"],
        "a": 0,
        "hint": "A Constituicao buscou incentivar a fiscalizacao cidada sem risco economico excessivo.",
        "ref": "Art. 5, LXXIII",
        "note": "A isencao e afastada em caso de ma-fe.",
        "exp": "A acao popular foi desenhada para permitir controle civico do patrimonio publico e da moralidade sem desestimular o cidadao por receio financeiro.",
    },
    {
        "level": 3,
        "q": "O mandado de seguranca individual protege direito liquido e certo nao amparado por habeas corpus ou habeas data, quando o responsavel pela ilegalidade ou abuso e:",
        "o": ["Qualquer particular com poder economico relevante", "Autoridade publica ou agente de pessoa juridica no exercicio de atribuicoes do Poder Publico", "Unicamente o Presidente da Republica", "Apenas o Ministerio Publico Federal"],
        "a": 1,
        "hint": "O polo passivo do mandado de seguranca tem definicao constitucional funcional.",
        "ref": "Art. 5, LXIX",
        "note": "O mandado de seguranca protege contra ato de autoridade publica ou de agente em exercicio de funcao publica.",
        "exp": "O conceito constitucional de autoridade coatora e funcional, nao organico, alcancando agentes privados quando exercem delegacao publica.",
    },
    # ── EXTRA NIVEL 4 ──
    {
        "level": 4,
        "q": "A assistencia social na Constituicao sera prestada a quem dela necessitar:",
        "o": ["Apenas mediante contribuicao previa ao sistema", "Independentemente de contribuicao a seguridade social", "Somente a trabalhadores formalmente registrados", "Mediante comprovacao de renda minima por tres anos"],
        "a": 1,
        "hint": "A assistencia social difere da previdencia exatamente neste ponto.",
        "ref": "Art. 203",
        "note": "A assistencia social independe de contribuicao previa.",
        "exp": "A Constituicao distingue assistencia social de previdencia: aquela nao exige contribuicao; esta sim.",
    },
    # ── EXTRA NIVEL 5 ──
    {
        "level": 5,
        "q": "Lei municipal proibe reuniao em praca historica da cidade nos fins de semana, alegando preservacao do patrimonio. Considerando o Art. 5, XVI, essa restricao e:",
        "o": ["Plenamente constitucional, pois patrimonio historico justifica qualquer restricao", "Inconstitucional, pois a Constituicao nao permite restricoes locais a liberdade de reuniao", "Potencialmente inconstitucional se a restricao generalizada anular o nucleo essencial da liberdade de reuniao", "Constitucional apenas se aprovada por referendum popular"],
        "a": 2,
        "hint": "A colisao entre liberdade de reuniao e preservacao do patrimonio exige proporcionalidade.",
        "ref": "Art. 5, XVI e Art. 216",
        "note": "Restricoes a direitos fundamentais devem ser proporcionais e nao podem esvaziar o nucleo essencial da garantia.",
        "exp": "A analise constitucional exige ponderacao: restricoes generalizadas que inviabilizam o exercicio da liberdade sao inconstitucionais, ainda que o fim seja legitimo.",
    },

]

MANIFEST = {
    "name": "Arena Constitucional",
    "short_name": "A3ILPB",
    "description": "Quiz juridico competitivo sobre direitos fundamentais da Constituicao de 1988.",
    "start_url": "/",
    "scope": "/",
    "display": "standalone",
    "background_color": "#060606",
    "theme_color": "#ff1744",
    "icons": [{"src": "/icon.svg", "sizes": "512x512", "type": "image/svg+xml", "purpose": "any maskable"}],
}

ICON_SVG = """<svg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 512 512'>
<defs><linearGradient id='bg' x1='0' y1='0' x2='1' y2='1'><stop offset='0%' stop-color='#040404'/><stop offset='100%' stop-color='#1a0509'/></linearGradient></defs>
<rect width='512' height='512' rx='112' fill='url(#bg)'/>
<rect x='44' y='44' width='424' height='424' rx='96' fill='none' stroke='#ff1744' stroke-width='18'/>
<text x='256' y='210' text-anchor='middle' font-size='110' font-family='Georgia,serif' fill='#ffffff'>A3</text>
<text x='256' y='316' text-anchor='middle' font-size='78' font-family='Trebuchet MS,sans-serif' font-weight='700' fill='#ff1744'>CF88</text>
</svg>"""

SERVICE_WORKER = """const CACHE_NAME='a3ilpb-pwa-v3';
const APP_SHELL=['/','/manifest.webmanifest','/icon.svg'];
self.addEventListener('install',e=>{e.waitUntil(caches.open(CACHE_NAME).then(c=>c.addAll(APP_SHELL)).then(()=>self.skipWaiting()));});
self.addEventListener('activate',e=>{e.waitUntil(caches.keys().then(ks=>Promise.all(ks.filter(k=>k!==CACHE_NAME).map(k=>caches.delete(k)))).then(()=>self.clients.claim()));});
self.addEventListener('fetch',e=>{const r=e.request;if(r.method!=='GET')return;const u=new URL(r.url);if(u.pathname.startsWith('/api/')){e.respondWith(fetch(r,{cache:'no-store'}));return;}e.respondWith(caches.match(r).then(c=>{if(c)return c;return fetch(r).then(n=>{if(n.ok&&u.origin===location.origin){const cp=n.clone();caches.open(CACHE_NAME).then(ca=>ca.put(r,cp));}return n;}).catch(()=>caches.match('/'));}));});"""

HTML = r"""<!DOCTYPE html>
<html lang='pt-BR'>
<head>
<meta charset='utf-8'>
<meta name='viewport' content='width=device-width,initial-scale=1'>
<meta name='theme-color' content='#ff1744'>
<meta name='apple-mobile-web-app-capable' content='yes'>
<link rel='manifest' href='/manifest.webmanifest'>
<link rel='icon' href='/icon.svg' type='image/svg+xml'>
<title>__TITLE__</title>
<style>
:root{
  --bg:#050505;--bg2:#0d0d0f;--card:#101012;--text:#f0f0f4;--muted:#9090a0;
  --red:#ff1744;--rs:rgba(255,23,68,.13);--rl:rgba(255,23,68,.55);
  --green:#00d58e;--yellow:#ffd166;--r:20px;
  --sh:0 0 0 1px rgba(255,23,68,.22),0 0 28px rgba(255,23,68,.14);
}
*{box-sizing:border-box;margin:0;padding:0}
html{scroll-behavior:smooth}
body{
  color:var(--text);font-family:'Trebuchet MS','Segoe UI',sans-serif;min-height:100vh;
  background:radial-gradient(circle at 10% 5%,rgba(255,23,68,.18),transparent 28%),
             radial-gradient(circle at 90% 90%,rgba(255,23,68,.12),transparent 28%),
             linear-gradient(180deg,#040404,#080809 50%,#040404);
}
.page{width:min(1200px,calc(100% - 20px));margin:0 auto;padding:16px 0 40px}
/* cards */
.box{border:1px solid var(--rl);border-radius:var(--r);box-shadow:var(--sh);
     background:linear-gradient(160deg,rgba(16,16,20,.97),rgba(10,10,12,.97))}
/* hero */
.hero{padding:28px;position:relative;overflow:hidden}
.hero::after{content:'';position:absolute;right:-60px;top:-60px;width:200px;height:200px;border-radius:50%;
  background:radial-gradient(circle,rgba(255,23,68,.3),transparent 65%);filter:blur(20px);pointer-events:none}
.eyebrow{display:inline-flex;align-items:center;gap:6px;padding:7px 14px;border-radius:999px;
  background:var(--rs);border:1px solid var(--rl);font-size:.78rem;font-weight:800;
  text-transform:uppercase;letter-spacing:.1em;color:#ffccd4}
.hero h1{font-family:Georgia,serif;font-size:clamp(2rem,5vw,3.8rem);line-height:1.04;margin:14px 0 10px;
  background:linear-gradient(135deg,#fff 40%,#ff6b7d);-webkit-background-clip:text;-webkit-text-fill-color:transparent}
.hero p{color:#ccccd8;line-height:1.7;max-width:820px}
.hero-stats{display:grid;grid-template-columns:repeat(auto-fit,minmax(150px,1fr));gap:10px;margin-top:18px}
.hero-stat{padding:14px;border-radius:16px;background:rgba(255,23,68,.07);border:1px solid rgba(255,23,68,.2)}
.hero-stat strong{display:block;font-size:1.5rem;color:#fff}
.hero-stat span{font-size:.82rem;color:var(--muted)}
/* layout */
.layout{display:grid;grid-template-columns:1.5fr .9fr;gap:16px;margin-top:16px}
.panel{padding:18px}
.panel h2{font-family:Georgia,serif;font-size:1.3rem;margin-bottom:12px;color:#fff}
/* chips */
.chip,.pill{
  display:inline-flex;align-items:center;padding:5px 10px;border-radius:999px;
  background:var(--rs);border:1px solid rgba(255,23,68,.32);
  color:#ffd7de;font-size:.78rem;font-weight:800;text-transform:uppercase;letter-spacing:.06em
}
/* levels */
.levels{display:grid;grid-template-columns:repeat(auto-fit,minmax(170px,1fr));gap:10px;margin-top:12px}
.level-card{padding:14px;border-radius:16px;background:rgba(255,23,68,.06);border:1px solid rgba(255,23,68,.18)}
.level-card h3{font-size:.95rem;color:#fff;margin:8px 0 6px}
.level-card p{font-size:.82rem;color:var(--muted);line-height:1.55}
/* buttons */
.btn{
  display:inline-flex;align-items:center;justify-content:center;gap:8px;
  border:1px solid var(--rl);border-radius:14px;padding:13px 18px;font-size:.95rem;font-weight:800;
  cursor:pointer;transition:transform .12s,box-shadow .12s,opacity .12s;background:#111115;color:var(--text)
}
.btn:hover:not(:disabled){transform:translateY(-2px);box-shadow:0 0 0 1px rgba(255,23,68,.4),0 0 22px rgba(255,23,68,.2)}
.btn:disabled{opacity:.45;cursor:not-allowed;transform:none;box-shadow:none}
.btn.primary{background:linear-gradient(135deg,#ff1744,#a40026);color:#fff;border-color:#ff1744}
.btn.secondary{background:rgba(255,23,68,.1);color:#ffdbe2;border-color:rgba(255,23,68,.35)}
.btn.ghost{background:rgba(255,255,255,.04);border-color:rgba(255,255,255,.12);color:var(--muted)}
/* actions row */
.actions{display:flex;flex-wrap:wrap;gap:10px;margin-top:14px}
/* hud */
.hud{display:grid;grid-template-columns:repeat(auto-fit,minmax(110px,1fr));gap:10px;margin-bottom:12px}
.hud-box{padding:12px;border-radius:14px;background:rgba(255,23,68,.06);border:1px solid rgba(255,23,68,.18)}
.lbl{font-size:.72rem;color:var(--muted);text-transform:uppercase;letter-spacing:.08em}
.val{font-size:1.4rem;font-weight:900;color:#fff;margin-top:4px}
/* progress */
.prog-wrap{height:10px;border-radius:999px;background:rgba(255,255,255,.06);overflow:hidden;margin:0 0 14px}
.prog-bar{height:100%;width:0;background:linear-gradient(90deg,#ff1744,#ff6b7d);transition:width .3s ease}
/* question card */
.qcard{padding:20px;margin-bottom:12px}
.qtop{display:flex;justify-content:space-between;align-items:center;flex-wrap:wrap;gap:8px;margin-bottom:6px}
.qnav{display:flex;justify-content:flex-end;margin-bottom:12px;position:sticky;top:8px;z-index:10}
.qcard h2{font-family:Georgia,serif;font-size:clamp(1.25rem,2.5vw,1.9rem);line-height:1.25;margin:12px 0 16px;color:#fff}
/* options */
.options{display:grid;gap:10px}
.option{
  width:100%;text-align:left;padding:14px 16px;border-radius:14px;cursor:pointer;font-size:.96rem;font-weight:700;
  background:linear-gradient(160deg,#141418,#0f0f12);color:var(--text);
  border:1px solid var(--rl);transition:transform .1s,box-shadow .1s
}
.option:hover:not(:disabled){transform:translateX(3px);box-shadow:0 0 0 1px rgba(255,23,68,.4)}
.option b{
  display:inline-flex;align-items:center;justify-content:center;
  width:32px;height:32px;border-radius:50%;margin-right:10px;
  background:rgba(255,23,68,.12);border:1px solid rgba(255,23,68,.32);color:#ffccd4;font-size:.85rem
}
.option.ok{background:rgba(0,213,142,.1);border-color:rgba(0,213,142,.5);box-shadow:0 0 0 1px rgba(0,213,142,.25),0 0 16px rgba(0,213,142,.15)}
.option.no{background:rgba(255,23,68,.14);border-color:rgba(255,23,68,.6)}
.option.cut{opacity:.22;pointer-events:none;filter:grayscale(1)}
/* help */
.help-grid{display:grid;grid-template-columns:repeat(auto-fit,minmax(160px,1fr));gap:10px;margin-top:12px}
.help-card{padding:12px;border-radius:16px;border:1px solid rgba(255,23,68,.18);background:rgba(255,23,68,.04)}
.help-card small{display:block;font-size:.78rem;color:var(--muted);margin-top:6px}
/* info / feedback */
.info{margin-top:12px;padding:14px;border-radius:14px;background:rgba(255,23,68,.07);border:1px solid rgba(255,23,68,.24);color:#dddde6;line-height:1.6}
.feedback{margin-top:12px;padding:18px;border-radius:16px;border:1px solid rgba(255,23,68,.28);
  background:linear-gradient(160deg,rgba(20,12,14,.97),rgba(12,12,15,.97))}
.feedback h3{font-size:1.1rem;color:#fff;margin-bottom:8px}
.feedback p{color:#c0c0cc;line-height:1.65;margin-top:6px}
/* aside stack */
.stack{display:grid;gap:16px;align-content:start}
/* ranking */
.rank-hdr{display:flex;justify-content:space-between;align-items:center;flex-wrap:wrap;gap:8px;margin-bottom:12px}
.ranking{display:grid;gap:8px}
.rank-item{padding:12px;border-radius:14px;background:rgba(255,23,68,.06);border:1px solid rgba(255,23,68,.18)}
.rank-item strong{color:#fff;font-size:.95rem}
.rank-item .meta{display:block;font-size:.82rem;color:#ffb0c0;margin-top:4px}
.rank-item .sub{display:block;font-size:.78rem;color:var(--muted);margin-top:2px}
/* medals */
.medal-list{display:grid;gap:8px}
.medal{padding:12px;border-radius:14px;background:rgba(255,215,0,.06);border:1px solid rgba(255,215,0,.22)}
.medal strong{color:#ffd700;font-size:.92rem}
.medal span{display:block;font-size:.8rem;color:var(--muted);margin-top:3px}
/* result */
.result-card{padding:20px}
.result-card h2{font-family:Georgia,serif;font-size:1.5rem;color:#fff}
.big-score{font-size:clamp(2.5rem,7vw,4rem);font-weight:900;color:#fff;margin:10px 0 8px;
  background:linear-gradient(135deg,#fff,#ff6b7d);-webkit-background-clip:text;-webkit-text-fill-color:transparent}
.result-card p{color:#b0b0c0;line-height:1.65}
.save-row{display:flex;gap:10px;flex-wrap:wrap;margin-top:16px}
.save-row input{
  flex:1 1 200px;min-width:0;border:1px solid var(--rl);border-radius:12px;
  padding:12px 14px;background:rgba(255,255,255,.03);color:var(--text);font-size:.95rem;outline:none
}
.save-row input::placeholder{color:var(--muted)}
.empty{padding:14px;border:1px dashed rgba(255,23,68,.3);border-radius:14px;color:var(--muted);font-size:.88rem}
.hidden{display:none!important}
@media(max-width:900px){.layout{grid-template-columns:1fr}}
@media(max-width:600px){
  .page{width:100%;padding:10px 8px 30px}
  .hero,.panel,.qcard,.feedback,.result-card{padding:14px}
  .save-row{flex-direction:column}
  .actions{flex-direction:column}
}
</style>
</head>
<body>
<div class='page'>

  <!-- HERO -->
  <section class='box hero'>
    <div class='eyebrow'>⚖️ Arena Constitucional — Ranking em Tempo Real</div>
    <h1>Guardiao da Constituicao</h1>
    <p>15 perguntas sorteadas aleatoriamente a cada desafio. Alternativas embaralhadas. Ranking global com desempate por menor tempo. Medals de conquista. Tema preto com vermelho neon.</p>
    <div class='hero-stats'>
      <div class='hero-stat'><strong>15</strong><span>Perguntas por desafio</span></div>
      <div class='hero-stat'><strong>Pool +35</strong><span>Questoes no banco</span></div>
      <div class='hero-stat'><strong>Live</strong><span>Ranking atualiza a cada 5s</span></div>
      <div class='hero-stat'><strong>Desempate</strong><span>Pontos + menor tempo</span></div>
    </div>
  </section>

  <div class='layout'>
    <main>

      <!-- INTRO -->
      <section class='box panel' id='intro'>
        <h2>Como funciona</h2>
        <p>Cada partida sorteia <strong>3 questoes por nivel</strong> do banco expandido. As alternativas mudam de posicao a cada questao. O ranking considera primeiro a pontuacao e depois o menor tempo total.</p>
        <div class='levels' id='levels'></div>
        <div class='actions'>
          <button class='btn primary' id='start'>▶ Iniciar desafio</button>
          <button class='btn secondary' id='reload-ranking'>↻ Atualizar ranking</button>
          <button class='btn ghost hidden' id='install-app'>📲 Instalar app</button>
        </div>
        <div class='info'><strong>Ranking online:</strong> para o ranking ser compartilhado entre todos os usuarios, o servidor Python deve estar acessivel na rede. Cada jogador que salvar seu resultado aparece para todos.</div>
      </section>

      <!-- GAME -->
      <section class='box panel hidden' id='game'>
        <div class='hud'>
          <div class='hud-box'><div class='lbl'>Pontuacao</div><div class='val' id='score'>0</div></div>
          <div class='hud-box'><div class='lbl'>Sequencia</div><div class='val' id='streak'>0</div></div>
          <div class='hud-box'><div class='lbl'>Tempo questao</div><div class='val' id='timer'>--</div></div>
          <div class='hud-box'><div class='lbl'>Tempo total</div><div class='val' id='elapsed'>00:00</div></div>
          <div class='hud-box'><div class='lbl'>Nivel</div><div class='val' id='level'>--</div></div>
        </div>
        <div class='prog-wrap'><div class='prog-bar' id='progress'></div></div>

        <!-- QUESTION CARD -->
        <div class='box qcard' id='question-anchor'>
          <div class='qnav'>
            <button class='btn primary' id='next' disabled>Proxima pergunta ▶</button>
          </div>
          <div class='qtop'>
            <span class='pill' id='counter'>Pergunta 1/15</span>
            <span class='pill' id='points'>+12 pts base</span>
          </div>
          <h2 id='question'></h2>
          <div class='options' id='options'></div>
        </div>

        <!-- HELPS -->
        <div class='help-grid'>
          <div class='help-card'>
            <button class='btn secondary' id='help-cut' style='width:100%'>✂ Eliminar 2 opcoes</button>
            <small>Uso unico por partida.</small>
          </div>
          <div class='help-card'>
            <button class='btn secondary' id='help-hint' style='width:100%'>💡 Dica juridica</button>
            <small>Uso unico por partida.</small>
          </div>
          <div class='help-card'>
            <button class='btn secondary' id='help-law' style='width:100%'>📜 Base constitucional</button>
            <small>Uso unico por partida.</small>
          </div>
        </div>

        <div class='info hidden' id='assist'></div>
        <div class='feedback hidden' id='feedback'>
          <h3 id='fb-title'></h3>
          <p id='fb-text'></p>
          <p id='fb-ref'></p>
        </div>
      </section>

    </main>

    <aside class='stack'>

      <!-- RANKING -->
      <section class='box panel'>
        <div class='rank-hdr'>
          <h2>🏆 Ranking Global</h2>
          <span class='chip'>Atualiza 5s</span>
        </div>
        <div class='ranking' id='ranking'>
          <div class='empty'>Carregando ranking compartilhado...</div>
        </div>
      </section>

      <!-- MEDALS -->
      <section class='box panel'>
        <h2>🥇 Medalhas</h2>
        <div class='medal-list' id='medals'>
          <div class='empty'>Inicie uma partida para ganhar medalhas.</div>
        </div>
      </section>

      <!-- RESULT -->
      <section class='box result-card hidden' id='result'>
        <h2 id='result-title'>Resultado final</h2>
        <div class='big-score' id='result-score'>0 pts</div>
        <p id='result-text'></p>
        <div class='save-row'>
          <input id='player' maxlength='30' placeholder='Seu nome para o ranking'>
          <button class='btn primary' id='save'>Salvar</button>
        </div>
        <div class='actions' style='margin-top:10px'>
          <button class='btn secondary' id='restart'>↺ Jogar novamente</button>
        </div>
      </section>

    </aside>
  </div>
</div>

<script id='q-data' type='application/json'>__QUESTIONS__</script>
<script id='l-data' type='application/json'>__LEVELS__</script>
<script>
'use strict';
const QUESTIONS = JSON.parse(document.getElementById('q-data').textContent);
const LEVELS    = JSON.parse(document.getElementById('l-data').textContent);
const LETTERS   = ['A','B','C','D'];
const QPL       = 3;   // questions per level
const BONUS     = 5;   // streak bonus
const POLL_MS   = 5000;

let installPrompt = null;

const state = {
  deck:[], index:0, score:0, streak:0,
  timeLeft:0, timer:null, answered:false,
  currentOptions:[], startedAt:0, totalSeconds:0,
  saved:false, used:{cut:false,hint:false,law:false},
  stats:{}, rankTimer:null
};

const $  = id => document.getElementById(id);
const ui = {
  intro:$('intro'), game:$('game'), result:$('result'),
  levels:$('levels'), score:$('score'), streak:$('streak'),
  timer:$('timer'), elapsed:$('elapsed'), level:$('level'),
  progress:$('progress'), counter:$('counter'), points:$('points'),
  question:$('question'), options:$('options'), next:$('next'),
  assist:$('assist'), feedback:$('feedback'),
  fbTitle:$('fb-title'), fbText:$('fb-text'), fbRef:$('fb-ref'),
  medals:$('medals'), ranking:$('ranking'),
  resultTitle:$('result-title'), resultScore:$('result-score'), resultText:$('result-text'),
  player:$('player'), save:$('save'),
  start:$('start'), restart:$('restart'),
  reloadRank:$('reload-ranking'), install:$('install-app'),
  helpCut:$('help-cut'), helpHint:$('help-hint'), helpLaw:$('help-law'),
  anchor:$('question-anchor')
};

/* ─── utils ─────────────────────────────────────────────────────────────── */
const shuffle = arr => {
  const a = [...arr];
  for (let i = a.length-1; i > 0; i--) {
    const j = Math.floor(Math.random()*(i+1));
    [a[i],a[j]] = [a[j],a[i]];
  }
  return a;
};

const fmtTime = s => {
  s = Math.max(0, s|0);
  return String(s/60|0).padStart(2,'0') + ':' + String(s%60).padStart(2,'0');
};

const lvlMeta = id => LEVELS.find(l => l.id === id);

/* ─── deck ───────────────────────────────────────────────────────────────── */
function buildDeck() {
  let deck = [];
  LEVELS.forEach(lv => {
    const pool = shuffle(QUESTIONS.filter(q => q.level === lv.id));
    deck = deck.concat(pool.slice(0, QPL));
  });
  return deck;
}

/* ─── medals ─────────────────────────────────────────────────────────────── */
function computeMedals() {
  const tot = Object.values(state.stats).reduce((s,x)=>s+x.total,0);
  const ok  = Object.values(state.stats).reduce((s,x)=>s+x.ok,0);
  const acc = tot ? ok/tot : 0;
  const medals = [];
  if (acc >= 0.8) medals.push({name:'🎯 Precisao Constitucional', desc:'Acertou 80%+ das questoes.'});
  if (state.totalSeconds > 0 && state.totalSeconds <= 360 && state.score >= 190)
    medals.push({name:'⚡ Celeridade Juridica', desc:'Alta pontuacao com conclusao rapida.'});
  if (state.stats[3] && state.stats[3].ok === state.stats[3].total && state.stats[3].total > 0)
    medals.push({name:'⚖️ Mestre dos Remedios', desc:'Dominou os remedios constitucionais.'});
  if (state.stats[5] && state.stats[5].ok >= 2)
    medals.push({name:'🏛️ Caso Concreto', desc:'Bom desempenho nos casos praticos.'});
  if (Object.values(state.stats).some(x=>x.bestStreak >= 4))
    medals.push({name:'🔥 Sequencia Implacavel', desc:'Manteve 4+ acertos consecutivos.'});
  if (ok === tot && tot >= 15)
    medals.push({name:'👑 Perfeicao Constitucional', desc:'Gabarito perfeito!'});
  return medals;
}

function renderMedals() {
  const m = computeMedals();
  ui.medals.innerHTML = m.length
    ? m.map(x=>`<div class='medal'><strong>${x.name}</strong><span>${x.desc}</span></div>`).join('')
    : "<div class='empty'>Nenhuma medalha ainda.</div>";
}

/* ─── player title ───────────────────────────────────────────────────────── */
function title(score) {
  if (score >= 220) return 'Arquiteto Constitucional';
  if (score >= 170) return 'Guardiao da Constituicao';
  if (score >= 120) return 'Defensor dos Direitos';
  return 'Aprendiz Constitucional';
}

/* ─── hud ────────────────────────────────────────────────────────────────── */
function updateHud() {
  const q = state.deck[state.index];
  state.totalSeconds = state.startedAt ? Math.floor((Date.now()-state.startedAt)/1000) : 0;
  ui.score.textContent   = state.score;
  ui.streak.textContent  = state.streak;
  ui.timer.textContent   = state.timeLeft > 0 ? state.timeLeft+'s' : '--';
  ui.elapsed.textContent = fmtTime(state.totalSeconds);
  ui.level.textContent   = q ? 'Nv '+q.level : '--';
  const pct = state.deck.length ? (state.index/state.deck.length)*100 : 0;
  ui.progress.style.width = pct+'%';
}

/* ─── timer ──────────────────────────────────────────────────────────────── */
function startTimer(seconds) {
  clearInterval(state.timer);
  state.timeLeft = seconds;
  updateHud();
  state.timer = setInterval(() => {
    state.timeLeft--;
    updateHud();
    if (state.timeLeft <= 0) { clearInterval(state.timer); if (!state.answered) answer(null,true); }
  }, 1000);
}

/* ─── render question ────────────────────────────────────────────────────── */
function renderQuestion() {
  state.answered = false;
  ui.feedback.classList.add('hidden');
  ui.assist.classList.add('hidden');
  ui.next.disabled = true;

  const q  = state.deck[state.index];
  const lv = lvlMeta(q.level);

  // Shuffle options, keeping track of which is correct
  state.currentOptions = shuffle(q.o.map((text, idx) => ({text, correct: idx === q.a})));

  ui.counter.textContent  = `Pergunta ${state.index+1}/${state.deck.length}`;
  ui.points.textContent   = `+${lv.base} pts base`;
  ui.question.textContent = q.q;

  ui.options.innerHTML = state.currentOptions.map((opt, i) => `
    <button class='option' data-i='${i}'>
      <b>${LETTERS[i]}</b>${opt.text}
    </button>
  `).join('');

  ui.options.querySelectorAll('.option').forEach(btn => {
    btn.addEventListener('click', () => answer(+btn.dataset.i, false));
  });

  ui.helpCut.disabled  = state.used.cut;
  ui.helpHint.disabled = state.used.hint;
  ui.helpLaw.disabled  = state.used.law;

  startTimer(lv.time);
  updateHud();
  // Scroll to question
  setTimeout(() => ui.anchor.scrollIntoView({behavior:'smooth', block:'start'}), 60);
}

/* ─── answer ─────────────────────────────────────────────────────────────── */
function answer(sel, timedOut) {
  if (state.answered) return;
  state.answered = true;
  clearInterval(state.timer);

  const q    = state.deck[state.index];
  const lv   = lvlMeta(q.level);
  const btns = [...ui.options.querySelectorAll('.option')];
  const cor  = state.currentOptions.findIndex(o => o.correct);

  btns.forEach(b => b.disabled = true);
  btns[cor].classList.add('ok');
  if (!timedOut && sel !== null && sel !== cor) btns[sel].classList.add('no');

  state.stats[q.level].total++;
  let fbT = timedOut ? 'Tempo esgotado' : 'Resposta incorreta';
  let fbB = q.exp;

  if (!timedOut && sel === cor) {
    state.stats[q.level].ok++;
    state.streak++;
    state.stats[q.level].bestStreak = Math.max(state.stats[q.level].bestStreak, state.streak);
    const gain = lv.base + (state.streak >= 2 ? BONUS : 0);
    state.score += gain;
    fbT = 'Resposta correta ✓';
    fbB = `${q.exp} Ganho: +${gain} pontos.`;
  } else {
    state.streak = 0;
    if (timedOut) fbB = `${q.exp} Tempo encerrado antes da resposta.`;
  }

  ui.fbTitle.textContent = fbT;
  ui.fbText.textContent  = fbB;
  ui.fbRef.textContent   = `Base: ${q.ref}. ${q.note}`;
  ui.feedback.classList.remove('hidden');
  ui.next.disabled = false;
  renderMedals();
  updateHud();
}

/* ─── next question ──────────────────────────────────────────────────────── */
function nextQuestion() {
  state.index++;
  if (state.index >= state.deck.length) { finish(); return; }
  renderQuestion();
}

/* ─── finish ─────────────────────────────────────────────────────────────── */
function finish() {
  clearInterval(state.timer);
  state.totalSeconds = Math.floor((Date.now()-state.startedAt)/1000);
  ui.game.classList.add('hidden');
  ui.result.classList.remove('hidden');
  ui.progress.style.width = '100%';
  renderMedals();

  const ok = Object.values(state.stats).reduce((s,x)=>s+x.ok,0);
  ui.resultTitle.textContent = title(state.score);
  ui.resultScore.textContent = `${state.score} pts`;
  ui.resultText.textContent  = `Acertou ${ok} de ${state.deck.length} questoes em ${fmtTime(state.totalSeconds)}. `
    + `Ranking: maior pontuacao vence; empate desfeito pelo menor tempo.`;
  ui.save.disabled     = false;
  ui.save.textContent  = 'Salvar no ranking';
  setTimeout(() => ui.result.scrollIntoView({behavior:'smooth', block:'start'}), 80);
}

/* ─── helpers ────────────────────────────────────────────────────────────── */
function showAssist(txt) { ui.assist.textContent = txt; ui.assist.classList.remove('hidden'); }

function useCut() {
  if (state.used.cut || state.answered) return;
  const wrong = [...ui.options.querySelectorAll('.option')]
    .filter(b => !state.currentOptions[+b.dataset.i].correct);
  shuffle(wrong).slice(0,2).forEach(b => b.classList.add('cut'));
  state.used.cut = true; ui.helpCut.disabled = true;
  showAssist('Duas opcoes incorretas foram removidas.');
}

function useHint() {
  if (state.used.hint || state.answered) return;
  state.used.hint = true; ui.helpHint.disabled = true;
  showAssist('Dica: ' + state.deck[state.index].hint);
}

function useLaw() {
  if (state.used.law || state.answered) return;
  const q = state.deck[state.index];
  state.used.law = true; ui.helpLaw.disabled = true;
  showAssist(`Base: ${q.ref}. ${q.note}`);
}

/* ─── ranking ────────────────────────────────────────────────────────────── */
function rankSort(list) {
  return [...list].sort((a,b)=>{
    if (b.score !== a.score) return b.score - a.score;
    return a.completion_seconds - b.completion_seconds;
  });
}

function renderRanking(list) {
  if (!Array.isArray(list) || !list.length) {
    ui.ranking.innerHTML = "<div class='empty'>Nenhum resultado ainda.</div>"; return;
  }
  ui.ranking.innerHTML = rankSort(list).slice(0,12).map((e,i)=>`
    <div class='rank-item'>
      <strong>${i+1}. ${e.name} — ${e.score} pts</strong>
      <span class='meta'>⏱ ${fmtTime(e.completion_seconds)} | ✓ ${e.correct_answers}/${e.total_questions}</span>
      <span class='sub'>${e.title}${e.medals&&e.medals.length?' | '+e.medals.join(', '):''}</span>
      <span class='sub'>${e.saved_at}</span>
    </div>
  `).join('');
}

async function loadRanking() {
  try {
    const r = await fetch('/api/ranking?t='+Date.now(), {cache:'no-store'});
    if (!r.ok) throw new Error();
    renderRanking(await r.json());
  } catch {
    ui.ranking.innerHTML = "<div class='empty'>Ranking indisponivel no momento.</div>";
  }
}

function startPoll() {
  if (state.rankTimer) clearInterval(state.rankTimer);
  state.rankTimer = setInterval(()=>{ if (!document.hidden) loadRanking(); }, POLL_MS);
}

async function saveRanking() {
  if (state.saved) return;
  const name = ui.player.value.trim();
  if (!name) { ui.player.focus(); return; }

  const ok = Object.values(state.stats).reduce((s,x)=>s+x.ok,0);
  const payload = {
    name, score: state.score,
    title: title(state.score),
    medals: computeMedals().map(m=>m.name),
    completion_seconds: state.totalSeconds,
    correct_answers: ok,
    total_questions: state.deck.length
  };

  ui.save.disabled = true; ui.save.textContent = 'Salvando...';
  try {
    const r = await fetch('/api/ranking', {
      method:'POST', headers:{'Content-Type':'application/json'},
      body: JSON.stringify(payload)
    });
    if (!r.ok) throw new Error();
    state.saved = true; ui.save.textContent = '✓ Salvo!';
    renderRanking(await r.json());
  } catch {
    ui.save.disabled = false; ui.save.textContent = 'Falha — tente novamente';
  }
}

/* ─── reset & start ──────────────────────────────────────────────────────── */
function reset() {
  clearInterval(state.timer);
  state.deck = buildDeck(); state.index = 0; state.score = 0; state.streak = 0;
  state.timeLeft = 0; state.answered = false; state.currentOptions = [];
  state.startedAt = Date.now(); state.totalSeconds = 0;
  state.saved = false; state.used = {cut:false,hint:false,law:false}; state.stats = {};
  LEVELS.forEach(lv => state.stats[lv.id] = {total:0, ok:0, bestStreak:0});
  ui.player.value = '';
  ui.feedback.classList.add('hidden'); ui.assist.classList.add('hidden');
  ui.next.disabled = true;
  renderMedals(); updateHud();
}

function startGame() {
  reset();
  ui.intro.classList.add('hidden'); ui.result.classList.add('hidden');
  ui.game.classList.remove('hidden');
  renderQuestion();
  setTimeout(()=>ui.game.scrollIntoView({behavior:'smooth',block:'start'}),50);
}

/* ─── levels display ─────────────────────────────────────────────────────── */
function renderLevels() {
  ui.levels.innerHTML = LEVELS.map(lv=>`
    <div class='level-card'>
      <span class='chip'>Nivel ${lv.id}</span>
      <h3>${lv.name}</h3>
      <p>${QPL} questoes sorteadas<br>${lv.base} pts base por acerto<br>${lv.time}s por questao</p>
    </div>
  `).join('');
}

/* ─── PWA ────────────────────────────────────────────────────────────────── */
function setupPWA() {
  if ('serviceWorker' in navigator)
    navigator.serviceWorker.register('/service-worker.js').catch(()=>{});
  window.addEventListener('beforeinstallprompt', e => {
    e.preventDefault(); installPrompt = e; ui.install.classList.remove('hidden');
  });
  window.addEventListener('appinstalled', () => { installPrompt=null; ui.install.classList.add('hidden'); });
}

/* ─── events ─────────────────────────────────────────────────────────────── */
ui.start.addEventListener('click', startGame);
ui.restart.addEventListener('click', startGame);
ui.next.addEventListener('click', nextQuestion);
ui.reloadRank.addEventListener('click', loadRanking);
ui.save.addEventListener('click', saveRanking);
ui.helpCut.addEventListener('click', useCut);
ui.helpHint.addEventListener('click', useHint);
ui.helpLaw.addEventListener('click', useLaw);
ui.install.addEventListener('click', async () => {
  if (!installPrompt) return;
  installPrompt.prompt();
  await installPrompt.userChoice;
  installPrompt = null; ui.install.classList.add('hidden');
});

/* ─── init ───────────────────────────────────────────────────────────────── */
renderLevels();
setupPWA();
loadRanking();
startPoll();
</script>
</body>
</html>"""


# ─── backend helpers ──────────────────────────────────────────────────────────

def clean_entry(item: dict) -> dict:
    return {
        "name": str(item.get("name", "Anonimo"))[:30],
        "score": max(int(item.get("score", 0)), 0),
        "title": str(item.get("title", "Participante"))[:80],
        "medals": [str(m)[:60] for m in item.get("medals", [])][:6],
        "completion_seconds": max(int(item.get("completion_seconds", 0)), 0),
        "correct_answers": max(int(item.get("correct_answers", 0)), 0),
        "total_questions": max(int(item.get("total_questions", 15)), 1),
        "saved_at": str(item.get("saved_at", ""))[:32],
        "created_at": str(item.get("created_at", ""))[:40],
    }


def sort_ranking(entries: list) -> list:
    return sorted(
        entries,
        key=lambda x: (
            -x["score"],
            x["completion_seconds"],
            x.get("created_at", ""),
            x["name"].lower(),
        ),
    )


def load_ranking() -> list:
    if not RANKING_FILE.exists():
        return []
    try:
        raw = json.loads(RANKING_FILE.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError):
        return []
    if not isinstance(raw, list):
        return []
    return sort_ranking([clean_entry(x) for x in raw if isinstance(x, dict)])[:RANKING_LIMIT]


def save_ranking(entry: dict) -> list:
    with LOCK:
        ranking = load_ranking()
        ranking.append(clean_entry(entry))
        ranking = sort_ranking(ranking)[:RANKING_LIMIT]
        RANKING_FILE.write_text(
            json.dumps(ranking, ensure_ascii=False, indent=2), encoding="utf-8"
        )
        return ranking


def render_html() -> bytes:
    html = HTML.replace("__TITLE__", TITLE)
    html = html.replace("__QUESTIONS__", json.dumps(QUESTIONS, ensure_ascii=False))
    html = html.replace("__LEVELS__", json.dumps(LEVELS, ensure_ascii=False))
    return html.encode("utf-8")


# ─── HTTP handler ──────────────────────────────────────────────────────────────

class QuizHandler(BaseHTTPRequestHandler):
    def send_bytes(self, body: bytes, ct: str, status=HTTPStatus.OK, cc=None):
        self.send_response(status)
        self.send_header("Content-Type", ct)
        self.send_header("Content-Length", str(len(body)))
        if cc:
            self.send_header("Cache-Control", cc)
        self.end_headers()
        self.wfile.write(body)

    def send_json(self, payload, status=HTTPStatus.OK):
        body = json.dumps(payload, ensure_ascii=False).encode("utf-8")
        self.send_bytes(body, "application/json; charset=utf-8", status,
                        "no-store, no-cache, must-revalidate")

    def do_GET(self):
        p = self.path.split("?")[0]
        if p in {"/", "/index.html"}:
            self.send_bytes(render_html(), "text/html; charset=utf-8")
        elif p == "/manifest.webmanifest":
            self.send_bytes(
                json.dumps(MANIFEST, ensure_ascii=False).encode(),
                "application/manifest+json; charset=utf-8",
            )
        elif p == "/service-worker.js":
            self.send_bytes(SERVICE_WORKER.encode(), "application/javascript; charset=utf-8")
        elif p == "/icon.svg":
            self.send_bytes(ICON_SVG.encode(), "image/svg+xml; charset=utf-8")
        elif p == "/api/ranking":
            self.send_json(load_ranking())
        else:
            self.send_error(HTTPStatus.NOT_FOUND)

    def do_POST(self):
        if self.path != "/api/ranking":
            self.send_error(HTTPStatus.NOT_FOUND)
            return
        size = int(self.headers.get("Content-Length", "0"))
        try:
            payload = json.loads(self.rfile.read(size) or b"{}")
        except json.JSONDecodeError:
            self.send_error(HTTPStatus.BAD_REQUEST, "JSON invalido")
            return
        name = str(payload.get("name", "")).strip()
        if not name:
            self.send_error(HTTPStatus.BAD_REQUEST, "Nome obrigatorio")
            return
        now = datetime.now()
        entry = {
            **payload,
            "name": name[:30],
            "saved_at": now.strftime("%d/%m/%Y %H:%M"),
            "created_at": now.isoformat(timespec="seconds"),
        }
        try:
            ranking = save_ranking(entry)
        except OSError as e:
            self.send_error(HTTPStatus.INTERNAL_SERVER_ERROR, str(e))
            return
        self.send_json(ranking, HTTPStatus.CREATED)

    def log_message(self, fmt, *args):
        pass


# ─── server bootstrap ─────────────────────────────────────────────────────────

def guess_ip() -> str:
    try:
        with socket.socket(socket.AF_INET, socket.SOCK_DGRAM) as s:
            s.connect(("8.8.8.8", 80))
            return s.getsockname()[0]
    except OSError:
        return "127.0.0.1"


def parse_args():
    p = argparse.ArgumentParser(description="Arena Constitucional — servidor local.")
    p.add_argument("--host", default="127.0.0.1")
    p.add_argument("--port", type=int, default=8000)
    p.add_argument("--no-browser", action="store_true")
    return p.parse_args()


def main():
    args = parse_args()
    host, port = args.host, args.port
    local = f"http://127.0.0.1:{port}" if host in {"0.0.0.0", "::"} else f"http://{host}:{port}"
    net   = f"http://{guess_ip()}:{port}" if host in {"0.0.0.0", "::"} else local
    server = ThreadingHTTPServer((host, port), QuizHandler)
    if not args.no_browser:
        threading.Timer(0.7, lambda: webbrowser.open(local)).start()
    print(f"Arena ativa: {local}")
    if net != local:
        print(f"Rede local:  {net}")
    print("Ctrl+C para encerrar.")
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        print("\nServidor encerrado.")
    finally:
        server.server_close()


if __name__ == "__main__":
    main()
