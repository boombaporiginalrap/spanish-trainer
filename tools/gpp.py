"""por / para chips: only the uses the PCIC lists (Gramática, Nociones generales, Funciones). Anything else
gets no chip. Each template is one PCIC item (REFS)."""
import re
from gcore import lemma_agreed

REFS = {
    'para_inf': 'PCIC A2 Gramática 15.3.5 «Para + infinitivo: Estudio español para trabajar» «comida para llevar»; B1 «Me he levantado temprano para terminar el trabajo» «Llevo gafas para ver mejor»',
    'para_mi': 'PCIC Funciones A2 «Para mí, viajar en tren es más cómodo» «Para mí, …»',
    'para_dest': 'PCIC Nociones A2 «Tenemos entradas para todos»; B2 «El primer puesto ha sido para él»',
    'para_plazo': 'PCIC Nociones B1 «por, para: Vendrá a casa por Navidad. Estará listo para el otoño.»',
    'para_hora': 'PCIC Nociones A1 [Hispanoamérica] «Son veinte para las diez»',
    'para_comp': 'PCIC Nociones B2 «muy + [adjetivo] + para: Está muy alto para su edad»',
    'para_uso': 'PCIC Nociones B1 «ser/servir/utilizar(se)/usar(se) ~ para»; B1 Gramática «X sirve para Y: La cuchara sirve para comer»',
    'por_inf': 'PCIC B1 Gramática 15.3.4 «Por (+ infinitivo): Lo hizo así por no saber otra manera»; B2 «El profesor le regañó por no haber estudiado»',
    'por_causa': 'PCIC A2 Gramática 15.3.4 «Equivalencia en oración simple con preposición por: Trabajo por dinero»; B1 «Llevo gafas por mi miopía»',
    'por_dia': 'PCIC Nociones A1 «por la ~ mañana/tarde/noche: Me ducho por la mañana»; B1 «Vendrá a casa por Navidad»',
    'por_lugar': 'PCIC Nociones A2 «pasar (por): El autobús no pasa por el centro»; B1 «seguir/continuar/cruzar/subir/bajar ~ por: Tienen que continuar por la autopista» «Había gente por todas partes»; B2 «Fuimos por el medio del bosque» «Pasa por donde están ellos»',
    'por_medio': 'PCIC Nociones A2 «Está hablando por teléfono»; Gramática A2 «entrada por Internet»; Funciones A2 «Por favor, envía esto por fax»; Nociones B2 «ventas por Internet»',
    'por_cambio': 'PCIC Nociones A2 «cambiar por: Quería cambiar euros por pesos»; C2 «el dinero que habrá pagado por eso»',
    'por_dist': 'PCIC Nociones A2 «kilómetros por hora»; B1 «El peso por persona son 20 kg» «[número] + por ciento»',
    'por_agente': 'PCIC B2 Gramática 12.1 «Pasiva de acción»; C1 «Restricciones en la aparición del complemento agente»; Nociones B2 «compuesto/formado ~ por/de»',
    'por_fijo': 'PCIC A2 «Por eso»; Nociones B1 «por suerte» «por el momento» «por último»; B2 «por supuesto» «por casualidad» «por completo» «por adelantado» Gramática B2 «Por si (acaso)»; C1 «por cierto» «Por culpa de que»',
}

FIXED = {('por', 'eso'): 'that\'s why / so', ('por', 'suerte'): 'luckily', ('por', 'el', 'momento'): 'for the moment',
         ('por', 'último'): 'finally / lastly', ('por', 'supuesto'): 'of course', ('por', 'casualidad'): 'by chance',
         ('por', 'completo'): 'completely', ('por', 'adelantado'): 'in advance', ('por', 'si', 'acaso'): 'just in case',
         ('por', 'cierto'): 'by the way', ('por', 'culpa', 'de'): 'because of (someone\'s fault)', ('por', 'si'): 'in case'}
OPIN = {'mí', 'ti', 'él', 'ella', 'usted', 'nosotros', 'nosotras', 'ustedes', 'ellos', 'ellas', 'vos'}
PERS_PRON = OPIN | {'todos', 'todas', 'alguien', 'nadie', 'cada'}
BOUND = {'y', 'pero', 'que', 'quizás', 'quizá', 'aunque', 'porque', 'si', 'vez', 'pues', 'entonces', 'como', 'sino', 'mientras', 'o'}
TIME_N = {'semana', 'mes', 'año', 'vez', 'lunes', 'martes', 'miércoles', 'jueves', 'viernes', 'sábado', 'domingo', 'temporada', 'verano', 'invierno', 'otoño', 'primavera', 'día', 'fin', 'reunión', 'clase', ',', '.', '?', '!', ';'}
TIME_DEST = {'mañana', 'entonces', 'hoy', 'el lunes', 'el martes', 'el miércoles', 'el jueves', 'el viernes', 'el sábado',
             'el domingo', 'la semana', 'el fin', 'fin', 'el otoño', 'el verano', 'el invierno', 'la primavera', 'navidad',
             'el mes', 'el año', 'las', 'la una', 'mediodía', 'la próxima', 'el próximo', 'pasado'}
