"""Grammar tagger: decides which grammar note applies to each Spanish line and writes a one-line explanation.
Steps: node tools/gextract.js (all displayed lines) -> python3 tools/gparse.py (spaCy es_core_news_md + spacy-lookups-data) -> python3 tools/gtag.py -> python3 tools/gbuild.py (writes content/gtags.js)."""
import os
WORK = os.environ.get('GTAG_WORK', '/tmp/gtag')
import json, re, collections, sys
P = json.load(open(WORK + '/parsed.json'))

def low(s): return s.lower()
def q(w): return '«' + w + '»'
ACC = {'lo', 'la', 'los', 'las'}
DAT = {'le', 'les'}
CLIT = '(?:me|te|se|nos|os)?(?:lo|la|los|las|le|les)'
INF_CL = re.compile(r'^(.+?(?:ar|er|ir|ír))(me|te|se|nos|os)?(lo|la|los|las|le|les)?(me|te|se|nos|os)?$', re.I)
COND_IRR = ('tendr', 'pondr', 'saldr', 'vendr', 'valdr', 'podr', 'sabr', 'cabr', 'habr', 'querr', 'dir', 'har', 'satisfar')
COND_END = ('ría', 'rías', 'ríamos', 'rían', 'ríais')

def is_cond(t):
    w = low(t[0]); lem = low(t[1])
    if not re.search(r'(ía|ías|íamos|ían|íais)$', w): return False
    if 'Mood=Cnd' in t[3] and re.search(r'r(ía|ías|íamos|ían|íais)$', w): return True
    for e in ('ía', 'ías', 'íamos', 'ían'):
        if w.endswith(e):
            stem = w[:-len(e)]
            if stem == lem and lem.endswith(('ar', 'er', 'ir')): return True
            if lem.endswith('ír') and stem == lem[:-2] + 'ir': return True
            if stem.startswith(COND_IRR) and stem.endswith('r') and lem[:2] == stem[:2]: return True
    return False

def mood(t): m = re.search(r'Mood=(\w+)', t[3]); return m.group(1) if m else ''
def tense(t): m = re.search(r'Tense=(\w+)', t[3]); return m.group(1) if m else ''
def vform(t): m = re.search(r'VerbForm=(\w+)', t[3]); return m.group(1) if m else ''
def isverb(t): return t[2] in ('VERB', 'AUX')

PRET_ENDS = None

def children(toks, i): return [j for j, t in enumerate(toks) if t[5] == i and j != i]

def words(toks): return [low(t[0]) for t in toks]

TAGS = {}
LE_SEEN = set()
LE_DO = {'acompañar','ayudar','llamar','atender','esperar','invitar','visitar','conocer','entender','escuchar','convencer','engañar','seguir','ver','saludar','felicitar','molestar_','recoger','buscar_','acompañar'}
REVIEW = collections.defaultdict(list)

def add(s, nid, expl):
    L = TAGS.setdefault(s, [])
    for x in L:
        if x[0] == nid and x[1] == expl: return
    L.append([nid, expl])

# ---------- lexicons ----------
WISH = {'buscar','fijar','fijarse','encargarse','vigilar','preocuparse','ocuparse','cerciorarse','asegurarse','luchar','trabajar','abogar','querer', 'esperar', 'pedir', 'preferir', 'recomendar', 'sugerir', 'aconsejar', 'necesitar', 'dejar', 'permitir', 'prohibir', 'exigir', 'rogar', 'desear', 'insistir', 'mandar', 'ordenar', 'proponer', 'hacer', 'lograr', 'conseguir', 'evitar', 'impedir', 'encargar', 'procurar', 'cuidar', 'asegurar', 'pretender', 'suplicar', 'invitar', 'animar', 'convencer', 'obligar', 'acostumbrar', 'avisar', 'decir', 'escribir', 'repetir', 'recordar', 'urgir', 'bastar', 'convenir', 'hacer falta', 'confiar', 'aguantar', 'tolerar', 'aceptar', 'soportar', 'merecer', 'votar', 'apostar'}
EMO = {'descartar','constar','insinuar','negar','dudar','entender','comprender','valorar','perdonar','disculpar','convencer','encajar','aplaudir','reprochar','criticar','justificar','explicar_','tolerar','soportar','extrañar','lamentar','agradecer','apreciar','alegrar', 'gustar', 'encantar', 'molestar', 'sentir', 'temer', 'dudar', 'lamentar', 'sorprender', 'extrañar', 'preocupar', 'importar', 'doler', 'fastidiar', 'odiar', 'agradecer', 'emocionar', 'enojar', 'enfadar', 'asustar', 'dar', 'parecer', 'negar', 'tener', 'encantar', 'interesar', 'aburrir', 'frustrar', 'indignar', 'avergonzar', 'tranquilizar', 'entristecer', 'ilusionar', 'admirar', 'celebrar', 'quejar', 'chocar', 'costar', 'creer', 'pensar', 'imaginar', 'suponer', 'ser', 'estar', 'poder', 'caber', 'gustar', 'dar igual', 'sospechar', 'fascinar', 'alucinar', 'flipar', 'cansar', 'hartar', 'apenar', 'aterrar', 'enorgullecer', 'halagar', 'divertir', 'relajar', 'calmar', 'consolar', 'agobiar', 'pesar'}
TIMECONJ = {'cuando': 'cuando', 'hasta': 'hasta que', 'apenas': 'apenas', 'mientras': 'mientras', 'después': 'después de que', 'despues': 'después de que', 'en cuanto': 'en cuanto', 'tan pronto': 'tan pronto como', 'luego': 'luego que'}
PURPCONJ = {'para': 'para que', 'antes': 'antes de que', 'sin': 'sin que', 'a menos': 'a menos que', 'salvo': 'salvo que', 'con tal': 'con tal de que', 'a no ser': 'a no ser que', 'aunque': 'aunque', 'por más': 'por más que', 'por mucho': 'por mucho que', 'siempre': 'siempre que', 'en caso': 'en caso de que', 'como': 'como', 'donde': 'donde', 'a fin': 'a fin de que', 'de modo': 'de modo que', 'de manera': 'de manera que', 'así': 'así', 'por': 'por… que', 'mal': 'mal que', 'ni': 'ni aunque', 'conque': 'con que', 'con': 'con que', 'a': 'a que', 'de': 'de que', 'porque': 'porque'}
PRONOMINAL = {
 'ir': ('ir = to go (somewhere)', 'irse = to leave, go away'),
 'quedar': ('quedar = to be left / to arrange to meet / to look (on someone)', 'quedarse = to stay'),
 'dormir': ('dormir = to sleep', 'dormirse = to fall asleep'),
 'llevar': ('llevar = to carry, take (someone/something)', 'llevarse = to take away with you / to get along'),
 'acordar': ('acordar = to agree on', 'acordarse (de) = to remember'),
 'parecer': ('parecer = to seem', 'parecerse (a) = to look like, resemble'),
 'cansar': ('cansar = to tire (someone)', 'cansarse = to get tired'),
 'poner': ('poner = to put', 'ponerse = to put on / to become (ponerse de acuerdo = to agree)'),
 'volver': ('volver = to come back', 'volverse = to turn into, become'),
 'llamar': ('llamar = to call', 'llamarse = to be named'),
 'despedir': ('despedir = to fire, see off', 'despedirse = to say goodbye'),
 'negar': ('negar = to deny', 'negarse (a) = to refuse'),
 'probar': ('probar = to taste, try', 'probarse = to try on (clothes)'),
 'perder': ('perder = to lose', 'perderse = to get lost / to miss out'),
 'encontrar': ('encontrar = to find', 'encontrarse = to meet up / to be (somewhere, a certain way)'),
 'fijar': ('fijar = to fix, set', 'fijarse = to notice, pay attention'),
 'aprovechar': ('aprovechar = to make good use of', 'aprovecharse (de) = to take advantage of'),
 'enterar': ('', 'enterarse (de) = to find out'),
 'casar': ('casar = to marry (a couple, as officiant)', 'casarse = to get married'),
 'levantar': ('levantar = to lift', 'levantarse = to get up'),
 'sentar': ('sentar = to seat / to suit (sentar bien)', 'sentarse = to sit down'),
 'sentir': ('sentir = to feel (something) / to be sorry', 'sentirse = to feel (a certain way)'),
 'comer': ('comer = to eat', 'comerse = to eat up (all of it)'),
 'tomar': ('tomar = to take, drink', 'tomarse = to have, drink up (all of it) / take (time off)'),
 'preocupar': ('preocupar = to worry (someone)', 'preocuparse = to worry, get worried'),
 'meter': ('meter = to put in', 'meterse = to get into / to meddle'),
 'echar': ('echar = to throw, pour', 'echarse = to lie down / to throw on'),
 'animar': ('animar = to encourage, cheer up (someone)', 'animarse = to dare, feel like doing'),
 'atrever': ('', 'atreverse = to dare'),
 'arrepentir': ('', 'arrepentirse = to regret'),
 'equivocar': ('', 'equivocarse = to be wrong, make a mistake'),
 'dar': ('dar = to give', 'darse cuenta = to realize'),
 'hacer': ('hacer = to do, make', 'hacerse = to become / to pretend'),
 'olvidar': ('olvidar = to forget', 'olvidarse (de) = to forget (about)'),
 'quitar': ('quitar = to take away, remove', 'quitarse = to take off (clothes)'),
 'portar': ('', 'portarse (bien/mal) = to behave'),
 'tratar': ('tratar = to treat / to try (tratar de)', 'tratarse de = to be about'),
 'mudar': ('', 'mudarse = to move (house)'),
 'despertar': ('despertar = to wake (someone) up', 'despertarse = to wake up'),
 'acostar': ('acostar = to put to bed', 'acostarse = to go to bed'),
 'dedicar': ('dedicar = to dedicate', 'dedicarse a = to do for a living'),
 'ocupar': ('ocupar = to occupy, take up', 'ocuparse de = to take care of'),
 'pasar': ('pasar = to happen / pass / spend', 'pasarse = to go too far / to stop by'),
 'creer': ('creer = to believe', 'creerse = to think you are (creérsela)'),
 'salir': ('salir = to go out', 'salirse = to leak / to get out of (a line, a group)'),
 'caer': ('caer = to fall / caer bien = to like someone', 'caerse = to fall down'),
 'morir': ('morir = to die', 'morirse = to die (sudden, emphatic) / morirse de = to be dying of'),
 'reír': ('reír = to laugh', 'reírse (de) = to laugh (at)'),
 'quejar': ('', 'quejarse = to complain'),
 'jugar': ('jugar = to play', 'jugarse = to risk'),
}
PRON_SE = {'me', 'te', 'se', 'nos', 'os'}
ACCID_V = {'olvidar', 'caer', 'perder', 'romper', 'acabar', 'quedar', 'ocurrir', 'escapar', 'descomponer', 'dañar', 'morir', 'quemar', 'mojar', 'ir', 'pasar', 'salir', 'borrar', 'rayar', 'manchar', 'cerrar', 'abrir', 'apagar', 'olvidarse', 'antojar', 'hacer', 'dormir', 'pegar', 'trabar', 'atorar', 'derramar', 'regar', 'soltar', 'desaparecer', 'complicar', 'cruzar', 'atravesar', 'acalambrar', 'hinchar', 'torcer', 'enredar', 'pinchar', 'reventar', 'descargar', 'congelar', 'cortar', 'vaciar', 'desinflar', 'zafar', 'partir', 'ensuciar', 'arrugar', 'desbordar', 'pasar', 'subir', 'bajar', 'nublar', 'trabarse'}
PERSONAL_NOUNS = set('mamá papá madre padre hermano hermana hijo hija abuelo abuela tío tía primo prima amigo amiga novio novia esposo esposa marido mujer niño niña niños niñas hijos hijas padres jefe jefa doctor doctora médico médica profesor profesora cliente clientes señor señora señorita gente vecino vecina vecinos compañero compañera compañeros mesero mesera policía bebé chico chica chicos chicas muchacho muchacha hombre persona personas alguien nadie todos todo usted ustedes él ella ellos ellas suegra suegro sobrino sobrina nieto nieta familia equipo invitados invitado invitada paciente pacientes empleado empleada empleados director directora gerente técnico técnica abogado abogada conductor taxista dueño dueña nadie cuál quién quiénes mascota perro perra gato gata alumno alumna alumnos estudiante estudiantes candidato candidata colegas colega pareja ex otro otra otros otras uno una cualquiera ninguno ninguna maestro maestra entrenador enfermera enfermero cuñado cuñada tíos primos abuelos hermanos amigos amigas'.split())
SABER_CON = {'saber', 'conocer'}
TIME_N = {'año', 'años', 'mes', 'meses', 'semana', 'semanas', 'día', 'días', 'rato', 'hora', 'horas', 'minuto', 'minutos', 'tiempo', 'siglos', 'década', 'décadas', 'segundos', 'segundo', 'ratito', 'ratico', 'noche', 'noches', 'momento', 'poco', 'mucho', 'rato.', 'ratos'}
FIXED_PORPARA = {'para colmo','para bien','para mal','por así decirlo','por más','por mucho que','por muy','por algo','para siempre','por siempre','por dentro','por fuera','por primera vez','por una vez','por última vez','para variar','por las buenas','por las malas','por encima','por debajo','por delante','por detrás','para empezar','para terminar','para acabar','para que conste','por lo que','por lo cual','por demás','por igual','por favor,','para eso están','por fa,','por otro','por otra','para colmo,','por su cuenta','por mi cuenta','por tu cuenta','por cuenta','por la cara','por las nubes','por los suelos','por un pelo','por los pelos','por si las moscas','por favor', 'por qué', 'por supuesto', 'por fin', 'por cierto', 'por eso', 'por suerte', 'por si acaso', 'por lo menos', 'por ejemplo', 'por lo visto', 'por ahora', 'por lo general', 'para nada', 'por casualidad', 'por fa', 'por dios', 'por lo tanto', 'por completo', 'por desgracia', 'por las dudas', 'por si', 'por poco', 'por lo pronto', 'por mi parte', 'por un lado', 'por otro lado', 'por otra parte', 'por separado', 'por adelantado', 'por favorcito', 'por fortuna', 'por supuestísimo'}

