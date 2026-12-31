# IQKEx Provider Manager

`providerv3.py` is an interactive command-line utility for adding and maintaining OpenAI-compatible AI providers in IQKEx/OpenCode. It is designed for Termux and Linux environments and uses only Python's standard library.

The script updates the IQKEx/OpenCode configuration safely, keeps a backup before changes, supports both manually entered and automatically discovered models, and verifies provider visibility through the `iqkex` command when it is installed.

## What this script does

For each provider, the script can store:

- A stable provider ID and display name.
- An OpenAI-compatible base URL.
- An API key, or an environment-variable reference instead of a stored key.
- One or more model IDs.
- The OpenCode provider package identifier required by the V2 configuration.

The script writes the V2 `providers` section and does not overwrite unrelated configuration fields. If the same provider ID exists in the old V1 `provider` section, the stale V1 entry is removed after the V2 entry is prepared.

## Features

- Interactive menu and command-line actions.
- Presets for popular hosted providers and local OpenAI-compatible servers.
- Custom provider support for any compatible endpoint.
- Model IDs entered directly, loaded from a text file, or fetched from `/models`.
- Automatic duplicate removal for provider models.
- API-key listing with masking.
- API-key replacement, removal, or environment-variable storage.
- Provider and model deletion with confirmation prompts.
- Timestamped backups before configuration changes.
- JSON/JSONC loading with support for comments and trailing commas.
- Atomic configuration writes with JSON validation before replacement.
- Detection of other `opencode.json` files in the current and parent directories.
- Optional `iqkex reload` and `iqkex models` verification after changes.

## Requirements

- Python 3.8 or newer.
- No third-party Python packages.
- IQKEx in `PATH` for automatic reload and verification. The configuration editor still works if IQKEx is not installed.
- Network access when using a hosted provider or the `auto` model-discovery option.

For remote providers, use the provider's API key. Ollama and LM Studio are local presets and do not require a remote API key.

## Installation

Clone or download this repository, then enter the script directory:

```bash
cd iqkex/provider-manager
python3 providerv3.py
```

The script does not need to be installed as a Python package and does not create a virtual environment.

On Termux, install Python if necessary:

```bash
pkg update && pkg upgrade
pkg install python
```

## Interactive menu

Run the script without arguments to open the menu:

```bash
python3 providerv3.py
```

The menu contains:

| Option | Action |
|---:|---|
| `1` | Add a provider from a preset or custom endpoint |
| `2` | List all providers with masked keys |
| `3` | Delete one or more providers |
| `4` | Change, remove, or externalize an API key |
| `5` | List, add, or remove models |
| `0` | Exit |

The script asks for a confirmation before destructive provider, model, or API-key removal operations.

To add another API key for a provider, run **Add provider** again and select the same preset or name. At the duplicate-provider prompt, pressing **Enter** now creates a separate account with its own key and provider ID; choose `1` only when you intend to replace the existing account's key. The manager does not impose a fixed account-count limit (practical storage and provider limits still apply).

## Command-line usage

```bash
# Open the interactive menu
python3 providerv3.py

# Show all available presets
python3 providerv3.py --presets

# Add a provider interactively
python3 providerv3.py --add

# Add a provider using its preset ID
python3 providerv3.py --add openrouter
python3 providerv3.py --add nvidia
python3 providerv3.py --add groq

# List providers; keys are masked in the output
python3 providerv3.py --list

# Delete providers
python3 providerv3.py --rm

# Change, remove, or externalize a provider key
python3 providerv3.py --key

# Add or remove models
python3 providerv3.py --models
```

Supported aliases:

- Delete: `--rm`, `--delete`, `--remove`, `--del`
- List: `--list`, `--ls`

## Supported provider presets

The current preset list includes:

| ID | Provider | Base URL |
|---|---|---|
| `openrouter` | OpenRouter | `https://openrouter.ai/api/v1` |
| `nvidia` | NVIDIA NIM | `https://integrate.api.nvidia.com/v1` |
| `groq` | Groq | `https://api.groq.com/openai/v1` |
| `cerebras` | Cerebras | `https://api.cerebras.ai/v1` |
| `gemini` | Google Gemini | `https://generativelanguage.googleapis.com/v1beta/openai` |
| `github-models` | GitHub Models | `https://models.github.ai/inference` |
| `huggingface` | Hugging Face | `https://router.huggingface.co/v1` |
| `sambanova` | SambaNova | `https://api.sambanova.ai/v1` |
| `together` | Together AI | `https://api.together.xyz/v1` |
| `fireworks` | Fireworks AI | `https://api.fireworks.ai/inference/v1` |
| `mistral` | Mistral | `https://api.mistral.ai/v1` |
| `deepseek` | DeepSeek | `https://api.deepseek.com/v1` |
| `xai` | xAI/Grok | `https://api.x.ai/v1` |
| `openai` | OpenAI | `https://api.openai.com/v1` |
| `anthropic` | Anthropic OpenAI-compatible endpoint | `https://api.anthropic.com/v1` |
| `cohere` | Cohere compatibility endpoint | `https://api.cohere.ai/compatibility/v1` |
| `perplexity` | Perplexity | `https://api.perplexity.ai` |
| `venice` | Venice AI | `https://api.venice.ai/api/v1` |
| `ollama` | Ollama local server | `http://localhost:11434/v1` |
| `lmstudio` | LM Studio local server | `http://localhost:1234/v1` |

