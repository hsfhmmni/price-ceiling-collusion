# Interactive Simulator Blueprint

11 November 2026 · Hasif Hammani

> Exported from the blueprint document on 11 November 2026. One diagram ("how the site is built") could not be exported.

A free website that lets anyone watch two pricing programs learn to keep prices high, then test what a price ceiling does to them, using the same model as the research article.

## Goals and principles

A reader with no economics or coding background should understand tacit collusion within five minutes of opening the site.

1. **Show, then explain.** Every idea appears first as something moving on screen, then in one or two plain sentences.
2. **Real data wherever possible.** Replays use runs saved from the actual experiments, so the site and the article never disagree.
3. **Honest labels.** Anything simulated live in the browser is marked as such, and every chart says which runs it comes from.
4. **Reader in control.** Readers change settings and predict outcomes instead of only watching.
5. **Works anywhere.** It runs on a phone, needs no account and no install, and costs nothing to host.

## Pages

The site has five pages, ordered the way a new reader should meet them.

| Page | What it is for |
| --- | --- |
| 1. The story | A scrolling walkthrough of the cola example. Competition, then tacit collusion, then the price ceiling, each with a small animation that plays as the reader scrolls |
| 2. Live simulator | Two agents learn from scratch in the browser while the reader changes the ceiling and other settings |
| 3. Replay | Timelapses of real runs saved from the experiments, chosen by ceiling level |
| 4. Results | Interactive versions of the article's main figures |
| 5. Info | Every setting explained, how the model works, what device is needed, and who built the site and why |

## Features

Only Must features go into the 2 January submission; everything else comes after.

| Priority | Page | Feature | What the reader sees or does |
| --- | --- | --- | --- |
| Must | Live simulator | Animated price chart | Both firms' prices over time, with labelled lines for the competitive price, monopoly price and ceiling, and a round counter |
| Must | Live simulator | Core controls | Ceiling slider (including no ceiling), play, pause, reset, timelapse speed |
| Must | Live simulator | Force a price cut | A button that appears once prices settle; the reader starts a punishment test and watches the response |
| Must | Live simulator | Exploration bar | Shows how often the agents are still choosing randomly, so readers see learning take over |
| Must | Info | Info page | Settings guide, model explainer, device requirements, and who built it and why (see Info page below) |
| Should | Replay | Real-run timelapse | Choose a ceiling level and a saved run, then watch it at any speed with a time slider |
| Should | Results | Interactive main figure | Profit gain against ceiling level; hover a point to see its exact value and number of runs |
| Should | Results | Settled-price histogram | Switch between ceiling levels to see where prices bunch |
| Should | Live simulator | Presets | One click loads a setup from the article, such as the baseline, a binding ceiling, a nonbinding ceiling or memoryless agents |
| Should | Live simulator | Event labels | Markers on the chart for exploration ending, prices settling and a forced price cut |
| Should | All | Glossary hover | Tap any underlined term, such as Nash price or Q-table, for a one-line definition |
| Could | Live simulator | Advanced settings | Sliders for learning rate, exploration decay and discount factor, plus a seed box |
| Could | Live simulator | Profit gain meter | A live gauge from 0, competitive, to 1, monopoly |
| Could | Live simulator | Inside the agent | A 15 by 15 colour grid of each agent's preferred price in every situation, changing as it learns |
| Could | Results | Punishment chart | Average prices after a forced price cut, at several ceiling levels |
| Could | The story | Scroll animations | The cola walkthrough with animations triggered by scrolling |
| Could | All | Download | Save a chart as an image or a run's data as a spreadsheet file |

## Standout features

These five ideas turn the site from a chart into something people remember. Each is marked Should or Could above, or listed here as new.

1. **Side-by-side markets.** Two markets run at once with the same random starting point, one with a ceiling and one without. The only difference on screen is the ceiling, which is exactly the comparison the research makes. New, Should.
2. **Predict first.** Before a run starts, the reader picks what they expect, such as prices rising, falling or staying the same. The site reveals the answer after the run. Predicting before watching makes the result stick. New, Could.
3. **What it costs shoppers.** A line under the chart translates prices into plain terms, for example that customers are paying 25% more than under competition. This makes the policy question concrete. New, Should.
4. **Be the regulator.** A short challenge where the reader picks a ceiling and tries to get the lowest price for shoppers. A reader who discovers that a careless ceiling can backfire has learned the main point of the research. New, Could.
5. **Shareable settings.** The current settings are saved in the page link, so a reader can send a friend the exact run they saw. New, Could.

