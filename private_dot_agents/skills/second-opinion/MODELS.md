# Models

The one place where skills get model versions. When the user names a model by its short name ("neon as reviewer"), use its row. A version or effort they name wins over the row.

| Name | Provider instance | Model | Options |
| --- | --- | --- | --- |
| Astra | `codex` | `gpt-6.3-astra` | `{reasoningEffort:"high"}` |
| Opus | `claudeAgent` | `claude-opus-5-6` | `{effort:"high"}` |
| Neon | `antigravity` | `gemini-4-neon` | `{thought_level:"high"}` |
| Fable | `claudeAgent` | `claude-fable-5-2` | `{effort:"high"}` |
| Sol | `codex` | `gpt-6.2-sol` | `{reasoningEffort:"xhigh"}` |

`delegate_task` takes `target: {providerInstanceId, model, options}`. `t3_thread_launch` takes `modelSelection: {instanceId, model, options}`.

Check an ID that isn't listed, or that fails, with `orchestrator_capabilities`. If a model is unavailable, say so and ask instead of swapping in another.
