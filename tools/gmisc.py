"""Chips for personal a, lo + adjective / lo que / lo de, relatives, preposition + infinitive, comparisons,
impersonal se and the article. Only uses listed in the PCIC Gramática; each template is one PCIC item (REFS)."""
import re
from gcore import lemma_agreed, heads_agree

REFS = {
    'pa_pers': 'PCIC A2 Gramática 12.2.2 «OD de persona con preposición a: Hoy he visto a Almudena en el cine»; A1 «OD de persona sin preposición: Tengo dos hermanos»',
    'lo_adj': 'PCIC B2 Gramática 3.1 «El neutro lo con adjetivo, con preposición de: lo interesante, lo mejor, lo peor, lo de ayer»',
    'lo_que': 'PCIC C1 Gramática 7.2 «En especificativas restrictivas sin antecedente expreso con lo que: Lo que dices es una tontería»',
    'lo_cuanto': 'PCIC C1 Gramática 3.1 «Con proposición relativa. Con el neutro lo: Lo mal que cantó»',
    'rel_prep': 'PCIC B2 Gramática 7.2 «El que, la que… Precedido de preposición: Los chicos de los que te hablé» «el lápiz con el que escribo»',
    'rel_sin': 'PCIC B2 Gramática 7.2 «Sin antecedente expreso: El que asistió ayer a la cena fue el menos indicado» «Quien asistió…»',
    'rel_quien': 'PCIC B1 Gramática 7.2 «Oposición que / quien: el chico que saludaste / el chico a quien saludaste»',
    'rel_expl': 'PCIC B2 Gramática 7.2 «En relativas explicativas: Esa chica, que es mi vecina, es muy simpática»',
    'rel_donde': 'PCIC B1 Gramática 8.8 «Relativo donde: Allí es donde voy»',
    'pi_antes': 'PCIC A2 Gramática 15.3.1 «antes de / después de + infinitivo: Me lavo los dientes antes de acostarme. A veces doy un paseo después de cenar»',
    'pi_al': 'PCIC B1 Gramática 15.3.1 «al + infinitivo: Al llegar, lo vi [= Cuando llegué lo vi]»',
    'pi_sin': 'PCIC B2 Gramática 9.4.1 «al yo decir, con ella volver, sin tú querer»',
    'cmp_mas': 'PCIC A2 Gramática 2.5 «Comparativo de superioridad más… que; de inferioridad menos… que»',
    'cmp_tan': 'PCIC A2 Gramática 2.5 «De igualdad: tan… como»; B1 «igual de»',
    'cmp_irr': 'PCIC A2 Gramática 2.5 «Comparativos cultos latinos más frecuentes: mejor, peor, mayor, menor»',
    'cmp_de': 'PCIC B1 Gramática 6 «No cuesta más de 20 euros»; B2 2.5 «Es más guapo de lo que me dijiste»; C1 «Sabe más de lo que esperaba»',
    'cmp_isimo': 'PCIC B1 Gramática 2.5 «Superlativo absoluto: sufijo -ísimo: guapísimo, buenísimo»',
    'cmp_sup': 'PCIC B1 Gramática 2.5 «Superlativo relativo: el más / menos… de»',
    'cmp_cuanto': 'PCIC C2 Gramática 15.3.8 «cuanto más / menos, con sentido de progresión: Hará menos cuanto más le pidas»; Funciones C1 «Cuanto más / menos…, más / menos me gusta»',
    'se_imp': 'PCIC B1 Gramática 7.1 / 13.3 «Forma se en impersonales y pasivas reflejas: En este restaurante se come muy bien. Se venden pisos.»',
    'art_gustar': 'PCIC A1 Gramática 3.1 «Obligatorio con sustantivo sujeto en construcciones con el verbo gustar: Me gusta la paella»; 3.3 «*Me gusta paella»; A2 «apetecer, encantar: Me encanta la paella»',
    'art_haber': 'PCIC A1 Gramática 3.1 «Incompatibilidad general con el verbo haber: *Ahí hay la mesa. / Ahí está la mesa»; 3.3 «Hay árboles en la plaza. No hay leche en la nevera»',
    'art_cuerpo': 'PCIC A2 Gramática 3.1 «Posesión inalienable: Me duele la cabeza»; 4 «Sustitución del posesivo por un artículo con partes del cuerpo»',
}

