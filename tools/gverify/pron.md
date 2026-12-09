# Pronoun chips (lo-le, le-to, le-no-to, se-lo, clitic, accid): verification log

The rule is in tools/gpron.py. Every explanation template there is tied to one PCIC item, listed in `REFS`.
A pronoun gets a chip only when both of these hold:
- spaCy and Stanza agree that it is a pronoun and on its case (Acc/Dat);
- the verb it belongs to is confirmed. That means both parsers give the same head, or the pronoun sits right before the verb group. The lemma must also be agreed by both parsers or be the only lemma verbecc has for that form.

Pronouns attached to the end of a verb are confirmed only when Stanza's split and verbecc's split give the same pronouns and the same lemma.

## Samples read, and what was fixed
- **«lo que», «lo mismo», «lo de», «lo mejor»:** both parsers mark these as PRON + obj. Excluded as articles.
- **«le pasa a cualquiera» / «le paso los datos»:** "happen" is now separate from "hand over". The happen reading needs a 3rd-person verb and no object that both parsers agree on.
- **«dejarles la llave», «prestarle el carro»:** these were wrongly called possessive. Possessive is now limited to:
  - a body part, with a verb that is not a giving verb;
  - a belonging, only with verbs that act on the thing itself (romper, perder, robar, arreglar…).
- **«la mano de obra»:** excluded.
- **«tomarle el pelo»:** idiom; sent to review.
- **«No le quiero quitar más tiempo»:** the parsers hang «le» on «quiero». The pronoun now goes to the infinitive that follows.
- **«¿Cuál le llama más?»:** llamar = attract. Leísmo with llamar now needs a 1st- or 2nd-person verb.
- **Leísmo wording:**
  - PCIC B2 says «le» is frequent with ayudar and entender, so no "not for a woman" line is given for those verbs.
  - For the other verbs, the PCIC contrast (Vimos a Luisa → La vimos) is given.
- **«se le notaba la edad»:** «la edad» is the subject, so this is not impersonal «se le». Impersonal «se le» now requires no subject.
- **«podrías anotarmelo», «podría volvermelo»:** wrong rewritten forms. No rewritten form is given now when there are two pronouns or a longer verb chain.
- **«Me lo podrías anotar»:** the position chip is now given once per cluster.
- **«darle vueltas a algo», «qué (se) le va a hacer», «hacerle caso»:** set phrases with their own wording (PCIC C1, neutral «le»).
- **«le sirve» (= is useful to):** now worded like gustar. «les sirvo» (I serve you) is still a recipient.
- **Old claims removed from the notes:**
  - "can I put «a él» after it" (not a valid test);
  - "never «Se las traje unas flores»" (not in PCIC);
  - the leísmo de cortesía citation (the RAE DPD page could not be reached from here to check it).

## Left without a chip (review2.json)
- le-unresolved (~1,290). The main verbs:
  - ser: «le soy sincero»;
  - tocar: «le toca»;
  - tener: «le tengo cariño»;
  - creer: «le creo»;
  - quedar: «le quedan dos días»;
  - salir, tomar.

  The PCIC names no dative type for these uses, so they get no chip.
- se-lo (~280): «se lo» where «se» could also be reflexive (llevárselo, tomárselo).
- pron-unparsed (~110): usted commands where neither parser gave a lemma verbecc knows (Piénselo, Llámelo).
- pron-head (~130): mostly «lo» + adjective (articles), plus a few lines the parsers misread («Le traje…» with traje = suit).