PART_DAY = {'mañana', 'tarde', 'noche', 'madrugada', 'mañanas', 'tardes', 'noches'}
ROUTE_V = {'pasar', 'seguir', 'continuar', 'cruzar', 'subir', 'bajar', 'ir', 'caminar', 'andar', 'entrar', 'salir',
           'circular', 'conducir', 'manejar', 'pasear', 'dar', 'meter', 'correr', 'volar', 'viajar', 'mirar', 'asomarse'}
PLACE_ADV = {'aquí', 'allí', 'ahí', 'acá', 'allá', 'dentro', 'fuera', 'encima', 'debajo', 'delante', 'detrás', 'arriba', 'abajo', 'donde'}
MEANS = {'teléfono', 'internet', 'correo', 'whatsapp', 'mensaje', 'fax', 'email', 'e-mail', 'mail', 'escrito', 'video',
         'videollamada', 'radio', 'televisión', 'tele', 'carta', 'chat', 'zoom', 'transferencia', 'mensajito', 'texto', 'app',
         'aplicación', 'web', 'línea', 'celular', 'móvil', 'redes'}
MONEY = {'dólares', 'dólar', 'pesos', 'peso', 'euros', 'euro', 'soles', 'bolívares', 'quetzales', 'colones', 'lempiras',
         'córdobas', 'guaraníes', 'bolivianos', 'mil', 'cien', 'millones', 'centavos', 'reales'}
PER = {'hora', 'persona', 'ciento', 'cabeza', 'día', 'noche', 'semana', 'mes', 'año', 'kilo', 'unidad', 'pieza', 'pasajero', 'niño', 'adulto'}
CAUSE_V = {'gracias', 'perdón', 'perdona', 'perdone', 'disculpa', 'disculpe', 'disculpas', 'siento', 'preocupado', 'preocupada',
           'felicidades', 'felicitaciones', 'agradezco', 'agradecido', 'agradecida', 'culpa', 'castigo', 'multa', 'molesto', 'molesta',
           'enojado', 'enojada', 'orgulloso', 'orgullosa'}


def q(w):
    return '«' + w + '»'


def span(s, T, a, b):
    return s[T[a].start:T[b].start + len(T[b].text)]


def gov_verb(T, j):
    """lemma of the verb both parsers attach the por / para phrase to"""
    t = T[j]
    if not (j + 1 < len(T)):
        return None
    # the preposition's head is its object; the object's head is the governor
    o = t.sp_head
    if o is None or not t.st or t.st[0].get('head_tok') != o:
        return None
    g = T[o].sp_head
    if g is None or not T[o].st or T[o].st[0].get('head_tok') != g:
        return None
    return lemma_agreed(T[g]) if T[g].isverb() else None


