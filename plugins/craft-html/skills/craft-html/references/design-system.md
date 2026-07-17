# Design system

Starting points, not skins. Pick the one whose mood fits the subject, then adapt its palette and
type — or design a fresh direction in the same spirit. Read at Phase 2–3.

## Anti-slop rules (always)

- **Fonts:** never Inter, Roboto, Arial, or a system font as the *display* face. Choose a face
  with personality. For Thai, pair a Latin display with a Thai companion (see
  `thai-bilingual.md`).
- **Colour:** no `#6366f1` generic indigo, no purple-gradient-on-white hero. Commit to a
  dominant colour with one or two sharp accents, set in the CSS variables from `base.css`. Prove
  AA contrast in **both** the light and dark theme.
- **Layout:** not everything centred, not the identical three-card feature grid every time. Vary
  rhythm — a full-bleed hero, an asymmetric split, a stat band, a quote, a comparison.
- **Atmosphere over flat fill:** layered gradients, a faint motif, grain, or a single graphic
  device beats a solid background. One well-staged entrance beats scattered micro-animations.
- **Decoration with intent:** no gratuitous glassmorphism, no drop shadows without purpose, no
  stock hero illustration. Abstract/CSS shapes, inline SVG, and real content imagery only.

## Choosing by mood

| The subject should feel… | Reach for |
| --- | --- |
| Confident, modern, product-led | Signal, Brass Ledger |
| Calm, editorial, premium | Washi, Botanical Dark |
| Technical, precise, engineered | Blueprint, Terminal |
| Warm, human, approachable | Riso, Washi |
| Bold, loud, poster-like | Broadsheet |

## The presets

Each is a launch pad — fonts (Google/Fontshare), a palette that works in light *and* dark, and
one signature device. Set the palette into the `base.css` variables so dark mode flips with it.

### Signal — confident product
Display **Fraunces** · body **Hanken Grotesk** · mono **Space Mono**. Off-white `#f4f1ea`, ink
`#16130f`, one hot accent (oxblood `#a23b2c` or cobalt `#2f53d8`). Signature: a thick accent rule
under section labels; large display headline; a calm, generous hero.

### Brass Ledger — warm dark premium
Display **Cormorant Garamond** (italic) · body **DM Sans** · mono **Space Mono**. Warm near-black
`#15120c`, ivory `#f1e7d2`, brass `#c79a45`. Signature: hairline gold rules, a faint motif
watermark, generous negative space. Ships dark-first.

### Washi — calm warm paper
Display **Newsreader** or **Fraunces** · body **Hanken Grotesk**. Washi cream `#f6f1e7`, warm
grey ink `#2b2622`, muted sage `#6f8f6a`. Signature: paper texture, soft serif headings, lots of
air. Light-first, with a deep-warm dark theme.

### Botanical Dark — elegant, atmospheric
Display **Cormorant** · body **IBM Plex Sans**. Near-black `#0f0f0f`, bone `#e8e4df`, warm accents
(terracotta `#d4a574`, dusty pink). Signature: blurred abstract gradient circles behind the hero,
a thin vertical accent line. No illustrations.

### Blueprint — engineered, studious
Display **Space Grotesk** · body **IBM Plex Sans** · mono **IBM Plex Mono**. Graph-paper ground
(`#f3f4f0` with a faint grid), ink, one cobalt accent. Signature: hairline grid, mono captions,
dimension-line motifs.

### Terminal — developer, hacker
Mono **JetBrains Mono** throughout (pair **Bai Jamjuree** for Thai). GitHub-dark `#0d1117`,
terminal green `#39d353`. Signature: scan lines, a blinking cursor in the hero, syntax-coloured
code blocks. Dark-first.

### Riso — crafted, lo-fi warm
Display **Bricolage Grotesque** · body **Hanken Grotesk**. Beige `#efe7d6`, ink, one riso accent
(green `#3a7d44` or pink). Signature: slight mis-registration overlap, halftone texture, hand-warm
edges.

### Broadsheet — bold poster
Display **Anton** or **Archivo Black** (pair **Kanit** for Thai) · body **Work Sans**. Paper white,
ink, one fire accent `#e23b2c`. Signature: massive headline type, few words above the fold,
newspaper rules. Low density — statements, not paragraphs.

## Custom directions

If the subject has a sharper opportunity than any preset — a chess course wanting an ivory-and-ink
board motif, a fintech page wanting a ledger grid — design it. Hold the same discipline: one
distinctive display face, a committed palette that survives dark mode, a recognizable section
system, one atmospheric device, and the responsive contract. Never label a section "custom" /
"preset" / "AI-generated" — the design speaks for itself.
