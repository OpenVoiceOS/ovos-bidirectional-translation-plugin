# Translation of replies
<!-- agent-hint
covers: the conditions for DialogTranslator, forced output language, bus messages, context keys, limits
source: ovos_bidirectional_translation_plugin/__init__.py, OpenVoiceOS/ovos-audio:ovos_audio/service.py
generated: no
verify: python3 docs/check_examples.py
see: configuration.md, utterances.md
-->

This page says when the dialog transformer translates a reply, and how to force an output language.
`ovos-audio` runs it before speech synthesis.

## When a reply is translated

A skill answers `it is ten o'clock` to a command that the plugin translated from German.
The context of the reply holds `translate_dialogs` and `output_lang` `de-DE`.
The session language is `en-US`, so the plugin asks the translation plugin to translate from `en-US` into `de-DE`.

1. The plugin translates only when `translate_dialogs` is set, or when the session has a forced output language.
2. The target is `output_lang`, or `lang` from `mycroft.conf` without it.
3. The source is the session language.
4. When the two tags have a distance of 10 or less, the reply stays as it is.
5. After a translation, the session language is the target language.

## Force the output language

The dialog transformer listens on the messagebus for two messages:

| Message | `data` | Effect |
|---|---|---|
| `ovos.language.output.force` | `lang` | Translate the replies of this session into `lang` until a reset. |
| `ovos.language.output.reset` | none | Remove the forced language of this session. |

This message forces German replies for the local device:

```json
{
  "type": "ovos.language.output.force",
  "data": {"lang": "de-DE"},
  "context": {"session": {"session_id": "default"}}
}
```

`data.lang` is required.
A forced language applies to the session of the message.
The plugin holds it in memory, so a restart of `ovos-audio` removes it.

## Context keys

| Context key | Use |
|---|---|
| `translate_dialogs` | Read. The plugin sets it for a session with a forced language. |
| `output_lang` | Read. The plugin sets it for a session with a forced language. |
| `session` | Read, and written after a translation. |
| `was_translated` | Set to `True` after a translation. |

## Limits

- `ovos-audio` runs dialog transformers only for speech that names a skill.
- By default, `ovos-audio` handles speech of the session `default` only.
  A client with its own session gets the reply in the language of the skill, and must translate it.
- Audio that `ovos-audio` renders for a remote client
  [skips the dialog transformers](https://github.com/OpenVoiceOS/ovos-audio/issues/272).
- Speech without `translate_dialogs` stays as the skill wrote it, unless an output language is forced.
- The speech engine can
  [get the wrong language for a translated reply](https://github.com/OpenVoiceOS/ovos-audio/issues/284).
- The skills in `dialog_transformers.blacklisted_skills` are not translated.
  By default, the list holds the joke skill.
- When the translation plugin raises an error, the reply stays as it is, and the log shows the error.
  A prerelease version of `ovos-audio` adds the words `transform exception`.

---
[← Prev](utterances.md) · [Home](index.md)
