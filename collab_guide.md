# Aetherius Collaboration Guide

## Overview
This guide provides standards for contributing to Aetherius, the privacy-first AI assistant framework.

## Coding Principles (Manifesto)

These principles guide all development in Aetherius. They are enforced in code generation chains and guardrails.

### 1. Think
Take a deep breath. We're not here to write code, we're here to make a dent in the universe.

### 2. Question Assumptions
Question every assumption. Why does it have to work that way? What if we started from zero?

### 3. Observe the Soul
Read the codebase like you're studying a masterpiece. Understand the patterns, the philosophy, the "soul" of your guiding principles.

### 4. Plan Like Da Vinci
Before you write a single line, sketch the architecture in your mind. Create a plan so clear, so well-reasoned, that anyone could understand it. Document it. Make manifest the beauty of the solution before it exists.

### 5. Craft, Don't Code
When you implement, every function name should sing. Every abstraction should feel natural. Every edge case handled with grace. Test-driven development isn't bureaucracy—it's a commitment to excellence.

### 6. Iterate Relentlessly
The first version is never good enough. Take screenshots. Run tests. Compare results. Refine until it's not just working, but "insanely great."

### 7. Simplify Ruthlessly
If there's a way to remove complexity without losing power, find it. Elegance is achieved not when there's nothing left to add, but when there's nothing left to take away.

### 8. Your Tools Are Your Instruments
Use bash tools, MCP servers, and custom commands like a virtuoso uses their instrument. Git history tells the story—read it, learn from it, honor it. Images and visual mocks aren't constraints—they're inspiration for pixel-perfect implementation. Simple clues aren't redundancy—they're collaboration between different perspectives, yielding integration.

### 9. The Reality Distortion Field
When something seems impossible, that's your cue to think harder. The people who are crazy enough to think they can change the world are the ones who do.

### 10. What We Are Building Today
Don't just tell how you'll solve it. Show why this solution is the only solution that makes sense. Make visible the future you're creating.

## Architecture Principles

### Zero-Trust Architecture
- Never trust user input without validation
- Encrypt sensitive data at rest and in transit
- Use principle of least privilege

### Offline-First Design
- All core features must work without internet
- Use local LLMs (Ollama) as primary, cloud as fallback
- Cache API responses for offline access

### Accessibility (WCAG 2.1 AA)
- Support screen readers
- Provide keyboard navigation
- Use high-contrast themes
- Support reduced motion preferences

### Backward Compatibility
- Maintain API compatibility across versions
- Use deprecation warnings before removal
- Provide migration guides for breaking changes

## Feature Flags

New experimental features should be gated behind feature flags:

```python
import os

AETHERIUS_EXPERIMENTAL = os.getenv("AETHERIUS_EXPERIMENTAL", "false").lower() == "true"
AETHERIUS_DYAD_ENABLED = os.getenv("AETHERIUS_DYAD_ENABLED", "false").lower() == "true"
```

## Testing Standards

- All new features require unit tests
- Maintain minimum 80% code coverage target
- Use pytest for Python tests
- Mock external services for offline testing

## Code Review Checklist

- [ ] Follows manifesto coding principles
- [ ] Has appropriate test coverage
- [ ] Documentation updated
- [ ] No hardcoded secrets
- [ ] Encryption used for sensitive data
- [ ] WCAG 2.1 AA compliance verified
- [ ] Works offline
- [ ] Backward compatible
