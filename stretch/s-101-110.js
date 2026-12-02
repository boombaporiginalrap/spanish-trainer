/* Level 2 stretch phrases: situations 101–110. */
(function () {
  const X = (n) => (k, es, en, fn, cue, ex, alt, reg, variants) => ({ id: n + "-" + (15 + k), situation: n, level: "stretch", es, en, function: fn, cue, examples: ex, alternatives: alt ? [alt] : [], tier: "A", register: reg || "informal", variants: variants || {} });
  let e;
  window.CONTENT.stretch = Object.assign(window.CONTENT.stretch || {}, {
    101: (e = X(101), [
      e(1, "Me muero por invitarte a salir.", "I'm dying to ask you out.", "state", "Bold, playful way to make your move.", ["Te lo confieso: me muero por invitarte a salir.", "Me muero por invitarte a salir, pero no sé si quieres."], "Llevo días queriendo invitarte."),
      e(2, "¿Y si un día de estos vamos por algo?", "How about we grab something one of these days?", "ask", "A soft, low-pressure invitation.", ["¿Y si un día de estos vamos por algo después del trabajo?", "Oye, ¿y si un día de estos vamos por algo?"], "¿Y si salimos un día?"),
      e(3, "Presiento que nos llevaríamos bien.", "I've got a feeling we'd get along.", "state", "Sharing a gut feeling about someone.", ["No sé por qué, pero presiento que nos llevaríamos bien.", "Presiento que nos llevaríamos bien. ¿Café?"], "Me da la impresión de que nos llevaríamos bien."),
      e(4, "Ya tenemos plan.", "It's a plan, then.", "agree", "They said yes to going out.", ["¿El viernes al concierto? Perfecto, ya tenemos plan.", "Ya tenemos plan: tú escoges el lugar."], "Ya quedamos, ¿eh?"),
      e(5, "No te quiero poner en un aprieto.", "I don't want to put you on the spot.", "qualify", "You sense they're unsure.", ["No te quiero poner en un aprieto; piénsalo.", "Si no puedes, dime. No te quiero poner en un aprieto."], "No te sientas obligada.")
    ]),
    102: (e = X(102), [
      e(1, "Hay química, ¿no?", "There's chemistry, right?", "ask", "The date is going really well.", ["No sé tú, pero hay química, ¿no?", "Jaja, hay química, ¿no?"], "Siento que conectamos."),
      e(2, "Me caes demasiado bien.", "I really, really like you.", "state", "Warm and a bit flirty.", ["Ay, me caes demasiado bien.", "Me caes demasiado bien; no quiero que se acabe la noche."], "Me caes increíble."),
      e(3, "¿Te animas a otro lugar?", "Up for going somewhere else?", "ask", "Extending the date.", ["Todavía es temprano. ¿Te animas a otro lugar?", "¿Te animas a otro lugar? Hay un bar aquí cerca."], "¿Seguimos la noche?"),
      e(4, "Se me fue el tiempo volando contigo.", "Time flew with you.", "state", "End-of-date compliment.", ["Ya son las dos. Se me fue el tiempo volando contigo.", "Se me fue el tiempo volando contigo, en serio."], "Ni sentí las horas."),
      e(5, "Avísame si quieres repetir.", "Let me know if you're up for doing it again.", "close", "Leaving the next step to them.", ["La pasé genial. Avísame si quieres repetir.", "Sin presión, avísame si quieres repetir."], "Si quieres, repetimos.")
    ]),
    103: (e = X(103), [
      e(1, "Si me permite opinar...", "If I may say...", "qualify", "You disagree gently with an elder.", ["Si me permite opinar, yo lo veo un poco distinto.", "Si me permite opinar, señor, en mi país es al revés."], "Con todo respeto..."),
      e(2, "Ya me contaron de sus famosas enchiladas.", "I've heard about your famous enchiladas.", "respond", "Flattering the home cook before dinner.", ["Ya me contaron de sus famosas enchiladas, señora.", "¡Por fin! Ya me contaron de sus famosas enchiladas."], "Dicen que usted cocina delicioso."),
      e(3, "Me sirvo yo, no se preocupe.", "I'll help myself, don't worry.", "respond", "They keep refilling your plate.", ["Gracias, me sirvo yo, no se preocupe.", "Ya comí muchísimo. Me sirvo yo, no se preocupe."], "Ya estoy bien, gracias."),
      e(4, "Tienen una familia muy bonita.", "You have a lovely family.", "respond", "A warm compliment to the parents.", ["De verdad, tienen una familia muy bonita.", "Tienen una familia muy bonita; se nota el cariño."], "Qué familia tan unida."),
      e(5, "Estoy en buenas manos.", "I'm in good hands.", "state", "Reassuring them you're well taken care of.", ["Gracias por preocuparse; estoy en buenas manos.", "Con Lucía, estoy en buenas manos."], "Me cuidan muy bien.")
    ]),
    104: (e = X(104), [
      e(1, "Mi casa es tu casa.", "My home is your home.", "respond", "Classic welcome to a guest.", ["Pasa, mi casa es tu casa.", "No pidas permiso, mi casa es tu casa."], "Estás en tu casa."),
      e(2, "Tomen asiento, ya les traigo algo.", "Take a seat, I'll bring you something.", "respond", "Guests are standing awkwardly.", ["Tomen asiento, ya les traigo algo para picar.", "Tomen asiento, ya les traigo algo de tomar."], "Siéntense, ya vengo."),
      e(3, "Está humilde, pero hecho con cariño.", "It's simple, but made with love.", "qualify", "Modestly presenting the food.", ["No es gran cosa: está humilde, pero hecho con cariño.", "Está humilde, pero hecho con cariño. ¡Buen provecho!"], "Es algo sencillo."),
      e(4, "Se quedan a dormir si quieren.", "You can stay the night if you like.", "state", "It's late and they live far.", ["Ya es tarde. Se quedan a dormir si quieren.", "Hay espacio; se quedan a dormir si quieren."], "Hay un cuarto libre."),
      e(5, "Aquí siempre son bienvenidos.", "You're always welcome here.", "close", "Warm goodbye at the door.", ["Gracias por venir; aquí siempre son bienvenidos.", "Ya saben: aquí siempre son bienvenidos."], "Vuelvan cuando quieran.")
    ]),
    105: (e = X(105), [
      e(1, "¡Arriba, abajo, al centro y pa' dentro!", "Up, down, to the center and down the hatch!", "state", "A playful group toast in many countries.", ["¡Salud! ¡Arriba, abajo, al centro y pa' dentro!", "Todos juntos: ¡arriba, abajo, al centro y pa' dentro!"], "¡Hasta el fondo!"),
      e(2, "Que se repita.", "Here's to more of these.", "close", "Toasting a great night.", ["¡Qué noche! Que se repita.", "Gracias por invitarme. ¡Que se repita!"], "¡Que vengan más así!"),
      e(3, "¡Que viva la cumpleañera!", "Hooray for the birthday girl!", "respond", "Cheering at a birthday party.", ["¡Que viva la cumpleañera!", "¡Que viva la cumpleañera! ¡Mordida, mordida!"], "¡Que viva el cumpleañero!"),
      e(4, "Te lo ganaste a pulso.", "You earned it all on your own.", "respond", "Praise for a hard-won achievement.", ["Ese ascenso te lo ganaste a pulso.", "Nadie te regaló nada: te lo ganaste a pulso."], "Fue puro mérito tuyo."),
      e(5, "Brindo por los que no pudieron estar.", "I toast to those who couldn't be here.", "state", "A heartfelt toast.", ["Y brindo por los que no pudieron estar.", "Antes de comer, brindo por los que no pudieron estar."], "Por los ausentes.")
    ]),
    106: (e = X(106), [
      e(1, "Te queda pintado.", "It fits you perfectly.", "respond", "A colloquial clothing compliment.", ["¡Ese vestido te queda pintado!", "Te queda pintado, llévatelo."], "Te queda perfecto."),
      e(2, "Tienes un don para...", "You have a gift for...", "respond", "Praising a talent.", ["Tienes un don para la cocina.", "Tienes un don para explicar las cosas."], "Naciste para..."),
      e(3, "Eres lo máximo.", "You're the best.", "respond", "Affectionate praise for a friend.", ["Me ayudaste con la mudanza. Eres lo máximo.", "Eres lo máximo, no sé qué haría sin ti."], "Eres lo mejor."),
      e(4, "Qué buen ojo tienes.", "What a good eye you have.", "respond", "They chose something well.", ["¿Tú escogiste los cuadros? Qué buen ojo tienes.", "Qué buen ojo tienes para la ropa."], "Tienes muy buen ojo."),
      e(5, "Eres un amor.", "You're a sweetheart.", "respond", "Someone is especially kind.", ["¿Me guardaste comida? Eres un amor.", "Gracias por todo, eres un amor."], "Eres un sol.")
    ]),
    107: (e = X(107), [
      e(1, "No te hagas.", "Don't play dumb.", "respond", "Someone pretends not to know.", ["No te hagas, tú te comiste el pastel.", "No te hagas, que te vi."], "No te hagas el loco."),
      e(2, "Ahora todo tiene sentido.", "Now it all makes sense.", "respond", "A hidden motive is revealed.", ["¿Por eso me invitaste? ¡Ahora todo tiene sentido!", "Ah, ahora todo tiene sentido: querías que te ayudara."], "Ahora entiendo todo."),
      e(3, "Tú y tus ideas.", "You and your ideas.", "respond", "Affectionate eye-roll.", ["¿Acampar en enero? Tú y tus ideas.", "Tú y tus ideas, jaja."], "¡Qué ocurrencias!"),
      e(4, "Te vas a acordar de mí.", "You'll remember I said this.", "state", "Playful warning.", ["Ese restaurante es malo; te vas a acordar de mí.", "No lleves sandalias. Te vas a acordar de mí."], "Luego no digas que no te avisé."),
      e(5, "Ni de chiste.", "No way, not even as a joke.", "disagree", "Refusing a ridiculous proposal.", ["¿Saltar en paracaídas? Ni de chiste.", "Ni de chiste me como eso."], "Ni loco.")
    ]),
    108: (e = X(108), [
      e(1, "Fue un partidazo.", "It was an amazing game.", "respond", "Raving about a match.", ["¿Lo viste? Fue un partidazo.", "Perdimos, pero fue un partidazo."], "¡Qué partido!"),
      e(2, "Nos metieron un gol en el último minuto.", "They scored on us in the last minute.", "state", "A painful loss.", ["Íbamos ganando y nos metieron un gol en el último minuto.", "Nos metieron un gol en el último minuto, qué coraje."], "Nos empataron al final."),
      e(3, "Se fueron a penales.", "It went to penalties.", "state", "Telling how a match ended.", ["Quedaron uno a uno y se fueron a penales.", "Se fueron a penales y ganó el visitante."], "Lo definieron en penales."),
      e(4, "Ese jugador está en racha.", "That player is on a streak.", "state", "Talking about form.", ["Ese jugador está en racha: tres goles en dos partidos.", "No lo saquen, ese jugador está en racha."], "Anda inspirado."),
      e(5, "¡Sí se puede!", "Yes, we can!", "state", "The classic chant when your team needs a comeback.", ["¡Vamos, equipo! ¡Sí se puede!", "Todo el estadio gritaba: ¡sí se puede!"], "¡Olé, olé, olé!")
    ]),
    109: (e = X(109), [
      e(1, "Ahorita te contesto.", "I'll answer you in a bit.", "state", "Quick reply when you're busy (\"ahorita\" can mean anything from now to never).", ["Estoy manejando, ahorita te contesto.", "Ahorita te contesto, estoy en una reunión."], "Al rato te escribo."),
      e(2, "Mándame un audio, que no puedo leer.", "Send me a voice note, I can't read right now.", "ask", "You're driving or walking.", ["Voy caminando; mándame un audio, que no puedo leer.", "Mándame un audio, que no puedo leer en el camión."], "Mejor un audio."),
      e(3, "Te mando la captura.", "I'll send you the screenshot.", "state", "Sharing what you saw.", ["Espera, te mando la captura.", "Te mando la captura del horario."], "Te paso el pantallazo. (Colombia)"),
      e(4, "Se me fue el mensaje a otro chat.", "I sent the message to the wrong chat.", "clarify", "Oops moment.", ["Perdón, se me fue el mensaje a otro chat.", "Ignora eso, se me fue el mensaje a otro chat."], "Me equivoqué de chat."),
      e(5, "Ya vi tu mensaje, ahora lo reviso.", "I saw your message, I'll check it in a sec.", "state", "Acknowledging without a full reply.", ["Ya vi tu mensaje, ahora lo reviso con calma.", "Ya vi tu mensaje, ahora lo reviso y te digo."], "Lo veo y te aviso.")
    ]),
    110: (e = X(110), [
      e(1, "¿Quién te enseñó eso?", "Who taught you that?", "ask", "A child does or says something surprising.", ["¡Qué palabra tan elegante! ¿Quién te enseñó eso?", "¿Sabes contar en inglés? ¿Quién te enseñó eso?"], "¿Dónde aprendiste eso?"),
      e(2, "A la una, a las dos y a las tres.", "On the count of three.", "state", "Starting a race or game.", ["Listos: a la una, a las dos y a las tres.", "Saltamos juntos: a la una, a las dos y a las tres."], "¡En sus marcas, listos, fuera!"),
      e(3, "Cuéntame qué hiciste hoy en la escuela.", "Tell me what you did at school today.", "ask", "Opening a chat with a child.", ["Cuéntame qué hiciste hoy en la escuela. ¿Jugaste?", "A ver, cuéntame qué hiciste hoy en la escuela."], "¿Qué aprendiste hoy?"),
      e(4, "¡Te gané!", "I beat you!", "state", "Playful competition with a child (let them win next).", ["¡Te gané! Bueno, la próxima ganas tú.", "¡Te gané! ¿Otra carrera?"], "¡Gané yo!"),
      e(5, "¿Me ayudas, por fa?", "Will you help me, please?", "ask", "Getting a child involved.", ["¿Me ayudas, por fa, a poner la mesa?", "¿Me ayudas, por fa? Tú eres más rápido."], "¿Me echas la mano?")
    ])
  });
})();
