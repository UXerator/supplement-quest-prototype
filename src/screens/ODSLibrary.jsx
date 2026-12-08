import { Link, useParams } from 'react-router-dom';
import { useQuest } from '../quest-context';
import { sheets } from '../ods-library';
import './study.css';

export default function ODSLibrary() {
  const { t, language } = useQuest();
  const { sheetId } = useParams();
  const sheet = sheets.find(item => item.id === sheetId);
  const sourceLink = item => <a href={item.url} target="_blank" rel="noopener noreferrer">
    {t('Open official NIH ODS fact sheet', 'Abrir la hoja oficial de NIH ODS')}
  </a>;
  if (sheetId) return (
    <article className="study-page study-source">
      <p><Link to="/ods-library">{t('Back to ODS library', 'Volver a la biblioteca ODS')}</Link></p>
      <h1 lang={sheet?.language === 'Español' ? 'es' : sheet ? 'en' : undefined}>
        {sheet?.title ?? t('Fact sheet not found', 'No se encontró la hoja informativa')}
      </h1>
      {sheet && <>
        <p>{sourceLink(sheet)}</p>
        {sheet.snapshot ? <>
          <p>{t('Offline text copy from NIH ODS. Use the official page for current information and original links. This sheet is for general education and is not an approved claim mapping.',
            'Copia de texto sin conexión de NIH ODS. Consulta la página oficial para ver información actualizada y los enlaces originales. La hoja es educativa; no es una revisión aprobada de afirmaciones.')}</p>
          <div lang={sheet.language === 'Español' ? 'es' : 'en'}>
            <p>{sheet.snapshot.updated}</p>
            {sheet.snapshot.blocks.map(({ tag, id, text }, i) => tag === 'H2'
              ? <h2 key={i} id={id}>{text}</h2>
              : <p key={i} className="study-sheet-text">{text}</p>)}
            <p>{sheet.snapshot.disclaimer}</p>
          </div>
        </> : <p>{t('A local copy is not available. The link opens the complete fact sheet on NIH ODS.',
          'No hay una copia local. El enlace abre la hoja informativa completa en NIH ODS.')}</p>}
      </>}
    </article>
  );
  return (
    <section className="study-page study-source">
      <h1>{t('NIH ODS fact sheet library', 'Biblioteca de hojas informativas de NIH ODS')}</h1>
      <p>{t('Consumer references for food-first choices and fitness claims. These sources are not individually reviewed Decision Card answers.',
        'Referencias para consumidores sobre alimentos y afirmaciones de rendimiento físico. Estas fuentes no son respuestas revisadas de tarjetas de decisión.')}</p>
      {[language, language === 'English' ? 'Español' : 'English'].map(group => (
        <section key={group}>
          <h2>{group}</h2>
          <ul>{sheets.filter(item => item.language === group).map(item => (
            <li key={item.id}><Link to={`/ods-library/${item.id}`} lang={group === 'Español' ? 'es' : 'en'}>{item.title}</Link>
              {' — '}{item.snapshot ? t('Offline text available', 'Texto disponible sin conexión') : t('Official website', 'Sitio web oficial')}
            </li>
          ))}</ul>
        </section>
      ))}
    </section>
  );
}
