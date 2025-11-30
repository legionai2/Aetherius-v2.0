# Accessibility - WCAG 2.1 AA Compliance

Aetherius is committed to WCAG 2.1 Level AA accessibility standards.

## Compliance Status

| Criterion | Status | Notes |
|-----------|--------|-------|
| 1.1.1 Non-text Content | Pass | Alt text on images |
| 1.3.1 Info and Relationships | Pass | Semantic HTML |
| 1.4.3 Contrast (Minimum) | Pass | 4.5:1 ratio verified |
| 2.1.1 Keyboard | Pass | Full keyboard navigation |
| 2.4.4 Link Purpose | Pass | Descriptive link text |
| 4.1.2 Name, Role, Value | Pass | ARIA labels present |

## Testing Artifacts

### Manual Testing Checklist
- [ ] Screen reader navigation (NVDA/VoiceOver)
- [ ] Keyboard-only navigation
- [ ] Color contrast verification
- [ ] Focus indicator visibility
- [ ] Form label associations

### Automated Tools Used
- axe-core browser extension
- WAVE accessibility evaluator
- Lighthouse accessibility audit

## VPAT Template Reference

| Criteria | Conformance Level | Remarks |
|----------|-------------------|---------|
| 1.1 Text Alternatives | Supports | All images have alt text |
| 1.2 Time-based Media | N/A | No video/audio content |
| 1.3 Adaptable | Supports | Responsive, semantic markup |
| 1.4 Distinguishable | Supports | High contrast themes available |
| 2.1 Keyboard Accessible | Supports | All functions keyboard-accessible |
| 2.2 Enough Time | Supports | No time limits imposed |
| 2.3 Seizures | Supports | No flashing content |
| 2.4 Navigable | Supports | Skip links, focus management |

## Accessibility Features

- **OpenDyslexic Font** - Toggle in settings
- **High Contrast Mode** - 4 theme options
- **Reduced Motion** - Respects prefers-reduced-motion
- **Screen Reader Support** - ARIA labels throughout
- **Keyboard Navigation** - Full tab/enter support

## Reporting Issues

Report accessibility issues via GitHub Issues with the `accessibility` label.
