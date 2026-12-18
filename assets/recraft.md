# Recraft prompt: professional finish for a wallpaper

This prompt gave the `lowpoly-neon` wallpaper its sharp, lit, "professional" finish. It was used on 2026-12-11, with the `art-director` skill, and the result is the desktop wallpaper `lowpoly-neon-recraft-art-director.png`.

## Settings

| Setting | Value |
|---|---|
| Recraft tool | `image_edit` |
| Model | `gpt_image_2p5_sunburst` (GPT Image 2.5 Sunburst). The same prompt on `nano_banana_2p1` hit the Free plan's limit for that model |
| Image size | `2:1` |
| Number of images | 1 |
| Input image | `generated/lowpoly-neon-2508x1174-layer-own-layer-own-model.png`: Templates `lowpoly-neon`, Drawing from parts, Layers own and own, default size and seed |
| Cost | 12 credits |
| Output | 1440×720, about 3 times the edge contrast of the input, with brighter colors and lit facets |

## The prompt

```
SUBJECT: This exact low-poly wallpaper, given a professional finish. Two layers of triangular facets: a raised, vivid front layer with irregular silhouettes, floating above a darker faceted back layer. Preserve every facet: same triangles, same corners, same silhouettes, same gaps between the layers. Do not add, merge, split or move any triangle.
STYLE: Premium low-poly 3D render, abstract desktop wallpaper, clean and modern. Smooth matte facets with a subtle satin sheen and a gentle tonal gradient across each face. Very thin, soft highlights only where facet edges face the light; no drawn outlines. Keep the neon palette saturated and in the same places: near-black indigo #140c32 on the left, electric violet #5c1a80 in the middle, hot magenta #c02878 and pink on the right, a hint of deep blue at the lower right corner. No gray or brown facets.
COMPOSITION: Identical framing to the input, straight-on view, edge to edge, full bleed, same proportions without stretching or cropping. The darker, calm left side stays uncluttered as space for desktop icons.
LIGHTING: One large soft studio light from the upper left. Soft, natural shadows with gradual falloff under the front layer in place of the hard black cut-out shadows, ambient occlusion in the gaps, and a faint violet and magenta glow of the front layer's color reflected onto the back layer. Deep blacks with visible detail.
TECHNICAL: Ultra-wide desktop wallpaper, crisp sharp edges on the front layer, back layer slightly out of focus, smooth gradients without banding or noise. No text, no watermark, no logo, no border, no new objects, no stock photo look.
```

## Using it again

1. Draw the wallpaper with `python3 generate.py`.
2. Ask Claude Code, in a session where Recraft is connected, to upload it and run `image_edit` with this prompt and these settings.
3. For another template, change the colors in STYLE to that template's own, and the shapes in SUBJECT (for example "hexagons" in place of "triangular facets").

The output is smaller than the input (1440×720), so draw the input at the size you want and expect Recraft to return its own size. Each run gives a slightly different picture.

## Not used

Two earlier tries on the same day, both on `nano_banana_2p1`, 7 credits each:

- A "high-end 3D studio render" with satin anodized facets. The colors came out grayish.
- A "1920s Art Deco inlaid wall panel" with gold lines along the facets, written with an `art-nouveau` skill that was removed afterwards.
