# What Twelve More Years of History Did to a "Good" Strategy

*A shorter companion to [case study 01](01-killing-an-overfit-strategy.md). Same
theme — don't fool yourself — but a different failure mode: the backtest that's
simply too short to have seen anything bad.*

---

## The strategy that looked finished

The strategy is a monthly ETF rotation across a basket of TSX-listed funds
(broad equity, sectors, bonds, gold). Rank each fund by its 189-day rate of
change, hold the top four equal-weight, and let winners drift until they fall out
of the top four. No explicit market filter — the idea is that gold rotates in as
a risk-off asset on its own when equities weaken, so the rotation *is* the risk
management.

On 2016–2026 daily data it looked done:

| Metric | Value |
|---|---|
| CAGR | +14.6% |
| Max drawdown | 25.2% |
| MAR | 0.58 |
| Benchmark (XIU buy & hold) | +12.8% CAGR, 35.5% DD |

It beat its benchmark in **8 of 10 years**, with lower drawdown. Ship it, right?

The problem is visible the moment you say the window out loud: **2016–2026 is one
bull cycle and one fast COVID crash.** The strategy had never once been run
through a slow, grinding, everything-goes-down bear market — because there wasn't
one in the sample. A backtest can only tell you about the regimes it contains,
and this one was missing the regime that matters most.

---

## Rebuilding the history

So I extended the price history back to 2004 using a second, independent data
source (a yfinance backfill of the same ETFs, dividend- and split-adjusted,
schema-matched to the primary database). Funds enter the ranking as they actually
listed — 8 eligible in 2008, all 15 by 2013 — so there's no survivorship or
look-ahead cheating on universe membership.

Two things fell out immediately, and neither was flattering.

### The edge survived — but shrank by more than half

![ETF rotation: CAGR and drawdown, headline window vs long history](../assets/etf_reality_check.png)

| Window | Strategy CAGR | Benchmark (XIU) CAGR |
|---|---|---|
| 2016–2026 (headline) | +14.6% | +12.8% |
| 2004–2026 (22-year) | +12.3% | +9.7% |
| **2004–2015 (true out-of-sample)** | **+8.7%** | +6.8% |

The 2004–2015 stretch was never seen by any parameter choice — it's genuinely
out of sample. The good news: the strategy still beat its benchmark there, by
about two percentage points. The *idea* is robust. The bad news: the excess
return is far more modest than the headline implies. Over the full 22 years the
edge over the benchmark is about **+2 to +2.5% CAGR**, not the fat spread the
2016–2026 window suggested. That window was simply being kind.

### The drawdown estimate was too optimistic by a third

The headline said 25.2% max drawdown. Running through 2008 told a different
story: **max drawdown was actually 32.6%** (July 2007 peak to March 2009 trough).
Better than buy-and-hold's brutal 47.9%, but a third worse than the number I'd
have planned around.

And the *reason* matters more than the number. The holdings log through the
Lehman autumn showed the strategy sitting in **75% equities plus 25% bonds** —
riding the least-bad falling assets all the way down. The whole premise was that
gold would rotate in and defend the book. But **no gold ETF existed in the
universe in 2008** (the fund lists in late 2010). The strategy's marquee risk
control had never actually been tested in the one event it was designed for. A
relative-momentum system with no absolute-momentum floor will always hold
*something*, even when everything is falling — it just rotates among losers.

---

## Was the edge ever real? A bootstrap check

Two percentage points of annual excess return over 22 years could still be luck —
one fortunate historical path. So rather than trust the single realized sequence,
I ran a **block bootstrap**: resample the monthly excess returns in blocks of six
(blocks preserve short-term autocorrelation that i.i.d. resampling would destroy)
and rebuild thousands of alternate histories to see how often the edge shows up
at all.

![Bootstrap 95% confidence interval for the annual excess return](../assets/etf_bootstrap_ci.png)

- Point estimate: **+2.4% annualized** excess return vs the benchmark
- 95% confidence interval: **[−0.8%, +6.5%]**
- Probability of no edge (edge ≤ 0): **≈ 6%**

