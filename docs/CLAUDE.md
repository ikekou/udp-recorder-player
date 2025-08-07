# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## Overview

This is a Python tool for recording and playing back UDP packets with precise timing preservation. CLI-only tool designed for automation and scripting.

## Common Commands

### Running the Tool

#### CLI Mode
```bash
# Record UDP packets
python -m src.cli record --port 8080 --output recording.json
python -m src.cli record --port 8080 --output recording.json --duration 5  # 5-second recording

# Play back recorded packets
python -m src.cli play --input recording.json --target-port 9999
python -m src.cli play --input recording.json --target-host 192.168.1.100 --target-port 8080
python -m src.cli play --input recording.json --target-port 9999 --packet-indices 1,3,5  # Selective playback
```


### Testing
```bash
# Run all tests
python -m pytest

# Run tests with coverage
python -m pytest --cov=src --cov-report=term-missing

# Run specific test module
python -m pytest tests/unit/test_recorder.py -v

# Run integration tests
python -m pytest tests/integration/ -v
```

### Development
```bash
# Install dependencies
pip install -r requirements.txt

# Install development dependencies (includes linting, formatting, testing tools)
pip install -r requirements-dev.txt

# Code formatting with black
black src/ tests/

# Linting with flake8
flake8 src/ tests/

# Type checking with mypy
mypy src/

# Manual testing script
python examples/test_cli_manual.py
```

## Architecture

The codebase follows a modular architecture with clear separation of concerns:

### Core Components
- **`src/packet_format.py`**: Defines the `PacketData` dataclass that represents UDP packet structure with timestamp, data, source address, and size
- **`src/recorder.py`**: Implements `UDPRecorder` class that listens on a specified port and captures incoming UDP packets with microsecond-precision timestamps
- **`src/player.py`**: Implements `UDPPlayer` class that replays recorded packets maintaining the original timing intervals between packets
- **`src/storage.py`**: Implements `PacketStorage` class for JSON serialization/deserialization of packet data with Base64 encoding for binary data
- **`src/viewer.py`**: Implements packet viewing functionality for CLI

### Entry Points
- **`src/main.py`**: Main entry point for CLI interface
- **`src/cli.py`**: Command-line interface implementation using argparse, provides `record`, `play`, and `view` subcommands

### Data Flow
1. **Recording**: UDP packets → `UDPRecorder` → `PacketData` objects → `PacketStorage` → JSON file
2. **Playback**: JSON file → `PacketStorage` → `PacketData` objects → `UDPPlayer` → UDP packets

### JSON Storage Format
```json
{
  "metadata": {
    "version": "1.0.0",
    "saved_at": <unix_timestamp>,
    "packet_count": <number>
  },
  "packets": [
    {
      "timestamp": <unix_timestamp>,
      "data": "<base64_encoded_data>",
      "source_addr": ["<ip>", <port>],
      "size": <bytes>
    }
  ]
}
```

## Test Configuration

The project uses pytest with the following configuration (pytest.ini):
- Code coverage requirement: 90% minimum
- Test timeout: 30 seconds
- Coverage reports in HTML and terminal formats
- Test markers: `unit`, `integration`, `gui`, `slow`

```bash
# Run tests with specific markers
python -m pytest -m unit          # Unit tests only
python -m pytest -m integration   # Integration tests only  
python -m pytest -m gui          # GUI tests only
python -m pytest -m "not slow"   # Skip slow tests
```

## Work Documentation Policy

### Automatic Work Logging
- **IMPORTANT**: Always create detailed work logs in `docs/ai/` after completing significant tasks
- **Naming Convention**: `docs/ai/YYYY-MM-DD_HHMM_task-description.md`
  - Format: 年-月-日_時分_作業内容
  - Example: `2025-08-07_1430_gui-removal-complete.md`
  - Ensures chronological ordering within the same day

### Critical Naming Rules
- **時刻は24時間形式（HHMM）**: `1430` not `0230PM`
- **ハイフン区切り**: `YYYY-MM-DD_HHMM_description` 
- **英語での説明**: `readme-restructuring`, `gui-removal-complete`
- **現在時刻使用**: 作業完了時の実際の時刻を使用

### Work Log Creation Checklist
**作業ログを作成する前に必ずチェック:**
1. ✅ 現在の日時を確認（`date`コマンドまたは環境情報参照）
2. ✅ 命名規則: `docs/ai/YYYY-MM-DD_HHMM_task-description.md`
3. ✅ 時刻は24時間形式（例: 23:51 → 2351）
4. ✅ 説明部分は英語でハイフン区切り
5. ✅ ファイル作成前にパスを再確認

### 命名例
```
正しい例:
- docs/ai/2025-08-07_2351_readme-restructuring.md
- docs/ai/2025-08-07_1820_claude-md-auto-documentation-setup.md
- docs/ai/2025-08-07_1430_gui-removal-complete.md

間違った例:
- docs/ai/2025-08-07_readme-restructuring.md (時刻なし)
- docs/ai/2025-08-07_235_readme-restructuring.md (時刻形式エラー)
- docs/ai/2025-08-07_2351_README構造改善.md (日本語使用)
```

### Documentation Standards
- Record all major changes: code modifications, refactoring, feature additions/removals
- Include: changes made, reasoning, before/after comparisons, testing results
- Document command history, file changes, and impact analysis
- Maintain chronological record of project evolution
- Proactively document without being asked each time

### Existing Files
Files have been renamed to follow the new time-based format:
- 2025-08-07_2240_add-data-readable-field.md
- 2025-08-07_2258_gui-removal-complete.md  
- 2025-08-07_2311_documentation-minimization-phase2.md
- 2025-08-07_1820_claude-md-auto-documentation-setup.md

## Important Notes

- The tool operates on UDP protocol only
- Timing precision is at microsecond level using `time.perf_counter()`
- All packet data is Base64-encoded when stored in JSON
- The recorder runs in a separate thread to avoid blocking packet reception
- Tests use helper utilities in `tests/helpers/` for UDP server simulation and timing verification
- CLI-only tool (GUI functionality has been removed)
- Example scripts in `examples/` directory provide manual testing capabilities