TO_VERBS = {'dar','decir','preguntar','pedir','mandar','enviar','traer','prestar','explicar','contar','mostrar','enseñar','escribir','regalar','devolver','pagar','ofrecer','recomendar','cobrar','pasar','vender','contestar','responder','avisar','agradecer','deber','hablar','presentar','entregar','servir','prometer','dejar','mandar','comentar','confesar','proponer','sugerir','informar','anunciar','aconsejar','cocinar','preparar','guardar','reservar','apartar','conseguir','comprar','buscar','llevar','poner','echar','cambiar','arreglar','revisar','tomar','hacer','abrir','cerrar','agregar','añadir','subir','bajar','quitar','robar','pintar','cortar','lavar','limpiar','envolver','calentar','marcar','firmar','leer','cantar','recordar','exigir','reclamar','asegurar','garantizar','confirmar','demostrar','transmitir','dedicar','perdonar','conceder','facilitar','ceder','alcanzar','acercar','pasar','dictar','señalar','indicar','repetir','aclarar','sacar','tirar','aplicar','inyectar','recetar','cobrar','descontar','rebajar','dejar','encargar','mostrar','agradecer','achacar','atribuir','reprochar','gritar','mentir','sonreír','escribir','responder','contestar','cumplir','fallar','mandar','enviar','regalar','recomendar','desear','deber','costar'}
EXPER_AMBIG = {'pasar','tocar','quedar','caer','hacer','dar','ir','sentar','servir','funcionar','venir','salir','llamar','alcanzar','costar'}
EXPER_PAT = r"\b(qué|lo que|a cualquiera|algo|nada|no)\s+(\w+\s+)?(le|les)\s+(pasa|pasó|pasaba|ha pasado|había pasado|pase|pasara)\b|\b(le|les)\s+(toca|tocaba|tocó|tocará|tocaría)\b(?!\s+(las?|los?|el|un|una)\s)|\b(le|les)\s+(queda|quedan|quedó|quedaba|quedaría)\s+(muy\s+|super\s+|súper\s+)?(bien|mal|grande|chico|pequeño|apretado|apretada|perfecto|perfecta|lindo|linda|bonito|bonita|largo|larga|corto|corta|tiempo|poco|mucho|algo|nada|un|una|dos|tres|bastante|espacio)\b|\b(le|les)\s+(cae|caen|cayó|caía|caería)\s+(bien|mal|gordo|gorda|de maravilla|pesado|pesada)\b|\b(le|les)\s+(hace|hacen|hizo|hacía|haría|hará)\s+(falta|daño|bien|mal|gracia|ilusión|caso)\b|\b(le|les)\s+(da|dan|dio|daba|daría|dará|dé)\s+(mucho\s+|un poco de\s+)?(miedo|pena|vergüenza|igual|risa|asco|flojera|pereza|gusto|lo mismo|rabia|nervios|ganas|sueño|hambre|sed|frío|calor|lástima|tristeza|curiosidad|confianza|alergia|tos|dolor)\b|\b(le|les)\s+(va|fue|iba|irá|iría|vaya)\s+(bien|mal|de maravilla|genial|fatal|regular)\b|\b(le|les)\s+(sienta|sentó|sentaría|sientan)\b|\b(le|les)\s+(sirve|sirvió|sirvan|serviría|funciona|funcionó|funcionaría)\b|\b(le|les)\s+(viene|vino|vendría|venía|vienen)\s+(bien|mal|de maravilla|de perlas|genial)\b|\b(le|les)\s+(cuesta|costó|costaba|costaría)\s+(trabajo|mucho|poco|un poco|creer|entender|aceptar|admitir)\b|\b(le|les)\s+(salió|sale|salieron|salen)\s+(bien|mal|caro|barato|el tiro)\b"
EXPER = {'gustar','encantar','doler','importar','interesar','molestar','parecer','faltar','quedar','preocupar','convenir','tocar','pasar','ocurrir','fascinar','apetecer','caer','sobrar','sentar','ir','hacer','costar','tocar','corresponder','alcanzar','servir','funcionar','agradar','disgustar','fastidiar','aburrir','sorprender','extrañar','asustar','dar','molestar','afectar','pesar','bastar','emocionar','urgir','tocar','incomodar','convenir','salir','venir','chocar','encantar','apasionar','llamar','preocupar','quedar','picar','arder','temblar','sudar','latir','sangrar','faltar','hacer falta','constar','resultar','costar'}
BODY = set('pie pies mano manos cabeza cara ojo ojos pelo cabello brazo brazos pierna piernas espalda boca diente dientes muela muelas nariz oreja orejas cuello hombro hombros rodilla rodillas dedo dedos uña uñas estómago barriga panza garganta corazón voz piel labios frente camisa chaqueta abrigo zapatos zapato bolso cartera celular teléfono carro coche casa maleta mochila llaves llave ropa vestido gafas lentes reloj tobillo muñeca codo pecho sangre presión temperatura herida'.split())
SET_LE = {'dale','dele','darle','échale','échele','échenle','ponle','póngale','ponerle','dénle','denle','apúrale','apúrele','órale','ándale','ándele','híjole','sígale','síguele','pásale','pásele','éntrale','éntrele','cáele','cáigale'}
PRON_EN = {'lo':'it / him / you (usted)','la':'it / her / you (usted)','los':'them / you all','las':'them / you all (women)','le':'to / for him, her, you (usted) or it','les':'to / for them or you all'}
PRON_BARE = {'le':'him, her, you (usted) or it','les':'them or you all'}

def inf_split(w):
    """split verb+enclitics -> (base, [clitics]) for infinitives/gerunds/imperatives"""
    w0 = w.lower(); cl = []
    for _ in range(3):
        m = re.search(r'(me|te|se|nos|os|lo|la|los|las|le|les)$', w0)
        if not m or len(w0) - len(m.group(1)) < 2: break
        cl.insert(0, m.group(1)); w0 = w0[:-len(m.group(1))]
    return w0, cl

STRIP = str.maketrans('áéíóú', 'aeiou')
def enclitics(t):
    """return list of clitics attached to a verb token, else []"""
    w = t[0]; vf = vform(t); md = mood(t)
    base, cl = inf_split(w)
    if not cl: return []
    b = base.translate(STRIP)
    if vf == 'Inf' and re.search(r'(ar|er|ir)$', b): return cl
    if vf == 'Ger' and b.endswith('ndo'): return cl
    if md in ('Imp', 'Sub') or vf == 'Fin':
        if base != base.translate(STRIP) or base in ('di','haz','pon','ten','ven','sal','ve','da','sé','dé','oye','mira'): 
            # accented imperative or monosyllable: but exclude real words like 'dámelo'? fine
            if len(cl) >= 1 and re.search(r'[aeiouáéíóú]$', base) or base in ('haz','pon','ten','ven','sal','oye'): return cl
        if b.endswith('mos') is False and base in ('vámo',): return cl
    return []

def verb_of(T, i):
    """for a clitic at i, find the lexical verb it belongs to"""
    h = T[i][5]; v = T[h]
    if v[2] == 'AUX':
        for j in children(T, h):
            if vform(T[j]) == 'Inf': return T[j]
    if v[2] not in ('VERB', 'AUX'):
        # search right for first verb
        for j in range(i + 1, min(len(T), i + 5)):
            if T[j][2] in ('VERB',): return T[j]
        return None
    # if head is modal with infinitive xcomp, clitic belongs to the infinitive
    if v[1] in ('poder', 'querer', 'deber', 'ir', 'tener', 'saber', 'necesitar', 'pensar', 'acabar', 'volver', 'empezar', 'dejar', 'tratar', 'intentar', 'preferir', 'soler', 'estar', 'seguir'):
        for j in children(T, h):
            if vform(T[j]) in ('Inf', 'Ger') and j > h: return T[j]
    return v

from spacy.lookups import load_lookups
LK = load_lookups('es', ['lemma_lookup']).get_table('lemma_lookup')
LEM_FIX = {'siéntate':'sentar','siéntese':'sentar','siéntense':'sentar','sentémonos':'sentar','sentarse':'sentar','sentarte':'sentar','sentarme':'sentar','sentarnos':'sentar','siéntenseme':'sentar','diste':'dar','quites':'quitar','quite':'quitar','quiten':'quitar','quitas':'quitar','des':'dar','den':'dar','dé':'dar','ve':'ir','vete':'ir','ven':'venir','sé':'saber','fue':'ir','fui':'ir','fuimos':'ir','fueron':'ir','fuiste':'ir','sal':'salir','haz':'hacer','pon':'poner','ten':'tener','di':'decir','vaya':'ir','vayas':'ir','vayan':'ir','vamos':'ir','siento':'sentir','sienta':'sentir','sientes':'sentir','siente':'sentir','sientan':'sentir','cuento':'contar','cuenta':'contar','cuentas':'contar','cuente':'contar','cuentes':'contar','río':'reír','ríe':'reír'}
VERBY = re.compile(r'(ar|er|ir|ír)$')
def lemma_word(w, pos='VERB'):
    w = w.lower()
    if w in LEM_FIX: return LEM_FIX[w]
    x = LK.get(w)
    if x and VERBY.search(x) and pos in ('VERB','AUX'): return x
    return None
def lem(t):
    w = t[0].lower()
    if w in LEM_FIX: return LEM_FIX[w]
    if t[2] not in ('VERB', 'AUX'): return t[1].lower()
    base, cl = inf_split(w)
    if cl:
        b = base.translate(STRIP)
        if VERBY.search(b): return {'oir':'oír','reir':'reír','sonreir':'sonreír','freir':'freír'}.get(b, b)
        if b.endswith('ndo'):
            x = lemma_word(b) or lemma_word(base)
            if x: return x
        x = lemma_word(base) or lemma_word(b)
        if x: return x
    x = lemma_word(w)
    if x: return x
    l = t[1].lower()
    if VERBY.search(l): return l
    return w

def disp(t): return t[0]

def r_pronouns(s, T):
    W = words(T)
    for i, t in enumerate(T):
        w = W[i]
        # standalone direct-object lo/la/los/las
        if w in ACC and t[2] == 'PRON' and t[4] not in ('det', 'fixed') and i + 1 < len(T):
            nx = W[i + 1]
            if nx in ('que', 'cual', 'cuales', 'mismo', 'misma', 'mismos', 'mismas', 'demás', 'suyo', 'mío', 'tuyo', 'nuestro', 'propio') or T[i + 1][2] in ('ADJ', 'NOUN', 'ADV', 'DET', 'PROPN', 'NUM', 'PUNCT', 'ADP'):
                if not (T[i+1][2] == 'ADV' and nx in ('no',)) : continue
            prev = W[i - 1] if i else ''
            v = verb_of(T, i)
            if not v: continue
            if prev == 'se' and i >= 1:
                continue  # handled by se-lo
            add(s, 'lo-le', lo_msg(t[0], w, lem(v)))
            r_place(s, T, i, v)
        if w in DAT and t[2] == 'PRON' and t[4] != 'det':
            v = verb_of(T, i)
            if v: r_le(s, T, i, t[0], v)
        # attached clitics
        if t[2] in ('VERB', 'AUX'):
            cl = enclitics(t)
            if cl:
                base = lem(t)
                if 'se' in cl and any(c in ACC for c in cl[cl.index('se')+1:]):
                    a = [c for c in cl if c in ACC][0]
                    if base in TO_VERBS:
                        add(s, 'se-lo', f"{q(t[0])}: se + {a} = le/les + {a}. Before lo, la, los, las, «le» and «les» change to «se».")
                for c in cl:
                    if c in ACC and 'se' not in cl[:cl.index(c)]:
                        add(s, 'lo-le', lo_msg(t[0], c, base, attached=True))
                    if c in DAT:
                        r_le(s, T, i, t[0], t, attached=c)
                r_attach(s, T, i, t, cl)

def lo_msg(form, w, vl, attached=False):
    other = 'le' if w in ('lo', 'la') else 'les'
    head = f"{q(form)}: -{w} = {PRON_EN[w]}" if attached else f"{q(form)} = {PRON_EN[w]}"
    m = f"{head}, the direct object of {q(vl)} (Spanish uses no «to» with it), so it's {w}, not {other}."
    if vl in LE_DO:
        m += f" When it means you (usted / ustedes), you'll also hear «{other}» here — see the note."
    return m

def r_place(s, T, i, v):
    """clitic placed before a modal + infinitive -> both orders possible"""
    h = T[i][5]
    if T[h][2] == 'AUX' or (T[h][1] in ('poder','querer','deber','ir','tener','saber','necesitar','pensar','acabar','volver','empezar','dejar','tratar','intentar','preferir','soler','seguir','estar') and vform(v) in ('Inf','Ger') and v is not T[h]):
        hv = T[h] if T[h][2] in ('VERB','AUX') else None
        if hv and vform(v) in ('Inf','Ger') and T.index(hv) > i:
            pr = T[i][0].lower()
            joined = v[0] + pr if vform(v) == 'Inf' else None
            alt = f" = {hv[0].lower()} {joined}" if joined else ''
            add(s, 'clitic', f"{q(T[i][0] + ' ' + hv[0])} … {q(v[0])}: with two verbs, the pronoun can go before the first verb or on the end of the infinitive{alt}. Both are correct.")

def r_attach(s, T, i, t, cl):
    vf = vform(t); md = mood(t)
    if vf == 'Inf':
        h = T[t[5]] if t[5] != i else None
        modal = None
        for k in range(max(0, i - 3), i):
            if T[k][2] in ('VERB', 'AUX') and vform(T[k]) == 'Fin' and lem(T[k]) in ('poder', 'querer', 'deber', 'necesitar', 'saber', 'pensar', 'preferir', 'intentar', 'tratar', 'volver', 'acabar', 'empezar', 'ir', 'tener', 'dejar'):
                between = ' '.join(x[0].lower() for x in T[k+1:i])
                if between in ('', 'a', 'de', 'que') and not (lem(T[k]) == 'tener' and between != 'que') and not (lem(T[k]) == 'ir' and between != 'a') and not (lem(T[k]) in ('volver', 'empezar') and between != 'a') and not (lem(T[k]) in ('acabar', 'tratar', 'dejar') and between != 'de'):
                    modal = (T[k], between)
        base, cl = inf_split(t[0])
        b = base.translate(STRIP)
        if modal and cl and not any(T[x][0].lower() in ('me','te','se','nos','lo','la','los','las','le','les') for x in range(max(0, i - 4), i)):
            mv, bt = modal
            alt = ' '.join(cl) + ' ' + mv[0].lower() + (' ' + bt if bt else '') + ' ' + b
            add(s, 'clitic', f"{q(t[0])}: pronouns attach to the end of an infinitive. With two verbs they can also go before the first one: «{alt}». Both are correct.")
        else:
            add(s, 'clitic', f"{q(t[0])}: pronouns attach to the end of an infinitive (-ar, -er, -ir).")
    elif vf == 'Ger':
        add(s, 'clitic', f"{q(t[0])}: pronouns attach to the end of an -ando/-iendo form (it gets a written accent).")
    else:
        add(s, 'clitic', f"{q(t[0])}: pronouns attach to the end of an affirmative command; in a negative command they go before the verb (no + pronoun + verb).")

def r_le(s, T, i, form, v, attached=None):
    w = (attached or form).lower()
    vl = lem(v)
    pron = PRON_EN[w]
    W = words(T)
    low_s = s.lower()
    if low(v[0]) in SET_LE or low(form) in SET_LE:
        add(s, 'le-no-to', f"{q(form)}: a set phrase where «le» is a vague «it» (dale = go ahead / come on).")
        return
    if 'se' in W[max(0, i-2):i] and not attached:
        add(s, 'le-no-to', f"«se {form} {v[0]}»: «{form}» is who it happened to ({PRON_BARE[w]}).")
        return
    objn = [T[j] for j in children(T, T.index(v)) if T[j][4] == 'obj' and T[j][2] in ('NOUN', 'PRON', 'PROPN') and T[j][0].lower() not in ('le','les','me','te','nos','se')]
    if vl in LE_DO and not objn and not (vl == 'llamar' and 'atención' in low_s) and not re.search(r'\b(a|de)\s+\w+(ar|er|ir)\b', low_s[T[i][6]:T[i][6]+60]) or (vl in ('ayudar','acompañar','atender','esperar','escuchar','entender','visitar','conocer') and not objn):
        add(s, 'lo-le', f"{q(form)} = {'you (usted)' if w == 'le' else 'you all (ustedes)'} as the direct object of {q(vl)}. Grammar books give {'lo / la' if w == 'le' else 'los / las'} here, but with usted many speakers in Latin America use «{w}» (le acompaño = lo / la acompaño). Both are correct.")
        return
    exper = (vl in EXPER and vl not in EXPER_AMBIG) or (vl in EXPER_AMBIG and re.search(EXPER_PAT, low_s))
    if exper:
        add(s, 'le-no-to', f"{q(form)} with {q(vl)}: like gustar, «{w}» is the one who feels or experiences it ({PRON_BARE[w]}).")
    else:
        # body part / belongings as the object with el/la
        objs = [T[j] for j in children(T, T.index(v)) if T[j][4] == 'obj' and T[j][2] == 'NOUN']
        if any(o[0].lower() in BODY for o in objs):
            o = [o for o in objs if o[0].lower() in BODY][0]
            add(s, 'le-no-to', f"{q(form)} … {q(o[0])}: «{w}» says whose {o[0]} it is ({PRON_BARE[w]}); Spanish uses el/la + {w} where English says his/her/your.")
        elif vl in TO_VERBS:
            add(s, 'le-to', f"{q(form)} = {pron}: the one on the receiving end of {q(vl)}.")
        else:
            LE_SEEN.add(vl)
            add(s, 'le-no-to', f"{q(form)} = {PRON_BARE[w]}: the one affected by {q(vl)}. English often has no «to» or «for» here.")
    if w == 'le' and re.search(r'\ba (los|las|mis|tus|sus|nuestros|nuestras|ustedes|ellos|ellas|todos|todas)\b', low_s[T[i][6]:]):
        add(s, 'le-to', f"Singular «le» with a plural after the verb («a los…») is common in Latin America; «les» is also correct.")

