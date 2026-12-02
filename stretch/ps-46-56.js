/* Level 2 stretch phrases: places P46–P56. */
(function () {
  const X = (n) => (k, es, en, fn, cue, ex, alt, reg) => ({ id: "P" + n + "-" + (15 + k), place: n, level: "stretch", es, en, function: fn, cue, examples: ex, alternatives: alt ? [alt] : [], tier: "A", register: reg || "neutral", variants: {} });
  let e;
  window.CONTENT.stretch = Object.assign(window.CONTENT.stretch || {}, {
    P46: (e = X(46), [
      e(1, "¿Le quedan...?", "Do you have any... left?", "ask", "Late in the day, things sell out.", ["¿Le queda pan?", "¿Le quedan huevos o ya se acabaron?"], "¿Todavía tiene...?"),
      e(2, "Ahorita le traigo el envase.", "I'll bring the bottle back in a bit.", "state", "Returnable bottles are common at corner stores.", ["Ahorita le traigo el envase, vivo aquí al lado.", "Me llevo la coca y enseguida le traigo el envase."], "Le dejo el envase después."),
      e(3, "Ya ni me acordaba que cerraba temprano.", "I'd totally forgotten you close early.", "state", "Small talk when you just make it before closing.", ["Uf, ya ni me acordaba que cerraba temprano los domingos.", "Ya ni me acordaba que cerraba temprano. ¡Gracias por atenderme!"], "Llegué justo."),
      e(4, "Me falta un peso, ¿se lo traigo al rato?", "I'm one peso short, can I bring it later?", "ask", "Coins don't quite add up.", ["Ay, me falta un peso, ¿se lo traigo al rato?", "Me falta un peso, ¿se lo traigo al rato? Vivo enfrente."], "Le quedo a deber."),
      e(5, "¿Cómo ha estado, doña...?", "How have you been, Mrs....?", "ask", "Warm chat with the owner you know.", ["¿Cómo ha estado, doña Rosa? ¿Y su nieto?", "¡Buenas! ¿Cómo ha estado, doña Mari?"], "¿Qué tal todo, don...?", "formal")
    ]),
    P47: (e = X(47), [
      e(1, "Échele bastante limón.", "Put plenty of lime on it.", "ask", "Loading up the toppings.", ["Échele bastante limón, por favor.", "Con salsa verde y échele bastante limón."], "Con mucho limón."),
      e(2, "Que no pique, por favor.", "Not spicy, please.", "ask", "You can't take the heat.", ["Que no pique, por favor, soy delicado.", "Para el niño, que no pique, por favor."], "Sin chile."),
      e(3, "¿Me da una probadita?", "Can I have a little taste?", "ask", "Trying before ordering.", ["¿Me da una probadita de la salsa?", "¿Me da una probadita del de chicharrón?"], "¿Puedo probar?"),
      e(4, "Bien doradito, por favor.", "Nice and crispy, please.", "ask", "How you like it cooked.", ["Un taco de suadero, bien doradito, por favor.", "Bien doradito, por favor, el pan."], "Bien tostado."),
      e(5, "Aquí se come mejor que en cualquier restaurante.", "You eat better here than in any restaurant.", "respond", "The highest praise for a street cook.", ["Señor, aquí se come mejor que en cualquier restaurante.", "Créeme, aquí se come mejor que en cualquier restaurante."], "Esto no lo encuentras en un restaurante.")
    ]),
    P48: (e = X(48), [
      e(1, "Una cerveza bien fría, por favor.", "A really cold beer, please.", "ask", "Ordering at the bar.", ["Una cerveza bien fría, por favor, de las nacionales.", "Para mí, una cerveza bien fría, por favor."], "Una de barril, por favor."),
      e(2, "Estoy un poco mareado.", "I'm a bit tipsy.", "state", "You've had enough.", ["Ya no, estoy un poco mareado.", "Uf, estoy un poco mareado; mejor un agua."], "Ya se me subió.", "informal"),
      e(3, "¿Pedimos algo para picar?", "Shall we order something to snack on?", "ask", "Drinking on an empty stomach.", ["Tengo hambre. ¿Pedimos algo para picar?", "¿Pedimos algo para picar, unas papas?"], "¿Pedimos una botana?", "informal"),
      e(4, "Este lugar se pone bueno después de la medianoche.", "This place gets good after midnight.", "state", "Night owls in Latin America go out late.", ["Llegamos temprano; este lugar se pone bueno después de la medianoche.", "Paciencia, este lugar se pone bueno después de la medianoche."], "Aquí la fiesta empieza tarde."),
      e(5, "¿Compartimos un taxi?", "Shall we share a taxi?", "ask", "Going home in the same direction.", ["Vivimos cerca. ¿Compartimos un taxi?", "¿Compartimos un taxi y dividimos?"], "¿Nos vamos juntos?", "informal")
    ]),
    P49: (e = X(49), [
      e(1, "Prefiero pagar la multa de forma oficial.", "I'd rather pay the fine officially.", "state", "Politely refusing to pay on the spot.", ["Gracias, pero prefiero pagar la multa de forma oficial.", "Entiendo, oficial, pero prefiero pagar la multa de forma oficial."], "Prefiero la multa por escrito."),
      e(2, "Traigo copia de mis documentos.", "I have copies of my documents.", "state", "You keep originals safe.", ["El pasaporte está en el hotel; traigo copia de mis documentos.", "Traigo copia de mis documentos, ¿le sirve?"], "Tengo fotocopias."),
      e(3, "¿Tiene que llevarse el carro?", "Do you have to tow the car?", "ask", "They mention the tow truck.", ["¿Tiene que llevarse el carro? Ya lo muevo.", "Por favor, ¿tiene que llevarse el carro?"], "¿Se lo lleva la grúa?"),
      e(4, "Prefiero hablar con mi abogado.", "I'd rather speak to my lawyer.", "state", "If it becomes serious.", ["Con todo respeto, prefiero hablar con mi abogado.", "Antes de firmar nada, prefiero hablar con mi abogado."], "Quiero un abogado."),
      e(5, "No me di cuenta, de verdad.", "I really didn't notice.", "clarify", "Sincere apology for a mistake.", ["Perdón, oficial, no me di cuenta, de verdad.", "No me di cuenta, de verdad; no volverá a pasar."], "Fue sin querer.")
    ]),
    P50: (e = X(50), [
      e(1, "¿Puedo manejar con mi licencia mientras tanto?", "Can I drive with my license in the meantime?", "ask", "Waiting for the local license.", ["¿Puedo manejar con mi licencia mientras tanto?", "Me la dan en un mes. ¿Puedo manejar con mi licencia mientras tanto?"], "¿Es válida la extranjera?"),
      e(2, "Se me venció la licencia.", "My license expired.", "state", "Renewing.", ["Se me venció la licencia el mes pasado.", "Se me venció la licencia; ¿qué hago?"], "Tengo la licencia vencida."),
      e(3, "¿Hay guía de estudio para el examen?", "Is there a study guide for the test?", "ask", "Preparing for the written test.", ["¿Hay guía de estudio para el examen en línea?", "¿Hay guía de estudio para el examen? ¿En inglés?"], "¿Dónde estudio las reglas?"),
      e(4, "Me puse muy nervioso en el examen práctico.", "I got really nervous in the driving test.", "state", "Explaining what went wrong.", ["Me puse muy nervioso en el examen práctico y se me apagó el carro.", "Me puse muy nervioso en el examen práctico, pero pasé."], "Me ganaron los nervios.", "neutral"),
      e(5, "¿Se puede hacer el trámite en línea?", "Can I do it online?", "ask", "Avoiding the line.", ["¿Se puede hacer el trámite en línea o tengo que venir?", "¿Se puede hacer el trámite en línea para la renovación?"], "¿Hay opción en línea?")
    ]),
    P51: (e = X(51), [
      e(1, "Me estoy poniendo al corriente.", "I'm getting up to speed.", "state", "Explaining you're still catching up.", ["Todavía me estoy poniendo al corriente con el proyecto.", "Me estoy poniendo al corriente; dame unos días."], "Me estoy actualizando."),
      e(2, "¿Hay algún documento donde esté todo esto?", "Is there a document with all this?", "ask", "Too much info on day one.", ["¿Hay algún documento donde esté todo esto?", "Perdón, ¿hay algún documento donde esté todo esto? Para repasarlo."], "¿Hay un manual?"),
      e(3, "¿Cómo se acostumbra aquí?", "What's the custom here?", "ask", "Office etiquette: lunch, dress, greetings.", ["¿Cómo se acostumbra aquí, de traje o casual?", "Para los cumpleaños, ¿cómo se acostumbra aquí?"], "¿Qué se suele hacer aquí?"),
      e(4, "Con gusto les ayudo.", "I'm happy to help you all.", "agree", "Offering your skills to the team.", ["Si necesitan algo de inglés, con gusto les ayudo.", "Con gusto les ayudo con la presentación."], "Cuenten conmigo."),
      e(5, "Ya me siento parte del equipo.", "I already feel part of the team.", "state", "End of the first week.", ["Gracias a ustedes, ya me siento parte del equipo.", "Ya me siento parte del equipo, de verdad."], "Ya me integré.")
    ]),
    P52: (e = X(52), [
      e(1, "¿Me puede corregir cuando me equivoque?", "Can you correct me when I make mistakes?", "ask", "Asking the teacher to be strict.", ["Profe, ¿me puede corregir cuando me equivoque?", "¿Me puede corregir cuando me equivoque, aunque sea mucho?"], "Corríjame, por favor."),
      e(2, "¿Cuál es la diferencia entre... y...?", "What's the difference between... and...?", "ask", "Two words look the same to you.", ["¿Cuál es la diferencia entre 'pedir' y 'preguntar'?", "¿Cuál es la diferencia entre 'ser' y 'estar' aquí?"], "¿Qué diferencia hay entre...?"),
      e(3, "Me trabé.", "I got stuck. / I tripped over my words.", "state", "Mid-sentence, the words won't come.", ["Perdón, me trabé. Lo digo otra vez.", "Me trabé con esa palabra."], "Se me trabó la lengua."),
      e(4, "¿Hay asesorías?", "Is there tutoring / office hours?", "ask", "You need extra help.", ["¿Hay asesorías los viernes?", "¿Hay asesorías para el examen final?"], "¿Hay horario de consulta?"),
      e(5, "Me tocó con...", "I got paired with...", "state", "Group work assignments.", ["Me tocó con Ana para el proyecto.", "Me tocó con dos brasileños; hablamos portuñol."], "Me pusieron con...")
    ]),
    P53: (e = X(53), [
      e(1, "¿Dónde está la bandera roja?", "Where's the red flag?", "ask", "Checking which zone is dangerous.", ["¿Dónde está la bandera roja? No quiero nadar ahí.", "¿Dónde está la bandera roja hoy?"], "¿Qué zona es peligrosa?"),
      e(2, "Me picó algo.", "Something stung / bit me.", "state", "A jellyfish, a bug.", ["¡Ay! Me picó algo en el pie.", "Me picó algo en el agua; creo que una medusa."], "Me mordió algo."),
      e(3, "¿Armamos un picnic?", "Shall we put together a picnic?", "ask", "Planning a park day.", ["Hace buen día. ¿Armamos un picnic?", "¿Armamos un picnic en el parque el domingo?"], "¿Hacemos un día de campo? (Mexico)"),
      e(4, "Está bravo el mar hoy.", "The sea is rough today.", "state", "Big waves.", ["Mejor no nos metamos, está bravo el mar hoy.", "Está bravo el mar hoy, ten cuidado."], "Hay mucho oleaje."),
      e(5, "Nos vemos en la entrada principal.", "Let's meet at the main entrance.", "state", "Big parks are easy to get lost in.", ["Si nos perdemos, nos vemos en la entrada principal.", "Nos vemos en la entrada principal a las cuatro."], "Quedamos en la entrada.")
    ]),
    P54: (e = X(54), [
      e(1, "¿Cómo pasó la noche?", "How did he/she do overnight?", "ask", "Asking the nurse or family.", ["¿Cómo pasó la noche la señora?", "¿Cómo pasó la noche? ¿Pudo dormir?"], "¿Qué tal la noche?"),
      e(2, "¿Le puedo hacer compañía un rato?", "Can I keep him/her company for a while?", "ask", "Offering to stay.", ["¿Le puedo hacer compañía un rato mientras ustedes comen?", "¿Le puedo hacer compañía un rato?"], "Me quedo un rato con él."),
      e(3, "Ya los relevo yo.", "I'll take over for you.", "state", "Family has been there all day.", ["Vayan a descansar, ya los relevo yo.", "Ya los relevo yo esta noche."], "Yo me quedo esta noche."),
      e(4, "Me tenías preocupado.", "You had me worried.", "state", "Seeing the patient after a scare.", ["¡Ay, me tenías preocupado!", "Me tenías preocupado; qué bueno verte."], "Nos diste un buen susto."),
      e(5, "Lo importante es que estás bien.", "The important thing is that you're OK.", "respond", "Comforting after an accident.", ["El carro no importa; lo importante es que estás bien.", "Lo importante es que estás bien. Lo demás se arregla."], "Lo demás es lo de menos.", "informal")
    ]),
    P55: (e = X(55), [
      e(1, "¿Me lo pueden apartar?", "Can you put it on hold for me?", "ask", "You'll come back to pay.", ["¿Me lo pueden apartar hasta mañana?", "¿Me lo pueden apartar con un anticipo?"], "¿Me lo guardan?"),
      e(2, "¿Viene armado o hay que armarlo?", "Does it come assembled or do I have to assemble it?", "ask", "Furniture that comes flat-packed.", ["Este librero, ¿viene armado o hay que armarlo?", "¿Viene armado o hay que armarlo? No tengo herramientas."], "¿Lo arman ustedes?"),
      e(3, "¿Me hace un descuento si pago de contado?", "Will you give me a discount if I pay cash?", "ask", "Negotiating at the store.", ["¿Me hace un descuento si pago de contado?", "Me llevo los dos. ¿Me hace un descuento si pago de contado?"], "¿Hay descuento en efectivo?"),
      e(4, "¿En qué horario llegan?", "What time window will you arrive in?", "ask", "Delivery day logistics.", ["¿En qué horario llegan? Trabajo en la tarde.", "¿En qué horario llegan el sábado?"], "¿A qué hora vienen?"),
      e(5, "¿Me pueden avisar antes de llegar?", "Can you let me know before you arrive?", "ask", "So you can be home.", ["¿Me pueden avisar antes de llegar? Es un edificio con portero.", "¿Me pueden avisar antes de llegar, media hora antes?"], "Me marcan antes, por favor.")
    ]),
    P56: (e = X(56), [
      e(1, "¿Lo puede hacer de un día para otro?", "Can you do it overnight?", "ask", "Rush job.", ["¿Lo puede hacer de un día para otro? Le pago extra.", "¿Lo puede hacer de un día para otro? Me voy de viaje."], "¿Lo puede tener para mañana?"),
      e(2, "Que no se note el arreglo.", "So the repair doesn't show.", "ask", "Asking for invisible mending.", ["Si se puede, que no se note el arreglo.", "Que no se note el arreglo, es mi traje favorito."], "Que quede invisible."),
      e(3, "Me aprieta de aquí.", "It's tight here.", "state", "Pointing at the problem area.", ["Me aprieta de aquí, de los brazos.", "Me aprieta de aquí cuando me siento."], "Me queda justo aquí."),
      e(4, "¿Le puede poner media suela?", "Can you resole them (half sole)?", "ask", "Shoe repair for worn soles.", ["¿Le puede poner media suela a estas botas?", "¿Le puede poner media suela o sale caro?"], "¿Le cambia la suela?"),
      e(5, "¿Le puede hacer un hoyito más al cinturón?", "Can you make another hole in the belt?", "ask", "Belt too loose (or too tight).", ["Bajé de peso. ¿Le puede hacer un hoyito más al cinturón?", "¿Le puede hacer un hoyito más al cinturón? Me queda flojo."], "¿Le hace otro agujero?")
    ])
  });
})();
