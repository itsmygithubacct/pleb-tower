# Pleb Tower asset provenance

## Relay station artwork

The title, industrial panel skin, two district landscapes, two weapon refits and Lock Tender sprite were created with OpenAI image generation from original text prompts for this game. No reference artwork was supplied. Lettering, statistics, controls, pad markers and combat effects are drawn by the game. The complete prompts are in [graphics/prompts.json](graphics/prompts.json).

| Image | Preparation and runtime use |
| --- | --- |
| Signal station | Cropped and scaled to the 480 × 342 title canvas. |
| Silt Lock and Salt Steps | Each landscape was scaled to a 960 × 480 scenery master. The causeway and boardwalk follow the authored lane coordinates. The composite masters cook to 480 × 240 RGB PNGs. |
| Instrument panel | Scaled to 80 × 80. The Kilix nine-slice renderer preserves four-pixel corners. |
| Pulse Fork, Sky Bell and Lock Tender | Cropped to the subject, scaled and centered on individual 32 × 32 RGBA canvases. |

## Earlier artwork and audio

The original Maple Loop and Rail Yard scenery used OpenAI image generation. Terrain, civilian, Array and tower sheets used Google Gemini. Masters, layout records, atlas dimensions and checksums are retained in the [graphics manifest](graphics/manifest.json).

The existing instrumental score used MiniMax with a project-authored prompt and no supplied reference recording. Sound effects combine project synthesis with processed CC0 or public-domain source recordings. Collection attribution, source URLs, licenses and hashes are in the [audio provenance record](audio/provenance.json). Runtime cues and variants are indexed in the [audio manifest](audio/manifest.json).

The README images are captures from the shipping renderer.
