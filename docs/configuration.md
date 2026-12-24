# Configuration
<!-- agent-hint
covers: plugin names, options, global keys, service keys, remote servers, load failures
source: ovos_bidirectional_translation_plugin/__init__.py, pyproject.toml, OpenVoiceOS/ovos-plugin-manager:ovos_plugin_manager/transformer_services.py, OpenVoiceOS/ovos-config:ovos_config/mycroft.conf, OpenVoiceOS/ovos-dinkum-listener:ovos_dinkum_listener/voice_loop/voice_loop.py
generated: no
verify: python3 docs/check_examples.py
see: utterances.md, replies.md
-->

Use this page to set up the two transformers and to find what each key does.

## A device with a microphone

This device uses English skills, and its user speaks Spanish:

```json
{
  "lang": "en-US",
  "secondary_langs": ["es-ES"],
  "intents": {
    "multilingual_matching": true
  },
  "language": {
    "detection_module": "ovos-lang-detect-plugin-linguonnx",
    "translation_module": "ovos-translate-plugin-nllb"
  },
  "utterance_transformers": {
    "ovos-utterance-translation-plugin": {
      "verify_lang": true,
      "translate_secondary_langs": true
    }
  },
  "dialog_transformers": {
    "ovos-dialog-translation-plugin": {}
  }
}
```

The listener accepts a language from a speech detector only when `lang` or `secondary_langs` holds a tag of that language.
It compares only the first part of the tag, for example `es`.
`verify_lang` makes the plugin detect the language of the text.
`translate_secondary_langs` makes it translate the Spanish commands.
Without that key, a secondary language is native and stays as it is.

The plugin does not set up speech recognition or the voice.
The [technical manual](https://openvoiceos.github.io/beta-technical-manual/bidirectional-translation/) gives those steps.

## A text client

A client that sends the correct language in the session needs no `verify_lang`:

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
  }
}
```

The client puts the language in the session of each message:

```json
{
  "type": "recognizer_loop:utterance",
  "data": {"utterances": ["wie spät ist es"]},
  "context": {"session": {"session_id": "user-1", "lang": "de-DE"}}
}
```

The reply to this client is in the primary language.
See [the limits of reply translation](replies.md#limits).

## Plugin names

| Name in `mycroft.conf` | Section | Entry point group | Class |
|---|---|---|---|
| `ovos-utterance-translation-plugin` | `utterance_transformers` | `opm.transformer.text` | `UtteranceTranslator` |
| `ovos-dialog-translation-plugin` | `dialog_transformers` | `opm.transformer.dialog` | `DialogTranslator` |

## Options of the utterance transformer

| Key | Default | Effect |
|---|---|---|
| `bidirectional` | `true` | Translate the reply to a translated command into the language of the user. |
| `verify_lang` | `false` | Detect the language of the text. The detected language replaces the session language. |
| `ignore_invalid_langs` | `false` | With `verify_lang`, ignore a detected language that is not native. |
| `translate_secondary_langs` | `false` | Keep only `lang` native, so the plugin also translates the secondary languages. |

The dialog transformer has no options.

## Global keys that the transformers use

| Key | Value in the default `mycroft.conf` | Use |
|---|---|---|
| `lang` | `en-US` | The primary language. The plugin translates commands into it. |
| `secondary_langs` | `[]` | More native languages. |
| `language.translation_module` | `ovos-translate-plugin-server` | The translation plugin of both transformers. |
| `language.detection_module` | `ovos-lang-detector-plugin-server` | The language detection plugin of the utterance transformer. |

## Keys of the transformer service

`ovos-plugin-manager` loads and orders the transformers in the prerelease versions of `ovos-core` and `ovos-audio`.
In their stable versions, `order` has no effect, and the transformer with the higher priority number runs first.
The service reads these keys in the `utterance_transformers` and `dialog_transformers` sections:

- `"active": false` in a plugin block stops the load of that transformer.
- `order` is a list of plugin names.
  Only the listed transformers run, in the order of the list.
- `blacklisted_skills`, in `dialog_transformers` only, lists skills whose speech no dialog transformer changes.
  The default list holds `skill-ovos-icanhazdadjokes.openvoiceos`.

Without `order`, the transformer with the lower priority number runs first.
Both translation transformers have priority 5.

## Remote servers

The default plugins are remote, and they use public servers.
Set `host` to use your own [ovos-translate-server](https://github.com/OpenVoiceOS/ovos-translate-server).
Replace the address in this example:

```json
{
  "language": {
    "detection_module": "ovos-lang-detector-plugin-server",
    "translation_module": "ovos-translate-plugin-server",
    "ovos-lang-detector-plugin-server": {"host": "https://translate.example.org"},
    "ovos-translate-plugin-server": {"host": "https://translate.example.org"}
  }
}
```

Both plugins come from `ovos-translate-server-plugin`.

## Load failures

The utterance transformer creates a detection plugin and a translation plugin when it loads.
It does this [also when `verify_lang` is off](https://github.com/OpenVoiceOS/ovos-bidirectional-translation-plugin/issues/31).
The dialog transformer creates a translation plugin only.

When an installed transformer raises an error at load, the log shows `Failed to load utterance transformer plugin` or
`Failed to load dialog transformer plugin`, with the plugin name.

The plugin package can be missing from the environment of a service, for example `ovos-audio`.
A prerelease version of `ovos-core` or `ovos-audio` then logs a warning.
The warning holds the plugin name, the section name and the words `is not installed`.
A stable version does not report a missing package.

---
[Home](index.md) · [Next →](utterances.md)
