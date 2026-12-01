import { useEffect, useRef } from 'react'
import { animate, useReducedMotion } from 'framer-motion'

export function MetricCount({ value }) {
  const label = useRef(null)
  const reducedMotion = useReducedMotion()
  useEffect(() => {
    if (reducedMotion) return undefined
    const element = label.current
    const animation = animate(0, value, {
      duration: 0.55,
      onUpdate: (current) => { element.textContent = Math.round(current).toLocaleString() },
    })
    return () => animation.stop()
  }, [value, reducedMotion])
  return <><span aria-hidden="true" ref={label}>{value.toLocaleString()}</span><span className="sr-only">{value.toLocaleString()}</span></>
}
