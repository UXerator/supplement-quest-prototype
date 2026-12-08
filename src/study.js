export const instrumentVersion = 'phase2-dry-run-v1';

export const susItems = [
  ['I think that I would like to use this system frequently.', 'Creo que me gustaría usar este sistema con frecuencia.'],
  ['I found the system unnecessarily complex.', 'El sistema me pareció innecesariamente complejo.'],
  ['I thought the system was easy to use.', 'Me pareció que el sistema era fácil de usar.'],
  ['I think that I would need the support of a technical person to be able to use this system.', 'Creo que necesitaría ayuda técnica para poder usar este sistema.'],
  ['I found the various functions in this system were well integrated.', 'Me pareció que las distintas funciones del sistema estaban bien integradas.'],
  ['I thought there was too much inconsistency in this system.', 'Me pareció que había demasiadas inconsistencias en este sistema.'],
  ['I would imagine that most people would learn to use this system very quickly.', 'Imagino que la mayoría de las personas aprendería a usar este sistema muy rápidamente.'],
  ['I found the system very cumbersome to use.', 'Me pareció que el sistema era muy engorroso de usar.'],
  ['I felt very confident using the system.', 'Me sentí muy seguro/a al usar el sistema.'],
  ['I needed to learn a lot of things before I could get going with this system.', 'Necesité aprender muchas cosas antes de poder empezar a usar este sistema.'],
];

export const knowledgeItems = [
  { id: 'mag-food', prompt: ['Can beans and seeds be food sources of magnesium?', '¿Pueden los frijoles y las semillas aportar magnesio?'], key: 'yes' },
  { id: 'd-food', prompt: ['Can some fortified foods provide vitamin D?', '¿Pueden algunos alimentos fortificados aportar vitamina D?'], key: 'yes' },
  { id: 'no-evidence', prompt: ['If the app finds no evidence on a claim, does that prove the claim is false?', 'Si la app no encuentra evidencia sobre una afirmación, ¿eso demuestra que es falsa?'], key: 'no' },
];

export const studyPrompts = {
  magnesium: ['What foods provide magnesium?', '¿Qué alimentos son fuente de magnesio?'],
  vitaminD: ['What foods provide vitamin D?', '¿Qué alimentos contienen vitamina D?'],
};

export function scoreSus(answers) {
  if (answers.length !== 10 || !Array.from(answers).every(n => Number.isInteger(n) && n >= 1 && n <= 5)) return null;
  return answers.reduce((sum, n, i) => sum + (i % 2 ? 5 - n : n - 1), 0) * 2.5;
}

export function scoreKnowledge(answers) {
  if (!knowledgeItems.every(({ id }) => ['yes', 'no', 'unsure'].includes(answers[id]))) return null;
  return knowledgeItems.filter(({ id, key }) => answers[id] === key).length;
}