PERSON_N = {'mamá', 'papá', 'madre', 'padre', 'hijo', 'hija', 'hijos', 'hijas', 'hermano', 'hermana', 'hermanos', 'hermanas',
            'abuelo', 'abuela', 'abuelos', 'tío', 'tía', 'primo', 'prima', 'amigo', 'amiga', 'amigos', 'amigas', 'jefe', 'jefa',
            'doctor', 'doctora', 'médico', 'médica', 'profesor', 'profesora', 'vecino', 'vecina', 'vecinos', 'novio', 'novia',
            'esposo', 'esposa', 'marido', 'mujer', 'niño', 'niña', 'niños', 'niñas', 'señor', 'señora', 'chico', 'chica',
            'cliente', 'clientes', 'gente', 'persona', 'personas', 'compañero', 'compañera', 'compañeros', 'gerente', 'técnico',
            'encargado', 'encargada', 'supervisor', 'supervisora', 'policía', 'abogado', 'abogada', 'pareja', 'familia',
            'bebé', 'empleado', 'empleada', 'empleados', 'paciente', 'pacientes', 'alumno', 'alumna', 'alumnos', 'dueño', 'dueña',
            'hombre', 'mujeres', 'hombres', 'sobrino', 'sobrina', 'suegra', 'suegro', 'nieto', 'nieta', 'nietos', 'testigo', 'ladrón'}
OPIN_PRON = {'alguien', 'nadie', 'todos', 'todas', 'ella', 'él', 'ellos', 'ellas', 'usted', 'ustedes', 'mí', 'ti', 'nosotros', 'quien'}
BODY = {'cabeza', 'espalda', 'pierna', 'piernas', 'brazo', 'brazos', 'mano', 'manos', 'pie', 'pies', 'estómago', 'muela',
        'muelas', 'diente', 'dientes', 'garganta', 'oído', 'oídos', 'ojo', 'ojos', 'rodilla', 'rodillas', 'cuello', 'pecho',
        'barriga', 'tobillo', 'hombro', 'hombros', 'dedo', 'dedos', 'cara', 'nariz', 'boca', 'corazón', 'pelo', 'uña', 'muñeca',
        'cadera', 'panza', 'codo', 'oreja', 'orejas', 'labio', 'labios', 'piel', 'cintura', 'frente'}
GUSTAR = {'gustar', 'encantar', 'apetecer', 'fascinar', 'interesar', 'molestar', 'importar', 'preocupar', 'aburrir', 'doler'}
IRR = {'mejor': 'better', 'peor': 'worse', 'mayor': 'older / bigger', 'menor': 'younger / smaller',
       'mejores': 'better', 'peores': 'worse', 'mayores': 'older / bigger', 'menores': 'younger / smaller'}


CHANGE = {'acabar', 'terminar', 'torcer', 'abrir', 'cerrar', 'mover', 'llenar', 'vaciar', 'apagar', 'encender', 'quemar',
          'secar', 'mojar', 'ensuciar', 'enfriar', 'calentar', 'salir', 'mejorar', 'empeorar', 'complicar', 'arreglar',
          'resolver', 'cancelar', 'retrasar', 'atrasar', 'adelantar', 'llevar', 'convertir', 'hundir', 'derrumbar', 'caer',
          'parar', 'detener', 'cortar', 'borrar', 'pasar', 'colgar', 'trabar', 'bloquear', 'descomponer', 'dañar', 'estropear',
          'agotar', 'acumular', 'extender', 'reducir', 'aumentar', 'notar', 'ver', 'oír', 'escuchar'}


