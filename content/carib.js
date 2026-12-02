/* PR/DR layer: how Puerto Ricans (pr) and Dominicans (dr) say a phrase when it differs from the neutral version.
   Only where it really differs. Everything here is understood across Latin America unless the note says otherwise. */
(function () {
  const M = window.CONTENT.carib = {};
  const INV = "In PR and DR, tú often goes before the verb in questions.";
  const B = (id, es, note) => { M[id] = { both: es, note: note || "" }; };
  const P = (id, es, note) => { M[id] = Object.assign(M[id] || {}, { pr: es, note: note || (M[id] && M[id].note) || "" }); };
  const D = (id, es, note) => { M[id] = Object.assign(M[id] || {}, { dr: es, note: note || (M[id] && M[id].note) || "" }); };
  const PD = (id, pr, dr, note) => { M[id] = { pr, dr, note: note || "" }; };

  /* ── Social ── */
  B("1-09", "¿Y qué tú haces?", INV);
  B("1-10", "¿De dónde tú eres?", INV);
  B("2-02", "¿Qué tú haces en tu tiempo libre?", INV);
  PD("3-07", "¿Qué es la que hay?", "¿Qué lo que?", "Very casual 'what's up', with friends only.");
  P("3-08", "Aquí, bregando.", "Bregar = to deal with things, struggle along. Very Puerto Rican.");
  B("3-11", "¿Viste el juego?", "In PR and DR it's 'el juego', and usually baseball (or basketball in PR).");
  P("7-01", "Tenemos que janguear un día de estos.", "Janguear = to hang out (from English), very Puerto Rican.");
  PD("7-09", "La pasé brutal.", "La pasé demasiado bien.", "PR: brutal = awesome. DR: demasiado = really, so much.");
  B("7-13", "Ya somos panas, ¿no?", "Pana = buddy, in PR and DR.");
  B("7-20", "Aquí tienes un pana.", "Pana = buddy.");
  PD("8-05", "Voy a hacer un party en casa.", "Voy a hacer un coro en mi casa.", "PR says 'un party'; in DR 'un coro' is a get-together or night out.");
  B("8-10", "Te busco a las...", "Buscar = to pick someone up, in the Caribbean.");
  PD("8-12", "Va a estar brutal.", "Va a estar duro.", "PR brutal / DR duro = awesome.");
  B("10-05", "Que Dios te bendiga.", "A very common goodbye in PR and DR, even among people who aren't religious.");
  P("10-14", "Cualquier cosa, me dejas saber.", "Dejar saber = let me know (from English), everyday Puerto Rican.");
  /* ── Opinions & conversation ── */
  B("23-12", "¿Y qué tú me cuentas?", INV);
  B("24-03", "¿Y qué tú hiciste?", INV);
  P("24-07", "¡Qué nice!", "Puerto Ricans mix in English words like nice, cool and party.");
  PD("24-11", "Eso suena brutal.", "Eso suena chévere.");
  B("25-04", "Me cogiste fuera de base.", "A baseball idiom used all over the Caribbean: you caught me off guard. (Coger is a normal verb in PR and DR.)");
  B("27-10", "¿Y al final qué tú hiciste?", INV);
  PD("28-05", "¡Diablo!", "¡Diache!", "The everyday Caribbean versions, and they're mild.");
  B("28-13", "¡Me estás vacilando!", "Vacilar = to joke around, tease.");
  P("28-14", "¡Ay, bendito!", "For something sad or unlucky. Extremely Puerto Rican.");
  PD("29-09", "¡Qué brutal!", "¡Qué jevi!", "PR brutal = awesome; DR jevi (from 'heavy') = cool.");
  P("29-17", "¡Qué nítido!", "Nítido = great, cool, in PR.");
  /* ── Daily life ── */
  B("32-07", "Ya tengo los pasajes.", "Pasaje = ticket (plane or bus) in the Caribbean.");
  B("35-04", "Se dañó...", "In PR and DR, things 'se dañan' when they break down.");
  B("36-20", "¡Dale!", "Dale = OK, deal, let's go. Used constantly in PR and DR.");
  P("40-16", "Eso es un mamey.", "Un mamey = something very easy, in PR.");
  /* ── Emotions ── */
  B("42-01", "Estoy jarto.", "Caribbean pronunciation of harto. Also means 'stuffed' after a big meal.");
  P("42-03", "¡Qué coraje!", "Coraje = anger, in PR.");
  B("47-10", "Ya no estoy bravo.", "Bravo = angry, in the Caribbean.");
  B("48-11", "A la orden.", "The usual reply to 'gracias' in PR and DR.");
  /* ── Work ── */
  P("51-11", "Trabajo part-time.", "Puerto Ricans often use the English term.");
  B("51-15", "¿Y en qué tú trabajas?", INV);
  PD("54-18", "Te quedó brutal.", "Te quedó duro.");
  B("56-02", "¿Me hace una rebajita?", "Rebaja = discount; the -ita makes it friendly.");
  /* ── Travel ── */
  PD("61-10", "¿Tienen parking?", "¿Tienen parqueo?", "PR says parking; DR says parqueo (and parquear = to park).");
  B("63-13", "¿Qué guagua me deja en...?", "Guagua = bus, in PR and DR.");
  PD("64-19", "Me quedé sin chavos.", "Me quedé sin cuartos.", "Money: chavos in PR, cuartos in DR.");
  P("66-17", "Vale cada chavo.");
  D("68-12", "¿Me da una funda?", "Funda = plastic or paper bag, in DR.");
  B("70-09", "¿Me puedes tirar una foto?", "Tirar una foto = take a photo, in the Caribbean.");
  /* ── Storytelling ── */
  PD("71-01", "Estuvo brutal.", "Estuvo duro.");
  B("71-13", "Se formó tremenda fiesta.", "Tremendo/tremenda = a huge, a great. Very Caribbean.");
  P("71-14", "Fue un revolú.", "Revolú = a mess, chaos, in PR.");
  B("73-03", "Es bien chévere.", "Bien = very; chévere = cool.");
  P("75-02", "Me escacharré de la risa.", "Puerto Rican for laughing so hard you fall apart.");
  PD("76-03", "Se enfogonó.", "Se puso bravísimo.", "PR enfogonarse = to get really mad.");
  B("76-17", "Se formó tremenda discusión.");
  B("78-09", "Le cogí el golpe.", "Cogerle el golpe = to get the hang of it, in the Caribbean.");
  /* ── Ideas & argument ── */
  PD("82-03", "Los chavos no alcanzan.", "Los cuartos no alcanzan.");
  B("82-16", "La cosa está mala.", "How people in PR and DR say times are hard.");
  PD("82-18", "Hay que estirar los chavos.", "Hay que estirar los cuartos.");
  B("91-14", "¡Dale, anímate!");
  /* ── Life abroad ── */
  P("101-17", "¿Y si un día de estos salimos a janguear?");
  PD("103-17", "Ya me contaron de su famoso arroz con gandules.", "Ya me contaron de su famoso sancocho.", "Swap in the dish they're proud of: arroz con gandules in PR, sancocho in DR.");
  B("106-05", "Eres un duro.", "Un duro / una dura = someone really good at something.");
  B("107-04", "Te estoy vacilando.", "Vacilar = to joke around, tease.");
  PD("107-14", "¡Embuste!", "¡Mentira!", "PR ¡Embuste! / DR ¡Mentira! = no way!");
  B("107-20", "¡Ni loco!");
  B("108-02", "Soy fanático de...", "Hincha is South American. In PR and DR you're a fanático.");
  B("108-03", "¿Viste el juego?", "In PR and DR the big sport is baseball (and basketball in PR).");
  B("108-06", "¡Qué jonrón!", "Golazo is football. In PR and DR, the baseball version is jonrón (home run).");
  B("108-14", "¡Dale, dale!");
  B("109-13", "Te llamo ahorita.", "Ahorita in PR and DR means 'in a bit', not 'right now'.");
  B("109-20", "Ya vi tu mensaje, ahorita lo chequeo.", "In PR and DR, chequear = to check; ahorita = in a bit.");
  B("110-01", "¿Cuántos años tú tienes?", INV);
  B("110-03", "¿En qué grado estás?");
  B("110-10", "¿Te diste?", "Darse = to bump or hit yourself.");

  /* ── Places ── */
  P("P1-15", "¿Aceptan mi plan médico?", "In PR, health insurance is 'el plan médico'.");
  PD("P1-20", "¿Me puede dar una excusa médica para el trabajo?", "¿Me puede dar un certificado médico para el trabajo?", "PR: excusa médica · DR: certificado médico.");
  B("P3-08", "Se me cayó un empaste.");
  B("P4-09", "¿Dónde está emergencias?", "In PR and DR it's 'la sala de emergencias'.");
  P("P6-03", "Necesito espejuelos nuevos.", "Espejuelos = glasses, in PR. DR says lentes.");
  P("P6-06", "Se me rompieron los espejuelos.");
  P("P6-11", "¿Me puede ajustar los espejuelos?");
  P("P6-14", "¿Puedo guiar después?", "Guiar = to drive, in PR.");
  P("P8-05", "La ATH se tragó mi tarjeta.", "In PR the ATM is 'la ATH' (said 'a-te-ache').");
  B("P10-14", "Quisiera unos sellos.", "Sellos = stamps in PR and DR.");
  B("P15-01", "¿Esta guagua va para...?", "Guagua = bus. In DR, shared taxis on fixed routes are 'conchos' or 'carros públicos'.");
  D("P15-11", "Me desmonto en la esquina.", "DR: desmontarse = to get off a vehicle.");
  B("P16-01", "Un pasaje para..., por favor.");
  B("P16-16", "¿La guagua tiene baño?");
  B("P16-18", "Se me fue la guagua.");
  B("P17-01", "¿Dónde chequeo las maletas?", "In PR and DR, chequear = to check (bags).");
  B("P18-04", "¿Me revisa las gomas?", "Gomas = tires, in PR and DR.");
  D("P18-11", "¿Cuánto falta para la próxima bomba?", "La bomba = gas station, in DR.");
  B("P18-14", "Se me pinchó una goma.");
  B("P18-20", "Se me metió un clavo en la goma.");
  D("P20-20", "¿Dónde hay una bomba cerca de aquí?");
  PD("P21-11", "¿Hay parking?", "¿Tiene parqueo?");
  P("P22-01", "Hay un salidero de agua.", "Salidero = a leak, in PR.");
  P("P22-07", "La pluma está goteando.", "Pluma = faucet, in PR. DR says la llave.");
  B("P23-14", "Hay muchos apagones.", "Apagón = power cut. Common in both islands.");
  B("P24-05", "¿Dónde está el zafacón?", "Zafacón = trash can, in PR and DR.");
  B("P25-02", "Es un apartamento de dos cuartos.");
  B("P27-03", "¿Me da una libra de...?", "PR and DR buy food by the pound (libra), not the kilo.");
  PD("P27-08", "No necesito bolsa.", "No necesito funda.");
  D("P27-09", "¿Tiene una funda?", "In DR, a bag is a funda.");
  P("P27-13", "¿Cuál es la fecha de expiración?", "PR says fecha de expiración; caducidad is less common.");
  B("P27-15", "¿Me lo cambia? Está dañado.", "Food that has gone bad 'está dañado' in the Caribbean.");
  B("P28-01", "¿A cómo la libra?");
  B("P28-03", "Deme dos libras.");
  B("P28-12", "Una libra nada más.");
  B("P29-07", "Quisiera encargar un bizcocho.", "Bizcocho = cake, in PR and DR (pastel means something else there).");
  B("P29-19", "¿Hacen bizcochos con diseño?");
  B("P30-01", "¿Me da una libra de carne molida?");
  D("P31-11", "Se fundió el bombillo.", "In DR, a light bulb is el bombillo.");
  P("P32-09", "Con pollina.", "Pollina = bangs, in PR.");
  P("P37-06", "¿Cuál es el password del wifi?");
  B("P43-13", "El carro se dio a la fuga.");
  B("P43-14", "Lo atropelló un carro.");
  D("P46-09", "Una fundita, por favor.", "In DR the corner store is the colmado, and a bag is a funda.");
  PD("P48-16", "Una Medalla bien fría, por favor.", "Una Presidente bien fría, por favor.", "Medalla is Puerto Rico's classic beer; Presidente is the Dominican one.");
  D("P48-18", "¿Pedimos una picadera?", "Picadera = finger food to share, in DR.");
  B("P53-10", "¿Nos tiras una foto?");
  B("P54-11", "¡Pa'lante, que tú puedes!", "¡Pa'lante! (para adelante) = keep going.");
  B("P55-01", "Estoy buscando una nevera.", "Nevera = fridge, in PR and DR.");
  B("P55-09", "¿Lo suben hasta el apartamento?");
  B("P56-05", "Se me rompió el zíper.", "Zíper = zipper, in the Caribbean.");
  B("P56-13", "¿Me los puede limpiar y brillar?", "In PR and DR, brillar = to shine (shoes).");
})();
