<p align="center">
  <img src="resource/dot_master.png" width="160" alt=".dot Logo">
</p>

<h1 align="center">.dot</h1>

<p align="center">
  Text Editing · Source Code Editing · Project Navigation
</p>

<p align="center">
  macOS | Apple Silicon | Version 0.1.0
</p>

---

## Overview

.dot is a lightweight macOS text and source code editor designed
for simplicity, precision and efficient editing.

It combines a minimal interface, syntax highlighting, project
navigation and practical editing tools with native macOS file
handling.

Developed by DrDaher — Artis Ingenium.

## Features

### Text and Source Code Editing

- Minimal dark interface.
- Syntax highlighting.
- Line numbering.
- Intelligent indentation.
- Animated caret.
- Multiple working files.
- Line and column indicators.
- Unsaved changes protection.

### Project Navigation

- Integrated project directory browser.
- Working files management.
- Resizable interface panels.
- Multiple-file opening.

### Search and Replace

- Integrated search and replace.
- Search result highlighting.
- Visual search result indicators.

### macOS Integration

- Native macOS application menu.
- Finder double-click file opening.
- Finder Open With integration.
- File drag-and-drop onto the Dock icon.
- File drag-and-drop directly into the application.
- Native macOS keyboard shortcuts.

## System Requirements

| Component | Requirement |
| :--- | :--- |
| Operating system | macOS |
| Architecture | Apple Silicon (ARM64) |
| Python installation | Not required for the standalone application |

Compatibility with Intel-based Macs and earlier macOS versions
has not been established.

## Installation

The standalone macOS application is distributed through the
[GitHub Releases](https://github.com/DrDaher/Dot/releases) page.

1. Download the desired macOS release.
2. Extract the downloaded ZIP archive.
3. Move Dot.app into the Applications folder.
4. Launch .dot.

The standalone application includes its required Python runtime
and dependencies.

### macOS Security

.dot is not currently notarized by Apple.

If macOS prevents the application from opening, review the security
notification under System Settings → Privacy & Security.

Only approve applications downloaded from a trusted source.

## Running from Source

Python 3.14 is the current development environment.

Clone the repository:

    git clone https://github.com/DrDaher/Dot.git
    cd Dot

Create and activate a virtual environment:

    python3 -m venv .venv
    source .venv/bin/activate

Install dependencies and launch the application:

    python -m pip install -r requirements.txt
    python main.py

## Building the Application

With the virtual environment activated, execute:

    python -m pip install -r requirements-build.txt
    python setup.py py2app

The generated standalone application will be available in:

    dist/Dot.app

## Development Status

Version 0.1.0 — Initial Release

.dot is under active development.

Future releases will focus on editing capabilities, performance,
usability and expanded language support.

## Support Development

.dot is an independently developed, open-source project.

If you find .dot useful and would like to support its continued
development, maintenance and future improvements, voluntary
contributions are greatly appreciated.

Donations are entirely optional and do not affect access to .dot
or its features.

<p align="center">
  <a href="DONATE.md">
    <img src="https://img.shields.io/badge/Support_Development-Whish_Money-FF0054?style=for-the-badge&logo=heart&logoColor=white" alt="Support Development">
  </a>
</p>

## License

.dot's original source code is released under the
[MIT License](LICENSE).

Third-party dependencies retain their respective licenses.
Additional licensing information is provided in the licenses directory.

---

<p align="center">
  DrDaher — Artis Ingenium
  <br>
  Copyright © 2026
</p>
