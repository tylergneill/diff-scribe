// Runs one scribe per page, in parallel. Start it with
// args = {scribe: <path of scribe.md>, notes: <path of notes.md, or "">, pages: [<page folders>]}
export const meta = {
  name: 'reconcile-pages',
  description: 'One scribe per page settles the disagreements between two texts',
  phases: [{ title: 'Reconcile' }],
}
phase('Reconcile')
await parallel(args.pages.map(page => () =>
  agent(`Read and follow ${args.scribe}.${args.notes ? ` The notes are in ${args.notes}.` : ''} Your page folder is ${page}.`,
    { label: page.split('/').pop(), phase: 'Reconcile', agentType: 'general-purpose' })))