def form_person(t):
    w = t[0].lower(); l = lem(t)
    if w in ('soy', 'estoy', 'voy', 'doy', 'he', 'sé', 'fui', 'di', 'vi', 'hice', 'dije', 'tuve', 'puse', 'pude', 'quise', 'supe', 'traje', 'vine', 'estuve'): return '1'
    if re.search(r'(amos|emos|imos)$', w): return '1'
    if re.search(r'(aste|iste)$', w): return '2'
    if re.search(r'o$', w) and not w.endswith('ó') and VERBY.search(l): return '1'
    if re.search(r'é$', w) and l.endswith('ar') and len(w) > 2: return '1'
    if re.search(r'í$', w) and re.search(r'(er|ir)$', l) and len(w) > 2: return '1'
    m = re.search(r'Person=(\d)', t[3]); return m.group(1) if m else '3'

def r_selo(s, T):
    W = words(T)
    for i in range(len(T) - 1):
        if W[i] == 'se' and W[i + 1] in ACC and T[i+1][2] == 'PRON':
            v = verb_of(T, i + 1)
            if not v: continue
            vl = lem(v); fin = v
            if vform(v) in ('Inf', 'Ger') and isverb(T[v[5]]) and vform(T[v[5]]) == 'Fin': fin = T[v[5]]
            if vform(v) in ('Inf', 'Ger'):
                for k in range(i + 2, min(len(T), i + 5)):
                    if isverb(T[k]) and vform(T[k]) == 'Fin': fin = T[k]; break
            per = form_person(fin)
            certain = per in ('1', '2') or vl in (TO_VERBS - {'llevar', 'poner', 'quitar', 'tomar', 'comer', 'echar', 'sacar', 'probar', 'buscar', 'comprar', 'conseguir', 'hacer', 'guardar', 'arreglar', 'cambiar', 'lavar', 'limpiar', 'cortar', 'pintar', 'abrir', 'cerrar', 'subir', 'bajar', 'agregar', 'añadir', 'robar', 'calentar', 'firmar', 'leer', 'tirar', 'reservar', 'apartar', 'preparar', 'cocinar', 'revisar', 'envolver', 'marcar', 'aplicar', 'merecer', 'recordar', 'imaginar', 'creer', 'saber', 'pensar'})
            if certain:
                add(s, 'se-lo', f"«se {T[i+1][0]}» = le/les + {W[i+1]}: before lo, la, los, las, «le» and «les» change to «se» ({q(v[0])}).")
                add(s, 'lo-le', f"{q(T[i+1][0])} = {PRON_EN[W[i+1]]}: the direct object of {q(vl)}, so it's {W[i+1]}.")
            elif not certain:
                REVIEW['se-lo'].append(s)

ADJ_WISH = {'buscar','fijar','fijarse','encargarse','vigilar','preocuparse','ocuparse','cerciorarse','asegurarse','luchar','trabajar','abogar','importante','necesario','mejor','preciso','fundamental','esencial','urgente','imprescindible','conveniente','recomendable','aconsejable','vital','clave','hora','bueno','justo','lógico','normal','natural','suficiente','obligatorio','útil','indispensable','prioritario','preferible','peor','primordial'}
ADJ_EMO = {'posible','imposible','probable','improbable','raro','increíble','extraño','triste','genial','bueno','malo','lástima','pena','una pena','una lástima','horrible','difícil','fácil','sorprendente','curioso','interesante','injusto','ridículo','absurdo','natural','lógico','normal','maravilloso','bien','mal','padre','chévere','bacano','qué','vergüenza','terrible','gracioso','fantástico','increíble','dudoso','duda','mentira','cierto','verdad','claro','obvio','evidente','seguro','suerte','milagro','casualidad','raro','alegría','orgullo','honor','placer','gusto','tranquilo','contento','feliz','orgulloso','agradecido','encantado','preocupado','sorprendido','triste','harto','cansado','molesto','nervioso','emocionado','feliz','satisfecho','loco','imposible'}
NEG = {'no','nunca','tampoco','jamás','ni'}
TIME_C = {'cuando':'cuando','hasta':'hasta que','apenas':'apenas','mientras':'mientras','después':'después de que','en cuanto':'en cuanto','tan pronto':'tan pronto como','una vez':'una vez que','cada vez':'cada vez que','siempre':'siempre que'}
ALWAYS_C = {'para':'para que','antes':'antes de que','sin':'sin que','a menos':'a menos que','salvo':'salvo que','con tal':'con tal de que','a no ser':'a no ser que','en caso':'en caso de que','a fin':'a fin de que','no sea':'no sea que'}

def mark_phrase(T, j):
    """text of subordinating marker(s) attached to verb j"""
    ms = [k for k in children(T, j) if T[k][4] in ('mark', 'advmod', 'case', 'fixed', 'cc') and k < j]
    words_ = []
    for k in ms:
        words_.append(T[k][0].lower())
        for f in children(T, k):
            if T[f][4] in ('fixed', 'case', 'mwe', 'flat') : words_.append(T[f][0].lower())
    return ' '.join(words_)

def pre_text(s, T, j, n=40):
    return s[:T[j][6]].lower()[-n:]

IND_END = re.compile(r'(aste|iste|asteis|isteis|aron|ieron|eron|aba|abas|ábamos|abais|aban|ía|ías|íamos|íais|ían|ó|é|í|amos|imos|o|as|an|ás|és|ís|áis|éis|ís)$')
SUBJ_END = re.compile(r'(e|es|emos|éis|en|a|as|amos|áis|an|ra|ras|ramos|rais|ran|se|ses|semos|seis|sen|é|és|és)$')
IND_OK = {'dé','esté','estés','estén','sé','vaya','vayas','vayamos','vayan','haya','hayas','hayamos','hayan','sea','seas','seamos','sean','sepa','sepas','sepamos','sepan','estemos','den','des','demos'}
def is_subj(t):
    if mood(t) != 'Sub': return False
    w = t[0].lower()
    if vform(t) in ('Ger', 'Inf', 'Part'): return False
    if re.search(r'(ndo|ar|er|ir)(me|te|se|nos|lo|la|los|las|le|les)+$', w.translate(STRIP)): return False
    if mood(t) == 'Sub' and re.search(r'(me|te|se|nos|lo|la|los|las|le|les)$', w) and re.search(r'[áéíóú]', w):
        base, cl = inf_split(w); w = base.translate(STRIP)
    if w in IND_OK: return True
    if re.search(r'(ra|ras|ramos|rais|ran|se|ses|semos|seis|sen)$', w) and re.search(r'(ie|ue|u|i|a|e|ye|uje|je|o)(ra|ras|ramos|rais|ran|se|ses|semos|seis|sen)$', w):
        return True
    if re.search(r'(aste|iste|aron|ieron|eron|aba|abas|ábamos|aban|ía|ías|íamos|ían|imos|ó)$', w): return False
    l = lem(t)
    if l not in ('ir', 'ser', 'haber', 'saber', 'estar', 'dar', 'caber'):
        if l.endswith('ar') and re.search(r'(a|as|amos|áis|an)$', w): return False
        if re.search(r'(er|ir|ír)$', l) and re.search(r'(e|es|emos|éis|en)$', w) and not re.search(r'(ie|ue)$', w): return False
    if re.search(r'(é|í)$', w) and len(w) > 3: return False
    return True
def trig_span(s, T, h, j):
    """text from trigger (incl. preceding no/clitics/aux) up to 'que' before verb j"""
    hi = T.index(h)
    st = hi
    if h[4] in ('xcomp',) and T[h[5]][2] in ('VERB', 'AUX') and 0 <= hi - h[5] <= 3: st = h[5]
    for base in {hi, st}:
        for k in children(T, base):
            if T[k][6] < T[st][6] and (T[k][0].lower() in NEG or T[k][4] in ('aux', 'aux:pass', 'cop') or T[k][0].lower() in ('me','te','se','le','les','nos','lo','la')) and st - k <= 4:
                st = k
    k = st - 1
    while k >= 0 and T[k][0].lower() in ('me','te','se','le','les','nos','lo','la','no') : st = k; k -= 1
    if T[st][6] > T[j][6]: return h[0]
    seg = s[T[st][6]:T[j][6]]
    m = re.search(r'^(.*?\bque)\b', seg, re.S)
    out = (m.group(1) if m else seg).strip()
    out = re.split(r'[,;:¿?¡!—–]|\by\b', out)[-1].strip() if re.search(r'[,;:¿?¡!—–]|\by\b', out) else out
    if out.lower().endswith(' que'): out = out[:-4]
    if out.lower() == 'que': out = ''
    return out if 0 < len(out) <= 35 else h[0]

def vdisp(T, j):
    out = []; k = j - 1
    while k >= 0 and T[k][0].lower() in ('me','te','se','nos','os','lo','la','los','las','le','les','no') and T[k][2] in ('PRON', 'ADV') and len(out) < 3:
        out.insert(0, T[k][0]); k -= 1
    return ' '.join(out + [T[j][0]])
