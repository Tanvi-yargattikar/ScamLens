import { motion } from 'motion/react'
import { useEffect, useState } from 'react'
import { AnimatedTabs } from './components/core/animated-background.jsx'
import { FeedbackPopover } from './components/core/morphing-popover.jsx'

const API = import.meta.env.VITE_API_URL || '/api'
async function api(path, body) {
  const res = await fetch(API + path, body ? { method: 'POST', headers: { 'Content-Type': 'application/json' }, body: JSON.stringify(body) } : undefined)
  const data = await res.json()
  if (!res.ok) throw new Error(typeof data.detail === 'string' ? data.detail : 'Request failed')
  return data
}
const pct = v => `${Math.round(v * 100)}%`
const nice = s => String(s).replaceAll('_', ' ')
const EXAMPLES = { 'KYC threat': 'URGENT: Your SBI account will be blocked today. Verify KYC at http://sbi-kyc.example', 'Bank alert': 'Your account has been debited with ₹450 for your recent purchase.', Friend: 'Reached home. Thanks for the lovely evening!' }
const TRICKS = ['leetspeak', 'zero_width', 'homoglyphs', 'spacing', 'mixed_script', 'hxxp', 'emoji_stuffing', 'alternating_case']

function useTask() {
  const [state, set] = useState({ busy: false, data: null, error: '' })
  const run = async fn => {
    set({ busy: true, data: null, error: '' })
    try { set({ busy: false, data: await fn(), error: '' }) } catch (e) { set({ busy: false, data: null, error: e.message }) }
  }
  return [state, run, () => set({ busy: false, data: null, error: '' })]
}
const Score = ({ r, title }) => <div className="score" data-level={r.risk >= .7 ? 'high' : r.risk >= .3 ? 'mid' : 'low'}>
  {title && <small>{title}</small>}<strong>{pct(r.risk)}</strong><span>{r.verdict}</span>
  <i><motion.b initial={{ width: 0 }} animate={{ width: pct(r.risk) }} /></i>
</div>

function Check({ text, setText }) {
  const [s, run, reset] = useTask()
  const change = v => { setText(v); reset() }
  const d = s.data
  return <div className="grid">
    <section className="card">
      <h2>Paste a message</h2>
      <textarea aria-label="Message" maxLength={1000} value={text} onChange={e => change(e.target.value)} />
      <div className="row">{Object.entries(EXAMPLES).map(([k, v]) => <button key={k} onClick={() => change(v)}>{k}</button>)}</div>
      <button className="primary" disabled={!text.trim() || s.busy} onClick={() => run(async () => {
        const [result, why] = await Promise.all([api('/analyze', { text }), api('/explain', { text })]); return { result, why }
      })}>{s.busy ? 'Checking…' : 'Check message'}</button>
      {s.error && <p role="alert">{s.error}</p>}
    </section>
    <section className={`card result-card${s.busy ? ' is-checking' : ''}`} aria-live="polite">
      {s.busy ? <div className="checking-state">
        <span className="scan-orb" aria-hidden="true"><i /></span>
        <p className="eyebrow">LIVE ANALYSIS</p>
        <h2>Looking for warning signs</h2>
        <p className="muted">Checking language patterns and links in your message.</p>
        <div className="scan-track" aria-hidden="true"><span /></div>
        <div className="scan-steps"><span>Language</span><span>Links</span><span>Risk score</span></div>
      </div> : !d ? <p className="muted empty-result">The score, the words that drove it and any link warnings show up here.</p> : <motion.div initial={{ opacity: 0, y: 16 }} animate={{ opacity: 1, y: 0 }}>
        <Score r={d.result} /><p className="muted">{d.result.notice}</p>
        <h3>Words that moved the score</h3>
        <p className="muted">Highlighted words raise the model’s score when present.</p>
        <p className="words">{d.why.words.map((w, i) => <motion.span key={i} title={`Impact ${pct(w.impact)}`} initial={{ opacity: 0 }} animate={{ opacity: 1 }} transition={{ delay: i * .03 }} style={{ '--heat': `${Math.min(80, Math.max(0, w.impact) * 300)}%` }}>{w.word}</motion.span>)}</p>
        {d.why.links.map((l, i) => <div className="link" key={i}><b>{l.host}</b><ul>{(l.flags.length ? l.flags : ['No obvious warning. This does not prove it is safe.']).map(f => <li key={f}>{f}</li>)}</ul></div>)}
        {d.result.tricks?.length > 0 && <><h3>Signals</h3><ul>{d.result.tricks.map((t, i) => <li key={i}><b>{nice(t.name)}</b> {Object.entries(t).find(([k, v]) => k !== 'name' && typeof v === 'string')?.[1]}</li>)}</ul></>}
        <FeedbackPopover onSubmit={b => api('/feedback', b)} />
      </motion.div>}
    </section>
  </div>
}