Read honestly: the edge is *probably* real — a 6% chance of being zero-or-worse
is not nothing, but it's on the right side. It is emphatically **not** a slam
dunk. The confidence interval crosses zero at its lower bound. This is a
"modest, likely-real ballast" verdict, not an "alpha engine" verdict — and the
bootstrap is what let me say that with a straight face instead of pointing at the
headline CAGR.

---

## The parameter I was proud of was noise

There's a smaller, sharper lesson buried in the long-history run. The strategy
uses a "one-month skip" in its momentum calculation — rank on the 189-day return
but ignore the most recent 21 days, a standard trick to dodge short-term
mean-reversion. I'd treated it as a validated design choice.

The two data sources disagreed on whether the skip helped:

| Data source | No skip | Skip 21 days |
|---|---|---|
| Primary (EODHD) | 16.1% CAGR | 14.5% CAGR |
| yfinance total return | 16.7% CAGR | 17.1% CAGR |

On one vendor's data, no-skip wins. On the other, skip wins. The difference
between "skip" and "no skip" is **smaller than the difference between two data
vendors pricing the same ETFs.** That means the skip parameter isn't capturing a
real market effect — it's within the noise floor of the measurement itself.
Re-tuning it in either direction would be fitting to vendor artifacts. The right
move is to leave it alone and stop pretending it's a meaningful lever. (The same
was true of the exact lookback length: neighboring values from 147 to 231 days
all beat the benchmark out of sample, and two of them beat the "chosen" 189.
There's nothing special about the specific number.)

This is a humbling and useful discipline: **before celebrating a parameter,
check whether the effect you're attributing to it is bigger than your
measurement error.** A shocking amount of the time it isn't.

---

## Lessons

1. **A short backtest is a backtest that hasn't met a crisis.** 2016–2026 never
   contained a slow bear market, so the strategy's headline drawdown was an
   artifact of the sample, not a property of the strategy. If your history
   doesn't include the bad regime, your risk numbers are fiction. Get more
   history before you trust the drawdown.

2. **Edges shrink out of sample — plan for it.** The excess return fell from a
   flattering in-sample spread to a modest ~2–2.5% once measured on data the
   design never saw. Discount every in-sample edge; the honest expectation is
   the out-of-sample one.

3. **Bootstrap the edge, don't eyeball it.** One realized history is one draw
   from a distribution of paths that could have happened. A block bootstrap turns
   "it beat the benchmark" into "here's the probability the edge is real and
   here's how wide the uncertainty is." That reframing is the difference between
   a claim and a guess.

4. **Check that your effect beats your measurement noise.** The skip parameter's
   effect was smaller than the disagreement between two data vendors. Any
   "improvement" inside the noise floor is not signal — it's something to leave
   alone, not to optimize.

5. **Test the risk control in the regime it's for.** The strategy's defensive
   mechanism (gold rotates in) had literally never run during a real crash,
   because the asset didn't exist in the universe yet. A safety feature you've
   never triggered in the scenario it's built for is a hope, not a control.

The strategy wasn't killed — unlike the overfits in
[case study 01](01-killing-an-overfit-strategy.md), the edge here was real. But
it was firmly *demoted*: from "beats its benchmark by a wide margin with a 25%
drawdown" to "modest ballast that delivers roughly benchmark-plus-2% at about
two-thirds of buy-and-hold's pain, and expect a 33% drawdown in the next
2008-class event." That reclassification — from alpha engine to ballast — is
worth more than any amount of parameter tuning, and none of the numbers that made
it possible were visible in the original ten-year window.

---

*Sources: all figures are transcribed from `etf_rotation_can.md` — the final
results table, the "Extended History Evaluation (July 2026)" section (22-year and
true-OOS returns, 2008 drawdown, block bootstrap statistics, and the skip /
lookback vendor-noise findings). Charts are regenerated from those numbers by
[`assets/make_charts.py`](../assets/make_charts.py). The bootstrap chart plots
the reported point estimate and 95% interval only; it does not reconstruct the
full resampled distribution.*