def r_subj(s, T):
    W = words(T)
    for j, t in enumerate(T):
        if not isverb(t) or not is_subj(t): continue
        ci = t[5] if t[4] in ('aux', 'aux:pass', 'cop') and t[5] != j else j
        core = T[ci]
        # skip the aux haber in "haya/hubiera + participle" -> treat the aux as the verb
        v = vdisp(T, j)
        if lem(t) == 'haber' and ci != j and vform(core) == 'Part' and ci - j <= 2: v = v + ' ' + s[t[6] + len(t[0]):core[6] + len(core[0])].strip()
        pre = pre_text(s, T, j, 60)
        imp = tense(t) == 'Imp'
        low_v = v.lower()
        cat = None; why = ''
        m = mark_phrase(T, j)
        # si-clauses
        if re.search(r'\bcomo si\s+(\w+\s+){0,3}$', pre) or re.search(r'\bcomo si\b', m):
            add(s, 'si', f"«como si {v}» = as if: «como si» is always followed by the -ra form.")
            continue
        if re.search(r'\bsi\s+(\w+\s+){0,3}$', pre) and ('si' in m.split() or re.search(r'\bsi\s+(no\s+)?(me |te |se |le |les |lo |la |nos )*$', pre)):
            if imp and re.search(r'^(hubier|hubies)', t[0].lower()):
                add(s, 'si', f"«si {v} …»: a past condition that didn't happen (si hubiera + -ado/-ido = if I had …, … habría = I would have …).")
            elif imp:
                add(s, 'si', f"«si {v}»: an imaginary or unlikely condition. «si» + -ra form, then the result in the conditional (-ría): si tuviera… iría = if I had… I would go.")
            continue
        cp = re.split(r'[.;:!?¡¿,—–«»"()]', pre)[-1]
        if re.match(r'^\s*(y\s+|pero\s+|o\s+)?si\s', cp) and not re.search(r'\bque\b', cp):
            if imp and re.search(r'^(hubier|hubies)', t[0].lower()) and False: pass
            if imp and re.search(r'^(hubier|hubies)', t[0].lower()):
                add(s, 'si', f"«si {v} …»: a past condition that didn't happen (si hubiera + -ado/-ido = if I had …, … habría = I would have …).")
            elif imp:
                add(s, 'si', f"«si {v}»: an imaginary or unlikely condition. «si» + -ra form, then the result in the conditional (-ría): si tuviera… iría = if I had… I would go.")
            continue
        if re.search(r'\bde ahí que\s+(\w+\s+){0,3}$', pre):
            add(s, 'subj-conj', f"«de ahí que {v}» = that's why …: always takes the subjunctive."); continue
        if re.search(r'\b(pongamos (por caso )?que|suponiendo que|en el supuesto de que|supongamos que)\s+(\w+\s+){0,3}$', pre):
            add(s, 'subj-conj', f"{q(v)}: after «pongamos que / suponiendo que» (= suppose that), the subjunctive."); continue
        if re.search(r'^\s*sea\s*$', low_v) and re.search(r'\bsea (cual|como|quien|lo que|donde)\s+$', pre):
            add(s, 'subj-rel', "«sea cual sea» = whatever it is: a repeated subjunctive means «no matter what»."); continue
        if re.search(r'\bcuant(os|as|o) más\s+(\w+\s+){0,1}$', pre):
            add(s, 'subj-rel', f"«cuantos más {v}» = the more (of us) there are …: open-ended, so the subjunctive."); continue
        if re.search(r'^(hubier)', t[0].lower()) and core[4] in ('ROOT', 'conj', 'parataxis', 'ccomp') and not re.search(r'\b(si|que|ojalá|como si)\b', cp):
            add(s, 'cond', f"«{v}» here = habría … (would have …): in a main clause the -ra form of haber can replace habría."); continue
        mw = re.search(r'\b(como|donde|cuando|adonde|lo que|quien) (usted|yo|tú|ustedes|él|ella|nosotros|ellos|uno) $', pre)
        if mw:
            add(s, 'subj-rel', f"«{mw.group(0).strip()} {v}» = however / wherever / whenever / whatever / whoever: open, not decided, so the subjunctive."); continue
        mn = re.search(r'\b(\w+) que\s+(no\s+)?(me |te |se |le |les |lo |la |nos )*$', pre)
        if mn and any(x[0].lower() == mn.group(1) and x[2] == 'NOUN' for x in T[:j]) and mn.group(1) not in ('hecho', 'caso'):
            add(s, 'subj-rel', f"{q(v)} is subjunctive because it describes «{mn.group(1)}» that isn't specific or known yet (whatever / any … that).")
            if imp: add(s, 'subj-past', f"{q(v)} is the past subjunctive (-ra form) because the sentence is set in the past or conditional.")
            continue
        md_ = re.search(r'\bdepende de (cómo|cuánto|cuántos|cuántas|qué|quién|quiénes|dónde|cuándo|cuál|lo que)\s+(\w+\s+){0,3}$', pre)
        if md_:
            add(s, 'subj-rel', f"«depende de {md_.group(1)} {v}»: the outcome isn't known yet, so the verb goes in the subjunctive.")
            continue
        if re.search(r'\b(como|donde|cuando|adonde)\s+$', pre) and core[4] not in ('ccomp',):
            w_ = re.search(r'\b(como|donde|cuando|adonde)\s+$', pre).group(1)
            add(s, 'subj-rel', f"«{w_} {v}» = however / wherever / whenever: open, not decided yet, so the subjunctive."); continue
        if re.search(r'\bpuede (ser )?que\s+(\w+\s+){0,4}$', pre):
            add(s, 'subj-emo', f"«puede que {v}» = maybe / it may be that: possibility takes the subjunctive.")
            continue
        if re.search(r'\b(el|la|los|las) que\s+(no\s+)?(me |te |se |le |les |lo |la |nos )*$', pre):
            add(s, 'subj-rel', f"«{re.search(r'(el|la|los|las) que', pre[-25:]).group(0) if re.search(r'(el|la|los|las) que', pre[-25:]) else 'el que'} {v}» = whichever / whoever (not known yet): the subjunctive marks it as open.")
            continue
        if re.search(r'\b(\w+)\s+a que\s+(\w+\s+){0,3}$', pre) and not re.search(r'\b(es|era|fue|sea)\s+a que', pre):
            add(s, 'subj-conj', f"«a que {v}»: after a verb + a que (to get someone to / so that), the subjunctive.")
            continue
        if re.search(r'\bsino que\s+(\w+\s+){0,3}$', pre) and re.search(r'\blo (\w+ )?(que \w+ )?(no )?es\b|\bno es (el|la|lo|que)\b', pre):
            add(s, 'subj-emo', f"«sino que {v}»: it continues a judgment earlier in the sentence (lo que me preocupa no es…, sino que…), so it keeps the subjunctive.")
            continue
        mlq = re.search(r'\blo (\w+ )?que (me |le |te |nos |les )?(\w+) es que\s+(\w+\s+){0,4}$', pre) or re.search(r'\blo (\w+) (no )?es que\s+(\w+\s+){0,4}$', pre)
        if mlq:
            add(s, 'subj-emo', f"«{mlq.group(0).split(' que ')[0] if ' que ' in mlq.group(0) else mlq.group(0)}… que {v}»: a judgment or feeling about it (lo grave es que…, lo que propongo es que…) takes the subjunctive.")
            continue
        if re.match(r'^\s*(y\s+|pero\s+|o\s+|ni\s+|solo\s+|sólo\s+|mejor\s+|por favor\s+|ahora\s+|bueno\s+|entonces\s+|así que\s+|pues\s+|tranquilo\s+|tranquila\s+|oiga\s+|mire\s+|y\s+no\s+)*(no\s+|nunca\s+)?(me |te |se |le |les |lo |la |los |las |nos )*$', cp) and not re.search(r'\bque\b', cp):
            per = re.search(r'Person=(\d)', t[3]); per = per.group(1) if per else ''
            num = 'Plur' if 'Number=Plur' in t[3] else 'Sing'
            if re.search(r'\bque\b[^.;:!?]*$', pre): pass
            elif re.search(r'\b(no|nunca)\s+(me |te |se |le |les |lo |la |los |las |nos )*$', cp):
                add(s, 'cmd', f"«{v}»: negative commands use the subjunctive form (no hables / no hable), with any pronoun before the verb."); continue
            if re.search(r'\bque\b[^.;:!?]*$', pre): pass
            elif per == '1' and num == 'Plur':
                add(s, 'cmd', f"{q(v)} = let's …: the nosotros command uses the subjunctive form."); continue
            elif per == '3' and not imp:
                add(s, 'cmd', f"{q(v)} is an usted command{' (ustedes)' if num == 'Plur' else ''}: it uses the subjunctive form (hable, coma, venga)."); continue
        if re.match(r'^\s*(y\s+|pero\s+|o\s+)?que\s+(\w+\s+){0,3}$', cp) and not re.search(r'\b(dijo|dije|digo|pido|quiero|espero|creo|pienso|sé|parece|es|está)\s+que', pre[-50:]) and core[4] in ('ROOT', 'conj', 'parataxis', 'ccomp', 'advcl', 'csubj', 'obj', 'nsubj', 'acl', 'dep'):
            if core[4] == 'csubj' or (re.match(r'^\W*que\b', s.lower()) and re.search(r'\b(no|significa|quiere|es|demuestra|importa)\b', s.lower()[T[j][6]:T[j][6]+60]) and core[4] not in ('ROOT', 'parataxis')):
                pass
            else:
                add(s, 'subj-wish', f"«que {v}…»: «que» + subjunctive on its own is a wish or an instruction (= I hope / may / make sure …).")
                continue
        if low_v in ('quisiera', 'quisieras', 'quisiéramos', 'quisieran') and not re.search(r'que\s+(\w+\s+){0,2}$', pre):
            add(s, 'cond', f"{q(v)} (= I'd like / would you like) is a polite way to say «quiero», softer than the present.")
            continue
        # time / always conjunctions
        found = None
        for k, lab in list(TIME_C.items()) + list(ALWAYS_C.items()):
            if re.search(r'\b' + k + r'\b', m) or re.search(r'\b' + re.escape(lab) + r'\s+(\w+\s+){0,3}$', pre):
                found = (k, lab); break
        if not found and re.search(r'\baunque\s+(\w+\s+){0,4}$', pre): found = ('aunque', 'aunque')
        if not found and re.search(r'\bpor (más|mucho|muy)\s+.*que\s+(\w+\s+){0,3}$', pre): found = ('por más', 'por más que')
        if found:
            k, lab = found
            if k in TIME_C:
                add(s, 'subj-conj', f"{q(v)} is subjunctive after «{lab}» because it hasn't happened yet (future or not yet real). About a fact or habit, «{lab}» takes the indicative.")
            elif k == 'aunque':
                add(s, 'subj-conj', f"«aunque {v}»: with the subjunctive, aunque = even if (not known, or it doesn't matter). With the indicative it means although (a fact).")
            elif k in ('por más',):
                add(s, 'subj-conj', f"«por más que … {v}» = no matter how much: takes the subjunctive.")
            else:
                add(s, 'subj-conj', f"{q(v)} is subjunctive because «{lab}» always takes the subjunctive.")
            if imp: add(s, 'subj-past', f"{q(v)} is the past subjunctive (-ra form) because the sentence is set in the past or conditional.")
            continue
        if re.search(r'\bojal[aá]\s+(que\s+)?(\w+\s+){0,3}$', pre) or re.search(r'\bojal[aá]\b[^.;:!?]*$', pre):
            add(s, 'subj-wish', f"«ojalá {v}» = I hope / if only: «ojalá» is always followed by the subjunctive." + (" With the -ra form it's an unlikely or impossible wish." if imp else ""))
            continue
        if re.search(r'\b(quizás?|tal vez|posiblemente|probablemente|acaso)\s+(\w+\s+){0,3}$', pre):
            mm = re.search(r'\b(quizás?|tal vez|posiblemente|probablemente|acaso)\b', pre).group(1)
            add(s, 'subj-emo', f"«{mm} {v}»: after «{mm}» (maybe) the subjunctive adds doubt. (A lo mejor takes the indicative.)")
            continue
        mde = re.search(r'\b(\w+) de que\s+(no\s+)?(me |te |se |le |les |lo |la |nos )*$', pre)
        if mde and mde.group(1) not in ('antes', 'después', 'luego', 'caso', 'fin', 'tal', 'modo', 'manera', 'hecho'):
            add(s, 'subj-emo', f"«{mde.group(1)} de que {v}»: after a noun of feeling, fear, chance or need + de que, the verb goes in the subjunctive (tengo miedo de que…, no hay forma de que…).")
            continue
        if re.search(r'\blo que\s+(no\s+)?(me |te |se |le |les |lo |la |nos )*$', pre):
            add(s, 'subj-rel', f"«lo que {v}» = whatever (not known or not decided yet): the subjunctive marks it as open.")
            continue
        # relative clause
        if core[4] in ('acl', 'acl:relcl') or re.search(r'\b(que|quien|quienes|donde|cuando|como)\s+(no\s+)?(me |te |se |le |les |lo |la |los |las |nos )*$', pre) and core[4] in ('acl','acl:relcl','advcl','obl','nmod','conj'):
            ante = T[core[5]]
            if re.search(r'\blo que\s+(\w+\s+){0,2}$', pre):
                add(s, 'subj-rel', f"«lo que {v}» = whatever (not known or not decided yet): the subjunctive marks it as open.")
                continue
            if re.search(r'\b(como|donde|cuando|quien)\s+(\w+\s+){0,2}$', pre) and core[4] != 'acl':
                cw = re.search(r'\b(como|donde|cuando|quien)\s+(\w+\s+){0,2}$', pre).group(1)
                add(s, 'subj-rel', f"«{cw} {v}» = however / wherever / whenever / whoever: the subjunctive marks it as open, not decided yet.")
                continue
            if core[4] in ('acl', 'acl:relcl'):
                add(s, 'subj-rel', f"{q(v)} is subjunctive because it describes {q(ante[0])} that may not exist or isn't known yet (busco a alguien que sepa… = someone who knows, whoever that is).")
                if imp: add(s, 'subj-past', f"{q(v)} is the past subjunctive (-ra form) because the sentence is set in the past or conditional.")
                continue
        # noun clause with que: find trigger
        if re.search(r'\bque\s+(\w+\s+){0,4}$', pre) or 'que' in m.split():
            h = T[core[5]]; hl = lem(h)
            negated = any(T[k][0].lower() in NEG for k in children(T, core[5]))
            # trigger words in the 8 words before que
            qpos = pre.rfind('que')
            ctx = pre[:qpos][-45:]
            trig = None
            for cand in [h]:
                TS = trig_span(s, T, h, j)
            if core[4] == 'csubj' and re.match(r'^\W*que\b', s.lower()):
                add(s, 'subj-emo', f"«Que {v}…» at the start of a sentence = the fact that …: a fact used as the topic takes the subjunctive.")
                continue
            if hl in WISH: trig = ('wish', TS)
            negated = negated or any(T[k][0].lower() in NEG for k in children(T, h[5])) and h[4] == 'xcomp' or TS.lower().startswith(('no ', 'nunca ', 'tampoco ', 'ni '))
            if hl in ('creer', 'pensar', 'parecer', 'imaginar', 'suponer', 'considerar', 'opinar', 'estar seguro', 'recordar', 'ser', 'estar', 'decir', 'ver', 'saber', 'notar', 'significar', 'querer decir', 'jurar', 'afirmar') and negated and not (hl in ('parecer', 'ser', 'estar') and not re.search(r'\b' + re.escape(h[0].lower()) + r'$', TS.lower())):
                trig = ('doubt', TS if TS.lower().startswith('no ') else 'no ' + TS)
            if not trig and hl in EMO and hl not in ('ser', 'estar', 'creer', 'pensar', 'imaginar', 'suponer', 'parecer', 'dar', 'tener', 'poder', 'caber'):
                trig = ('emo', TS)
            if not trig and hl in ('dar',) and re.search(r'\b(miedo|pena|gusto|risa|rabia|vergüenza|igual|lo mismo|coraje|tristeza|alegría|nervios|ansiedad|lástima|ganas)\b', ctx + ' ' + s.lower()):
                trig = ('emo', 'dar ' + re.search(r'\b(miedo|pena|gusto|risa|rabia|vergüenza|igual|lo mismo|coraje|tristeza|alegría|nervios|ansiedad|lástima|ganas)\b', ctx + ' ' + s.lower()).group(1))
            if not trig and hl in ('tener',) and re.search(r'\b(miedo|ganas|ganitas|cuidado)\b', ctx):
                trig = ('emo' if 'miedo' in ctx else 'wish', 'tener ' + re.search(r'\b(miedo|ganas|ganitas|cuidado)\b', ctx).group(1))
            if not trig:
                am = re.search(r'\b(es|sea|era|fue|sería|será|está|estaba|estoy|estás|están|estamos|parece|me parece|qué|más vale|hace falta|basta con|vale la pena|no hace falta|ya era|ya es|da igual|da lo mismo)\s+(muy\s+|tan\s+|más\s+|bien\s+|súper\s+|re\s+|una\s+|un\s+)?(\w+)?\s*(de\s+)?$', ctx)
                if am:
                    adj = (am.group(3) or am.group(1)).lower()
                    full = am.group(0).strip()
                    if adj in ADJ_WISH or am.group(1) in ('más vale', 'hace falta', 'basta con', 'vale la pena', 'no hace falta'):
                        trig = ('wish', full)
                    elif adj in ADJ_EMO or am.group(1) in ('qué', 'da igual', 'da lo mismo'):
                        trig = ('emo', full)
            if not trig and re.search(r'(^|[¡¿.,;:—–-]\s*|^\s*)(y\s+|pues\s+|ah\s+|ay\s+|bueno\s+|ojo\s+|y\s+que\s+)?que\s+(no\s+)?(me |te |se |le |les |lo |la |los |las |nos )*$', pre[-40:]) and core[4] in ('ROOT', 'conj', 'parataxis', 'ccomp', 'advcl', 'csubj', 'obj', 'nsubj'):
                trig = ('wishq', 'que')
            if re.search(r'\b(no es|no era|no fue|no será|no sería)\s+que\s*$', pre[:qpos+3]):
                trig = ('doubt', re.search(r'\b(no es|no era|no fue|no será|no sería)\s+que\s*$', pre[:qpos+3]).group(1)); trig = (trig[0], trig[1])
                add(s, 'subj-emo', f"«{trig[1]} que {v}» = it's not that …: denying a reason takes the subjunctive.")
                continue
            if re.match(r'^\W*ni que\b', s.lower()) or re.search(r'[.!?¡¿]\s*ni que\s+(\w+\s+){0,2}$', pre):
                add(s, 'subj-emo', f"«Ni que {v}…» = as if …! (sarcastic): always followed by the -ra form.")
                continue
            if not trig and re.search(r'\bel hecho de\s*$', ctx):
                trig = ('emo', 'el hecho de')
            if trig:
                kind, tw = trig
                if kind == 'wish':
                    add(s, 'subj-wish', f"{q(v)} is subjunctive after «{tw} que»: wanting, asking, advising or needing someone else to do something.")
                elif kind == 'wishq':
                    add(s, 'subj-wish', f"«que {v}…»: «que» + subjunctive on its own is a wish or an order (= I hope / make sure …).")
                elif kind == 'doubt':
                    add(s, 'subj-emo', f"{q(v)} is subjunctive after «{tw} que»: denying or doubting it. (Without «no», it takes the indicative.)")
                else:
                    add(s, 'subj-emo', f"{q(v)} is subjunctive after «{tw} que»: a feeling, judgment or doubt about the action, not a plain fact.")
                if imp and kind != 'wishq': add(s, 'subj-past', f"{q(v)} is the past subjunctive (-ra form) because «{tw}» is in the past or conditional (quiero que vengas → quería que vinieras).")
                continue
            # fallback: nearest trigger word before que in the same clause
            seg = re.split(r'[.;:!?¡¿,—–«»"()]', pre[:qpos])[-1]
            ws = re.findall(r'\w+', seg)
            negs = any(x in NEG for x in ws)
            fb = None
            for wd in reversed(ws[-7:]):
                lw = (lemma_word(wd) or wd).lower()
                if wd in ADJ_WISH: fb = ('wish', wd); break
                if wd in ADJ_EMO and wd not in ('bien', 'mal', 'claro', 'cierto', 'verdad', 'obvio', 'evidente', 'seguro'): fb = ('emo', wd); break
                if lw in WISH and lw not in ('hacer', 'decir', 'dejar', 'escribir', 'repetir', 'recordar', 'confiar', 'esperar_'): fb = ('wish', wd); break
                if lw in EMO and lw not in ('ser', 'estar', 'creer', 'pensar', 'imaginar', 'suponer', 'parecer', 'dar', 'tener', 'poder', 'caber', 'costar'): fb = ('emo', wd); break
                if lw in ('creer', 'pensar', 'parecer', 'imaginar', 'suponer', 'decir', 'ver', 'saber', 'significar', 'estar', 'ser') and negs: fb = ('doubt', wd); break
                if lw == 'creer' and re.search(r'\bcuesta creer\b', seg): fb = ('doubt', 'me cuesta creer'); break
                if wd in ('duda', 'dudas') : fb = ('emo', 'poner en duda' if 'pongo' in ws or 'poner' in ws else wd); break
            if re.search(r'¿\s*(te|le|les|os) parece (bien )?que\s+(\w+\s+){0,3}$', pre):
                add(s, 'subj-wish', f"«¿Te / Le parece que {v}…?» = shall we …? / is it OK if …?: a suggestion takes the subjunctive."); continue
            if re.search(r'\bcon que\s+(\w+\s+){0,3}$', pre):
                add(s, 'subj-conj', f"«con que {v}» = as long as / if only: takes the subjunctive."); continue
            if fb:
                kind, tw = fb
                tws = seg.strip()
                tws = tws[tws.lower().rfind(tw.split()[0].lower()) if tw.split()[0].lower() in tws.lower() else 0:].strip() or tw
                if negs and kind == 'doubt' and not tws.lower().startswith('no'): tws = 'no … ' + tws
                if len(tws) > 30: tws = tw
                msgs = {'wish': f"{q(v)} is subjunctive after «{tws} que»: wanting, asking, advising or needing someone else to do something.",
                        'emo': f"{q(v)} is subjunctive after «{tws} que»: a feeling, judgment or doubt about the action, not a plain fact.",
                        'doubt': f"{q(v)} is subjunctive after «{tws} que»: denying or doubting it."}
                add(s, 'subj-wish' if kind == 'wish' else 'subj-emo', msgs[kind])
                if imp: add(s, 'subj-past', f"{q(v)} is the past subjunctive (-ra form) because the verb before it is in the past or conditional.")
                continue
            REVIEW['subj-que'].append((s, v))
            continue
        # commands
        if core[4] in ('ROOT', 'conj', 'parataxis') or j == 0:
            per = re.search(r'Person=(\d)', t[3]); per = per.group(1) if per else ''
            num = 'Plur' if 'Number=Plur' in t[3] else 'Sing'
            if re.search(r'\b(no|nunca|jamás|ni)\s+(me |te |se |le |les |lo |la |los |las |nos )*$', pre[-25:]):
                add(s, 'cmd', f"«{v if v.lower().startswith(('no ','nunca ')) else 'no … ' + v}»: negative commands use the subjunctive form (no hables / no hable), with any pronoun before the verb.")
            elif per == '1' and num == 'Plur':
                add(s, 'cmd', f"{q(v)} = let's …: the nosotros command uses the subjunctive form.")
            elif per in ('3', ''):
                add(s, 'cmd', f"{q(v)} is an usted command{' (ustedes)' if num == 'Plur' else ''}: it uses the subjunctive form (hable, coma, venga).")
            else:
                REVIEW['subj-other'].append((s, v))
            continue
        if re.search(r'\b(no hay|habrá|hay|no había|había) quien\s+(\w+\s+){0,2}$', pre) or re.search(r'\b(quien|donde|cuando|como|cuanto|cuantos|cuantas)\s+(no\s+)?(me |te |se |le |les |lo |la |nos )*$', pre):
            w_ = re.search(r'\b(quien|donde|cuando|como|cuanto|cuantos|cuantas)\s+(no\s+)?(me |te |se |le |les |lo |la |nos )*$', pre)
            add(s, 'subj-rel', f"«{w_.group(1) if w_ else 'quien'} {v}» = whoever / wherever / whenever / however: not a specific known one, so the subjunctive.")
            continue
        if re.search(r'\bno porque\s+(\w+\s+){0,3}$', pre):
            add(s, 'subj-conj', f"«no porque {v}» = not because …: denying a reason takes the subjunctive."); continue
        if re.search(r'\bse \w+ por donde se\s*$', pre):
            add(s, 'subj-rel', f"«{v} por donde {v}» = however you look at it: a repeated subjunctive means «no matter how»."); continue
        REVIEW['subj-other'].append((s, v))