SE_V = {'vender', 'alquilar', 'hablar', 'necesitar', 'buscar', 'comer', 'vivir', 'trabajar', 'decir', 'usar', 'utilizar',
        'permitir', 'prohibir', 'aceptar', 'admitir', 'recomendar', 'ofrecer', 'pagar', 'cobrar', 'entregar', 'servir',
        'preparar', 'escribir', 'pronunciar', 'saber', 'esperar', 'entender', 'requerir', 'exigir', 'solicitar', 'dormir',
        'llegar', 'respirar', 'tratar', 'considerar', 'calcular', 'construir', 'cocinar', 'beber', 'tomar', 'aprender',
        'enseñar', 'celebrar', 'acostumbrar', 'regalar', 'reservar', 'reciclar', 'cultivar', 'producir', 'fabricar'}


def clause_cmd(T, j):
    """«no se crea…», «siéntese»: the se belongs to a command"""
    return T[j + 1].feat('Mood') in ('Imp', 'Sub') and (j == 0 or T[j - 1].low in ('no', ',', '.', '¡', '¿'))


def q(w):
    return '«' + w + '»'


def span(s, T, a, b):
    return s[T[a].start:T[b].start + len(T[b].text)]


def both_dep(t):
    return t.sp_dep if t.st and t.st[0]['dep'].split(':')[0] == t.sp_dep.split(':')[0] else None


