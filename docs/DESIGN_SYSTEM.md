# Design system

MoveMate uses navy #112B46 for headings and primary text, mint #52D6AD for emphasis and primary-action backgrounds, deep green #16785D for accents, soft mint #EAF9F3 for highlights, #F7F9FC for surfaces, #FFFFFF for cards and #526174 for secondary text. Use navy text on mint, then measure contrast for every text, icon, focus and control state. Use Plus Jakarta Sans and Inter for English, Vazirmatn for Persian, and select licensed self-hosted Gurmukhi and Simplified Chinese fonts in Phase 2.

Design mobile-first with an 8px spacing scale and approximately 1280px content width. Use semantic navigation, logical CSS properties, readable card grids, reasonable touch targets, visible focus, and reduced motion. Provide focus restoration and Escape dismissal for dialogs. Keep persistent mobile CTAs and chat launcher from overlapping content or one another. Provide print styles for the checklist.

Place a quote CTA in the hero, after useful service information and in the footer. Show click-to-call when a verified number is configured. Use genuine company photos where available, with neutral development placeholders and descriptive alt text. Omit unverifiable trust claims. Review the five approved competitor sites before visual signoff and record observations or access restrictions. Competitor review remains pending.

## The Moving Journey

The homepage uses Plus Jakarta Sans and Inter from local Latin variable fonts, a warm studio background, navy type and mint calls to action. The service carousel has native horizontal scrolling, snap points, mouse drag, arrow keys and previous/next buttons. It stays still until the visitor interacts. The illustrated area route represents the region artistically. The static journey retains all six chapters, links and service illustrations.

## Motion architecture

The journey occupies 600 small viewport heights. The sticky stage shares one orthographic camera, truck and renderer. The automatic 5.4-second opening in `opening.js` moves the truck, wheels and camera against the evening skyline. Visitors can pause, replay or skip the sequence. The first stage height of scrolling blends into daylight and moves the neighbouring home out of view. The remaining distance drives the six chapters from 0 to 1, with boundaries at 0, 0.15, 0.35, 0.55, 0.8 and 0.95. `start.js` uses IntersectionObserver and checks the current viewport bounds before drawing to avoid a late frame after fast scrolling. Update the copy in `templates/journey.html`, boundaries in `chapters.js` and corresponding transform intervals in `timeline.js` together.

The procedural models in `models.js` use local coordinates, shared materials, rounded geometry and articulated hinges. The cargo shell lifts to show loading. Cartons travel with the truck by transforming local cargo coordinates into scene space. `landscape.js` draws a curved road and builds the skyline. For future GLB upgrades, retain each named group and pivot, match model units and orientation, and replace only its geometry. Check box and ramp alignment and rerun the reversible timeline tests. The miniature is stylized, with simplified packing motions and a symbolic route.

Small screens use compact geometry, smaller shadow maps and a capped pixel ratio. Reduced motion skips the 3D import. Context loss restores the static layout. The renderer disposes scene resources on teardown. Local font files are from Fontsource variable packages version 6.0.0, with OFL notices in `static/fonts`. The original MoveMate poster and service illustrations are local SVGs. Three.js 0.180.0 is pinned and distributed as local ES modules through `frontend/build.mjs`.

## Phase 3 typography

English retains Inter and Plus Jakarta Sans. Fontsource variable WOFF2 assets provide Vazirmatn 6.0.1 for Persian (44,380 bytes), Noto Sans Gurmukhi 6.0.0 for Punjabi (32,780 bytes) and Noto Sans SC 6.0.0 for Simplified Chinese (14 unicode-range subsets totalling 821,980 bytes). The accompanying OFL licenses are in static/fonts. These are file sizes. The browser requests matching ranges and uses system fallbacks for uncovered customer text. Check glyph coverage when editing the Chinese catalog.

Script-specific styles use font-display swap, adjusted heading spacing and responsive sizes. Persian uses RTL text and directional carousel controls. The desktop hero keeps text to the left of the moon and the canvas retains its original direction. Phone, email and reference values use LTR presentation.