TU_IRR = {'di','haz','pon','ven','sal','ten','ve','sé','da','oye','mira','ve'}
US_IRR = {'diga','haga','ponga','venga','salga','tenga','vaya','sea','dé','oiga','mire','sepa','traiga','vea','dígame'}
def r_imper(s, T):
    low_s = s.lower()
    for j, t in enumerate(T):
        if not (isverb(t) and mood(t) == 'Imp'): continue
        if j > 0 and T[j-1][2] in ('DET', 'ADP', 'NUM'): continue
        cp = re.split(r'[.;:!?¡¿,—–«»"()]', low_s[:t[6]])[-1]
        if re.search(r'\bque\b', cp): continue
        w = t[0].lower(); cl = enclitics(t)
        base = inf_split(w)[0] if cl else w
        b = base.translate(STRIP)
        if w in ('vista',) and re.match(r'\s*(al|a la|de)\b', low_s[t[6]+len(w):]): continue
        l = lem(t)
        if b in TU_IRR: kind = 'tu'
        elif b in {x.translate(STRIP) for x in US_IRR}: kind = 'us'
        elif b.endswith('n') and ((l.endswith('ar') and b.endswith('en')) or (re.search(r'(er|ir|ír)$', l) and b.endswith('an'))): kind = 'uds'
        elif b.endswith('n'): kind = None
        elif b.endswith('mos') or b.endswith('mo'): kind = 'nos' if (l.endswith('ar') and re.search(r'emos?$', b)) or (re.search(r'(er|ir|ír)$', l) and re.search(r'amos?$', b)) or b in ('vamos', 'vamo') else None
        elif l.endswith('ar'): kind = 'tu' if b.endswith('a') else 'us' if b.endswith('e') else None
        elif re.search(r'(er|ir|ír)$', l): kind = 'tu' if b.endswith('e') else 'us' if b.endswith('a') else None
        else: kind = None
        if kind == 'tu': add(s, 'cmd', f"{q(t[0])} is an affirmative tú command (it looks like the él/ella present: habla, come, escribe)." + (" Pronouns attach to the end." if cl else ""))
        elif kind == 'us': add(s, 'cmd', f"{q(t[0])} is an usted command: it uses the subjunctive form (hable, coma, venga)." + (" Pronouns attach to the end." if cl else ""))
        elif kind == 'uds': add(s, 'cmd', f"{q(t[0])} is an ustedes command: it uses the subjunctive form (hablen, coman, vengan)." + (" Pronouns attach to the end." if cl else ""))
        elif kind == 'nos': add(s, 'cmd', f"{q(t[0])} = let's …: the nosotros command uses the subjunctive form.")

def r_cond(s, T):
    for j, t in enumerate(T):
        if not isverb(t) or not is_cond(t): continue
        v = t[0]; l = lem(t); pre = pre_text(s, T, j, 80)
        if l == 'haber' and any(vform(T[k]) == 'Part' for k in range(j+1, min(len(T), j+3))): continue  # perfect handles
        has_si_imp = False
        sent_rng = [k for k in range(len(T)) if not any(T[m][0] in ('.', '!', '?', ';') for m in range(min(k, j), max(k, j)))]
        for a in sent_rng:
            if T[a][0].lower() == 'si':
                for b in range(a + 1, min(len(T), a + 6)):
                    if isverb(T[b]) and is_subj(T[b]) and tense(T[b]) == 'Imp': has_si_imp = True; break
                    if T[b][2] == 'PUNCT': break
        if has_si_imp:
            add(s, 'si', f"{q(v)} (conditional) is the result of an imaginary «si» condition: si + -ra form … -ría = if … would.")
            continue
        if re.search(r'\b(dijo|dije|dijeron|dijiste|dijimos|pensé|pensaba|creí|creía|creíamos|prometió|prometiste|prometí|sabía|sabíamos|avisó|avisaron|juró|aseguró|explicó|comentó|contó|imaginé|imaginaba|suponía|esperaba)\s+que\s+(\w+\s+){0,4}$', pre):
            add(s, 'cond', f"{q(v)}: after a past verb of saying or thinking, the conditional = the future seen from the past (dijo que vendría = he said he would come).")
            continue
        if l == 'poder':
            add(s, 'cond', f"{q(v)} = could / would be able to. In a question it's a softer, polite request (¿Podría…? = Could you…?).")
        elif l == 'deber':
            add(s, 'cond', f"{q(v)} = should (advice). Softer than «debe».")
        elif l in ('gustar', 'encantar'):
            add(s, 'cond', f"{q(v)} = would like / would love: the polite way to say what you want.")
        elif l == 'importar':
            add(s, 'cond', f"{q(v)} = would you mind: a very polite request.")
        elif l in ('tener',) and re.search(r'\b' + v.lower() + r'\s+que\b', s.lower()):
            add(s, 'cond', f"«{v} que» = would have to / should.")
        elif l in ('ser', 'estar', 'haber', 'tener') and re.search(r'\b(serían|sería|tendría|tendrían|habría)\s+(las|la|como|unos|unas|más o menos)\b', s.lower()) and not re.search(r'\bsi\b', s.lower()):
            add(s, 'cond', f"{q(v)} can be a guess about the past (serían las diez = it was probably about ten). Otherwise: would.")
        else:
            add(s, 'cond', f"{q(v)} is conditional (-ía ending on the infinitive) = would …: something possible, imagined, or said politely.")

PARTS = {'Pres': ('present perfect', 'have / has + -ed'), 'Imp': ('past perfect', 'had + -ed: it happened before another past moment'), 'Fut': ('future perfect', 'will have + -ed, or a guess about the past (habrá salido = he must have left)')}
def r_perfect(s, T):
    for j, t in enumerate(T):
        if lem(t) != 'haber' or t[2] != 'AUX': continue
        part = None
        for k in range(j + 1, min(len(T), j + 4)):
            if vform(T[k]) == 'Part' or re.search(r'(ado|ido|to|cho|so)$', T[k][0].lower()) and T[k][2] in ('VERB','AUX') and T[k][5] == T[j][5] or (T[j][5] == k):
                if vform(T[k]) == 'Part' or T[j][5] == k: part = T[k]; break
        if not part: continue
        a = t[0]; p = part[0]
        md = mood(t); tn = tense(t)
        if vform(t) in ('Inf',) or re.match(r'^haber(me|te|se|lo|la|le|nos|los|las|les)*$', a.lower()):
            pre_ = s.lower()[:t[6]].rstrip()
            if re.search(r'\bde$', pre_) and re.match(r'^\W*de\b', s.lower()[max(0, len(pre_) - 2):]) and re.search(r'(^|[.;:!?¡¿,]\s*)de$', pre_):
                add(s, 'perfect', f"«de {a} {p}» = if I / you had …: de + haber + -ado is a short way to say si hubiera …")
            else:
                add(s, 'perfect', f"«{a} {p}» (perfect infinitive) = having …-ed / to have …-ed: something already done before the main verb (gracias por haber venido = thanks for coming / for having come).")
            continue
        if vform(t) == 'Ger':
            add(s, 'perfect', f"«{a} {p}» = having …-ed: it was done before the main action."); continue
        if is_cond(t):
            add(s, 'perfect', f"«{a} {p}» (conditional perfect) = would have + -ed: something that didn't happen.")
        elif md == 'Sub' and tn == 'Imp':
            add(s, 'perfect', f"«{a} {p}» (past perfect subjunctive) = had + -ed, after si, ojalá, or a subjunctive trigger: si lo hubiera sabido = if I had known.")
        elif md == 'Sub':
            add(s, 'perfect', f"«{a} {p}» (present perfect subjunctive) = has / have + -ed, after a subjunctive trigger: espero que hayas llegado bien.")
        elif tn == 'Pres':
            add(s, 'perfect', f"«{a} {p}» (present perfect) = have / has + -ed. In Latin America it's used for experiences or a period that isn't over (¿Has ido a…? / Este año he viajado mucho); a finished event usually takes the preterite (Ya comí).")
        elif tn == 'Imp':
            add(s, 'perfect', f"«{a} {p}» (past perfect) = had + -ed: it had already happened before another past moment.")
        elif tn == 'Fut':
            add(s, 'perfect', f"«{a} {p}» (future perfect) = will have + -ed, or a guess about the past (ya habrá llegado = he must have arrived by now).")
        elif tn == 'Past':
            add(s, 'perfect', f"«{a} {p}» (preterite perfect, formal or literary) = had + -ed, right after a moment: apenas hubo terminado = as soon as he had finished.")

def is_impf(t):
    return isverb(t) and mood(t) == 'Ind' and tense(t) == 'Imp' and not is_cond(t) and re.search(r'(aba|abas|ábamos|aban|ía|ías|íamos|ían|era|eras|éramos|eran|iba|ibas|íbamos|iban)$', t[0].lower())
def is_pret(t):
    return isverb(t) and mood(t) == 'Ind' and tense(t) == 'Past'
def r_imppret(s, T):
    imps = [t for t in T if is_impf(t) and not (lem(t) == 'haber' and t[2] == 'AUX')]
    if not imps: return
    pres = [t for t in T if is_pret(t)]
    i = imps[0]
    if lem(i) == 'haber': desc = 'there was / there were (a background situation)'
    elif lem(i) in ('ser', 'estar', 'tener', 'haber', 'parecer', 'saber', 'conocer', 'querer', 'poder', 'creer', 'pensar', 'sentir', 'vivir', 'llamar', 'gustar', 'encantar', 'necesitar', 'existir', 'quedar', 'faltar'):
        desc = 'a state or background (what was going on, what something was like)'
    else: desc = 'background, something in progress (was …ing), or a habit (used to)'
    msg = f"{q(i[0])} (imperfect) = {desc}."
    if i[0].lower() in ('quería', 'queríamos') and re.search(r'^\W*(\w+[,.]?\s+){0,4}' + i[0].lower() + r'\s+\w+(ar|er|ir)', s.lower()):
        msg = f"{q(i[0])} + infinitive = I wanted to …: the imperfect here is a polite, softer way to bring something up (softer than «quiero»)."
    if pres: msg += f" {q(pres[0][0])} (preterite) = an event that happened and finished at one point."
    add(s, 'imp-pret', msg)

ADJ_CHANGE = {'listo': ('ser listo = clever', 'estar listo = ready'), 'aburrido': ('ser aburrido = boring', 'estar aburrido = bored'), 'malo': ('ser malo = bad (character, quality)', 'estar malo = sick / bad-tasting'), 'bueno': ('ser bueno = good (character, quality)', 'estar bueno = tasty / attractive (informal)'), 'rico': ('ser rico = rich', 'estar rico = delicious'), 'vivo': ('ser vivo = sharp, clever', 'estar vivo = alive'), 'seguro': ('ser seguro = safe', 'estar seguro = sure'), 'verde': ('ser verde = green (color)', 'estar verde = unripe / inexperienced'), 'despierto': ('ser despierto = sharp', 'estar despierto = awake'), 'atento': ('ser atento = thoughtful', 'estar atento = paying attention'), 'interesado': ('ser interesado = selfish', 'estar interesado = interested'), 'orgulloso': ('ser orgulloso = proud, arrogant', 'estar orgulloso = proud (of something)'), 'callado': ('ser callado = quiet (personality)', 'estar callado = silent (right now)'), 'nuevo': ('ser nuevo = new', 'estar nuevo = like new'), 'cansado': ('ser cansado = tiring', 'estar cansado = tired'), 'grave': ('ser grave = serious', 'estar grave = seriously ill'), 'libre': ('ser libre = free (not a prisoner)', 'estar libre = available, not busy'), 'abierto': ('ser abierto = open-minded', 'estar abierto = open'), 'católico':('',''), 'feliz': ('ser feliz = a happy person / happy in life', 'estar feliz = happy right now')}
TIME_W = re.compile(r'^(el (\d+|uno|dos|tres|cuatro|cinco|seis|siete|ocho|nueve|diez|once|doce|trece|catorce|quince|dieciséis|diecisiete|dieciocho|diecinueve|veinte|veinti\w+|treinta|treinta y uno)\b|la una|las \w+|tarde|temprano|hora|hoy|mañana|lunes|martes|miércoles|jueves|viernes|sábado|domingo|de día|de noche|mediodía|medianoche|primavera|verano|otoño|invierno|navidad|\d)')
def span(s, a, b):
    i, j = (a, b) if a[6] <= b[6] else (b, a)
    txt = s[i[6]: j[6] + len(j[0])]
    return txt if len(txt) <= 40 else a[0] + ' … ' + b[0]
