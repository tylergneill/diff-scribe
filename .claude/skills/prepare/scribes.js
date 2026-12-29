// Runs one scribe per page, in parallel, for transcribe, proofread and reconcile. Start it with
// args = {scribe: <path of the job's scribe.md>, read: [<notes.md, a source skill, ...>], pages: [<page folders>]}
export const meta = {
  name: 'scribes',
  description: 'One scribe per page',
  phases: [{ title: 'Pages' }],
}
phase('Pages')
const also = (args.read || []).length ? ` Read these first: ${args.read.join(', ')}.` : ''
await parallel(args.pages.map(page => () =>
  agent(`Read and follow ${args.scribe}.${also} Your page folder is ${page}.`,
    { label: page.split('/').pop(), phase: 'Pages', agentType: 'general-purpose' })))