def r_porpara(s, T, prev, add, REVIEW, STATS):
    for j, t in enumerate(T):
        if t.low not in ('por', 'para') or t.pos() != 'ADP':
            continue
        nx = [x.low for x in T[j + 1:j + 4]]
        n1 = nx[0] if nx else ''
        prv = T[j - 1].low if j > 0 else ''
        if t.low == 'por':
            done = False
            for ph, mean in FIXED.items():
                if tuple(x.low for x in T[j:j + len(ph)]) == ph:
                    if ph == ('por', 'si') and len(T) > j + 2 and T[j + 2].low == 'acaso':
                        continue
                    add(s, 'por-para', f"{q(span(s, T, j, j + len(ph) - 1))} = {mean}: a fixed phrase with por.", 'por_fijo')
                    done = True
                    break
            if done or n1 in ('favor', 'qué', 'que', 'ejemplo', 'fin', 'lo', 'tanto', 'ciento') and not (n1 == 'ciento'):
                continue
            if j > 0 and lemma_agreed(T[j - 1]) in ('estar', 'quedar', 'faltar'):
                continue  # «está por ver», «queda por hacer»: estar por is in ser / estar
            if T[j + 1:j + 2] and T[j + 1].feat('VerbForm') == 'Inf' and T[j + 1].isverb() or n1 in ('no', 'haber') and len(T) > j + 2 and T[j + 2].feat('VerbForm') == 'Inf':
                add(s, 'por-para', f"«por + infinitive»{' (' + q(span(s, T, j, j + 1 + (n1 in ('no', 'haber')))) + ')'}: por gives the reason or cause (Lo hizo así por no saber otra manera).", 'por_inf')
                continue
            if n1 in ('la', 'las') and len(nx) > 1 and nx[1] in PART_DAY or n1 == 'navidad':
                add(s, 'por-para', f"{q(span(s, T, j, j + (1 if n1 == 'navidad' else 2)))}: por + part of the day or a time of year = when, roughly (Me ducho por la mañana. Vendrá a casa por Navidad).", 'por_dia')
                continue
            if n1 in MEANS or len(nx) > 1 and n1 in ('el', 'la', 'un', 'una') and nx[1] in MEANS and nx[1] not in ('línea', 'escrito', 'redes'):
                m = j + 1 if n1 in MEANS else j + 2
                if T[m].low in ('línea',):
                    continue
                add(s, 'por-para', f"{q(span(s, T, j, m))}: por + a means of communication = by (Está hablando por teléfono. Entrada por Internet).", 'por_medio')
                continue
            if n1.isdigit() and len(nx) > 1 and nx[1] in MONEY or n1 in MONEY or (n1 in ('un', 'una', 'unos', 'el', 'lo') or n1.isdigit()) and len(nx) > 1 and nx[1] in MONEY:
                add(s, 'por-para', f"«por» + an amount = in exchange for (Quería cambiar euros por pesos. Pagó mucho dinero por eso).", 'por_cambio')
                continue
            if j > 0 and (T[j - 1].low.isdigit() or T[j - 1].pos() == 'NUM' or T[j - 1].low in ('kilómetros', 'metros', 'dólares', 'pesos', 'euros', 'peso', 'precio', 'uno', 'una', 'veces', 'vez')) and n1 in PER:
                add(s, 'por-para', f"{q(span(s, T, j, j + 1))} = per (kilómetros por hora. El peso por persona son 20 kg).", 'por_dist')
                continue
            if any(lemma_agreed(x) == 'cambiar' for x in T[max(0, j - 5):j]) and T[j + 1:j + 2] and T[j + 1].pos() in ('NOUN', 'DET', 'PRON', 'NUM'):
                add(s, 'por-para', f"«cambiar … por» = exchange … for (Quería cambiar euros por pesos).", 'por_cambio')
                continue
            m = t.st[0] if t.st else None
            o = t.sp_head
            pp = T[o].sp_head if o is not None else None
            if o is not None and m and m.get('head_tok') == o and T[o].st and T[o].st[0]['dep'] == 'obl:agent' and pp is not None and T[pp].feat('VerbForm') == 'Part' and not re.match(r'(preocupad|enojad|pelead|molest|emocionad|cansad|interesad|conocid|agradecid|obsesionad|asustad|sorprendid|encantad|fascinad|apasionad|afectad|angustiad|indignad|ofendid|frustrad|motivad|estresad|nervios|loc)', T[pp].low):
                add(s, 'por-para', f"{q(span(s, T, j, o))}: after a passive participle, por = by: who did it.", 'por_agente')
                continue
            gv = gov_verb(T, j)
            if gv in ROUTE_V and (n1 in PLACE_ADV or n1 in ('el', 'la', 'los', 'las', 'esta', 'este', 'esa', 'ese', 'todas', 'todo', 'toda', 'aquella') and len(nx) > 1 and T[j + 2].pos() in ('NOUN', 'PROPN', 'ADJ', 'DET')) and nx[1:2] != ['culpa'] and 'culata' not in nx:
                add(s, 'por-para', f"{q(t.text)} + place = through / along / by (El autobús no pasa por el centro. Tienen que continuar por la autopista).", 'por_lugar')
                continue
            if n1 in ('aquí', 'allí', 'ahí', 'acá', 'allá') or n1 == 'todas' and len(nx) > 1 and nx[1] == 'partes':
                add(s, 'por-para', f"{q(span(s, T, j, j + (2 if n1 == 'todas' else 1)))} = around / this way (Miras por aquí. Había gente por todas partes).", 'por_lugar')
                continue
            if prv in CAUSE_V or j > 1 and T[j - 2].low in ('gracias', 'perdón', 'disculpas') and prv in ('mil', 'muchas', 'mucho'):
                add(s, 'por-para', f"{q(span(s, T, j - 1, j))}: por gives the reason (Trabajo por dinero. Llevo gafas por mi miopía).", 'por_causa')
                continue
            continue
        # ---------------- para
        if n1 == 'que' or n1 == 'qué':
            continue
        if T[j + 1:j + 2] and T[j + 1].feat('VerbForm') == 'Inf' and T[j + 1].isverb() or n1 == 'no' and len(T) > j + 2 and T[j + 2].feat('VerbForm') == 'Inf':
            add(s, 'por-para', f"«para + infinitive»{' (' + q(span(s, T, j, j + 1 + (n1 == 'no'))) + ')'} = (in order) to / for …ing: the purpose (Estudio español para trabajar. Llevo gafas para ver mejor).", 'para_inf')
            continue
        after = [x for x in T[j + 2:j + 9]]
        opin_pred = any(lemma_agreed(x) in ('ser', 'estar', 'parecer', 'resultar', 'significar', 'valer', 'importar') for x in after if x.isverb()) or any(x.low in ('no', 'sí', 'también', 'tampoco') and (k2 == len(after) - 1 or after[k2 + 1].text in ('.', ',', ';', '?', '!')) for k2, x in enumerate(after))
        if n1 in OPIN and opin_pred and not any(x.low in ('yo', 'te', 'le', 'les') for x in after[:2]) and (j == 0 or T[j - 1].text in ('.', ',', ';', '¿', '¡', ':', '—') or prv in BOUND) and len(T) > j + 2 and T[j + 2].pos() not in ('ADP',) and nx[1] not in ('solo', 'sola', 'solos', 'solas', 'mismo', 'misma'):
            add(s, 'por-para', f"{q(span(s, T, j, j + 1))} = for me / you…, in my / your… view: whose opinion it is (Para mí, viajar en tren es más cómodo).", 'para_mi')
            continue
        if n1 in ('las', 'la') and len(nx) > 1 and (nx[1].isdigit() or nx[1] in ('una', 'dos', 'tres', 'cuatro', 'cinco', 'seis', 'siete', 'ocho', 'nueve', 'diez', 'once', 'doce')) and j > 0 and (T[j - 1].pos() == 'NUM' or T[j - 1].low in ('cuarto', 'minutos', 'veinte', 'diez', 'cinco', 'quince')):
            add(s, 'por-para', f"{q(span(s, T, j - 1, j + 2))}: telling the time in Latin America, para = to / before (Son veinte para las diez).", 'para_hora')
            continue
        if prv in ('alto', 'alta', 'bajo', 'baja', 'grande', 'pequeño', 'pequeña', 'joven', 'maduro', 'madura') and j > 1 and T[j - 2].low in ('muy', 'demasiado', 'bastante') and nx[:1] in (['su'], ['tu'], ['mi'], ['la'], ['el']):
            add(s, 'por-para', f"{q(span(s, T, j - 2, j + 2))}: para = for, considering (Está muy alto para su edad).", 'para_comp')
            continue
        if n1 in PERS_PRON or T[j + 1:j + 2] and T[j + 1].pos() == 'PROPN' and T[j + 1].text[:1].isupper():
            if n1 == 'cada':
                continue
            add(s, 'por-para', f"{q(span(s, T, j, j + 1))} = for: who it is meant for or who it concerns (Tenemos entradas para todos. El primer puesto ha sido para él).", 'para_dest')
            continue
        two = ' '.join(nx[:2])
        if n1 in TIME_DEST or two in TIME_DEST:
            if n1 == 'las' and not (len(nx) > 1 and (nx[1].isdigit() or nx[1] in ('dos', 'tres', 'cuatro', 'cinco', 'seis', 'siete', 'ocho', 'nueve', 'diez', 'once', 'doce'))):
                continue
            if two in ('la próxima', 'el próximo') and len(nx) > 2 and nx[2] not in TIME_N:
                continue
            add(s, 'por-para', f"{q(span(s, T, j, j + (2 if two in TIME_DEST and n1 not in TIME_DEST else 1)))}: para + a time = for / by that time: a date or deadline (Estará listo para el otoño).", 'para_plazo')
            continue
        gv = gov_verb(T, j)
        if gv in ('servir', 'usar', 'utilizar') or prv in ('sirve', 'sirven', 'servía', 'útil', 'bueno', 'buena', 'malo', 'mala'):
            add(s, 'por-para', f"{q(t.text)} = for: what something is used for or good for (La cuchara sirve para comer).", 'para_uso')
