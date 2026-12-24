# OVOS Bidirectional Translation Plugin documentation
<!-- agent-hint
covers: the reading order of the documentation
source: ovos_bidirectional_translation_plugin/__init__.py, pyproject.toml
generated: no
verify: python3 docs/check_examples.py
see: ../README.md
-->

Talk to OpenVoiceOS in a language that its skills do not support.

```mermaid
flowchart LR
    A[Command in the language of the user] --> B[Utterance transformer]
    B --> C[Skill, in the primary language]
    C --> D[Dialog transformer]
    D --> E[Reply in the language of the user]
```

The [README](../README.md) has the install steps and a short configuration.

| Page | What you get there |
|---|---|
| [Configuration](configuration.md) | Each key, setups for a voice device and for a text client, remote servers. |
| [Translation of commands](utterances.md) | When the plugin translates, how it compares language tags, the limits. |
| [Translation of replies](replies.md) | When a reply is translated, and the bus messages that force a language. |
