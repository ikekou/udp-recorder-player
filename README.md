# UDP Packet Recorder & Player

[🇯🇵 日本語版はこちら / Japanese Version](README.ja.md)

A comprehensive Python tool for recording and playing back UDP packets with microsecond-precision timing preservation. Built for network testing, debugging, and automation with a powerful CLI interface.

## Features

### Core Capabilities
- **🎯 Precision Recording**: Capture UDP packets with microsecond-accurate timestamps
- **⏱️ Timing Preservation**: Maintain exact intervals between packets during playback
- **🔍 Intelligent Data Detection**: Automatically identify and display JSON, text, or binary data
- **📊 Selective Playback**: Replay specific packets by index (e.g., 1,3,5)
- **🌐 Cross-Network Support**: Send packets to any host and port
- **💾 Enhanced JSON Storage**: Human-readable format with metadata and versioning
- **🚀 Non-Blocking Architecture**: Thread-safe, efficient packet handling
- **📝 Verbose Monitoring**: Real-time packet display during recording and playback

### Advanced Features
- **Auto-generated Filenames**: Timestamps-based naming for easy organization
- **Duration-based Recording**: Set specific recording time (e.g., 5 seconds)
- **Loop Playback**: Repeat packet sequences continuously with optional delays
- **Interactive & Non-interactive Modes**: Works in terminals and automation scripts
- **Binary Data Preservation**: Base64 encoding for binary packets
- **Automatic Directory Creation**: Creates output directories as needed
- **90% Test Coverage**: Comprehensive unit and integration tests

## Installation

```bash
git clone https://github.com/bassdrum-org/udp-recorder-player.git
cd udp-recorder-player
pip install -r requirements.txt
```

## Quick Start

### Recording
```bash
# Auto-generate filename with timestamp (recommended)
python -m src.cli record --port 8080

# Record for 5 seconds with verbose output
python -m src.cli record --port 8080 --duration 5 --verbose

# Specify custom output file
python -m src.cli record --port 8080 --output my_recording.json
```

### Playback
```bash
# Basic playback to localhost
python -m src.cli play --input recording.json --target-port 9999

# Playback with packet display
python -m src.cli play --input recording.json --target-port 9999 --verbose

# Selective playback (packets 1, 3, and 5)
python -m src.cli play --input recording.json --target-port 9999 --packet-indices 1,3,5

# Loop playback (repeat until stopped with Ctrl+C)
python -m src.cli play --input recording.json --target-port 9999 --loop

# Loop playback with 3-second delay between iterations
python -m src.cli play --input recording.json --target-port 9999 --loop --loop-delay 3

# Cross-network playback
python -m src.cli play --input recording.json --target-host 192.168.1.100 --target-port 8080
```

## CLI Reference

### Recording Options
```bash
python -m src.cli record [OPTIONS]

Options:
  --port PORT              Port to listen on (required)
  --output PATH           Output file path (default: recordings/recording_YYYYMMDD_HHMMSS.json)
  --duration SECONDS      Recording duration in seconds (default: manual stop with Ctrl+C)
  -v, --verbose          Display received packets in real-time
  --help                 Show help message
```

### Playback Options
```bash
python -m src.cli play [OPTIONS]

Options:
  --input PATH            Recording file to play (required)
  --target-host HOST      Target host (default: localhost)
  --target-port PORT      Target port (required)
  --packet-indices LIST   Comma-separated packet indices to play (e.g., 1,3,5)
  -l, --loop             Enable loop playback (repeat until Ctrl+C)
  --loop-delay SECONDS   Delay between loop iterations in seconds (default: 0)
  -v, --verbose          Display sent packets
  --help                 Show help message
```

## Data Formats

### Recording Format (JSON)
```json
{
  "metadata": {
    "version": "1.0.0",
    "saved_at": "2024-12-29T10:30:45.123456",
    "packet_count": 3
  },
  "packets": [
    {
      "timestamp": 1703823045.123456,
      "data": "SGVsbG8gV29ybGQ=",
      "data_readable": "Hello World",
      "source_ip": "127.0.0.1",
      "source_port": 54321,
      "size": 11
    }
  ]
}
```

### Intelligent Data Display
The tool automatically detects and formats data:
- **JSON**: Displayed as compact, single-line format
- **Text**: Shows first 50 characters with UTF-8 decoding
- **Binary**: Displayed as hexadecimal representation

## Usage Examples

### Testing with Netcat
```bash
# Terminal 1: Start recording
python -m src.cli record --port 8080 --output test.json --duration 10 -v

# Terminal 2: Send test packets
echo "Hello UDP" | nc -u localhost 8080
echo '{"type": "test", "value": 123}' | nc -u localhost 8080

# Terminal 3: Listen for playback
nc -ul 9999

# Terminal 1: Replay packets
python -m src.cli play --input test.json --target-port 9999 -v
```

### Automated Testing
```bash
# Record packets from an application
python -m src.cli record --port 5000 --duration 30 --output app_traffic.json

# Replay to test environment
python -m src.cli play --input app_traffic.json --target-host test.server.com --target-port 5000

# Continuous load testing with loop playback
python -m src.cli play --input app_traffic.json --target-port 5000 --loop --loop-delay 5

# Selective replay for debugging
python -m src.cli play --input app_traffic.json --target-port 9999 --packet-indices 1,2,3 -v
```

### Network Debugging
```bash
# Capture problematic packets with verbose output
python -m src.cli record --port 8080 -v --output debug_$(date +%Y%m%d_%H%M%S).json

# Analyze specific packets
python -m src.cli play --input debug_*.json --target-port 9999 --packet-indices 42 -v
```

## Advanced Configuration

### Custom Packet Processing
The tool supports custom packet callbacks for advanced processing:

```python
from src.recorder import UDPRecorder

def packet_handler(packet_data):
    print(f"Custom processing: {packet_data.size} bytes from {packet_data.source_ip}")

recorder = UDPRecorder(port=8080, packet_callback=packet_handler)
```

## Requirements

- Python 3.8+
- No external dependencies for core functionality
- Optional: pytest, black, flake8, mypy for development

## Performance

- **Timing Accuracy**: Microsecond precision maintained
- **Memory Efficiency**: Streaming operations for large recordings
- **Throughput**: Handles high-frequency packet streams
- **Scalability**: Tested with recordings containing thousands of packets

## Use Cases

- **Network Testing**: Replay production traffic in test environments
- **Debugging**: Capture and analyze problematic network patterns
- **Load Testing**: Replay traffic patterns for stress testing
- **Protocol Development**: Test UDP-based protocol implementations
- **Education**: Learn about UDP networking and packet timing
- **Automation**: Integrate with CI/CD pipelines for network testing

## Limitations

- UDP protocol only (no TCP support)
- Maximum packet size limited by UDP (typically 65,507 bytes)
- Timing accuracy depends on system load and network conditions
- Binary data displayed as hex (no protocol-specific parsing)

## License

MIT License - See LICENSE file for details

## Support

For issues, questions, or feature requests, please visit:
- GitHub Issues: [github.com/bassdrum-org/udp-recorder-player/issues](https://github.com/bassdrum-org/udp-recorder-player/issues)

## Acknowledgments

Built with Python's robust networking libraries and designed for reliability in production environments.