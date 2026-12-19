import { motion } from 'motion/react'
import { useId, useState } from 'react'

export function AnimatedTabs({ tabs, value, onChange }) {
  const id = useId()
  const [hover, setHover] = useState(null)
  return <nav className="tabs" onMouseLeave={() => setHover(null)}>
    {tabs.map(t => <button key={t} aria-current={t === value} onClick={() => onChange(t)} onMouseEnter={() => setHover(t)} onFocus={() => setHover(t)}>
      {(hover ?? value) === t && <motion.span layoutId={id} className="tab-bg" transition={{ type: 'spring', bounce: .2, duration: .3 }} />}
      <span>{t}</span>
    </button>)}
  </nav>
}
