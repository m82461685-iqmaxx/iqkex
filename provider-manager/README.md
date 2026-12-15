# IQKEx Provider Manager

A small interactive Python utility for managing OpenAI-compatible providers and models in the IQKEx/OpenCode configuration.

The script supports adding providers from common presets or using a custom endpoint, listing configured providers with masked API keys, deleting providers, changing API-key storage, and adding or removing models.

## Features

- Supports common providers such as OpenRouter, NVIDIA NIM, Groq, Cerebras, Gemini, GitHub Models, Hugging Face, Mistral, DeepSeek, OpenAI, and more.
- Supports local OpenAI-compatible servers such as Ollama and LM Studio.
- Accepts model names as comma- or space-separated input.
- Can read model IDs from a `.txt` file, one model per line.
- Can fetch available models automatically from `<base-url>/models`.
- Writes the IQKEx/OpenCode V2 `providers` configuration.
- Creates a timestamped backup before changing an existing configuration.
- Validates the generated JSON before replacing the configuration.
- Runs `iqkex reload` and checks `iqkex models` when the `iqkex` command is available.
- Masks API keys when providers are listed.

## Requirements

- Python 3.8 or newer.
- No third-party Python packages are required; the script uses only the standard library.
- IQKEx should be installed and available in `PATH` if you want automatic reload and verification.
- An API key is required for remote providers. Local providers such as Ollama and LM Studio do not require one.

## Quick start

```bash
cd provider-manager
python3 providerv3.py
```

The interactive menu provides these actions:

1. Add a provider
2. List all providers
3. Delete providers
4. Change, remove, or externalize an API key
5. Add or remove models

Choose `0` to exit.

## Command-line usage

```bash
# Open the interactive menu
python3 providerv3.py

# Show provider presets
python3 providerv3.py --presets

# Add a provider interactively
python3 providerv3.py --add

# Add a provider using a preset ID
python3 providerv3.py --add openrouter
python3 providerv3.py --add nvidia
python3 providerv3.py --add groq

# List configured providers; API keys are masked
python3 providerv3.py --list

# Delete providers
python3 providerv3.py --rm

# Change, remove, or move an API key to an environment variable
python3 providerv3.py --key

# Add or remove models
python3 providerv3.py --models
```

The delete command also accepts `--delete`, `--remove`, or `--del`. The list command also accepts `--ls`.

## Adding models

When adding a provider, the script accepts any of these model-input formats:

```text
# Multiple IDs typed directly
llama-3.1-8b-instruct, qwen2.5-72b-instruct

# A text file containing one model ID per line
~/models.txt

# Fetch every model from the provider's models endpoint
auto

# Fetch only model IDs containing a word
auto:llama
```

Blank lines and lines beginning with `#` or `//` are ignored when reading a model file.

## Configuration location

By default, the script reads and updates:

```text
~/.config/opencode/opencode.json
```

If `~/.config/opencode/opencode.jsonc` exists and the JSON file does not, the JSONC file is used instead. You can override the base configuration directory with `XDG_CONFIG_HOME`:

```bash
XDG_CONFIG_HOME=/path/to/config python3 providerv3.py --list
```

Before modifying an existing configuration, a timestamped backup is created next to it, for example:

```text
opencode.json.bak-1734300000
```

The script also removes a stale V1 `provider` entry when the same provider ID is written in the V2 `providers` section.

## API-key security

API keys are entered interactively and are stored in the IQKEx/OpenCode configuration unless you choose the environment-variable option from the key-management menu.

For better security, choose the environment-variable option and export the variable before starting IQKEx:

```bash
export OPENROUTER_API_KEY="your-key"
python3 providerv3.py --key
```

Do not commit `opencode.json`, backups, or API keys to a public repository. The list operation masks keys, but the configuration file itself may still contain the full value.

## Termux notes

This script is suitable for Termux. If you need to read a model list from shared Android storage, run this once and grant permission:

```bash
termux-setup-storage
```

Then provide a path such as:

```text
/sdcard/Download/models.txt
```

## Troubleshooting

### `iqkex` command not found

The configuration can still be written, but the script cannot automatically run the reload and model verification steps. Install IQKEx or ensure its executable is in `PATH`, then run:

```bash
iqkex reload
iqkex models
```

### Models are not visible

Try restarting the IQKEx service:

```bash
iqkex service restart
iqkex models
```

If another `opencode.json` or `opencode.jsonc` exists in the current or parent directories, IQKEx may merge it and override the global configuration. The script warns when it detects such files. Use `iqkex debug config` to inspect the configuration files IQKEx loads.

### Provider model discovery fails

Some providers do not expose a compatible `/models` endpoint. In that case, type model IDs manually or provide a `.txt` file instead of using `auto`.

## Project files

```text
.
├── providerv3.py   # Provider manager script
└── README.md       # Usage and configuration guide
```

## License

No license was supplied with the original script. Add a license file before redistributing this project.