def r_serestar(s, T):
    W = words(T); low_s = s.lower()
    for j, t in enumerate(T):
        l = lem(t)
        if l not in ('ser', 'estar') or not isverb(t): continue
        v = t[0]
        if l == 'estar':
            nx = T[j+1] if j + 1 < len(T) else None
            # progressive -> periphrasis note handles
            if any(vform(T[k]) == 'Ger' for k in range(j+1, min(len(T), j+3))) : continue
        if t[4] != 'cop' and not (l == 'estar' and t[4] in ('ROOT', 'conj', 'ccomp', 'advcl', 'acl', 'xcomp', 'csubj', 'parataxis')):
            if l == 'ser' and t[4] == 'aux:pass':
                p = T[t[5]]
                add(s, 'ser-estar', f"«{v} {p[0]}» = ser + -ado/-ido: the passive (it was done by someone). «estar + -ado» would describe the resulting state.")
            continue
        h = T[t[5]] if t[4] == 'cop' else None
        after = low_s[t[6] + len(v):].strip()
        if l == 'ser':
            if re.search(r'\bcu[aá]nto(s|as)?\s*$', low_s[:t[6]]):
                add(s, 'ser-estar', f"«{low_s[:t[6]].split()[-1]} {v}» (ser): asking for a total or a price uses ser (¿cuánto es? = how much is it?)."); continue
            if TIME_W.match(after) and h is not None:
                add(s, 'ser-estar', f"{q(v)} (ser): time, dates and days use ser (es la una, son las cinco, es tarde)."); continue
            if h is not None and any(T[k][0].lower() == 'en' and T[k][4] == 'case' for k in children(T, T.index(h))) and h[2] in ('NOUN','PROPN','PRON','ADV'):
                add(s, 'ser-estar', f"{q(v)} (ser) + place: where an event takes place uses ser (la fiesta es en mi casa). Where a thing or person is uses estar."); continue
            if h is not None and any(T[k][0].lower() == 'de' and T[k][4] == 'case' for k in children(T, T.index(h))):
                add(s, 'ser-estar', f"«{v} de …» (ser): origin, material or owner (soy de Bogotá, es de madera, es de Ana)."); continue
            if h is not None and h[2] == 'ADJ':
                a = h[0].lower()
                if a in ADJ_CHANGE and ADJ_CHANGE[a][0]: add(s, 'ser-estar', f"«{span(s, t, h)}»: {ADJ_CHANGE[a][0]} (but {ADJ_CHANGE[a][1]})."); continue
                add(s, 'ser-estar', f"«{span(s, t, h)}» (ser): what someone or something is like — its nature or a judgment, not a passing state."); continue
            if h is not None and h[2] in ('NOUN', 'PROPN', 'PRON', 'NUM', 'DET'):
                add(s, 'ser-estar', f"{q(v)} (ser) + {q(h[0])}: identity — who or what someone or something is (ser + a noun is always ser)."); continue
            continue
        # estar
        if h is None:
            if re.match(r'^en ', after):
                add(s, 'ser-estar', f"«{v} en …» (estar): where someone or something is, or the situation it's in (en casa, en camino, en oferta)."); continue
            if re.match(r'^(aquí|acá|allí|allá|ahí|cerca|lejos|arriba|abajo|afuera|adentro|al lado|detrás|delante|enfrente|frente|por aquí|por allá)', after):
                add(s, 'ser-estar', f"{q(v)} (estar): where someone or something is (location uses estar)."); continue
            continue
        if h[2] == 'ADJ' or vform(h) == 'Part':
            a = h[0].lower()
            if a in ADJ_CHANGE and ADJ_CHANGE[a][1]: add(s, 'ser-estar', f"«{span(s, t, h)}»: {ADJ_CHANGE[a][1]} (but {ADJ_CHANGE[a][0]})."); continue
            if vform(h) == 'Part' or re.search(r'(ado|ada|ados|adas|ido|ida|idos|idas|to|ta|tos|tas|cho|cha)$', a):
                add(s, 'ser-estar', f"«{span(s, t, h)}» (estar): the state something is in, often the result of an action (está cerrado = it's closed)."); continue
            add(s, 'ser-estar', f"«{span(s, t, h)}» (estar): how someone or something is right now — a state or condition, not what they're like in general."); continue
        if h[2] == 'ADV' and h[0].lower() in ('bien', 'mal', 'regular', 'mejor', 'peor', 'fatal', 'genial', 'perfecto', 'así'):
            add(s, 'ser-estar', f"«{span(s, t, h)}» (estar): how someone or something is doing (estar bien / mal)."); continue
        if any(T[k][0].lower() == 'en' and T[k][4] == 'case' for k in children(T, T.index(h))):
            add(s, 'ser-estar', f"«{v} en …» (estar): where someone or something is, or the situation it's in (en casa, en camino, en oferta)."); continue
        if any(T[k][0].lower() in ('cerca', 'lejos', 'por', 'debajo', 'encima', 'dentro', 'fuera', 'junto', 'frente', 'enfrente', 'detrás', 'delante', 'al', 'a') and T[k][4] == 'case' for k in children(T, T.index(h))) or h[0].lower() in ('aquí','acá','allí','allá','ahí','cerca','lejos','arriba','abajo','afuera','adentro','casa'):
            add(s, 'ser-estar', f"{q(v)} (estar): where someone or something is (location uses estar)."); continue
        if any(T[k][0].lower() == 'de' and T[k][4] == 'case' for k in children(T, T.index(h))):
            add(s, 'ser-estar', f"«{v} de …» (estar): a temporary role or state (estar de vacaciones, estar de acuerdo, estar de mal humor)."); continue

PERSON_P = {'mí','ti','usted','ustedes','él','ella','ellos','ellas','nosotros','nosotras','vos','todos','todas','alguien','nadie','quién','quienes','quiénes'}
TIMEW = r'(el |la |los |las |este |esta |)(lunes|martes|miércoles|jueves|viernes|sábado|domingo|mañana|hoy|pasado mañana|la noche|las \d|las (una|dos|tres|cuatro|cinco|seis|siete|ocho|nueve|diez|once|doce)|la una|fin de|finales|el \d|enero|febrero|marzo|abril|mayo|junio|julio|agosto|septiembre|octubre|noviembre|diciembre|navidad|cuándo|entonces|ya|siempre|el próximo|la próxima|la semana|el mes|el año|mediodía|esta tarde|esta noche|esa fecha|cuando)'
def r_porpara(s, T):
    low_s = s.lower()
    for j, t in enumerate(T):
        w = t[0].lower()
        if w not in ('por', 'para') or t[2] not in ('ADP', 'SCONJ'): continue
        after = low_s[t[6] + len(w):].strip()
        before = low_s[:t[6]].strip()
        two = (w + ' ' + after)
        if any(two.startswith(f) for f in FIXED_PORPARA): continue
        nx = T[j+1] if j + 1 < len(T) else None
        if not nx or nx[2] == 'PUNCT': continue
        if w == 'para':
            if after.startswith('que'): continue  # subj-conj
            if vform(nx) == 'Inf':
                add(s, 'por-para', f"«para {nx[0]}» = (in order) to …: para + infinitive gives the purpose."); continue
            if re.match(TIMEW, after) and not re.match(r'(mañana|la noche) (es|son|está|tengo)', after):
                add(s, 'por-para', f"«para {after.split()[0]} …»: para + a time = a deadline or a planned time (by / for)."); continue
            if re.match(r'(mí|ti|usted|ustedes|él|ella|nosotros|ellos|ellas)\b', after) and re.search(r'(^|[¡¿,.]\s*|y\s+)$', before):
                add(s, 'por-para', f"«para {after.split()[0].strip(',.')}» = in my / your opinion, or for (the person who benefits)."); continue
            if re.match(r'(mí|ti|usted|ustedes|él|ella|nosotros|ellos|ellas|todos|alguien|quién|mi |tu |su |sus |mis |tus |los niños|la niña|el niño|los chicos|mamá|papá|[A-ZÁÉÍÓÚ])', t[0] and s[t[6] + len(w):].strip()) or nx[0].lower() in PERSONAL_NOUNS:
                add(s, 'por-para', f"«para {nx[0]}…»: para + a person = for (who it's meant for, who receives it)."); continue
            if re.match(r'(allá|acá|aquí|allí|la casa|casa|el centro|la playa|el aeropuerto|la oficina|el trabajo|la ciudad|donde|dónde|adelante|atrás|arriba|abajo|afuera|adentro|la izquierda|la derecha)', after) or re.search(r'\b(voy|vamos|va|van|vas|ir|salgo|sale|salimos|salen|viene|vengo|camino|maneja|maneje|tome|toma|sigue|siga|salió|fue|fui|fuimos|se fue|me voy|nos vamos|se va|vete|váyase)\s*$', before):
                add(s, 'por-para', f"«para {nx[0]}…»: para + a place = destination (going toward)."); continue
            if re.match(r'(qué|que)\b', after) or after.startswith('qué'):
                continue
            add(s, 'por-para', f"«para {nx[0]}…» = for: the purpose, use or goal (para = where it's headed)."); continue
        # por
        if re.match(r'(la mañana|la tarde|la noche|las mañanas|las tardes|las noches|el día|la madrugada|la mañanita|la tardecita)', after):
            add(s, 'por-para', f"«por {after.split()[0]} {after.split()[1]}» = in the (morning / afternoon / evening): por + part of the day."); continue
        if re.search(r'\b(gracias|perdón|perdone|disculpe|disculpa|disculpas|discúlpeme|discúlpame|perdóname|perdóneme|felicidades|felicitaciones|preocupa|preocupo|preocupes|preocupe|preocupado|preocupada|preocuparse|preocuparte|preocuparme|lo siento|siento|culpa|castigo|multa|premio|orgulloso|orgullosa|enojado|enojada|molesto|molesta|interesa|interesado|interesada|felicitar|felicito|felicitamos|agradezco|agradecido|agradecida|pena|vergüenza|razón|motivo|nervioso|nerviosa|emocionado|emocionada)\s*$', before):
            add(s, 'por-para', f"«{before.split()[-1]} por …»: por gives the reason or cause (thanks for / sorry for / worried about)."); continue
        if vform(nx) == 'Inf':
            add(s, 'por-para', f"«por {nx[0]}» = for / because of (doing): por + infinitive gives the reason."); continue
        if re.match(r'(teléfono|correo|mail|email|whatsapp|mensaje|internet|la app|la aplicación|avión|bus|tren|barco|carta|escrito|transferencia|video|videollamada|zoom|el celular|celular|radio|la tele|televisión|tarjeta|nequi|daviplata|chat|texto|redes|instagram|facebook|messenger|el chat|correo electrónico|la web|la página)', after):
            add(s, 'por-para', f"«por {after.split()[0]}» = by / via: por + the means used."); continue
        if re.match(r'(persona|cabeza|hora|día|noche|mes|semana|año|kilo|libra|metro|ciento|unidad|pieza|plato|botella|viaje|vez|cada)\b', after) or re.match(r'(\$|\d|un |una |dos |tres |cien|mil|veinte|treinta|cincuenta|diez|cinco)', after) and re.search(r'(pago|pagué|pagó|pagas|paga|pagar|cambio|cambié|vendo|vendí|vende|venden|vender|cobra|cobran|cobró|cobrar|compré|compra|comprar|dan|doy|da|dio|dieron|lo dejo|se lo dejo|te lo dejo|cuesta|sale)\s*$', before):
            add(s, 'por-para', f"«por {after.split()[0]}…» = per / in exchange for: por + price, rate or unit."); continue
        if re.match(r'(aquí|acá|allí|allá|ahí|ese lado|este lado|el centro|la calle|el parque|la playa|la ciudad|el barrio|la zona|la ventana|la puerta|el puente|el camino|la carretera|todas partes|todos lados|dentro|fuera|encima|debajo|detrás|delante|el pasillo|la entrada|la salida|donde|dónde|el río|el mar|el lado|la orilla|la avenida|la autopista|la esquina|el túnel|el bosque|la montaña|el aeropuerto|europa|el mundo|el país|la región|el área)', after):
            add(s, 'por-para', f"«por {after.split()[0]}…» = around / through / along: por + a place you move through or near."); continue
        if re.match(r'(dos|tres|cuatro|cinco|seis|siete|ocho|diez|quince|veinte|treinta|unos|unas|un|una|muchos|muchas|mucho|poco|pocos|años|meses|semanas|días|horas|minutos|un rato|mucho tiempo|un tiempo|un momento|el momento|ahora|siempre|un año|una semana|un mes|toda la|todo el|varios|varias)\b', after) and re.search(r'(horas|minutos|años|meses|semanas|días|rato|tiempo|momento|ahora|siempre|vida|noche|día|semana|mes|año)', after[:30]):
            add(s, 'por-para', f"«por {after.split()[0]}…»: por + a length of time = for (how long)."); continue
        if re.search(r'\b(hecho|hecha|escrito|escrita|pintado|pintada|creado|creada|construido|construida|organizado|organizada|atendido|atendida|aprobado|aprobada|firmado|firmada|revisado|revisada|dirigido|dirigida|elegido|elegida|recomendado|recomendada|traducido|traducida|diseñado|diseñada|causado|causada|afectado|afectada|apoyado|apoyada|invitado|invitada|operado|operada|cubierto|cubierta|pagado|pagada|producido|producida|fundado|fundada)\s*$', before):
            add(s, 'por-para', f"«{before.split()[-1]} por …» = done by: por + who did it (passive)."); continue
        if re.search(r'\b(paso|pasa|pasamos|pasan|pase|pasé|pasó|pasar|pasarme|pasarte|pasarlo|voy|va|vamos|vas|ir|vengo|viene|venir|vine|vino|fui|fue|vuelvo|vuelve|volver|mando|manda|mandar|baja|bajo|bajar|sube|subo|salgo|sale|salir|regreso|regresa|regresar)\s*$', before):
            add(s, 'por-para', f"«{before.split()[-1]} por …»: ir / venir / pasar por = to go get / pick up / stop by (or go by way of)."); continue
        if nx[2] == 'NOUN' and re.search(r'(\$|\d|\b(mil|cien|ciento|cincuenta|veinte|treinta|diez|cinco|pesos|dólares|soles|euros|precio|cuesta|cobra|cobran|paga|pagan|sale)\b)', low_s[:t[6]]) and not re.match(r'(el|la|los|las|un|una|mi|su|tu)\b', after):
            add(s, 'por-para', f"«por {nx[0]}» = per / for each: por + a unit (por persona, por hora)."); continue
        add(s, 'por-para', f"«por {nx[0]}…»: por = because of, through, in exchange for, or on behalf of — the reason or means behind something (para looks ahead to a goal).")

def r_persa(s, T):
    for j, t in enumerate(T):
        if t[0].lower() not in ('a', 'al') or t[2] != 'ADP': continue
        h = T[t[5]]
        if h[4] != 'obj': continue
        v = T[h[5]]
        if not isverb(v): continue
        hw = h[0].lower()
        PA = {'visitar','conocer','llamar','ver','ayudar','cuidar','buscar','esperar','invitar','acompañar','extrañar','querer','amar','saludar','felicitar','escuchar','entender','convencer','contratar','despedir','atender','recoger','tener','encontrar','molestar','engañar','respetar','criticar','apoyar','perder','dejar','admirar','odiar','abrazar','besar','mirar','llevar','traer','conocer','avisar_','asustar','preocupar_','animar','defender','proteger','salvar','matar','operar','examinar','revisar','entrevistar','elegir','nombrar','votar','seguir','presentar_','echar','despertar','acostar','bañar','vestir','peinar','calmar','tranquilizar','interrumpir','molestar','aguantar','soportar','reconocer','recordar','olvidar','imaginar','oír','ubicar','localizar','contactar','consultar','recibir','incluir','excluir','aceptar','rechazar','juzgar','culpar','acusar','denunciar','demandar','castigar','premiar','felicitar','agradecer_','extrañar','necesitar','preferir'}
        if lem(v) not in PA: continue
        if any(T[k][0].lower() in ('le','les') for k in range(max(0, T.index(v) - 3), T.index(v))) or re.search(r'(le|les)$', v[0].lower()) and enclitics(v): continue
        if hw in ('mí', 'ti', 'sí'): continue
        if h[2] == 'PROPN' or hw in PERSONAL_NOUNS or hw in PERSON_P:
            if lem(v) in ('ir', 'llegar', 'venir', 'volver', 'regresar', 'subir', 'bajar', 'entrar', 'salir', 'dar', 'decir', 'llamar' if False else '__'): continue
            add(s, 'pers-a', f"«{span(s, t, h)}»: Spanish puts «a» before a person (or pet) who is the direct object of {q(lem(v))}. English has no word here.")

