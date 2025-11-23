# Assets Directory

This directory contains visual assets for the README.md and documentation.

## Adding Screenshots

To add a terminal screenshot:

1. **Using CLI:** Run `screenshot terminal-interface` in the Aetherius CLI
2. **Manual:** Capture a screenshot of the application and save as `terminal-screenshot.png`
3. **Move to assets:** Copy the file to this directory

Example terminal screenshot should show:
- The Aetherius CLI interface with amber/orange theme
- Multiple features in use (tasks, weather, chat)
- Terminal dashboard if possible

## Recommended Dimensions

- `terminal-screenshot.png`: 800x400px minimum (16:10 aspect ratio)
- `logo.svg`: Scalable vector graphic (if creating custom logo)
- `demo.gif`: Animated demonstration (optional, keep under 5MB)

## File Naming Convention

- `terminal-screenshot.png` - Main CLI interface screenshot
- `web-interface.png` - PWA web interface screenshot
- `dashboard-demo.gif` - Animated demo of features
- `architecture-diagram.svg` - System architecture visualization

## Usage in README

The README.md references these assets using relative paths:

```markdown
![Aetherius Terminal Interface](assets/terminal-screenshot.png)
```

Make sure files are committed to Git so they display on GitHub.
