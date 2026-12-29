// Runs scribes in parallel, for transcribe and proofread. Start it with one of these:
// args = {scribe: <path of the job's scribe.md>, read: [<notes.md, a source skill, ...>], pages: [<page folders>]}
//   one scribe per page
// args = {tasks: [<task files>]}
//   one scribe per task file, where a skill has a script that writes them (clay-print)
export const meta = {
  name: 'scribes',
  description: 'One scribe per page or task file',
  phases: [{ title: 'Pages' }],
}
phase('Pages')
const also = (args.read || []).length ? ` Read these first: ${args.read.join(', ')}.` : ''
const jobs = args.tasks
  ? args.tasks.map(task => [task, `Read and carry out the task described in ${task}.`])
  : args.pages.map(page => [page, `Read and follow ${args.scribe}.${also} Your page folder is ${page}.`])
await parallel(jobs.map(([path, prompt]) => () =>
  agent(prompt, { label: path.split('/').pop(), phase: 'Pages', agentType: 'general-purpose' })))
