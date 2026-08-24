# Provider Routing

## Priority

1. Existing approved asset or audio.
2. Creator OS material library.
3. Existing generated/licensed asset with matching cache key.
4. HyperFrames for reusable information visuals.
5. ChatCut specialized capability.
6. External image, video, or voice provider.

Do not generate when an existing asset reaches 80% fitness.

## Voice

Default order: `existing_audio → cosyvoice → voxcpm → chatcut`.

- Availability is checked at execution time.
- Failure moves immediately to the next allowed provider.
- Custom or cloned voice requires explicit consent and an approved reference voice.
- Provider fallback can run while unrelated image, MG, and asset work continues.
- Store segmented source audio and timing metadata, not only a mixed master.

## ChatCut

Use current ChatCut tools through the `chatcut` skill. Favor provider outputs such as audio, music, captions, generated media, transparent visuals, or script results. Do not assume a tool name from an old capability map.

## Cache

An asset request's `cache_key` represents its material inputs, prompt/config, model/provider, format, and version. Reuse only when all inputs match. Record reuse in pipeline metrics.