## Visual design

The site borrows the general look of a financial trading terminal, such as the Bloomberg Terminal: dark, dense, data-first, with live numbers ticking. It takes the style only, never Bloomberg's name, logo or exact screens.

**One warning shapes everything.** Real terminals are built for trained professionals and look intimidating to everyone else. That clashes with the goal of a newcomer understanding the idea in five minutes. The rule is terminal look, beginner layout. The Live, Replay and Results pages are dense; the Story and Info pages stay spacious; every panel carries a one-line plain-English caption.

**Colour.** A near-black background, amber for live numbers and headings, and off-white for labels. Firm A is blue and Firm B is orange, a pair colour-blind readers can tell apart, and the two lines also differ in style (solid and dashed). Reference lines are muted: green dotted for the competitive price, grey dotted for the monopoly price, red dashed for the ceiling. A light theme toggle keeps the site readable in daylight and printable.

**Type.** Numbers in a monospace font, where every digit has the same width so ticking values don't jump around, such as IBM Plex Mono or JetBrains Mono, both free. Explanations in a plain sans-serif font.

**Layout.** The screen is a grid of panels with thin borders. Each panel has a slim header bar with its title on the left and a status badge on the right, LIVE or REAL DATA.

**Terminal touches**

- A function-key bar along the top, with F1 Story, F2 Live, F3 Replay, F4 Results, F5 Info. The keys work on a keyboard, and on phones the bar becomes a bottom tab bar.
- A ticker strip under the bar showing round number, Firm A price, Firm B price, profit gain and exploration rate, updating as the simulation runs.
- Numbers flash green briefly when they rise and red when they fall, like a terminal quote screen, with an arrow too so the change doesn't depend on colour.
- An event feed panel, like a news wire, logging moments with their round number, such as exploration falling below 1%, prices settling, a price cut forced, or punishment starting.
- An optional command line where a reader can type short commands such as CEIL 1.78 or RUN. A playful extra, Could priority.

**How each feature looks**

| Feature | Terminal treatment |
| --- | --- |
| Price chart | Black panel, two bright price lines, faint grid. The current price is shown as a tag on the right edge of each line, like a quote label |
| Controls | Compact rows of setting and value, each with its keyboard shortcut shown faintly beside it |
| Force a price cut | A red alert-style button. The chart flashes once when it fires and the event feed logs it |
| Exploration bar | A thin amber meter that drains from 100% towards 0% as learning takes over |
| Profit gain meter | A large monospace number with a small arc gauge underneath, from 0 to 1 |
| Replay time controls | Range buttons for 1K, 10K, 100K and ALL rounds, like a trading chart's 1D, 1M and 1Y buttons, plus a scrubber |
| Histogram | Thin amber bars with the ceiling marked in red, so bunching at the ceiling is obvious |
| Inside the agent | A dense colour grid, like a market heatmap, with hover tags for exact values |
| Side-by-side markets | Two equal panes labelled NO CEILING and CEILING 1.78, sharing one time axis |
| Cost to shoppers | A single line in the ticker, such as SHOPPERS PAY +21% vs COMPETITION |

## Info page

The Info page has four parts, in this order.

### 1. Settings guide

Shown as a grid of cards. Each card displays the real button or slider, in the same terminal style, with its description underneath, so readers learn the controls by looking at them.

