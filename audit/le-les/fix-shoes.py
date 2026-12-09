import os; os.chdir('/home/user/spanish-trainer')
R=[('places/p-52-56.js','D("Iris", "(al zapatero) Y aquí, se despegó la suela. ¿Conviene repararlos?", "(to the shoe repairer) And here, the sole came unstuck. Is it worth repairing them?")','D("Iris", "(al zapatero) Y estos zapatos: se despegó la suela. ¿Conviene repararlos?", "(to the shoe repairer) And these shoes: the sole came unstuck. Is it worth repairing them?")',1),
('places/p-52-56.js','D("Zapatero", "Sí, se lo pego y le cambio las tapas.", "Yes, I\'ll glue it and replace the heel tips.")','D("Zapatero", "Sí, se la pego y les cambio las tapas.", "Yes, I\'ll glue the sole back on and replace the heel tips.")',1),
('places/p-52-56.js','D("Iris", "¡Quedó como nuevo! ¿Cuánto le debo?", "It looks like new! How much do I owe you?")','D("Iris", "¡Quedaron como nuevos! ¿Cuánto le debo?", "They look like new! How much do I owe you?")',1),
('content/exact.js','"9":"(To the shoemaker) And here, it unstuck itself the sole. Is it convenient to repair them?"','"9":"(To the shoemaker) And these shoes: it unstuck itself the sole. Is it convenient to repair them?"',1),
('content/exact.js','"13":"It stayed like new! How much do I owe you?"','"13":"They stayed like new! How much do I owe you?"',1),
('content/exact.js','"parts":"le puede cambiar = can you change to it · las tapas = the caps (heel tips)"','"parts":"les puede cambiar = to them (the shoes) can you change · las tapas = the caps (heel tips)"',1)]
for f,a,b,n in R:
  s=open(f,encoding='utf-8').read(); c=s.count(a); assert c==n,(f,a[:50],c); open(f,'w',encoding='utf-8').write(s.replace(a,b))
print('ok')
