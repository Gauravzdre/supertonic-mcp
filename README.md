# Supertonic MCP

A lightweight [Model Context Protocol (MCP)](https://modelcontextprotocol.io/) server that exposes [Supertonic 3](https://github.com/supertone-inc/supertonic) on-device text-to-speech to AI tools like Cursor, Claude Desktop, and any MCP-compatible client.

Generate 44.1 kHz WAV files locally — no cloud API, no API keys, full privacy.

## Features

- **On-device TTS** — powered by [Supertonic 3](https://github.com/supertone-inc/supertonic) via ONNX Runtime
- **31 languages** — English, Korean, Japanese, French, German, and more
- **10 preset voices** — M1–M5 (male), F1–F5 (female)
- **MCP tools** — `synthesize_speech`, `list_voices`, `list_languages`
- **Cursor-ready** — stdio transport with quiet startup (no stderr banner noise)
- **Windows-friendly** — includes a portable `run_mcp_server.bat` launcher

## Requirements

- Python 3.10+
- ~500 MB disk space for Supertonic 3 model assets (auto-downloaded on first run)

## Quick Start

### 1. Install dependencies

```bash
git clone https://github.com/Gauravzdre/supertonic-mcp.git
cd supertonic-mcp
pip install -r requirements.txt
```

### 2. Test locally

```bash
python examples/test_tts.py
```

Audio is saved to `outputs/`. The first run downloads models from Hugging Face.

### 3. Run the MCP server

**stdio (for Cursor / Claude Desktop):**

```bash
python -m mcp_server
```

**Windows batch launcher:**

```bat
run_mcp_server.bat
```

**HTTP transport (for remote MCP clients):**

```bash
python -m mcp_server --transport streamable-http --port 8765
```

## Cursor Setup

Add to your Cursor MCP config (`~/.cursor/mcp.json` or project `.cursor/mcp.json`):

```json
{
  "mcpServers": {
    "supertonic": {
      "command": "python",
      "args": ["-m", "mcp_server"],
      "cwd": "/absolute/path/to/supertonic-mcp",
      "env": {
        "SUPERTONIC_MCP_OUTPUT_DIR": "/absolute/path/to/supertonic-mcp/outputs/mcp",
        "FASTMCP_SHOW_SERVER_BANNER": "false"
      }
    }
  }
}
```

**Windows tip:** If `python` is not found by Cursor, use the full path to your Python executable, or point `command` at `run_mcp_server.bat`.

See [`mcp-config.example.json`](mcp-config.example.json) for a template.

Reload MCP servers in **Cursor Settings → MCP** after saving.

## MCP Tools

### `synthesize_speech`

Generate speech and save a WAV file.

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `text` | string | required | Text to speak |
| `voice` | string | `M1` | Preset voice (M1–M5 male, F1–F5 female) |
| `lang` | string | `en` | Language code or `na` for unknown language |
| `speed` | float | `1.05` | Speech speed (0.7–2.0) |
| `total_steps` | int | `8` | Quality steps (5–12 recommended) |
| `output_path` | string | auto | Optional custom output path |
| `include_base64` | bool | `false` | Include base64-encoded WAV in response |

**Example prompt for your AI agent:**

> Use supertonic to read aloud: "Identify pump types and their operating principles" with male voice M1 in English.

### `list_voices`

Returns all preset voices with gender labels.

### `list_languages`

Returns supported ISO language codes.

## Environment Variables

| Variable | Description |
|----------|-------------|
| `SUPERTONIC_MCP_OUTPUT_DIR` | Directory for generated WAV files (default: `./outputs/mcp`) |
| `FASTMCP_SHOW_SERVER_BANNER` | Set to `false` to suppress startup banner (recommended for Cursor) |
| `SUPERTONIC_INTRA_OP_THREADS` | ONNX Runtime thread count (optional) |
| `SUPERTONIC_INTER_OP_THREADS` | ONNX Runtime thread count (optional) |

## Project Structure

```
supertonic-mcp/
├── mcp_server/
│   ├── __init__.py
│   ├── __main__.py      # Entry point: python -m mcp_server
│   └── server.py        # MCP tools and TTS logic
├── examples/
│   └── test_tts.py      # Standalone test script
├── run_mcp_server.bat   # Windows launcher
├── mcp-config.example.json
├── requirements.txt
└── README.md
```

## License

This MCP server wrapper is released under the [MIT License](LICENSE).

The [Supertonic](https://github.com/supertone-inc/supertonic) TTS model is released under the [OpenRAIL-M License](https://github.com/supertone-inc/supertonic/blob/main/LICENSE). Model weights are downloaded separately from [Hugging Face](https://huggingface.co/Supertone/supertonic-3) on first use.

## Credits

- [Supertonic](https://github.com/supertone-inc/supertonic) by [Supertone Inc.](https://github.com/supertone-inc)
- Built with the [MCP Python SDK](https://github.com/modelcontextprotocol/python-sdk)

## Contributing

Issues and pull requests are welcome.