def r_misc(s, T, prev, add, REVIEW, STATS):
    low = s.lower()
    n = len(T)
    for j, t in enumerate(T):
        w = t.low
        nx = T[j + 1] if j + 1 < n else None
        # ---------------- personal a: verb + a + person as the direct object (both parsers: obj)
        if w == 'a' and nx is not None and j > 0:
            k = j + 1
            while k < n and T[k].pos() in ('DET',) or k < n and T[k].low in ('mi', 'tu', 'su', 'mis', 'tus', 'sus', 'nuestro', 'nuestra', 'nuestros', 'nuestras', 'este', 'esta', 'ese', 'esa', 'esos', 'esas', 'estos', 'estas'):
                k += 1
            if k < n and (T[k].low in PERSON_N or T[k].low in ('alguien', 'nadie') or T[k].pos() == 'PROPN' and T[k].text[:1].isupper()):
                o = T[k]
                if both_dep(o) == 'obj' and heads_agree(o, T) is not None and T[heads_agree(o, T)].isverb() and heads_agree(o, T) < j:
                    v = heads_agree(o, T)
                    L = lemma_agreed(T[v])
                    if L and L not in ('ser', 'estar', 'parecer', 'gustar', 'tener', 'haber'):
                        add(s, 'pers-a', f"«{span(s, T, v, k)}»: when the direct object is a person, Spanish puts «a» before it (Hoy he visto a Almudena en el cine). Things take no «a».", 'pa_pers')
            continue
        # ---------------- lo + adjective / lo de / lo que / lo + adj + que
        if w == 'lo' and nx is not None and not nx.isverb() and nx.low not in ('me', 'te', 'se', 'le', 'nos', 'les', 'lo', 'la') and not (j > 0 and T[j - 1].low in ('se', 'me', 'te', 'nos')):
            if nx.low == 'que':
                add(s, 'lo-neut', f"«lo que» = what / the thing that (not in a question) (Lo que dices es una tontería).", 'lo_que')
            elif nx.low == 'de':
                add(s, 'lo-neut', f"{q(span(s, T, j, j + 1))} = the matter of / the thing about (lo de ayer).", 'lo_adj')
            elif nx.pos() in ('ADJ', 'ADV') or nx.low in ('más', 'menos', 'mejor', 'peor'):
                k = j + 1
                while k < n and (T[k].low in ('más', 'menos', 'muy', 'tan') or T[k].pos() == 'ADV' and k == j + 1 and T[k + 1:k + 2] and T[k + 1].pos() == 'ADJ'):
                    k += 1
                if k < n and T[k].pos() in ('ADJ', 'ADV') or k < n and T[k].low in ('mejor', 'peor'):
                    if k + 1 < n and T[k + 1].low == 'que' and T[k].low not in ('mejor', 'peor', 'mismo', 'único', 'máximo', 'mínimo', 'primero', 'último', 'poco', 'mucho', 'demás', 'suficiente', 'necesario', 'menos', 'más', 'normal', 'bueno', 'malo', 'importante', 'principal', 'raro', 'curioso', 'interesante', 'triste', 'peor') and not (j > 0 and T[j - 1].low in ('a', 'por')):
                        add(s, 'lo-neut', f"{q(span(s, T, j, k + 1))} … = how …: lo + adjective / adverb + que (Lo mal que cantó).", 'lo_cuanto')
                    elif not (j > 0 and T[j - 1].low in ('a', 'por', 'de')) and T[k].low not in ('mismo',):
                        add(s, 'lo-neut', f"{q(span(s, T, j, k))} = the … thing / part: lo + adjective, with no noun (lo interesante, lo mejor, lo peor).", 'lo_adj')
            continue
        # ---------------- relatives
        if w in ('que', 'quien', 'quienes', 'cual', 'cuales') and j > 0:
            p = T[j - 1].low
            pp = T[j - 2].low if j > 1 else ''
            if w == 'que' and p in ('el', 'la', 'los', 'las') and pp in ('de', 'con', 'en', 'para', 'por', 'a', 'sobre', 'sin', 'desde', 'hacia', 'entre', 'según'):
                if T[j - 1].sp_pos == 'DET' and j > 2 and T[j - 3].pos() in ('NOUN', 'PRON', 'PROPN'):
                    add(s, 'rel', f"{q(span(s, T, j - 2, j))}: after a preposition, the relative is el / la / los / las que, agreeing with the noun (la casa de la que te hablé; el lápiz con el que escribo).", 'rel_prep')
            elif w == 'que' and p in ('el', 'la', 'los', 'las') and (j == 1 or T[j - 2].text in ('.', ',', ';', '¿', '¡', ':', '—') or pp in ('y', 'pero', 'que', 'es', 'son', 'fue', 'era')) and T[j - 1].sp_pos in ('DET', 'PRON'):
                if j + 1 < n and T[j + 1].isverb():
                    add(s, 'rel', f"{q(span(s, T, j - 1, j))} with no noun before it = the one who / the one that (El que asistió ayer a la cena fue el menos indicado).", 'rel_sin')
            elif w in ('quien', 'quienes') and p in ('a', 'con', 'de', 'en', 'para', 'por') and j > 1 and (T[j - 2].low in PERSON_N or T[j - 2].low in ('alguien', 'nadie', 'persona', 'personas') or T[j - 2].pos() == 'PROPN'):
                add(s, 'rel', f"{q(span(s, T, j - 1, j))}: quien refers back to a person, here after a preposition (el chico a quien saludaste).", 'rel_quien')
            elif w == 'que' and p == ',' and j > 1 and T[j - 2].pos() in ('NOUN', 'PROPN', 'PRON') and both_dep(T[j]) is not None and j + 1 < n and T[j + 1].isverb():
                # explicativa: relative clause between commas adding information
                if any(x.text == ',' for x in T[j + 1:]) or T[-1].text in ('.', '!', '?'):
                    if T[j - 2].pos() == 'PROPN' or T[j - 2].low in ('yo', 'tú', 'usted', 'él', 'ella', 'nosotros', 'ustedes'):
                        add(s, 'rel', f"«, que …»: a relative clause between commas adds extra information about something already identified (Esa chica, que es mi vecina, es muy simpática).", 'rel_expl')
            continue
        # ---------------- preposition + infinitive
        if nx is not None and nx.feat('VerbForm') == 'Inf' and nx.isverb():
            if w == 'al' and t.pos() in ('ADP', None):
                add(s, 'prep-inf', f"{q(span(s, T, j, j + 1))} = when / on …ing: al + infinitive (Al llegar, lo vi = Cuando llegué, lo vi).", 'pi_al')
                continue
            if w == 'de' and j > 0 and T[j - 1].low in ('antes', 'después'):
                add(s, 'prep-inf', f"{q(span(s, T, j - 1, j + 1))}: after antes de / después de, Spanish uses the infinitive where English uses -ing (antes de acostarme, después de cenar).", 'pi_antes')
                continue
            if w == 'sin' and t.pos() == 'ADP':
                add(s, 'prep-inf', f"{q(span(s, T, j, j + 1))} = without …ing: after a preposition, Spanish uses the infinitive (sin tú querer).", 'pi_sin')
                continue
        # ---------------- comparisons
        if w in ('más', 'menos') and j + 1 < n:
            # más / menos … que (within 4 words), not «más de», not «lo más»
            for k in range(j + 1, min(n, j + 5)):
                if T[k].text in (',', '.', ';', '?', '!'):
                    break
                if T[k].low in ('lo', 'remedio', 'nada', 'nadie') or T[k].low == 'de' and k > j + 1:
                    break
                if T[k].low == 'que' and T[k].sp_pos in ('SCONJ', 'CCONJ') and T[k].st and T[k].st[0]['upos'] in ('SCONJ', 'CCONJ') and T[j + 1].pos() in ('ADJ', 'ADV', 'NOUN', 'DET') and not (j > 0 and T[j - 1].low in ('lo', 'no', 'nada')):
                    add(s, 'comp', f"«{w} … que» = {'more' if w == 'más' else 'less'} … than (más… que, menos… que).", 'cmp_mas')
                    break
                if T[k].low == 'de' and k == j + 1 and k + 1 < n and (T[k + 1].pos() == 'NUM' or T[k + 1].low.isdigit() or T[k + 1].low in ('lo',)):
                    if T[k + 1].low == 'lo' and k + 2 < n and T[k + 2].low == 'que':
                        add(s, 'comp', f"«{w} de lo que» = {'more' if w == 'más' else 'less'} than (+ a whole clause) (Es más guapo de lo que me dijiste).", 'cmp_de')
                    elif T[k + 1].low != 'lo':
                        add(s, 'comp', f"{q(span(s, T, j, k + 1))}: before a number, «than» is «de», not «que» (No cuesta más de 20 euros).", 'cmp_de')
                    break
            continue
        if w == 'tan' and j + 2 < n:
            for k in range(j + 2, min(n, j + 5)):
                if T[k].low == 'de':
                    break
                if T[k].low == 'como' and T[j + 1].pos() in ('ADJ', 'ADV'):
                    add(s, 'comp', f"«tan … como» = as … as (tan… como).", 'cmp_tan')
                    break
            continue
        if w == 'igual' and nx is not None and nx.low == 'de' and j + 2 < n and T[j + 2].pos() == 'ADJ':
            add(s, 'comp', f"{q(span(s, T, j, j + 2))} = just as …, equally … (igual de).", 'cmp_tan')
            continue
        if w in IRR and t.pos() in ('ADJ', 'ADV') and nx is not None and nx.low == 'que' and not (j + 2 < n and T[j + 2].isverb()) and not (w.startswith(('mayor', 'menor')) and j > 0 and T[j - 1].pos() == 'NOUN') and not (j > 0 and (T[j - 1].low in ('lo', 'el', 'la', 'los', 'las') or lemma_agreed(T[j - 1]) == 'ser')):
            add(s, 'comp', f"{q(t.text)} = {IRR[w]}: an irregular comparative (mejor, peor, mayor, menor) + que = than.", 'cmp_irr')
            continue
        if w in ('el', 'la', 'los', 'las') and nx is not None and nx.low in ('más', 'menos') and j + 3 < n and T[j + 2].pos() == 'ADJ' and T[j + 3].low in ('de', 'del'):
            add(s, 'comp', f"{q(span(s, T, j, j + 3))} = the most / least … of / in (el más / menos… de).", 'cmp_sup')
            continue
        if w == 'cuanto' and nx is not None and nx.low in ('más', 'menos'):
            add(s, 'comp', f"«cuanto {nx.low} …, más / menos …» = the more / less …, the more / less … (Hará menos cuanto más le pidas).", 'cmp_cuanto')
            continue
        if re.search(r'ísim[oa]s?$', w) and t.pos() in ('ADJ', 'ADV') and len(w) > 6:
            add(s, 'comp', f"{q(t.text)}: -ísimo = very, extremely (guapísimo, buenísimo).", 'cmp_isimo')
            continue
        # ---------------- impersonal / passive se: se + 3rd person verb, no subject both parsers find
        if w == 'se' and nx is not None and nx.isverb() and nx.feat('Person') == '3' and nx.feat('VerbForm') == 'Fin':
            v = j + 1
            L = lemma_agreed(nx)
            if not L or L in CHANGE or L in ('ir', 'quedar', 'poner', 'sentir', 'llamar', 'dar', 'tratar', 'parecer', 'encontrar', 'volver', 'hacer', 'casar', 'morir', 'acordar', 'preocupar', 'enojar', 'caer', 'romper', 'perder', 'olvidar', 'notar'):
                continue
            subj = [x for x in T if x.sp_head == v and x.sp_dep.startswith('nsubj') and x.st and x.st[0]['dep'].startswith('nsubj') and x.st[0].get('head_tok') == v]
            any_subj = [x for x in T if (x.sp_head == v and x.sp_dep.startswith('nsubj')) or (x.st and x.st[0]['dep'].startswith('nsubj') and x.st[0].get('head_tok') == v)]
            if j > 0 and T[j - 1].low in ('me', 'te', 'le', 'les', 'nos', 'lo', 'la', 'los', 'las'):
                continue
            # the se must be the impersonal / passive marker in Stanza (expl:pv / expl:impers / expl:pass) and no subject that is a person
            st = t.st[0]['dep'] if t.st else ''
            modal = L in ('poder', 'deber', 'soler', 'necesitar') and j + 2 < n and T[j + 2].feat('VerbForm') == 'Inf'
            if (modal or L in SE_V) and st in ('expl:impers', 'expl:pass', 'expl:pv', 'expl') and not [x for x in any_subj if x.pos() in ('PROPN', 'PRON') or x.low in PERSON_N] and not clause_cmd(T, j):
                add(s, 'se-one', f"{q(span(s, T, j, v))}: «se» + verb with no one named as doing it = people in general / it is done (En este restaurante se come muy bien. Se venden pisos).", 'se_imp')
            continue
        # ---------------- article
        if t.isverb():
            L = lemma_agreed(t)
            if L in GUSTAR and L != 'doler' and j + 2 < n and T[j + 1].low in ('el', 'la', 'los', 'las') and T[j + 2].pos() == 'NOUN' and j > 0 and T[j - 1].low in ('me', 'te', 'le', 'nos', 'les'):
                add(s, 'article', f"{q(span(s, T, j, j + 2))}: with gustar / encantar, the thing liked takes el / la even when it's general (Me gusta la paella; never *Me gusta paella).", 'art_gustar')
            elif L == 'doler' and j + 2 < n and T[j + 1].low in ('el', 'la', 'los', 'las') and T[j + 2].low in BODY:
                add(s, 'article', f"{q(span(s, T, j, j + 2))}: parts of the body take el / la, not mi / tu (Me duele la cabeza).", 'art_cuerpo')
            elif t.low in ('hay', 'había', 'habrá', 'haya', 'hubo', 'habría', 'hubiera') and L == 'haber' and j + 1 < n and T[j + 1].pos() == 'NOUN' and T[j + 1].low not in ('que', 'tiempo'):
                add(s, 'article', f"{q(span(s, T, j, j + 1))}: «hay» never takes el / la: hay + a noun with no article, or un / una (Hay árboles en la plaza. No hay leche en la nevera).", 'art_haber')
