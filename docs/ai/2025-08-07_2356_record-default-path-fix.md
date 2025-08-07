# Record Command Default Path Fix

## Task
recordコマンドの自動ファイル名生成でrecordingsディレクトリに保存されるように修正

## Problem
現在のコードでは`--output`オプションを指定しない場合、プロジェクトルートに`udp_recording_{timestamp}.json`として保存されていた。ユーザーはrecordingsディレクトリに保存されることを期待していた。

## Solution
`src/cli.py`の324-325行目を修正：

**Before:**
```python
output_file = f"udp_recording_{timestamp}.json"
```

**After:**
```python
output_file = f"recordings/udp_recording_{timestamp}.json"
```

## Changes Made
- File: `src/cli.py:325`
- Changed auto-generated filename path to include `recordings/` directory
- Existing `mkdir(parents=True, exist_ok=True)` in `record_command` ensures directory creation

## Impact
- Auto-generated recording files now saved in `recordings/` directory
- Maintains backward compatibility for explicit `--output` paths
- No breaking changes to existing functionality

## Testing
Manual verification confirmed:
- `python -m src.cli record --port 8080` now saves to `recordings/udp_recording_{timestamp}.json`
- Explicit `--output` option still works as expected