# Feature: Add `data_readable` Field to Packet Storage
# Date: 2025-08-07
# Author: User with Claude Code assistance

## 1. Original User Request

> 「記録するときに、今のjsonのdataの項目を、エンコードされていない形で保存するように変更することはできる？」

### Context
- UDP packet recorder/playerプロジェクトで、パケットデータはJSONで保存される
- 現在の`data`フィールドは16進数文字列でエンコードされており、人間が読みにくい
- 特にJSONデータやテキストデータの場合、直接内容を確認したい

### Current JSON Format
```json
{
  "timestamp": 1723818134.114,
  "data": "7b2274797065223a22636f756e74526573756c74222c...",  // 16進数エンコード
  "source_addr": ["192.168.1.101", 61556],
  "size": 54
}
```

## 2. Investigation / Options Considered

### Option 1: Smart encoding in single data field
- JSONデータ → JSONオブジェクトとして保存
- テキストデータ → 文字列として保存
- バイナリデータ → 16進数文字列のまま

**問題点：**
- データ形式の推測が必要（ヒューリスティクス）
- 読み取り側で複数形式への対応が必要
- JSON内にJSONを保存すると可読性が悪化（エスケープ問題）

### Option 2: Separate fields approach
- `data_raw`: 常に16進数文字列（再生用）
- `data_readable`: デコード済みオブジェクト/テキスト（人間用）
- `data_type`: データ種類の識別

**メリット：**
- 信頼性と可読性のバランス
- 再生側は無変更
- 下位互換性維持

### Option 3: Type-tagged approach
- `data_type`フィールドで形式を指定
- 形式に応じて`data`フィールドの内容を変更

**問題点：**
- 全ての読み取り側で複数形式対応が必要
- 新しい形式追加時の破壊的変更

## 3. External AI Advice (o3)

### Prompt to o3:
```
I have a UDP packet recorder/player application that currently stores packet data in JSON files. The packet data field is stored as hex-encoded strings to handle binary data, but this makes JSON files hard to read when the data contains readable text or JSON.

Current approach:
{
  "data": "7b2274797065223a22636f756e74526573756c74222c..."  // hex-encoded
}

I'm considering these options to make data more readable while maintaining compatibility:

Option 1: Smart encoding in single data field
Option 2: Separate fields approach  
Option 3: Type-tagged approach

The player needs packet.data as bytes for socket.sendto(), so from_dict() must always return bytes regardless of storage format.

What's the best approach? Are there better alternatives?
```

### o3's Key Recommendations:
1. **Use Option 2** - separate fields approach with these modifications:
   - Use **Base64** instead of hex (33% overhead vs 100%)
   - `data_raw`: Base64 encoded (always present)
   - `data_parsed`: Human-readable view (optional)
   - `data_type`: Type hint (optional)

2. **Rationale:**
   - Option 1 requires heuristics that can break
   - Option 3 requires all readers to handle multiple formats
   - Option 2 provides reliability + readability without breaking readers

3. **Additional Benefits:**
   - File size reduction (Base64 vs hex)
   - Future extensibility without breaking changes
   - Clear separation of concerns

## 4. Final Decision

**Adopted approach: Modified Option 2**

- Keep existing `data` field as 16-hex string (maintains Player compatibility)
- Add optional `data_readable` field for human readability
- No changes to Player or other existing code

### Why this variation:
1. **Zero breaking changes**: Player continues to work unchanged
2. **Complete backward compatibility**: Existing JSON files remain valid
3. **Minimal implementation**: Only modify `PacketData.to_dict()`
4. **Progressive enhancement**: New field is optional

### New JSON Format:
```json
{
  "timestamp": 1723818134.114,
  "data": "7b2274797065223a22636f756e74526573756c74222c...",  // existing 16進数
  "data_readable": {"type": "countResult", "termIndex": 2, "angleA": 45.0},  // NEW
  "source_addr": ["192.168.1.101", 61556],
  "size": 54
}
```

## 5. Implementation Steps

### Step 1: Modify PacketData.to_dict()
File: `src/packet_format.py`

