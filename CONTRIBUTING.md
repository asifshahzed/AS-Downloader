# Contributing Guidelines

Thank you for your interest in contributing to **ALL DOWNLOADER**!

## Guidelines

1. **Follow PEP 8**: Ensure python code adheres to PEP 8 standards. Use type annotations (`type hints`).
2. **Never Block GUI Thread**: All background tasks, URL extractions, downloads, or FFmpeg executions must run inside `QThread` workers.
3. **Safe Subprocess Calls**: Never construct shell command strings from raw user inputs. Always pass argument lists to `subprocess.Popen` / `run_ffmpeg_command`.
4. **Unit & Integration Tests**: Include pytest test coverage for any new platform adapters, services, or validators.
