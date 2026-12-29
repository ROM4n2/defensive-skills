# Protocol and SDK decisions

Follow one representative request from the caller to the next boundary. Identify the component that owns state and the behavior that cannot be lost. Inspect the dependency lock, imports and actual call sites. Check maintained upstream SDKs even when none is installed.

| User goal | Evidence worth obtaining | Product responsibility to check |
|---|---|---|
| Drive an agent through ACP | Compare the existing adapter and negotiated capabilities with the supported SDK version. Trace a permission request followed by cancellation. | Which actions need approval, which messages survive and how the session resumes. |
| Call a model deployment | Check the provider's official SDK and the target endpoint, API version, authentication and deployment mapping. | Credential boundaries, routing and model selection. |
| Consume streamed tool calls | Check whether the supported client already decodes the wire format and exposes the events the product needs. | Combine fragments by call identity and decide what to display on interruption. |

For example, a missing SSE parser in a service is expected when the client already emits typed events. Inspect the client API and a relevant fixture before proposing a decoder. If the client loses a required event, check supported extension points before replacing the transport.

Prefer a versioned API reference, source, examples or release notes for capability claims. Use community reports to locate failure cases. Distinguish a documented guarantee from a local observation. If a decisive claim remains unresolved, propose the smallest safe probe and say how each result changes the choice. Do not install a dependency or call a paid service just to fill a comparison table.
