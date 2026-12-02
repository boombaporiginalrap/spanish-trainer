/* Places: everyday locations, step A only.
   Schema per place: title, seeAlso (optional), expressions[15] (same fields as lessons, id "P<n>-NN", place: n),
   hear[6–8] {es, en}  (what staff and locals will say to you),
   words[~10] {es, en, regional?}  (key vocabulary, with main regional variants),
   dialogue[10–14] {speaker, es, en}.
   Phrases said to staff default to usted, which is what you'd normally use with them. */
window.CONTENT.places = {};
window.CONTENT.placeCategories = [
  { name: "Health", ids: [1, 2, 3, 4, 5, 6, 7, 54] },
  { name: "Emergencies", ids: [42, 43, 44, 45] },
  { name: "Money & paperwork", ids: [8, 9, 10, 11, 12, 13] },
  { name: "Getting around", ids: [14, 15, 16, 17, 18, 19, 20, 49, 50] },
  { name: "Home", ids: [21, 22, 23, 24, 25, 26] },
  { name: "Errands", ids: [27, 28, 29, 30, 31, 32, 33, 34, 35, 36, 46, 55, 56] },
  { name: "Everyday life", ids: [37, 38, 39, 40, 41, 47, 48, 53] },
  { name: "Work & study", ids: [51, 52] }
];
