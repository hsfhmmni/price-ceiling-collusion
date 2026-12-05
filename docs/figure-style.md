# Figure style guide: captivating but understandable

Collected on 13 November 2026 from published guides and gallery examples (sources at the end). It turns the figure plan in [analysis-plan.md](analysis-plan.md) (section 10) into concrete matplotlib choices. The audience is a general reader, so **every figure makes one point, and says it in words.**

## Seven rules for every figure

1. **The title states the finding, not the topic.** "A ceiling at 1.85 pulls fewer runs below it than no ceiling does", not "Share below ceiling". The subtitle says what was run: "2,000 runs per setting, memory k = 1". (Rougier et al. rules 2 and 4; Economist style)
2. **Label lines and points directly; avoid legends.** Put the name at the end of each line, or next to each dot, in the same colour. The reader never has to match colours to a key. (Python Graph Gallery dumbbell and line-label examples)
3. **Grey for context, colour for the point.** Draw everything in light grey, then draw the one series that carries the message in colour. When related charts are compared, repeat the reference series faintly in grey behind each chart's own line. (Python Graph Gallery "small multiple with highlights")
4. **Strip the frame.** Remove the top and right spines, keep only faint horizontal gridlines, and keep only the ticks that matter. (Rougier et al. rules 5 and 8, "do not trust the defaults", "avoid chartjunk")
5. **Annotate the moment that matters.** One arrow plus a short note ("rival punishes here", "most runs untouched by this ceiling") does more than a paragraph of caption. Use `ax.annotate` with a curved arrow.
6. **Show uncertainty in a way people feel.** For a general audience, prefer **frequency framing**: "each dot = 10 runs". Use plain 95% intervals where figures are dense, and always say what the bars mean. Never ask readers to judge significance from overlapping bars. (Wilke, chapter 16)
7. **Same colours everywhere.** The colours match the website, are colour-blind safe, and are always paired with a second cue (line style or marker shape).

## Shared style (`analysis/style.py`)