| Setting | What it does | Range and default |
| --- | --- | --- |
| Mode | Switches between Live, where agents learn in your browser, and Replay, where real saved runs are shown | Live by default |
| Price ceiling | The highest price either firm may charge. Prices above it are removed from both agents' choices | Any of the allowed prices, or none. Default none |
| Play and pause | Starts or freezes the simulation without losing progress | Paused at start |
| Reset | Wipes both agents' memory and starts learning from scratch | — |
| Speed | How many rounds pass between each redraw of the chart. Faster skips more rounds on screen, but the agents still play every round | 1 to 100,000 rounds per frame |
| Force a price cut | Makes one firm cut its price for a single round, then shows how its rival responds. Available once prices settle | — |
| Presets | Loads a setup used in the article in one click | Baseline, binding ceiling, nonbinding ceiling, memoryless agents |
| Memory | When off, agents cannot see last round's prices, so they cannot punish price cuts. Used as the control | On by default |
| Learning rate | How strongly one new experience changes an agent's estimates. Higher learns faster but forgets faster | 0.025 to 0.25. Default 0.15 |
| Exploration decay | How quickly agents stop trying random prices. Higher means less exploring and quicker but rougher learning | Default 4 × 10⁻⁶ |
| Discount factor | How much agents care about future profit compared with profit now. Patient agents collude more easily | 0 to 0.99. Default 0.95 |
| Seed | A number that fixes the random choices, so the same seed always replays the same run | Any whole number |
| Side by side | Runs a second market with no ceiling next to the first, using the same seed | Off by default |
| Theme | Switches between the dark terminal look and a light version | Dark by default |

Defaults match the article's baseline, from Calvano et al. (2020).

### 2. How the model works

The cola example in short, then the market and the learning rule in plain words, with links to the full article and the code.

### 3. What you need to run it

- **Browser.** Any up-to-date version of Chrome, Edge, Firefox or Safari, with JavaScript switched on.
- **Device.** Works on phones, tablets and laptops. A laptop or desktop is recommended for the dense pages and the agent heatmap.
- **Internet.** Needed only to load the page. No account, no installation, and no personal data collected.
- **Speed.** A full live run takes about a few seconds on a laptop. The exact figure is filled in after the Phase 0 speed test.

### 4. About

- **Who built it.** Hasif Hammani, a pre-university student, as the companion to the research article. Add a short line about yourself and a link to the article.
- **Why.** Pricing software is spreading, and research shows it can learn to keep prices high without any agreement. Price ceilings are a common response, but nobody had tested whether they help or backfire against learning algorithms. The site lets anyone see the answer for themselves.
- **How it was checked.** The website's model is tested against the article's Python results.
- **Credits.** The market model and settings come from Calvano, Calzolari, Denicolò and Pastorello (2020). Links to the code repository and licence.

## How it is built

The site is plain HTML, CSS and JavaScript with no server, so it is free to host and nothing can break while nobody is maintaining it.

*Diagram not exported: "How the site is built · 3 services, 3 parts in the browser". See the original blueprint document.*

Replay and Results only draw saved data, so they are exactly as trustworthy as the experiments. The live simulator is a second copy of the model written in JavaScript, which is why its averages are checked against the Python results.

## Accessibility, honesty and performance

**Accessibility.** Colours are chosen so colour-blind readers can tell the two firms apart, and the firms are also told apart by line style. Every control works with a keyboard. Readers who turn on reduced motion in their device settings get still charts instead of animations. Text and buttons stay readable on a phone screen.

**Honesty.** Each chart carries a small label saying Live in your browser or Real experiment data, with the number of runs behind it. Live results that differ from the article are expected, because one browser run is a single random outcome, and the site says so.

**Performance.** The simulation runs in a background thread of the browser, called a Web Worker, so the page never freezes while agents learn. The chart redraws a few dozen times per second at most, however fast the simulation runs underneath.

## Build phases

Phase 1 is the only one that must finish before submission; the others continue after 2 January.

| Phase | Dates | Contents | Done when |
| --- | --- | --- | --- |
| 0. Speed test | 25 Nov to 4 Dec | Bare JavaScript model, one run, no visuals | One full run's time is measured in the browser |
| 1. Minimum simulator | 5 to 21 Dec | All Must features | A friend can open the link on a phone and run a punishment test |
| 2. Real data | January | Replay page, Results page, presets, glossary, cost to shoppers | Every article figure has an interactive version |
| 3. Engagement | February onwards | Side-by-side markets, predict first, be the regulator, shareable links, inside the agent | Picked by what readers ask for |

The Must list is deliberately small. If the experiments slip, the simulator shrinks before the article does.

## Open decisions

- [ ] Charting library. A simple one is easier to learn; a fast one handles millions of points better. Decide after the speed test.
- [ ] Whether live mode can use the full model or needs a smaller version. Decided by the speed test.
- [x] Who writes the code. Decided by the author.
