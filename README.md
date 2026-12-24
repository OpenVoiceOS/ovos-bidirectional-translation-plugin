# OVOS Bidirectional Translation Plugin
<!-- agent-hint
covers: what the two transformer plugins do, install, configuration keys, one worked exchange
source: ovos_bidirectional_translation_plugin/__init__.py, pyproject.toml, test/test_plugin.py
generated: no
verify: python3 docs/check_examples.py
see: docs/index.md
-->

This package holds two [OpenVoiceOS](https://github.com/OpenVoiceOS) transformer plugins.
They let a user talk to the assistant in a language that its skills do not support.
The utterance transformer translates a command into the primary language of the assistant.
The dialog transformer translates the reply into the language of the user.
The plugin is in alpha.

## Install

Stable release 0.1.2 translates a command and then
[discards the translation](https://github.com/OpenVoiceOS/ovos-bidirectional-translation-plugin/issues/6).
Install a prerelease:

```bash
uv pip install --prerelease=allow ovos-bidirectional-translation-plugin ovos-translate-plugin-nllb ovos-plugin-linguonnx
```

`ovos-core` runs the utterance transformer, and `ovos-audio` runs the dialog transformer.
Install the packages for both services, then restart OpenVoiceOS.

The plugin does not translate text itself.
It uses a translation plugin, here `ovos-translate-plugin-nllb`.
The utterance transformer also needs a language detection plugin, here from `ovos-plugin-linguonnx`.

## Configuration

Add these keys to `mycroft.conf`:

```json
{
  "intents": {
    "multilingual_matching": true
  },
  "language": {
    "detection_module": "ovos-lang-detect-plugin-linguonnx",
    "translation_module": "ovos-translate-plugin-nllb"
  },
  "utterance_transformers": {
    "ovos-utterance-translation-plugin": {}
  },
  "dialog_transformers": {
    "ovos-dialog-translation-plugin": {}
  }
}
```

- A transformer loads only when its section names it.
- Without your own `language` section, OpenVoiceOS selects remote plugins.
  They send text to public servers.
- `ovos-core` matches a translated command
  [in the language of the user first](https://github.com/OpenVoiceOS/ovos-core/issues/1151).
  `multilingual_matching` makes it try the primary language too.

A device with a microphone also needs `verify_lang`, because the plugin reads the language from the session.

These keys go in the `ovos-utterance-translation-plugin` block.
A native language is a language that the plugin does not translate.
The native languages are `lang` and each entry of `secondary_langs`.

| Key | Default | Effect |
|---|---|---|
| `bidirectional` | `true` | Translate the reply to a translated command into the language of the user. |
| `verify_lang` | `false` | Detect the language of the text. The detected language replaces the session language. |
| `ignore_invalid_langs` | `false` | With `verify_lang`, ignore a detected language that is not native. |
| `translate_secondary_langs` | `false` | Keep only `lang` native, so the plugin also translates the secondary languages. |

The dialog transformer has no options.

## Example

The primary language is `en-US`, and the session of the user has the language `de-DE`.
`test/test_plugin.py` checks these two calls with a stand-in translator.
The words of a real translation plugin can be different.

| Transformer | Session language before | Input | Output | Session language after |
|---|---|---|---|---|
| utterance | `de-DE` | `wie spät ist es` | `what time is it` | `en-US` |
| dialog | `en-US` | `it is ten o'clock` | `es ist zehn Uhr` | `de-DE` |

## Documentation

| Page | What you get there |
|---|---|
| [Configuration](docs/configuration.md) | Each key, setups for a voice device and for a text client, remote servers. |
| [Translation of commands](docs/utterances.md) | When the plugin translates, how it compares language tags, the limits. |
| [Translation of replies](docs/replies.md) | When a reply is translated, and the bus messages that force a language. |
| [OVOS technical manual: Bidirectional Translation](https://openvoiceos.github.io/beta-technical-manual/bidirectional-translation/) | The setup of speech recognition and a voice in the language of the user. |

## Related projects

- [ovos-translate-plugin-nllb](https://github.com/OpenVoiceOS/ovos-translate-plugin-nllb): local translation.
- [ovos-translate-server-plugin](https://github.com/OpenVoiceOS/ovos-translate-server-plugin): remote translation and language detection.
- [ovos-google-translate-plugin](https://github.com/OpenVoiceOS/ovos-google-translate-plugin): translation with Google Translate.

## License

Apache-2.0. See [LICENSE](LICENSE).