The preset URL can be changed during setup. Select the custom option when the provider is not in this list.

## Adding models

During provider setup or model editing, enter one of the following:

### Type model IDs

Separate IDs with commas, spaces, or semicolons:

```text
llama-3.1-8b-instruct, qwen2.5-72b-instruct
```

### Load IDs from a text file

Provide a path to a `.txt` file containing one model ID per line:

```text
~/models.txt
```

Blank lines and lines beginning with `#` or `//` are ignored. Duplicate IDs are stored only once.

### Discover IDs from the provider

Use `auto` to request `<base-url>/models`:

```text
auto
```

Use `auto:word` to keep only IDs containing a case-insensitive filter:

```text
auto:llama
auto:free
```

The discovery request sends the API key as a Bearer token and has a 25-second timeout. Some providers do not expose a compatible models endpoint; use manual IDs or a text file for those providers.

## Configuration behavior

By default, the script selects the first available file in this order:

1. `~/.config/opencode/opencode.json`
2. `~/.config/opencode/opencode.jsonc`
3. A new `~/.config/opencode/opencode.json`

Set `XDG_CONFIG_HOME` to use another configuration directory:

```bash
XDG_CONFIG_HOME=/path/to/config python3 providerv3.py --list
```

The script understands regular JSON and common JSONC formatting, including `//` comments, `/* ... */` comments, and trailing commas.

When saving an existing file, it first creates a timestamped backup beside it:

```text
opencode.json.bak-1734300000
```

The new JSON is validated before an atomic replacement. If an existing configuration cannot be parsed, the original is copied to a `.broken-TIMESTAMP` file and the script starts with a fresh configuration instead of silently discarding it.

## IQKEx verification flow

After a write, the script attempts to:

```bash
iqkex reload
iqkex models
```

It checks that the configured provider's models appear as `provider-id/model-id`. For deletion, it checks that removed provider IDs no longer appear.

If `iqkex` is not available, the script reports that verification was skipped and leaves the configuration change in place. You can verify manually later:

```bash
iqkex reload
iqkex models
```

If the provider is still missing, restart the service and inspect the loaded configuration:

```bash
iqkex service restart
iqkex models
iqkex debug config
```

## API-key security

The list command masks stored keys, but the configuration file can contain the complete key. Never commit `opencode.json`, its backups, or any file containing a real API key to GitHub.

For improved security, use the key-management action and select the environment-variable option. Then export the variable before starting IQKEx:

```bash
export OPENROUTER_API_KEY="your-key"
python3 providerv3.py --key
```

The script stores the selected variable name in the provider entry instead of storing the key value. Do not paste real API keys into issue reports, screenshots, commits, or public documentation.

## Termux storage

To load a model list from Android shared storage, run this once in Termux:

```bash
termux-setup-storage
```

Then use a path such as:

```text
/sdcard/Download/models.txt
```

## Troubleshooting

### `iqkex` command not found

The file can still be edited. Install IQKEx or add it to `PATH`, then run `iqkex reload` and `iqkex models` manually.

### Models are not visible

Check that the base URL is correct, the API key is valid, and the model ID is supported by the provider. Then try:

```bash
iqkex service restart
iqkex debug config
iqkex models
```

### A provider seems to be overridden

IQKEx may merge another `opencode.json` or `opencode.jsonc` from the current directory or a parent directory. The script warns when it detects these files. Inspect the complete merge using `iqkex debug config`.

### `auto` model discovery fails

The provider may not implement an OpenAI-compatible `/models` endpoint, may require a different URL, or may reject the key. Enter model IDs manually or use a `.txt` model list instead.

### An existing configuration is damaged

Look for the backup or broken-file copy printed by the script, restore it if necessary, and check the JSON before trying again.

## Project files

```text
provider-manager/
├── providerv3.py   # Provider manager script
└── README.md       # Script documentation
```

## License

No license was supplied with the original script. Add a license file before redistributing or modifying this utility.
