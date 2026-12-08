import catalog from './ods-sources.json';

const snapshots = import.meta.glob('./ods-snapshots/*.json', { eager: true, import: 'default' });
export const sheets = catalog.map(source => ({
  ...source,
  snapshot: snapshots[`./ods-snapshots/${source.id}.json`] ?? null,
}));
