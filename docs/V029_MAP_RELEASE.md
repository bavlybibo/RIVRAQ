# Final map acceptance

The Windows WebKit 27.2 capture stayed blank with visible DOM markers after
1, 4 and 12 seconds. The style and tiles loaded, the canvas was 758 × 328,
the context was live and MapLibre returned 22 features. A render callback
read RGBA (248,244,240,255) from the framebuffer. Preserving that buffer
still produced a blank screenshot. This isolates the observed failure to
the WebGL presentation or capture path in this environment. It does not
establish a Safari or hardware defect. Leaflet showed actual geography there.

Use the existing raster renderer on Windows WebKit. Require the vector
renderer to settle with a valid canvas and visible vector features for
vector styles. Keep the 7 second initial vector deadline per provider and
9 second style and raster deadlines. On failed raster loading, return to
the labelled Natural Earth coastline. A timed out or disconnected attempt
must never replace a newer view. Preserve consent and provider attribution.

The raster probe also showed an oversized Leaflet attribution flag from
the generic SVG rule. Both detailed maps had a scale obscured by the offline
coordinate overlay. Scope the rule to the offline drawing, reserve the final
size before tile selection and separate the coordinate and scale labels.

Acceptance requires direct inspection of actual map pixels in English and
Arabic at 390 and 1440 CSS pixels in Chromium, Firefox and WebKit, visible
scale and attribution, renderer/version assertions, offline return, and
synthetic failures. Network or renderer status alone cannot pass this gate.
Preserve failed screenshots alongside the release evidence. No new dependency
or change to geographic coordinates or scientific evidence is necessary.

The first corrected 390 px Chromium and Firefox images showed wrapped
attribution covering the vector scale. The WebKit raster pair overlapped
at zoom 7. Reserve separate space for the scale above narrow attribution,
check the rectangles and resulting images, and open the raster comparison
at zoom 9 so both numbers can be read in the featured case. Only the zoom
changes. Other pairs may still overlap and retain the local comparison.

In the final 12 inspected captures, Chromium and Firefox displayed OpenFreeMap
geometry with a 20 km bar. Windows WebKit displayed Leaflet raster geography
and a 10 km bar. At both widths all three engines kept attribution, scale and
coordinates distinct. The two source estimates were identifiable. Russian
place names in provider artwork remain as supplied. Desktop WebKit cannot
establish iPhone behavior. This fallback sacrifices vector styles and relief
on the affected platform. No assertion of a repaired WebKit compositor is made.
