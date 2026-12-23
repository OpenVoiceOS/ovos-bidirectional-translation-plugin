# Translation of commands
<!-- agent-hint
covers: the steps of UtteranceTranslator, language tag matching, context keys, limits
source: ovos_bidirectional_translation_plugin/__init__.py, test/test_lang_matching.py, test/test_plugin.py, OpenVoiceOS/ovos-core:ovos_core/intent_services/service.py
generated: no
verify: python3 docs/check_examples.py
see: configuration.md, replies.md
-->

This page says when the utterance transformer translates a command, and what it adds to the message.
`ovos-core` runs it before intent matching.

## Example

The primary language is `en-US`.
A command `wie spät ist es` arrives in a session with the language `de-DE`.
German is not native, so the plugin asks the translation plugin to translate from `de-DE` into `en-US`.
The command becomes the translation, for example `what time is it`.
The session language becomes `en-US`.
The message context keeps `de-DE` as the language of the reply.

## Steps

```mermaid
flowchart TD
    A[Read the session language] --> B{verify_lang?}
    B -- yes --> C[Detect the language of the text]
    B -- no --> D{Session language native?}
    C --> D
    D -- yes --> E[Keep the command]
    D -- no --> F[Translate into the primary language]
```

1. The plugin reads the language from the session in the message context.
   Without a session in the context, it uses the default session.
2. With `verify_lang`, it detects the language of the first candidate utterance.
   When the detected tag is not close to the session language, the detected tag replaces it.
3. With `ignore_invalid_langs`, a detected language that is not native does not replace the session language.
4. When the session language is not native, the plugin translates the first candidate utterance.
   The session language becomes the primary language.

`ignore_invalid_langs` also stops the translation of each language that only the detector finds.
Leave it `false` when the detector must find the language of the user.

## Language matching

The plugin compares language tags by distance, not as text.
Two tags match when their distance is 10 or less.
These examples come from `test/test_lang_matching.py`:

- `ar-SA` matches the native language `ar`.
- `pt-BR` matches the native language `pt-PT`.
- `en-GB` matches the primary language `en-US`.
- `arz`, a member of the macrolanguage `ar`, matches `ar`.
- `de-DE` does not match `en-US` or `ar`, so the plugin translates it.

The plugin holds no list of languages.
The translation plugin and the detection plugin decide which languages they support.

## Context keys

| Context key | When the plugin sets it | Value |
|---|---|---|
| `was_translated` | Always | `True` when the plugin translated the command, else `False`. |
| `detected_lang` | With `verify_lang` | The tag from the detection plugin. |
| `output_lang` | Translated command, with `bidirectional` | The session language before the translation. |
| `translate_dialogs` | Translated command, with `bidirectional` | `True`. The dialog transformer reads it. |
| `session` | Always | The serialized session with its language. |

## Limits

- The plugin [translates only the first candidate utterance](https://github.com/OpenVoiceOS/ovos-bidirectional-translation-plugin/issues/32).
  The other candidates stay in the source language.
- With `verify_lang`, the text detector
  [overrides the language that a speech detector found](https://github.com/OpenVoiceOS/ovos-bidirectional-translation-plugin/issues/30).
  A text detector often fails on one word.
- `ovos-core` matches the translated text
  [in the language of the user first](https://github.com/OpenVoiceOS/ovos-core/issues/1151).
  Set `intents.multilingual_matching` to `true`.
- When the translation plugin raises an error, the log shows `transform exception` and the command stays as it is.

---
[← Prev](configuration.md) · [Home](index.md) · [Next →](replies.md)
