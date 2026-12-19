import { AnimatePresence, motion } from 'motion/react'
import { useId, useState } from 'react'

export function FeedbackPopover({ onSubmit }) {
  const id = useId()
  const [open, setOpen] = useState(false)
  const [note, setNote] = useState('')
  const [label, setLabel] = useState('genuine')
  const [status, setStatus] = useState('')
  const send = async e => {
    e.preventDefault()
    try { await onSubmit({ correct_label: label, note }); setStatus('Thanks, saved.'); setOpen(false); setNote('') }
    catch { setStatus('Could not save. Try again.') }
  }
  return <div className="pop-anchor">
    <AnimatePresence initial={false}>
      {open ? <motion.form key="f" layoutId={id} className="popover" onSubmit={send} onKeyDown={e => e.key === 'Escape' && setOpen(false)}>
        <label>This message is really<select value={label} onChange={e => setLabel(e.target.value)}><option value="genuine">genuine</option><option value="scam">a scam</option></select></label>
        <textarea autoFocus maxLength={300} value={note} onChange={e => setNote(e.target.value)} placeholder="Why? Leave out personal details." />
        <div className="row"><button type="button" onClick={() => setOpen(false)}>Close</button><button>Submit</button></div>
      </motion.form> : <motion.button key="b" layoutId={id} onClick={() => { setOpen(true); setStatus('') }}>Report a wrong result</motion.button>}
    </AnimatePresence>
    <small role="status">{status}</small>
  </div>
}