Palette: **chosen for tritanopia (blue–yellow colour blindness) first, then every other vision type** (updated 13 Nov 2026, author's request). About 30 colour-blind-safe candidates from Paul Tol, Okabe–Ito and IBM were searched by computer for the set whose closest pair stays most distinct under simulated tritanopia, with two rules: no black (it clashes with text), and the ceiling stays red. `python -m analysis.palette_check` simulates the three common kinds of colour blindness, prints how far apart each important pair stays, and draws `figures/samples/palette.png`.

| Element | Colour | Second cue |
|---|---|---|
| Firm A | Blue `#648FFF` (IBM) | Solid line, filled circle |
| Firm B | Rose `#CC79A7` (Okabe–Ito) | Dashed line, filled square |
| Competitive price $p_N$ | Indigo `#332288` (Tol) | Dotted line, labelled at the right edge |
| Monopoly price $p_M$ | Slate `#6E7B8B` | Dotted line, labelled at the right edge |
| Ceiling $\bar{p}$ | Red `#CC3311` (Tol) | **Dash-dot** line, so it never looks like Firm B's dashes |
| Pulled up / pushed down (Figure 5) | No colour: an **arrowhead** shows the direction, plus the words "pulled up" / "pushed down" | Colour keeps one meaning per figure set |
| Context | Cool grey `#C3C8CF` | Drawn first, thin |
| Text / secondary text | `#1E2328` / `#5B6470` | – |
| Highlighted zone | Warm paper `#F3F0EA` | – |
| Memory k = 1 / memoryless k = 0 | Same colour | Filled marker / hollow marker |

Colour-blindness check (CIELAB difference; above 20 is easy to tell apart): every important pair stays at **29.5 or more in all four vision types**, and the line pairs at **44 or more under tritanopia**. The previous palette's weakest pair was 13.3 (Firm A vs competitive, under tritanopia).

**Layout rules** (13 Nov 2026): no text sits on a line or mark; reference labels live in the right margin; when two lines end together they share one label; notes such as $\Delta_c$ status use small numbered marks with a one-line key instead of cramped words; the smallest text is 8 pt.

**Added 4 Dec 2026** (author's request: clearer, more precise, no overlaps, not too compact, no colons):

- **No colons** anywhere in a figure. Subtitles, notes and the source line are written as plain sentences ("The cut paid off in 4% of 1,248 tests", not "cut paid off: 4%").
- **One chart per picture.** No picture combines several charts. Figures with several parts are saved as separate charts (3a and 3b, 4a and 4b, 7a to 7d), each with its own title, subtitle and source line, and charts that belong together share identical axes so they still compare side by side. A test fails if a saved picture holds more than one chart.
- **Room to breathe.** Figures are taller than before.
- **Guide lines.** Faint vertical lines lead the eye from each point to its axis label (Figures 4 and 6). Reference levels get a dotted line with a label in the right margin (for example the no-ceiling level in S4 and the zero line in S2). Labels that sit over a guide line get a white backing, so the line passes behind the words.
- **Leaders, not crossings.** A label that names a line sits in empty space and is joined to the line by a short leader drawn where there is no data point (Figure 4).
- **Precise numbers.** The benchmark prices are shown to three decimals (1.473 and 1.925), so the monopoly price is never confused with ceiling 13 (1.93). A scale that would leave most of a panel empty is fitted to the data (S4). A legend explains a symbol only when the symbol appears (Figure 5).
- **Checked automatically.** `analysis/figure_check.py` runs whenever a figure is saved. It reports any colon, any two pieces of text that overlap, any text sitting on a plotted line or marker, and any text below 8 pt. `python -m analysis.make_figures` prints the result, and a test (`tests/test_make_figures.py`) fails if a figure breaks a rule.

| Element | Choice |
|---|---|
| Font | **Ubuntu**, the article's font, for text and for the letters in maths (matplotlib mathtext: $p_N$, $p_M$, $\bar{p}$, $\Delta_c$); symbols Ubuntu lacks come from STIX Sans, and single glyphs such as ● and □ from DejaVu Sans. The font files are kept in `analysis/fonts/` (Ubuntu Font Licence, `UFL.txt`) and loaded from there, so Windows, Colab and Linux all draw the same figures without installing anything. Titles 12.5 pt bold, subtitles 9.5 pt italic, labels 8.5–9 pt |
| PDF output | Fonts embedded as real text (`pdf.fonttype = 42`), so labels stay searchable and editable |
| Frame | Top and right spines off; y-grid only, very light |
| Size | Single column 3.5 in wide, full width 7 in; `layout="constrained"` |
| Output | PNG at 300 dpi + PDF into `figures/`; the same function draws both |
| Footer | Small grey source line: experiment, runs, seeds |

The website uses the same hues: lighter tints in its dark theme and deeper shades in its light theme for text contrast (`web/css/style.css`).

## Figure by figure

| # | Figure | Inspiration | What makes it captivating | What keeps it understandable |
|---|---|---|---|---|
| 1 | **Learning loop** | Process diagram | Four boxes in a loop (look at the market, choose a price, earn a profit, update the table), joined by arrows; the one place a ceiling acts is marked in red at step 2 | Plain words in every box; the stopping rule in the middle |
| 2 | **Market price line** | Number-line strip; lollipop chart | Above each of the 13 ceilings, a lollipop whose height is its **binding share**, so the reader sees ceilings "biting" less as they rise. $p_N$ and $p_M$ are triangles on the price line | Ceilings labelled "price (grid point)"; Δ_c status as numbered marks ¹ ² ³ with a one-line key |
| 3a, 3b | **One run over time** | Line chart with labels at line end | Two separate charts from the same seed, 3a without a ceiling and 3b with ceiling 11, on identical axes. A shaded band marks the period when agents still mostly explore; a dotted drop line marks when the run converged | Firm labels at the line ends (one shared label when the lines end together); "converged after … million rounds" beside the drop line |
| 4a, 4b | **Main result** | Dot-and-interval plot; grey-context highlight | Two separate charts with the same horizontal layout, 4a average market price and 4b average **profit per firm** per ceiling, with 95% intervals; memory filled, memoryless hollow. Ceilings 11–13 shaded as the focal-point test zone; "none" set apart by a gap and divider; faint guide lines from each point to its ceiling label | Reference lines "price = ceiling" and "best profit the ceiling allows", each named with a short leader. Margin labels are spread apart automatically so they never overlap. Δ_c moves to an appendix table |
| 5 | **Focal-point test (H1)** | Annotated dumbbell chart with arrows | One row per ceiling: hollow dot = share of no-ceiling runs below that price, filled dot = share under the ceiling, joined by an **arrow** (left = pulled up, right = pushed down) and the words on the right. A star marks results that survive the Holm correction. Rows 11–13 dark; mechanical rows thin and pale | Each row label shows the price, grid point and **binding share**; no colour carries meaning |
| 6 | **Where prices settle** | Quantile dot plot (frequency framing) | One row per setting (no ceiling, 9, 11, 13). **40 dots per row, each = 2.5% of runs**, so rows with different run counts compare fairly; dots sit at real prices (nearest half price step). The ceiling is a red dash-dot line; red dots are runs at the ceiling | Each row states its runs and "at ceiling: k (x%)" |
| 7a–7d | **Punishment response** | One chart per setting, with grey context | Four separate charts on identical axes: 7a no ceiling, 7b–7d ceilings 9, 11, 13. Each shows the **change in price from before the cut**, so charts starting at different prices compare directly; 7b–7d repeat the no-ceiling response in light grey | "forced cut" and "rival punishes" pointers in 7a; each subtitle says how often the cut paid off; a "before" tick |

Supporting figures follow the same rules: S1 (rounds to converge) as box plots, the box holding the middle half of runs and its line marking the median; S2 (memoryless change) as two lines, with and without memory, against a labelled "no change" line; S3 (cycle shares) as 100% stacked bars; S4 (did the cut pay off?) as one dot per ceiling with its pooled share and a run-clustered 95% interval, against a labelled no-ceiling level.

**For the website and presentations:** Wilke recommends *hypothetical outcome plots*, showing random equally likely outcomes one after another, for general audiences. The website's Replay page does this naturally by playing real saved runs one after another; a matplotlib animation of Figure 6 filling up dot by dot would do the same in a talk.

## What we avoid

- Legends that force colour-matching, 3-D effects, pie charts, dual y-axes, rainbow colour maps.
- Bars for averages: a dot with an interval shows the same number with less ink, and does not imply the axis must start at zero.
- Confidence "strips" and error-bar-overlap judgements (Wilke warns both mislead).
- Extra packages just for styling. `highlight_text` (coloured words inside titles) is a nice optional extra, but everything above works with matplotlib alone.

## Sources

- Rougier, N. P., Droettboom, M. and Bourne, P. E. (2014). [Ten Simple Rules for Better Figures](https://pmc.ncbi.nlm.nih.gov/articles/PMC4161295/). *PLOS Computational Biology* 10(9).
- Rougier, N. P. [*Scientific Visualization: Python + Matplotlib*](https://github.com/rougier/scientific-visualization-book). Free book with source code for every figure.
- Wilke, C. O. [*Fundamentals of Data Visualization*, chapter 16: Visualizing uncertainty](https://clauswilke.com/dataviz/visualizing-uncertainty.html), and the [directory of visualizations](https://clauswilke.com/dataviz/directory-of-visualizations.html).
- Python Graph Gallery: [dumbbell chart with custom annotations](https://python-graph-gallery.com/web-dumbell-chart/), [small multiples with highlights](https://python-graph-gallery.com/web-small-multiple-with-highlights), [line chart with labels at line end](https://python-graph-gallery.com/web-line-chart-with-labels-at-line-end), [ridgeline chart with annotation](https://python-graph-gallery.com/web-ridgeline-by-text/), [Economist-style line and area chart](https://python-graph-gallery.com/web-lineplots-and-area-chart-the-economist).
- Ritz, R. [Making Economist-Style Plots in Matplotlib](https://towardsdatascience.com/making-economist-style-plots-in-matplotlib-e7de6d679739). *Towards Data Science*.
