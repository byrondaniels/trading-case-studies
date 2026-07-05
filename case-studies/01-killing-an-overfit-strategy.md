# Killing an Overfit Strategy

*How I stress-test a trading strategy so I don't fool myself — and what it looks
like when the tests do their job.*

---

## The setup

I run a systematic momentum strategy on Canadian equities. The mechanics are
ordinary: each day after the close, rank TSX stocks by their 60-day rate of
change, buy the strongest ones that are also near their 52-week highs, and sell
when they either overextend above a moving average or roll over. Twelve
positions, equal weight, with an index-based bear filter that flattens the book
in downturns.

On its ten-year backtest (2016–2026, daily bars, dividend-adjusted total
return) the strategy earns a **25.8% CAGR against a 23.7% maximum drawdown — a
MAR ratio of 1.09**, on 735 trades with a 43.5% win rate. That's a respectable
risk-adjusted profile, and the natural next question is the one that kills most
retail quants: *can I make it better?*

This is the story of trying, and of the validation battery that decided which
"improvements" were real. Two of the attempts are worth walking through in
detail, because they fail in the two most instructive ways a strategy tweak can
fail.

The punchline up front: **almost everything that looked like an improvement was
an artifact of measuring on the same data I tuned on.** The only changes I kept
were the handful that survived being measured on data they were never fit to.

---

## The one number that lies to you

Every backtest produces a headline: CAGR, drawdown, MAR, computed over the whole
history. That single number is the most seductive and least trustworthy output
in the entire pipeline, because you can always find *some* parameter setting that
makes it bigger. With enough knobs and one fixed dataset, improving the
full-window score is not research — it's memorization.

The antidote is **out-of-sample discipline**: never trust a result measured on
the data you used to choose the parameters. The cheapest honest version of this
is a **split-half walk-forward** — fit and eyeball on the first half of history,
then judge on the second half, which the parameter choice never got to see. A
real edge tends to show up in both halves. An overfit one shines in the first
and collapses in the second.

I hold every candidate to this test. Here's what it caught.

---

## Attempt 1: the quality filter that actually worked (and why I believe it)

The strategy's worst trades were "fallen stars" — stocks with a positive 3-month
ROC that were nonetheless sliding *down* from a prior high. High recent momentum,
deteriorating stock. So I added a **52-week-high proximity filter**: reject any
entry trading more than X% below its 52-week high, forcing candidates to be
genuine leaders rather than any name with a positive trailing return.

Then I swept the threshold. The full-window results:

| Filter (reject if farther than X below high) | CAGR | Max DD | MAR | Trades |
|---|---|---|---|---|
| none | 24.8% | 36.2% | 0.68 | 916 |
| within 30% | 26.7% | 33.7% | 0.79 | 797 |
| within 25% | 27.9% | 26.7% | 1.04 | 776 |
| within 20% | **28.7%** | 30.5% | 0.94 | 762 |
| **within 15% (chosen)** | 25.8% | **23.7%** | **1.09** | 735 |

![Quality filter tuning: CAGR, drawdown and MAR across thresholds](../assets/quality_filter_curve.png)

Notice what I *didn't* do: I didn't pick the 20% threshold, even though it has
the highest CAGR (28.7%). I picked 15%, because it has the best *risk-adjusted*
return (MAR 1.09) and the lowest drawdown (23.7%). Chasing the highest CAGR on a
single sample is how you end up on a knife-edge optimum that evaporates out of
sample. The tuning curve here is smooth and single-peaked in MAR — nearby
thresholds behave sensibly — which is the shape you *want* to see before
trusting any of it.

But smoothness on the full window isn't proof. The real test is the
walk-forward:

| Window | Variant | CAGR | Max DD | MAR |
|---|---|---|---|---|
| 2016–2020 (train) | baseline (no filter) | +28.3% | 20.4% | 1.38 |
| 2016–2020 (train) | 15% filter | +28.6% | 18.8% | **1.52** |
| 2021–2026 (validate) | baseline (no filter) | +19.6% | 37.0% | **0.53** |
| 2021–2026 (validate) | 15% filter | +28.2% | 21.2% | **1.33** |

This is what a durable improvement looks like. In the *training* half the filter
was a mild win (MAR 1.52 vs 1.38). In the *validation* half — data the design
never touched — the baseline fell apart (MAR crashed to 0.53 as drawdowns blew
out to 37%) while the filtered version held together at MAR 1.33. The filter
didn't just win overall; it won specifically in the half it wasn't fit to, and
it won by *fixing the failure mode* (drawdown) rather than by juicing returns.
That's the signature of an edge that generalizes.

**Kept.** This filter shipped.

---

## Attempt 2: the trap — when every combination fails

Encouraged, I ran a broader sweep for further single-parameter improvements over
the same window. Three individual tweaks came back clean, each beating the
baseline *and* passing both walk-forward halves on its own:

- Selling into strength sooner (tightening the extension exit)
- Lowering the minimum-extension entry floor
- Cutting the losing-position time stop from 45 to 20 days

Three independent, individually-validated wins. The obvious move is to combine
them — surely three good ingredients make a better strategy.

They don't. **Every pairing and the full triple produced gorgeous full-window
numbers and then failed the second half.** The three-way combination hit a MAR
of 1.54 over the full window and 1.90 in the first half — and then only 1.24 in
the validation half, with second-half CAGR *below* the baseline it was supposed
to beat.

This is the textbook overfitting signature, and it has a mechanical explanation.
All three tweaks harvest the *same* underlying edge: faster capital recycling on
a market where momentum names turn over quickly. Individually, each captures a
slice of that edge. Stacked, they don't add — they *over-rotate*, churning
capital past the point of diminishing returns, and the excess churn is exactly
the kind of behavior that's tuned to the training regime and doesn't survive a
regime change.

