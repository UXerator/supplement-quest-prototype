import { useRef, useState } from 'react';
import { useQuest } from '../quest-context';
import { instrumentVersion, knowledgeItems, scoreKnowledge, scoreSus, studyPrompts, susItems } from '../study';
import './study.css';

export default function StudySurvey() {
  const { t, language } = useQuest();
  const [step, setStep] = useState(0);
  const [answers, setAnswers] = useState({});
  const [consent, setConsent] = useState(false);
  const [sessionCode, setSessionCode] = useState('');
  const heading = useRef(null);
  const go = next => {
    setStep(next);
    requestAnimationFrame(() => heading.current?.focus());
  };
  const reset = () => {
    setAnswers({});
    setConsent(false);
    setSessionCode('');
    go(0);
  };
  const put = (id, value) => setAnswers(previous => ({ ...previous, [id]: value }));
  const labels = [
    t('Study information', 'Información del estudio'), t('Before using the app', 'Antes de usar la app'),
    t('Practice tasks', 'Tareas de práctica'), t('After using the app', 'Después de usar la app'),
    t('Facilitator export', 'Exportación para la persona facilitadora'),
  ];
  const yesNo = [['yes', t('Yes', 'Sí')], ['no', t('No', 'No')], ['unsure', t('Not sure', 'No estoy seguro/a')]];
  const scale = (low, high) => [1, 2, 3, 4, 5].map(n => [n, n === 1 ? `1 — ${low}` : n === 5 ? `5 — ${high}` : String(n)]);
  const confidenceOptions = scale(t('Not at all confident', 'Nada seguro/a'), t('Very confident', 'Muy seguro/a'));
  const agreement = scale(t('Strongly disagree', 'Totalmente en desacuerdo'), t('Strongly agree', 'Totalmente de acuerdo'));
  const question = (id, prompt, options) => (
    <fieldset className="study-question" key={id}>
      <legend>{prompt}</legend>
      {options.map(([value, label]) => (
        <label key={value}><input required type="radio" name={id} checked={answers[id] === value}
          onChange={() => put(id, value)} />{label}</label>
      ))}
    </fieldset>
  );
  const knowledge = phase => <>
    {knowledgeItems.map(({ id, prompt }) => question(`${phase}-${id}`, t(...prompt), yesNo))}
    {question(`${phase}-confidence`, t('How confident are you that you can check a supplement claim against a reliable source?',
      '¿Qué tan seguro/a te sientes de poder comprobar una afirmación sobre un suplemento en una fuente fiable?'), confidenceOptions)}
  </>;
  const exportAnswers = () => {
    const raw = phase => Object.fromEntries(knowledgeItems.map(({ id }) => [id, answers[`${phase}-${id}`]]));
    const sus = susItems.map((_, i) => answers[`sus-${i + 1}`]);
    const data = {
      instrument_version: instrumentVersion, mode: 'dry-run', session_code: sessionCode, language,
      pre: { language: answers['pre-language'], answers: raw('pre'), correct_of_3: scoreKnowledge(raw('pre')), confidence: answers['pre-confidence'] },
      post: { language: answers['post-language'], answers: raw('post'), correct_of_3: scoreKnowledge(raw('post')), confidence: answers['post-confidence'] },
      simulated_choice: answers.choice, reported_notebook_save: answers.notebook, intention: answers.intention,
      sus_items: sus, sus_score: scoreSus(sus),
    };
    const url = URL.createObjectURL(new Blob([JSON.stringify(data, null, 2)], { type: 'application/json' }));
    const link = document.createElement('a');
    link.href = url;
    link.download = `supplementquest-dry-run-${sessionCode}.json`;
    link.click();
    setTimeout(() => URL.revokeObjectURL(url), 1000);
  };
  return (
    <section className="study-page">
      <h1>{t('Phase 2 study survey', 'Encuesta del estudio de fase 2')}</h1>
      <p className="study-banner">{t('Facilitator dry run only — do not enroll participants yet.',
        'Solo para ensayos con la persona facilitadora. No inscribas participantes todavía.')}</p>
      <p>{t('Step', 'Paso')} {step + 1} / 5</p>
      <h2 tabIndex={-1} ref={heading}>{labels[step]}</h2>
      {step < 4 && <form onSubmit={event => {
        event.preventDefault();
        if (step === 0) setSessionCode(Array.from(crypto.getRandomValues(new Uint8Array(8)), n => n.toString(16).padStart(2, '0')).join(''));
        if (step === 1) put('pre-language', language);
        if (step === 3) put('post-language', language);
        go(step + 1);
      }}>
        {step === 0 && <>
          <p>{t('This exercise rehearses a study on how people check supplement claims. You can stop at any time. Use only the fictional questions. Do not enter names, contact details, medications or personal health information.',
            'Este ejercicio ensaya un estudio sobre cómo se comprueban afirmaciones acerca de suplementos. Puedes parar en cualquier momento. Usa solo las preguntas ficticias. No ingreses nombres, datos de contacto, medicamentos ni información personal de salud.')}</p>
          <p>{t('Survey responses stay in this tab until reset or reload. The facilitator can download a local copy at the end. Claim-check tasks are separate and send the fictional question to the app server.',
            'Las respuestas se quedan en esta pestaña hasta que se borren o se recargue la página. Al final se puede descargar una copia local. Las consultas son independientes y envían la pregunta ficticia al servidor de la app.')}</p>
          <label className="study-consent"><input type="checkbox" required checked={consent} onChange={event => setConsent(event.target.checked)} />
            {t('I choose to take part in this dry run.', 'Elijo participar en este ensayo.')}</label>
        </>}
        {step === 1 && knowledge('pre')}
        {step === 2 && <>
          <ol>
            <li>{t('Imagine someone is comparing a supplement with foods they already buy. Check this question:', 'Imagina que alguien compara un suplemento con alimentos que ya compra. Consulta esta pregunta:')} <strong>{t(...studyPrompts.magnesium)}</strong></li>
            <li>{t('Read the Decision Card. Open the full ODS source details and find the official link.', 'Lee la tarjeta de decisión. Abre los detalles de la fuente de ODS y busca el enlace oficial.')}</li>
            <li>{t('Try saving the card, and reopen it in the notebook. Then check:', 'Intenta guardar la tarjeta y volver a abrirla en el cuaderno. Después consulta:')} <strong>{t(...studyPrompts.vitaminD)}</strong></li>
            <li>{t('After reading the second card, find the optional sharing preview. Do not actually share or publish.', 'Después de leer la segunda tarjeta, busca la vista previa para compartir. No compartas ni publiques el contenido.')}</li>
            <li>{t('In the fact sheet library, find the exercise and athletic performance sheet in your language. Find one warning about evaluating a performance claim.',
              'En la biblioteca, busca la hoja sobre ejercicio y rendimiento físico en tu idioma. Encuentra una advertencia sobre cómo evaluar una afirmación de rendimiento.')}</li>
          </ol>
          <p><a href={`/input?lang=${language === 'Español' ? 'es' : 'en'}`} target="_blank" rel="noopener noreferrer">{t('Open claim check in a new tab', 'Abrir la consulta en otra pestaña')}</a></p>
          <p>{t('Return here after trying the tasks, even if a task did not work.', 'Vuelve aquí después de intentar las tareas, aunque alguna no haya funcionado.')}</p>
        </>}
        {step === 3 && <>
          {knowledge('post')}
          {question('choice', t('In a fictional shopping task, an ad makes a supplement claim you cannot verify. What would you do first?',
            'En una compra ficticia, un anuncio hace una afirmación sobre un suplemento que no puedes verificar. ¿Qué harías primero?'), [
            ['buy', t('Buy based on the ad', 'Comprar basándome en el anuncio')],
            ['verify', t('Pause and check a reliable source', 'Esperar y consultar una fuente fiable')],
            ['unsure', t('Not sure', 'No estoy seguro/a')],
          ])}
          {question('notebook', t('Were you able to save a Decision Card?', '¿Pudiste guardar una tarjeta de decisión?'), yesNo)}
          {question('intention', t('Next time I see an unfamiliar supplement claim, I intend to check an authoritative source before deciding.',
            'La próxima vez que vea una afirmación desconocida sobre un suplemento, tengo la intención de consultar una fuente fiable antes de decidir.'), agreement)}
          <h3>{t('System Usability Scale (SUS)', 'Escala de usabilidad del sistema (SUS)')}</h3>
          <p>{t('“The system” refers to the SupplementQuest claim-check app, not this survey.',
            '«El sistema» se refiere a la app de consulta SupplementQuest, no a esta encuesta.')}</p>
          {susItems.map((prompt, i) => question(`sus-${i + 1}`, `${i + 1}. ${t(...prompt)}`, agreement))}
          <p><small>{t('Source: John Brooke, SUS: A Quick and Dirty Usability Scale (1996). Spanish copy is a draft adaptation pending review.',
            'Fuente: John Brooke, SUS: A Quick and Dirty Usability Scale (1996). Adaptación al español pendiente de revisión.')}</small></p>
        </>}
        <button type="submit" className="btn btn-primary">{t('Continue', 'Continuar')}</button>
      </form>}
      {step === 4 && <>
        <p>{t('Hand the device back to the facilitator. Download only to the designated test folder, then clear the tab.',
          'Devuelve el dispositivo a la persona facilitadora. Descarga el archivo solo en la carpeta de pruebas designada y luego borra las respuestas.')}</p>
        <button type="button" className="btn btn-primary" onClick={exportAnswers}>{t('Download dry-run responses', 'Descargar respuestas del ensayo')}</button>
      </>}
      {step > 0 && <button type="button" className="btn btn-outline study-stop" onClick={reset}>
        {t('End session and clear responses', 'Terminar la sesión y borrar las respuestas')}
      </button>}
    </section>
  );
}