function Stress({ text, setText }) {
  const [picked, setPicked] = useState(['leetspeak'])
  const [s, run, reset] = useTask()
  const toggle = t => { setPicked(p => p.includes(t) ? p.filter(x => x !== t) : [...p, t]); reset() }
  return <section className="card">
    <h2>Can a scammer fool the model?</h2>
    <p className="muted">Disguise a message, then see whether cleaning it up restores the score.</p>
    <textarea aria-label="Message to disguise" maxLength={1000} value={text} onChange={e => { setText(e.target.value); reset() }} />
    <div className="row">{TRICKS.map(t => <button key={t} aria-pressed={picked.includes(t)} onClick={() => toggle(t)}>{nice(t)}</button>)}</div>
    <button className="primary" disabled={!picked.length || !text.trim() || s.busy} onClick={() => run(() => api('/lab', { text, transformations: picked }))}>{s.busy ? 'Running…' : 'Run stress test'}</button>
    {s.error && <p role="alert">{s.error}</p>}
    {s.data && <><p className="attacked">{s.data.attacked_message}</p><div className="three">{['original', 'attacked', 'defended'].map(k => <Score key={k} title={k} r={s.data[k]} />)}</div></>}
  </section>
}

const flat = (o, p = '') => Object.entries(o ?? {}).flatMap(([k, v]) => typeof v === 'number' ? [[p + k, v]] : v && typeof v === 'object' && !Array.isArray(v) ? flat(v, `${p}${k} / `) : [])
function Evidence() {
  const [s, run] = useTask()
  useEffect(() => { run(() => Promise.all(['split-inflation', 'robustness', 'efficiency'].map(async n => [n, (await api('/results/' + n)).result]))) }, [])
  return <section className="card"><h2>Measured results</h2>
    <p className="muted">From the experiments run on this project’s dataset. They do not measure real-world accuracy.</p>
    {s.busy && <p>Loading…</p>}{s.error && <p role="alert">{s.error}</p>}
    {s.data?.map(([n, r], i) => <details key={n} open={i === 0}><summary>{nice(n.replace('-', ' '))}</summary><table><tbody>{flat(r).map(([k, v]) => <tr key={k}><td>{nice(k)}</td><td>{Number.isInteger(v) ? v : v.toFixed(3)}</td></tr>)}</tbody></table></details>)}
  </section>
}

export default function App() {
  const [tab, setTab] = useState('Check')
  const [text, setText] = useState(EXAMPLES['KYC threat'])
  return <main>
    <header><b className="logo" aria-label="ScamLens">
      <svg className="logo-mark" viewBox="0 0 40 40" fill="none" aria-hidden="true">
        <circle cx="17" cy="17" r="13" stroke="url(#lens-gradient)" strokeWidth="2" />
        <path d="M24.5 26.5 34 36" stroke="url(#lens-gradient)" strokeWidth="3" strokeLinecap="round" />
        <path d="M23 10.5c-1.6-1.1-3.3-1.5-5.3-1.5-3.3 0-5.6 1.6-5.6 4 0 5.5 10.5 2.8 10.5 8.3 0 2.5-2.4 4.3-5.8 4.3-2.2 0-4.1-.7-5.7-2" stroke="url(#lens-gradient)" strokeWidth="2.2" strokeLinecap="round" />
        <defs>
          <linearGradient id="lens-gradient" x1="5" y1="5" x2="34" y2="35" gradientUnits="userSpaceOnUse">
            <stop stopColor="#c4b5fd" />
            <stop offset="1" stopColor="#67e8f9" />
          </linearGradient>
        </defs>
      </svg>
      <span className="logo-word"><span>Scam</span><span className="logo-accent">Lens</span></span>
    </b><AnimatedTabs tabs={['Check', 'Stress test', 'Evidence']} value={tab} onChange={setTab} /></header>
    <h1>See why a message looks risky.</h1>
    {tab === 'Check' ? <Check text={text} setText={setText} /> : tab === 'Stress test' ? <Stress text={text} setText={setText} /> : <Evidence />}
  </main>
}