def r_loneut(s, T):
    W = words(T); low_s = s.lower()
    for j, t in enumerate(T):
        if W[j] != 'lo' or j + 1 >= len(T): continue
        nx = T[j+1]; n = W[j+1]
        if n == 'que':
            pre = low_s[:t[6]]
            if re.search(r'\btodo\s*$', pre): add(s, 'lo-neut', "«todo lo que» = everything (that) / all (that).")
            elif re.search(r'\ba\s*$', pre): continue
            else: add(s, 'lo-neut', "«lo que» = what / the thing that (not a question). In a question it's «qué».")
        elif n == 'mejor' and re.search(r'\ba\s*$', low_s[:t[6]]):
            add(s, 'lo-neut', "«a lo mejor» = maybe. Unlike quizás or tal vez, it takes the normal (indicative) verb.")
        elif n in ('de',):
            add(s, 'lo-neut', "«lo de …» = the thing about / the matter of … (lo de ayer = what happened yesterday).")
        elif n == 'mismo':
            add(s, 'lo-neut', "«lo mismo» = the same (thing).")
        elif nx[2] in ('ADJ',) or (nx[2] == 'ADV' and n in ('más', 'menos', 'bien', 'mal', 'rápido', 'tarde', 'temprano', 'lejos', 'cerca', 'poco', 'mucho')) or (vform(nx) == 'Part' and nx[4] in ('amod','nsubj','obj','ROOT','nmod','obl','det')):
            rest = low_s[nx[6]:]
            if n in ('primero', 'primer', 'último', 'único', 'mismo', 'mejor', 'peor', 'mínimo', 'máximo', 'demás', 'otro', 'poco', 'mucho', 'suficiente', 'necesario', 'justo', 'normal') and re.match(r'\w+\s+que\b', rest):
                add(s, 'lo-neut', f"«lo {nx[0]} que» = the {nx[0]} thing that … (lo + adjective = the … thing).")
            elif re.match(r'\w+(\s+\w+)?\s+que\b', rest) and not re.match(r'(más|menos)\s', rest) and nx[2] in ('ADJ', 'ADV'):
                add(s, 'lo-neut', f"«lo {nx[0]} que» = how {nx[0]} (lo bien que = how well, lo difícil que es = how hard it is).")
            elif n in ('más', 'menos'):
                add(s, 'lo-neut', f"«lo {nx[0]} …» = the most / least … (lo más importante = the most important thing).")
            else:
                add(s, 'lo-neut', f"«lo {nx[0]}» = the {nx[0]} thing / what's {nx[0]}: lo + adjective (lo bueno = the good thing, lo difícil = the hard part).")

def nexts(T, j, n=4): return T[j+1:j+1+n]
def first_form(T, j, forms, maxd=4):
    for k in range(j + 1, min(len(T), j + 1 + maxd)):
        if T[k][2] in ('VERB', 'AUX') and vform(T[k]) in forms: return T[k]
        if T[k][2] in ('PUNCT',) : return None
        if T[k][2] in ('VERB','AUX') and vform(T[k]) == 'Fin': return None
    return None
def pre_clitics(T, j):
    out = []; k = j - 1
    while k >= 0 and T[k][0].lower() in ('me','te','se','nos','os','lo','la','los','las','le','les') and T[k][2] == 'PRON':
        out.insert(0, T[k][0]); k -= 1
    return ' '.join(out + [T[j][0]])
def r_periph(s, T):
    W = words(T)
    for j, t in enumerate(T):
        if not isverb(t): continue
        l = lem(t); v = pre_clitics(T, j); w1 = W[j+1] if j + 1 < len(T) else ''; w2 = W[j+2] if j + 2 < len(T) else ''
        def inf_after(prep, d=3):
            for k in range(j + 1, min(len(T), j + 1 + d)):
                if W[k] == prep:
                    for m in range(k + 1, min(len(T), k + 4)):
                        if vform(T[m]) == 'Inf' or (T[m][2] in ('VERB','AUX') and re.search(r'(ar|er|ir|ír)(me|te|se|nos|lo|la|los|las|le|les)*$', T[m][0].lower()) and vform(T[m]) != 'Fin'): return T[m]
                        if T[m][2] in ('VERB', 'AUX', 'PUNCT', 'NOUN'): return None
                    return None
                if T[k][2] in ('VERB', 'AUX', 'PUNCT', 'NOUN', 'PROPN'): return None
            return None
        if l == 'ir' and mood(t) in ('Ind', 'Sub') and tense(t) in ('Pres', 'Imp') and not is_cond(t):
            x = inf_after('a', 2)
            if x: add(s, 'periph', f"«{v} a {x[0]}» = going to …: ir a + infinitive is the everyday way to talk about the future." if tense(t) == 'Pres' else f"«{v} a {x[0]}» = was going to …"); continue
        if l == 'acabar':
            x = inf_after('de', 2)
            if x: add(s, 'periph', f"«{v} de {x[0]}» = just (did): acabar de + infinitive = something that has just happened."); continue
        if l == 'volver':
            x = inf_after('a', 2)
            if x: add(s, 'periph', f"«{v} a {x[0]}» = … again: volver a + infinitive = to do something again."); continue
        if l == 'dejar':
            x = inf_after('de', 2)
            if x: add(s, 'periph', f"«{v} de {x[0]}» = stop …ing / quit: dejar de + infinitive."); continue
        if l in ('empezar', 'comenzar', 'ponerse', 'poner') :
            x = inf_after('a', 2)
            if x and (l != 'poner' or 'se' in W[max(0,j-2):j] or v.lower().endswith('se')): add(s, 'periph', f"«{v} a {x[0]}» = start …ing."); continue
        if l in ('terminar', 'acabar'):
            x = inf_after('de', 2)
            if x: add(s, 'periph', f"«{v} de {x[0]}» = finish …ing."); continue
        if l == 'tratar':
            x = inf_after('de', 2)
            if x: add(s, 'periph', f"«{v} de {x[0]}» = try to …"); continue
        if l == 'soler':
            x = first_form(T, j, ('Inf',), 2)
            if x: add(s, 'periph', f"«{v} {x[0]}» = usually …: soler + infinitive = what normally happens."); continue
        if l == 'tener' and w1 == 'que':
            x = first_form(T, j + 1, ('Inf',), 3)
            if x: add(s, 'periph', f"«{v} que {x[0]}» = have to / must: tener que + infinitive."); continue
        if l == 'haber' and v.lower() in ('hay', 'había', 'habrá', 'habría', 'hubo', 'haya', 'hubiera') and w1 == 'que':
            x = first_form(T, j + 1, ('Inf',), 3)
            if x: add(s, 'periph', f"«{v} que {x[0]}» = you have to / it's necessary to: a general need, no specific person."); continue
        if l == 'deber' and not is_cond(t):
            x = first_form(T, j, ('Inf',), 2)
            if w1 == 'de' and first_form(T, j + 1, ('Inf',), 2):
                add(s, 'periph', f"«{v} de …» = must (probably): deber de + infinitive is a guess."); continue
            if x: add(s, 'periph', f"«{v} {x[0]}» = must / should: deber + infinitive."); continue
        if l in ('seguir', 'continuar'):
            x = first_form(T, j, ('Ger',), 3)
            if x: add(s, 'periph', f"«{v} {x[0]}» = still …ing / keep …ing."); continue
        if l == 'llevar':
            x = first_form(T, j, ('Ger',), 5)
            if x and re.search(r'(año|mes|semana|día|hora|minuto|rato|tiempo|vida|poco|mucho|rato)', s.lower()):
                add(s, 'periph', f"«{v} … {x[0]}» = have been …ing for (time): llevar + time + -ando/-iendo."); continue
        if l == 'estar' and not is_cond(t):
            x = first_form(T, j, ('Ger',), 3)
            if x: add(s, 'periph', f"«{v} {x[0]}» = is / am / are …ing: estar + -ando/-iendo for an action in progress."); continue
            if w1 == 'a' and w2 == 'punto':
                add(s, 'periph', f"«{v} a punto de …» = about to …"); continue
            x = inf_after('por', 2)
            if x: add(s, 'periph', f"«{v} por {x[0]}» = about to … / still to be …"); continue
        if l in ('andar', 'ir', 'venir') and tense(t) != 'Fut':
            x = first_form(T, j, ('Ger',), 2)
            if x and l != 'ir' or (x and l == 'ir'):
                if x: add(s, 'periph', {'andar': f"«{v} {x[0]}» = going around …ing (andar + -ando).", 'ir': f"«{v} {x[0]}» = gradually …ing (ir + -ando).", 'venir': f"«{v} {x[0]}» = have been …ing (over time, up to now)."}[l]); continue
        if l in ('hacer', 'dejar') and not is_cond(t):
            x = first_form(T, j, ('Inf',), 2)
            if x and (W[j+1] if j + 1 < len(T) else '') not in ('de', 'que', 'a'):
                add(s, 'periph', {'hacer': f"«{v} {x[0]}» = make (someone) …: hacer + infinitive means causing someone to do something (me hizo reír = he made me laugh).", 'dejar': f"«{v} {x[0]}» = let / allow (someone) to …: dejar + infinitive."}[l]); continue
        if l == 'acabar':
            x = first_form(T, j, ('Ger',), 2)
            if x: add(s, 'periph', f"«{v} {x[0]}» = end up …ing: acabar + -ando/-iendo."); continue
        if l == 'pensar':
            x = first_form(T, j, ('Inf',), 2)
            if x and not w1 == 'en': add(s, 'periph', f"«{v} {x[0]}» = plan to …: pensar + infinitive."); continue
        if l == 'quedar':
            x = inf_after('en', 2)
            if x: add(s, 'periph', f"«{v} en {x[0]}» = agree to / arrange to …"); continue

REL_PREP = {'a':'to','de':'of / about','en':'in / on','con':'with','por':'for / through','para':'for','sin':'without','sobre':'about','desde':'from'}
def r_rel(s, T):
    W = words(T); low_s = s.lower()
    for j, t in enumerate(T):
        w = W[j]
        if w in ('quien', 'quienes'):
            pre = low_s[:t[6]].strip()
            if re.search(r'\b(a|de|con|para|por|sin|en|sobre)\s*$', pre):
                p = pre.split()[-1]
                add(s, 'rel', f"«{p} {t[0]}» = {REL_PREP.get(p,p)} whom: «quien» is for people, mostly after a preposition.")
            else:
                add(s, 'rel', f"{q(t[0])} = who / whoever: «quien» refers to people (with no noun before it, it means the one who / whoever).")
        elif w in ('el', 'la', 'los', 'las') and j + 1 < len(T) and W[j+1] in ('que', 'cual', 'cuales'):
            pre = low_s[:t[6]].strip()
            ph = t[0] + ' ' + T[j+1][0]
            if re.search(r'\b(a|de|con|para|por|sin|en|sobre|desde|entre|hacia|según|durante|mediante)\s*$', pre):
                p = pre.split()[-1]
                add(s, 'rel', f"«{p} {ph}» = {REL_PREP.get(p,p)} which / whom: after a preposition Spanish adds el/la/los/las before que (or cual).")
            elif W[j+1] == 'que':
                add(s, 'rel', f"{q(ph)} = the one(s) who / which: el/la/los/las + que with no noun before it.")
            else:
                add(s, 'rel', f"{q(ph)} = which / who: a more formal relative than «que».")
        elif w in ('cuyo', 'cuya', 'cuyos', 'cuyas'):
            add(s, 'rel', f"{q(t[0])} = whose: it agrees with the thing owned, not the owner.")
        elif w == 'donde' and t[2] != 'SCONJ' and j > 0 and T[j-1][2] in ('NOUN', 'PROPN', 'PUNCT', 'ADP', 'ADV') and T[j-1][0].lower() not in ('de','a','por','hasta','desde','para','hacia'):
            if j > 0 and T[j-1][2] == 'NOUN':
                add(s, 'rel', f"«{T[j-1][0]} donde» = where (the place where): «donde» without an accent links a place to what happens there.")

PREP_EN = {'sin': 'without …ing', 'antes de': 'before …ing', 'después de': 'after …ing', 'en vez de': 'instead of …ing', 'en lugar de': 'instead of …ing', 'además de': 'besides …ing', 'a pesar de': 'despite …ing', 'de tanto': 'from so much …ing', 'con solo': 'just by …ing'}
def r_prepinf(s, T):
    low_s = s.lower()
    for j, t in enumerate(T):
        if not (t[2] in ('VERB','AUX') and (vform(t) == 'Inf')): continue
        pre = low_s[:t[6]].rstrip()
        m = re.search(r'(?:^|\W)(al|sin|antes de|después de|en vez de|en lugar de|además de|a pesar de|de tanto|con solo)\s*$', pre)
        if not m: continue
        p = m.group(1)
        if p == 'al':
            add(s, 'prep-inf', f"«al {t[0]}» = when / on …ing: al + infinitive = at the moment of doing it.")
        else:
            add(s, 'prep-inf', f"«{p} {t[0]}» = {PREP_EN[p]}: after a preposition Spanish uses the infinitive where English uses -ing.")

def r_hace(s, T):
    low_s = s.lower()
    for m in re.finditer(r'\b(desde hace|hace|hacía|hará)\s+((?:un|una|dos|tres|cuatro|cinco|seis|siete|ocho|nueve|diez|quince|veinte|treinta|cuarenta|cincuenta|cien|mil|muchos|muchas|mucho|poco|pocos|pocas|unos|unas|varios|varias|algunos|algunas|\d+|más de|casi|como|ya|un par de|media|medio|tanto|tantos|tantas|bastante|bastantes|cuánto|cuántos|cuántas)\s+)*(?:años?|meses|mes|semanas?|días?|horas?|minutos?|segundos?|rato|ratito|ratico|tiempo|siglos?|décadas?|momento|noches?|tiempito|poquito|nada|poco|mucho)\b', low_s):
        k = m.group(1); ph = m.group(0)
        rest = low_s[m.end():]
        if k == 'desde hace':
            add(s, 'hace', f"«{ph}» = for (time), and it's still going on: desde hace + time with the present."); continue
        if re.match(r'\s*que\b', rest):
            add(s, 'hace', f"«{ph} que …» = for (time) / (time) ago: with the present = it's been going on that long; with the preterite = that long ago."); continue
        add(s, 'hace', f"«{ph}» = (time) ago: hace + time after a past verb.")

def r_saber(s, T):
    for j, t in enumerate(T):
        l = lem(t)
        if l not in ('saber', 'conocer') or t[2] not in ('VERB', 'AUX'): continue
        v = t[0]; low_s = s.lower(); after = low_s[t[6] + len(v):].strip()
        if l == 'saber':
            if re.match(r'(a |bien|rico|riquísimo|delicioso|feo|horrible|mal|raro|salado|dulce)\b', after) and not re.search(r'(sé|sabes|sabe|sabemos|saben)\s+(bien|mal)\s+(que|lo|cómo|qué)', low_s):
                add(s, 'saber', f"{q(v)} here = tastes (saber a = taste like; sabe rico = it tastes good)."); continue
            if first_form(T, j, ('Inf',), 2) and not re.match(r'(qué|que|cómo|dónde|cuándo|si|quién|cuál|cuánto)', after):
                add(s, 'saber', f"«{v} {first_form(T, j, ('Inf',), 2)[0]}» = know how to …: saber + infinitive is a skill."); continue
            if tense(t) == 'Past' and mood(t) == 'Ind':
                add(s, 'saber', f"{q(v)} (preterite of saber) = found out."); continue
            add(s, 'saber', f"{q(v)} (saber) = know a fact or information (saber que…, saber dónde…). For people and places it's «conocer»."); continue
        if tense(t) == 'Past' and mood(t) == 'Ind':
            add(s, 'saber', f"{q(v)} (preterite of conocer) = met (for the first time)."); continue
        add(s, 'saber', f"{q(v)} (conocer) = know / be familiar with a person, place or thing, or meet someone. For facts it's «saber».")