```python
# Add import
import json

# Modify to_dict method
def to_dict(self) -> dict:
    """辞書形式に変換"""
    result = {
        'timestamp': self.timestamp,
        'data': self.data.hex(),  # 既存フィールド維持
        'source_addr': self.source_addr,
        'size': self.size
    }
    
    # UTF-8デコードを試行して可読フィールドを追加
    try:
        decoded_text = self.data.decode('utf-8')
        # JSONパースを試行
        try:
            decoded_json = json.loads(decoded_text)
            result['data_readable'] = decoded_json
        except json.JSONDecodeError:
            # JSON以外のテキスト
            result['data_readable'] = decoded_text
    except UnicodeDecodeError:
        # バイナリデータの場合は可読フィールドを追加しない
        pass
    
    return result
```

### Step 2: Update Test
File: `tests/unit/test_packet_format.py`

Update `test_packet_data_to_dict` to handle optional `data_readable` field:

```python
def test_packet_data_to_dict(self):
    # 必須フィールドを確認
    assert result['timestamp'] == 1234567890.123
    assert result['data'] == '546573740001'
    assert result['source_addr'] == ("127.0.0.1", 8080)
    assert result['size'] == 6
    
    # data_readable フィールドが追加されている場合もある
    if 'data_readable' in result:
        assert result['data_readable'] == "Test\x00\x01"
```

### Step 3: Keep from_dict() unchanged
No changes required - continues to use existing `data` field

## 6. Validation / Tests

### Test Commands:
```bash
# Run packet format tests
python -m pytest tests/unit/test_packet_format.py -v

# Test the new functionality
python -c "
from src.packet_format import PacketData
import time

# Test JSON data
json_data = b'{\"type\":\"countResult\",\"termIndex\":2}'
packet = PacketData(time.time(), json_data, ('127.0.0.1', 8080), len(json_data))
result = packet.to_dict()
print('JSON data:', result.get('data_readable'))

# Test plain text
text_data = b'Hello World'
packet = PacketData(time.time(), text_data, ('127.0.0.1', 8080), len(text_data))
result = packet.to_dict()
print('Text data:', result.get('data_readable'))

# Test binary data
binary_data = b'\x00\x01\x02\xFF'
packet = PacketData(time.time(), binary_data, ('127.0.0.1', 8080), len(binary_data))
result = packet.to_dict()
print('Binary data readable:', result.get('data_readable', 'None'))
"
```

### Expected Results:
- JSON data: Should parse as JSON object in `data_readable`
- Text data: Should appear as string in `data_readable`
- Binary data: No `data_readable` field should be added
- All existing functionality continues to work

## 7. Rollback Plan

If issues arise:
1. **Immediate rollback**: Revert `src/packet_format.py` changes
2. **Partial rollback**: Comment out the `data_readable` logic in `to_dict()`
3. **Emergency**: Use git to revert to previous commit

No rollback needed for Player or other components since they remain unchanged.

## 8. Follow-ups / Ideas Parked

### Future Improvements:
1. **Switch to Base64 encoding** (as suggested by o3):
   - Reduces file size by 33% compared to hex
   - More standard for binary data in JSON
   
2. **Simplify CSV conversion**:
   - `json_to_csv.py` could use `data_readable` directly
   - Remove current decoding logic in CSV converter

3. **Configuration options**:
   - Environment variable to disable `data_readable` generation
   - CLI flag to control readable field inclusion

4. **Enhanced type detection**:
   - Detect structured formats (protobuf, msgpack)
   - Add format-specific parsers

### Monitoring:
- Watch for file size impact
- Monitor any performance impact during recording
- Collect feedback on readability improvement

## 9. Related Files Changed

- `src/packet_format.py` - Main implementation
- `tests/unit/test_packet_format.py` - Test updates

## 10. Git Commit Message

```
feat: add data_readable field to packet storage for improved readability

- Add optional data_readable field to PacketData.to_dict()
- JSON data appears as parsed objects, text as strings
- Binary data omits readable field (backwards compatible)
- Existing data field unchanged - no breaking changes
- Player and other components require no modifications

Resolves human-readability issues in JSON packet files while
maintaining full backward compatibility.
```