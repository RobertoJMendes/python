import React from 'react'
import './GlowButton.css'

export function GlowButton({
  children = 'Clique aqui',
  onClick,
  type = 'button'
}) {
  return (
    <button type={type} className="glow-btn" onClick={onClick}>
      <span className="glow-btn-content">{children}</span>
    </button>
  )
}