The lesson I took from this — and now apply as a rule — is: **adopt at most one
tweak from a family of tweaks that exploit the same mechanism.** Individual
validation is necessary but not sufficient; the combination has to clear the bar
independently, and here it never did.

---

## Attempt 3: the curve fit that topped the leaderboard

The most dangerous failure wasn't the combination trap — it was a single change
that looked *unambiguously* like the best idea I'd had.

I ran a wave of fourteen structural experiments: different ranking formulas,
entry-timing rules, exit mechanisms, position sizing, regime filters. One stood
out. A **Chandelier exit** — trail the stop at the recent peak minus three times
the 14-day Average True Range, replacing the fixed percentage trail — produced
the best full-window MAR of the entire wave:

![Full-window MAR ranking across the wave-3 variants](../assets/full_window_trap.png)

| Variant | Full-window CAGR | Max DD | Full-window MAR |
|---|---|---|---|
| **Chandelier exit** | **28.79%** | 23.32% | **1.23** |
| Breadth filter | 26.04% | 22.94% | 1.14 |
| Baseline (incumbent) | 25.80% | 23.73% | 1.09 |
| Ext-tighten exit | 24.17% | 23.73% | 1.02 |
| ROC / volatility ranking | 11.99% | 17.96% | 0.67 |

Ranked purely on the full-window scoreboard, the Chandelier exit wins. If I
promoted strategies by leaderboard position — as an enormous amount of published
backtesting effectively does — this ships.

It shouldn't, and the walk-forward is why:

![Walk-forward MAR by half for baseline, quality filter, and chandelier exit](../assets/walk_forward_mar.png)

| Window | Variant | MAR |
|---|---|---|
| 2016–2020 (train) | baseline | **1.52** |
| 2016–2020 (train) | Chandelier | 1.34 |
| 2021–2026 (validate) | baseline | 1.33 |
| 2021–2026 (validate) | Chandelier | 1.32 |

Split the record in half and the story inverts. In the *first* half the baseline
was the better risk-adjusted strategy (MAR 1.52 vs 1.34). In the *second* half
they're essentially tied (1.33 vs 1.32). The Chandelier's entire full-window
advantage is concentrated in the back half of the sample — its CAGR edge there is
real for *that* stretch, but it isn't a stable, both-halves improvement the way
the quality filter was. Put the two winners side by side and the contrast is the
whole point of the chart above: the green pair (quality filter) is tall in *both*
halves; the red pair (Chandelier) is not better than the incumbent in either.

There were two more strikes against it. The Chandelier version generated **30%
more trades** (956 vs 735) — real, unmodeled cost in commissions and slippage
that the backtest happily ignores. And the ATR trail fired *more* damage-control
exits (101 vs 74), because an ATR-scaled stop whipsaws on exactly the volatile
names momentum strategies live on. A better number on paper, bought with turnover
the paper doesn't charge you for.

**Rejected.** It ranked first and I threw it out, because ranking first on the
window you optimized against is not evidence of anything.

---

## The scoreboard

| Attempt | Full-window verdict | Walk-forward verdict | Decision |
|---|---|---|---|
| 52-week-high quality filter | Best MAR at chosen threshold | Wins **both** halves; fixes the drawdown failure mode | **Ship** |
| Three "faster recycling" tweaks | Each wins individually; combos look great | Combos fail the validation half | **Ship at most one, never the stack** |
| Chandelier ATR exit | Ranks #1 on the full window | Loses train half, ties validate half; +30% turnover | **Reject** |

The through-line: the full-window column is *wrong three times out of three*
about what to do. Every real decision was made in the walk-forward column.

---

## Lessons for anyone who evaluates models

None of this is specific to trading. The same failure modes show up anywhere you
tune parameters against a fixed dataset and report the result — model selection,
A/B analysis, any "we tried a bunch of configs and picked the best one" workflow.

1. **The metric you optimized is not evidence.** A score computed on the data you
   tuned against measures how well you memorized it, not how well it
   generalizes. Hold out data the selection never touches, and let *that* number
   make the decision.

2. **Individually-valid changes can combine into an overfit whole.** Three tweaks
   that each pass validation separately failed together here because they
   exploited the same underlying mechanism and stacked past the point of real
   edge. Validate the combination independently; don't assume additivity.

3. **Distinguish "wins everywhere" from "wins on average."** The quality filter
   won in both halves. The Chandelier exit won on average but only because of one
   half. A single aggregate number can't tell these apart — you have to slice the
   record and look.

4. **Count the costs the backtest ignores.** A 30%-higher trade count is a real
   expense (commissions, slippage) that a frictionless simulation shows as free.
   The best-looking result was partly an accounting illusion.

5. **Rank on robustness, not on the leaderboard.** The change that topped the
   full-window scoreboard was the one I rejected. If your promotion criterion is
   "highest score on the optimization window," you will systematically ship your
   overfits.

The uncomfortable truth is that a good validation process mostly produces
*rejections*. Of the improvements explored across these waves, one shipped and
more than a dozen were thrown out — several of which looked, on the headline
number, better than the thing I kept. That ratio isn't a sign the process is too
strict. It's the process working. The whole job is to be the person who throws
out their own best-looking idea when the out-of-sample data says to.

---

*Sources: the numbers in this write-up are transcribed from the strategy's
research logs — `rs_extension_can.md` (headline results, quality-filter tuning,
walk-forward table), `rs_extension_can_wave3_experiments.md` (structural
experiment results and the Chandelier walk-forward), and the associated tuning
notes. Charts are regenerated from those figures by
[`assets/make_charts.py`](../assets/make_charts.py). Parameter names and swept
ranges are shown; specific live production values are omitted.*