SE_ONE_V = {'poder','decir','hablar','ver','notar','vender','rentar','alquilar','necesitar','buscar','permitir','prohibir','entregar','pagar','aceptar','cobrar','usar','hacer','escribir','pronunciar','comer','vivir','trabajar','saber','esperar','cocinar','preparar','servir','incluir','abrir','cerrar','llegar','entrar','respirar','oír','escuchar','pedir','recomendar','reciclar','dar','sacar','tomar','beber','conseguir','encontrar','hacer','requerir','recoger','echar','acostumbrar','agradecer','aprender','cancelar','cambiar','calcular','cocer','compartir','considerar','cumplir','debe','deber','dejar','entender','evitar','explicar','firmar','mandar','mostrar','ofrecer','organizar','pensar','perder','preferir','presentar','prestar','reservar','respetar','resolver','revisar','sugerir','tratar','valorar','llenar','armar','aplicar','atender','anunciar','baila','bailar','celebrar','cuidar','decidir','descansar','disfrutar','estudiar','festejar','jugar','leer','limpiar','manejar','mover','nadar','pintar','planear','practicar','probar','producir','recibir','repetir','sembrar','tirar','usar','viajar','visitar','votar'}
def r_seone(s, T):
    W = words(T)
    for j, t in enumerate(T):
        if W[j] != 'se' or t[4] not in ('expl:pass', 'expl:impers'): continue
        v = T[t[5]]
        if not isverb(v): continue
        nb = W[max(0, j-1):j+3]
        if any(x in ('me','te','le','les','nos','lo','la','los','las') for x in W[j+1:j+2]): continue
        if 'Person=3' not in v[3] and vform(v) != 'Inf': continue
        vl = lem(v)
        if vl not in SE_ONE_V: continue
        if any(T[k][4] == 'nsubj' and (T[k][0].lower() in PERSON_P or T[k][2] == 'PROPN' or T[k][0].lower() in PERSONAL_NOUNS) for k in children(T, T.index(v))): continue
        if vl == 'llamar': continue
        if vl == 'hacer' and re.search(r'\bse \w+ (pasar|el|la|los|las)\b', s.lower()): continue
        if is_subj(v) and re.search(r'(^|[.;:!?¡¿,]\s*)(y\s+|pero\s+)?(no\s+)?se\s*$', s.lower()[:t[6]+2]): continue
        if vl == 'ver' and re.search(r'\bse\s+(ve|veía|vio|verá|vería|ven|veían)\s+(muy\s+|tan\s+|súper\s+|re\s+)?(bien|mal|lindo|linda|bonito|bonita|guapo|guapa|cansado|cansada|feliz|contento|contenta|triste|joven|mayor|delgado|delgada|bien|rico|rica|preocupado|preocupada|nervioso|nerviosa|rara|raro|diferente|igual|mejor|peor)', s.lower()):
            add(s, 'se-one', f"«se {v[0]} …» = it looks / you look …: here «se ve» describes how something or someone looks."); continue
        plur = 'Number=Plur' in v[3]
        ph = span(s, t, v)
        if vl == 'tratar' and re.search(r'\bse trata(ba|ría|rá)? de\b', s.lower()):
            add(s, 'se-one', f"«{ph} de» = it's about / it's a matter of: impersonal se, no subject."); continue
        add(s, 'se-one', f"«{ph}» with no one named as doing it: Spanish uses se where English says you, one, they, or the passive (se habla español = Spanish is spoken)." + (" The verb is plural because the thing is plural." if plur else ""))

def r_verbse(s, T):
    W = words(T)
    for j, t in enumerate(T):
        if not isverb(t): continue
        l = lem(t)
        if l not in PRONOMINAL or not PRONOMINAL[l][1]: continue
        cl = enclitics(t)
        refl = None
        per = re.search(r'Person=(\d)', t[3]); per = per.group(1) if per else ''
        num = 'Plur' if 'Number=Plur' in t[3] else 'Sing'
        want = {('1','Sing'):'me', ('2','Sing'):'te', ('3','Sing'):'se', ('1','Plur'):'nos', ('2','Plur'):'os', ('3','Plur'):'se'}.get((per, num))
        if cl and cl[0] in PRON_SE: refl = cl[0]
        else:
            k = j - 1
            prev = []
            while k >= 0 and W[k] in ('me','te','se','nos','os','lo','la','los','las','le','les','no','ya','también','nunca','siempre') and len(prev) < 4:
                prev.insert(0, W[k]); k -= 1
            ps = [p for p in prev if p in PRON_SE]
            # clitic climbing: "me voy a quedar" / "se puede ir"
            if not ps and T[j][4] in ('xcomp','ccomp') :
                h = t[5]; k = h - 1; pv = []
                while k >= 0 and W[k] in ('me','te','se','nos','os','no','ya','lo','la') : pv.insert(0, W[k]); k -= 1
                ps = [p for p in pv if p in PRON_SE]
            if ps:
                if len([p for p in prev if p in ('me','te','le','les','nos')]) and 'se' in ps and ps[0] == 'se' and len(ps) > 1: continue  # accidental se me olvidó
                refl = ps[0]
                if want and refl != want and vform(t) == 'Fin': continue
                if refl == 'se' and any(p in ACC for p in prev): continue  # se lo = le lo
        if not refl: continue
        if l == 'dar' and not re.search(r'\bcuenta\b', s.lower()[t[6]:t[6]+30]): continue
        if refl == 'se' and l in ('perder','ir','hacer','poner','volver','encontrar','levantar','sentar','quitar','comer','tomar','meter','echar','olvidar','llevar','probar','jugar','salir','pasar','creer','aprovechar','animar','ocupar','tratar','acordar','caer','morir','fijar','sentir','llamar','despedir','negar','preocupar','casar','despertar','parecer','dormir','quedar','volver','reír','dedicar','cansar') and l not in ('acordar','quedar','llamar','sentir','parecer','dormir','despertar','dedicar','casar','preocupar','reír','despedir','negar','fijar','cansar'):
            continue
        nxt = s.lower()[t[6] + len(t[0]):].strip()
        if refl == 'se' and re.search(r'\bse\s+(me|te|le|les|nos)\s+(\w+\s+)?' + re.escape(t[0].lower()) + r'\b', s.lower()): continue
        if refl == 'se' and l == 'llamar' and re.search(r'\b(se llama(n|ba)?)\s+(a|al)\b', s.lower()): continue
        a, b = PRONOMINAL[l]
        add(s, 'verb-se', f"{q(t[0])} → {b}" + (f" (compare {a})." if a else "."))

def r_accid(s, T):
    W = words(T)
    for j in range(len(T) - 2):
        if W[j] == 'se' and W[j+1] in ('me','te','le','les','nos','os'):
            v = T[j+2] if isverb(T[j+2]) else (T[j+3] if j + 3 < len(T) and isverb(T[j+3]) else None)
            if not v: continue
            vl = lem(v)
            if vl == 'ocurrir':
                add(s, 'accid', f"«se {W[j+1]} {v[0]}» = it occurred to (someone): the idea is the subject and «{W[j+1]}» is the person it came to."); continue
            if vl in ACCID_V and vl not in ('hacer', 'antojar', 'subir', 'bajar', 'nublar', 'ir' if 'va a' in s.lower() else '__'):
                add(s, 'accid', f"«se {W[j+1]} {v[0]}»: the thing is the subject and «{W[j+1]}» is the person it happened to — it wasn't on purpose (se me olvidó = I forgot, it slipped my mind).")

GEN_V = {'gustar','encantar','interesar','fascinar','molestar','preocupar','aburrir','importar','apasionar','chocar','caer','disgustar'}
BARE_V = {'tener','haber','incluir','necesitar','querer','buscar','traer','vender','comprar','pedir','usar','tomar','comer','beber'}
def r_article(s, T):
    for j, t in enumerate(T):
        if t[2] != 'NOUN': continue
        h = T[t[5]]
        dets = [T[k] for k in children(T, j) if T[k][4] in ('det', 'nummod', 'amod') and T[k][2] in ('DET', 'NUM', 'PRON')]
        if lem(h) in ('tener', 'haber') and t[0].lower() in ('razón','hambre','sed','frío','calor','miedo','sueño','prisa','suerte','cuidado','ganas','éxito','lugar','sentido','vergüenza','pena','gracia','cabida','remedio','culpa','idea','que','derecho','fama','fe','prioridad','importancia','solución','arreglo'): continue
        if t[4] == 'obj' and isverb(h) and lem(h) in BARE_V and not dets and not any(T[k][4] in ('case',) for k in children(T, j)):
            if j > 0 and T[j-1][2] in ('DET','NUM','PRON','ADJ') and T[j-1][5] == j: continue
            if t[0][0].isupper() and j > 0: continue
            if abs(T.index(h) - j) > 2: continue
            add(s, 'article', f"«{span(s, h, t)}» has no article: an amount or kind in general, not a specific one (tiene seguro, hay agua, necesito ayuda).")
        if t[4] == 'nsubj' and isverb(h) and lem(h) in GEN_V and any(d[0].lower() in ('el','la','los','las') for d in dets):
            d = [d for d in dets if d[0].lower() in ('el','la','los','las')][0]
            add(s, 'article', f"«{d[0]} {t[0]}» with {q(lem(h))}: Spanish uses el/la/los/las for things in general (me gusta el café = I like coffee), where English has no article.")

FUTP = {'ser','estar','haber','tener','andar','costar','pasar','querer','poder','saber','llegar','venir','hacer','ir','pensar','valer','quedar','decir'}
def r_futprob(s, T):
    low_s = s.lower()
    for j, t in enumerate(T):
        if not isverb(t) or tense(t) != 'Fut' or mood(t) != 'Ind': continue
        if lem(t) not in FUTP: continue
        pre = low_s[:t[6]]
        if not ('?' in low_s[t[6]:] and '¿' in pre): continue
        q0 = pre[pre.rfind('¿'):]
        if re.search(r'\b(crees|cree|creen|piensas|piensa|si|cuándo)\b', q0): continue
        w = t[0].lower()
        nxt = low_s[t[6] + len(w):]
        if re.search(r'¿\s*(y\s+)?no\s*$', q0) and w == 'será':
            add(s, 'fut-prob', "«¿No será…?» = could it be (that) …?: the future here is a guess about now, not a future event."); continue
        if lem(t) == 'haber' and re.match(r'\s+\w+(ado|ido|to|cho|so)\b', nxt):
            add(s, 'fut-prob', f"«{w}{re.match(r'\s+\w+', nxt).group(0)}» in a question = I wonder what / whether … happened: the future perfect makes a guess about the past."); continue
        if re.search(r'¿\s*(y\s+)?(qué|dónde|quién|cómo|cuánto|cuál)?\s*$', q0) or re.search(r'¿\s*(y\s+)?(qué|dónde|quién|cómo|cuánto|cuál)?\s*(le|te|me|lo|la|se)?\s*$', q0):
            if lem(t) in ('ser', 'haber', 'estar', 'valer', 'tener', 'andar', 'costar', 'pasar'):
                add(s, 'fut-prob', f"«¿{t[0]}…?» = I wonder … / could it be …?: in a question, the future often wonders about now rather than asking about the future."); continue

def r_comp(s, T):
    low_s = s.lower()
    for m in re.finditer(r'\btan\s+(\w+)\s+como\b', low_s):
        add(s, 'comp', f"«tan {m.group(1)} como» = as {m.group(1)} as: equal comparison."); 
    for m in re.finditer(r'\btanto|tanta|tantos|tantas\b', low_s):
        if re.search(r'\b(tanto|tanta|tantos|tantas)\s+(\w+\s+){0,2}como\b', low_s[m.start():m.start()+40]):
            add(s, 'comp', "«tanto … como» = as much / as many … as (tanto agrees with the noun: tantas horas como…)."); break
    for m in re.finditer(r'\b(más|menos)\s+(\w+\s+){0,2}?(que|de)\s', low_s):
        w = m.group(3); frag = m.group(0).strip()
        if w == 'de' and re.match(r'(más|menos)\s+de\s+(lo que|la que|el que|los que|las que|\d|un|una|dos|tres|cuatro|cinco|seis|siete|ocho|nueve|diez|veinte|treinta|cien|mil|media|medio)', frag + ' ' + low_s[m.end():m.end()+12]):
            if re.match(r'(más|menos)\s+de\s+(lo|la|el|los|las) que', low_s[m.start():m.start()+25]):
                add(s, 'comp', "«más / menos de lo que …» = more / less than …: before a whole clause, «de lo que», not «que».")
            else:
                add(s, 'comp', "«más / menos de» + a number = more / less than (más de diez = more than ten).")
        elif w == 'que' and re.search(r'(^|[.;:!?¡¿,]\s*)$', low_s[:m.start()]) and frag.startswith('más que'):
            add(s, 'comp', "«Más que X, …» = rather than X / more than X, …: reframing, not a plain comparison.")
        elif w == 'que' and not re.search(r'\b(nada|nadie|nunca|no)\s+(\w+\s+){0,2}más\s+que', low_s[max(0,m.start()-20):m.end()]):
            add(s, 'comp', f"«{frag}» = more / less … than: más / menos + adjective, noun or adverb + que.")
    for m in re.finditer(r'\b(mejor|peor|mayor|menor)\s+que\b', low_s):
        if re.search(r'\blo\s+$', low_s[:m.start()]): continue
        nxt = [t for t in T if t[6] > m.end()][:3]
        if nxt and any(isverb(t) and vform(t) == 'Fin' for t in nxt[:2]): continue
        add(s, 'comp', f"«{m.group(1)} que» = {dict(mejor='better',peor='worse',mayor='older / bigger',menor='younger / smaller')[m.group(1)]} than: irregular comparatives (not «más bueno»).")
    for m in re.finditer(r'\bcuanto\s+(más|menos)\b', low_s):
        add(s, 'comp', "«cuanto más …, más …» = the more …, the more …"); break
    if re.search(r'\b\w+ísim[oa]s?\b', low_s) and not re.search(r'\b(mismísim|muchísim)', low_s[:0]):
        mm = re.search(r'\b(\w+ísim[oa]s?)\b', low_s)
        add(s, 'comp', f"«{mm.group(1)}» = very / extremely …: -ísimo on an adjective or adverb is stronger than muy.")

def run():
    for s, T in P.items():
        try:
            r_pronouns(s, T); r_selo(s, T); r_subj(s, T); r_imper(s, T); r_cond(s, T); r_perfect(s, T); r_imppret(s, T)
            r_serestar(s, T); r_porpara(s, T); r_persa(s, T); r_loneut(s, T); r_periph(s, T); r_rel(s, T); r_prepinf(s, T)
            r_hace(s, T); r_saber(s, T); r_comp(s, T); r_seone(s, T); r_verbse(s, T); r_accid(s, T); r_article(s, T); r_futprob(s, T)
        except Exception as e:
            print('ERR', s, repr(e)); raise
run()
TAGS.clear(); REVIEW.clear(); run()
if __name__ == '__main__':
    c = collections.Counter(x[0] for L in TAGS.values() for x in L)
    print(len(TAGS), sum(c.values())); print(c.most_common())
    print({k: len(v) for k, v in REVIEW.items()})
    json.dump(TAGS, open(WORK + '/tags.json', 'w'), ensure_ascii=False)
    json.dump(REVIEW, open(WORK + '/review.json', 'w'), ensure_ascii=False)
