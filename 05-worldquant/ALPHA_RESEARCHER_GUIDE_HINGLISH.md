# Complete Alpha Researcher Guide (Zero se Pro — Hinglish Edition)

**Author / Journey:** Sachin Kumar (`SK13724`) — `0` alphas se **`56` submitted alphas**, **WorldQuant BRAIN Challenge - India Rank `186 / 888`**, aur **Sygnal Winter Sprint** ke real lessons.

> **Is guide ka maksad:** Sirf scripts chalana nahi, balki ek **real Alpha Researcher ki tarah sochna** — taaki tum kisi bhi platform (WorldQuant BRAIN, Sygnal, CrunchDAO, ya interview) par **bilkul scratch se** apna hypothesis bana sako, data check kar sako, noise aur asli signal mein farak kar sako, aur fail hoti hui alpha ko khud diagnose karke pass kara sako.

---

## Part 1: "When You Start Researching From Scratch, How Do You Actually Begin?"

Ek aam beginner sabse badi galti kya karta hai? Woh platform kholke seedha random formula likhna shuru kar deta hai (`ts_rank(a) * ts_zscore(b)`). **Asli researcher kabhi formula se shuru nahi karta — woh 3 cheezon se shuru karta hai:**

### Step 1: Market Inefficiency / Story Socho ("Trade ke dusri taraf bewakoof kaun hai?")
Har consistent profit kisi dusre participant ki galti, majboori, ya delay se aata hai:
- **Panic / Fear:** Jab log darte hain toh option protection mehenga kharidte hain.
- **Overreaction:** Jab news ya social buzz aata hai toh retail traders bina soche price ko bahut upar/neeche kheench dete hain.
- **Slow Diffusion:** Jab company ke fundamentals/analyst estimates badalte hain toh bada paisa ek din mein nahi lagta — weeks lagte hain.
- **Forced / Liquidity Flow:** Small-caps, index rebalancing, ya intraday open/close par log majboori mein trade karte hain.

### Step 2: Data Khol Ke Pehle Uska Swabhav (Nature) Dekho
Koi bhi formula likhne se pehle data ke 4 basic checks karo:
1. **Missing values (`NaN%`) & Frequency:** Quarterly data (`actual_cashflow_per_share_value_quarterly`) saal mein sirf 4 baar update hota hai — bina `ts_backfill(..., 15)` lagaye adha universe blank rahega.
2. **Units & Scale-Invariance:** Raw `operating_income` ya `ebitda` ek ₹5 lakh crore ki company aur ₹5,000 crore ki company mein compare nahi ho sakta. Hamesha `close`, `cap`, `assets`, ya `enterprise_value` se divide karke **yield / ratio** banao (`cfps / close`, `ebitda / ev`).
3. **Numerical Stability (`/` vs `-`):**
   - *Real Example (`vrp_120`):* Jab humne `implied_volatility_call_120 / (parkinson_volatility_120 + 0.01)` likha, toh `50` mein se `49` simulations timeout/error ho gayin kyunki small denominator par math unstable ho rahi thi. Jaise hi divide hata ke **minus (`iv - rv`)** kiya, seedha **20 alphas pass** ho gayin (`A1rePm8Q`: `Sharpe 2.17, Fitness 1.81, SC 0.4268`)!
4. **Asset Type & Distribution Check (Sygnal `E5/D3` Real Example):**
   - Jab humne Sygnal par `S1..S12` ka `min / max / 1-tick vol` check kiya, toh dikha ki `S2/S3/S4` options jaise hain (`500–1350 bps` per 5-min bar, intraday decay karte hain) jabki `S1/S5–S12` normal assets (`1–5 bps` vol). Aur `S2 f33` mein `0` long / `7,811` short the — matlab woh alpha nahi, sirf falling instrument ko short karne ka beta tha!

---

## Part 2: Har Hypothesis jo Humne Use Ki (Zero se 56 Alphas tak)

Yeh woh **exact hypotheses** hain jo tumhare submitted alphas ke peeche hain — har ek ki economic story aur real example:

| # | Family / Hypothesis | Economic Story (Kyun Chalta Hai?) | Tumhara Real Winner |
|---|---|---|---|
| 1 | **Option IV Skew** (`call_IV - put_IV`) | Dar ke time log Puts mehenga kharidte hain (skew negative hota hai). Jab Call vs Put IV spread extreme ho, smart money fear fade karta hai. | **`58A8JPe6`** (`S=2.84, F=3.60, Margin=95.7 bps`) |
| 2 | **Volatility Risk Premium (`vrp_120`)** (`call_120 - parkinson_120`) | Option implied vol aksar realized vol se mehengi hoti hai. Jab gap abnormal ho, stock relative outperform / mean-revert karta hai. | **`A1rePm8Q`** (`S=2.17, F=1.81, SC=0.4268`) |
| 3 | **IV Term Structure** (`30d - 120d` Call/Put) | Short-term panic (30d IV) vs long-term baseline (120d IV) — event fear spike hone par short-term vol mean-revert hoti hai. | **`ZYdWROrQ`** (`S=1.92, F=1.24`), **`9qdAqpoK`** (`S=1.57`) |
| 4 | **Analyst Forward/Actual Cashflow & EPS Yield** (`cfps / close`, `eps / close`) | Company ka actual ya expected cashflow/EPS share price ke hisaab se zyada ho toh share undervalued hai (value drift). | **`npe7wLeE`** (`S=2.32, F=1.75`), **`e7VWG7ag`** (`S=2.07, F=1.91`) |
| 5 | **Analyst Dispersion (`cfps_disp`)** (`-(cfps_high - cfps_low) / |mean|`) | Jab analysts aapas mein confuse hon (high dispersion), uncertainty zyada hoti hai; low-dispersion stable companies better risk-adjusted return deti hain. | **`2rXKoE75`** (`S=1.90, F=1.27, SC=0.5214`) |
| 6 | **Analyst Coverage (`cfps_coverage`)** (`anl4_afv4_cfps_number`) | Kitne analysts track kar rahe hain — institutional attention & information transparency edge (completely orthogonal to earnings value!). | **`E58VjPRK`** (`S=1.56, F=1.04, SC=0.3910`) |
| 7 | **Fundamental Value (`ebitda / ev`, `ROA`)** | Operating cash profit vs total Enterprise Value (`ebitda / ev`) ya asset efficiency (`oi / assets`) — quality companies weak companies ko harati hain. | **`kqWr83O6`** (`S=2.05, F=1.51`), **`N1Jx1YlE`** (`S=1.73`) |
| 8 | **News & Social Buzz Overreaction** (`nws12_afterhsz_sl`, `scl12_buzz`) | After-hours news ya retail buzz spike par price overreact karta hai; smooth karke 2–3 day reversal ke saath trade karne par mean-reversion edge milta hai. | **`Vkmg06AM`** (`S=1.97, F=1.15, SC=0.5730`), **`3qkrdzqO`** (`S=1.80`) |
| 9 | **Dividend Yield (`af_div_value / close`)** | High dividend yield + short-term dip — income-backed value floor. | **`rKNwpZpE`** (`S=1.39, F=1.08`, `70/30` factor-heavy!) |
| 10 | **Intraday Microstructure (`vwap_range`, `pv1`)** | Close vs VWAP position normalized by high-low range + volume surge — intraday buying/selling exhaustion. | `YPEqW7zl` (`S=1.84`), `N1JmnXp8` (`S=1.77`) |

---

## Part 3: Idea ko Aage Kaise Badhate Hain? (2-Leg Architecture)

### Akela Factor Kyun Fail Hota Hai?
- **Sirf Slow Fundamental (`ebitda / ev`):** Sharpe `1.3` aata hai, par Turnover sirf `~5%` hota hai → BRAIN **`LOW_FITNESS`** deta hai (capital fast enough rotate nahi ho raha).
- **Sirf Fast Reversal (`-ts_delta(close, 3)`):** Turnover `~70%` hota hai → transaction costs profit kha jaate hain.

### 2-Leg Combination Kyun Jeetta Hai?
> *"Uss saste/strong share ko TAB khareedo jab woh pichle 3 din mein thoda gira ho (`buy quality on a dip`)."*

Standard clean pipeline:
```text
scale(winsorize(group_neutralize(
    rank(ts_zscore(ts_backfill(FACTOR, 15), 60)) + rank(ts_zscore(-ts_delta(close, 3), 10)),
    industry
), std=2.5))
```
1. **`ts_zscore(..., 60)`:** Stock ko uske *khud ke* pichle 60 din se compare karta hai (level bias hatata hai).
2. **`rank(A) + rank(B)` (Add, NEVER Multiply):** Multiply (`rank(A) * rank(B)`) karne se `0.1 * 0.1 = 0.01` ho jaata hai aur saare weights chipak ke Returns maar dete hain (**Scale Trap**). Addition spread bachata hai.
3. **`group_neutralize(..., industry / subindustry)`:** Sector bias hatata hai taaki tum sirf peer-vs-peer stock selection pe bet karo.
4. **`winsorize(std=2.5)` + `Decay` + `Truncation`:** Outliers cut karta hai, daily churn smooth karta hai (`Decay 25–35`), aur single-stock risk cap karta hai (`Trunc 0.05–0.06`).

---

## Part 4: Genuine Signal vs. Noise Kaise Pehchanein? (6-Point Litmus Test)

Yeh har quant interview ka sabse important sawaal hai. Ek signal asli tabhi hai jab yeh **6 checks** pass kare:

1. **1-Line Economic Reason:** Tum bina math ke explain kar sako ki trade *kyun* paisa banayega.
2. **Parameter Plateau (Needle Nahi Hona Chahiye):** Agar `Decay = 20, 25, 30, 35` sab pe `Sharpe ~ 1.6–2.0` hai, toh signal real hai. Agar sirf `Decay = 27` pe chalta hai aur `25` pe collapse hota hai, toh woh noise/overfit hai.
3. **Cross-Neutralization Stability:** `INDUSTRY`, `SUBINDUSTRY`, aur `MARKET` — teeno ya kam se kam 2 pe positive structure dikhna chahiye.
4. **Year-by-Year Consistency:** Profit kisi 1 crazy saal (e.g., 2020 COVID) se nahi aana chahiye; har saal positive/steady ho.
5. **Sub-Universe Liquidity (`SubUniv PASS`):** Sirf chhote illiquid stocks pe nahi, liquid large-caps mein bhi edge chalni chahiye.
6. **Out-of-Sample / Cross-Symbol Consistency (Sygnal Real Lesson!):**
   - *Case 1 (`S4 -f2`):* Visible 124 days (`5723–5902`) pe **`5.08` Sharpe**, lekin 480 hidden OOS days pe **`0.15` Sharpe**! Kyun? Kyunki `f2` ka sign baaki symbols (`S5–S11`) par ulta tha — sirf ek lucky slice par overfit tha.
   - *Case 2 (`S4 +z_f37`):* Raw `f37` ka Spearman IC `+0.157` tha, par `rolling(150)` z-score lagane par `S4` pe **`-2.38` Sharpe** aaya kyunki `f37` ka level intraday time-trend se juda tha aur rolling detrending ne sign palat diya!
   - **Seekh:** Hamesha `train <= T` par fit/check karo aur `val > T` (plus multiple symbols) par verify karo!

---

## Part 5: When an Alpha Doesn't Perform Well — Exact Debugging Guide

Jab alpha fail ho, toh andhadhund operators mat badlo. Failure mode padho aur **surgical fix** lagao:

| Failure Symptom | Asli Kaaran | Exact Fix |
|---|---|---|
| **Sharpe Strongly Negative (`< -1.2`)** | Hypothesis ka sign ulta hai (trend vs reversal). | `-1 *` lagao aur confirm karo ki ulta logic economically valid hai. |
| **Good Sharpe, Low Fitness, High Turnover (`> 45%`)** | Fast leg daily noise pe overtrade kar raha hai; costs profit kha rahe hain. | Fast leg ko `ts_decay_linear(..., 10..20)` se smooth karo, `Decay` badhao (`10 -> 30`), ya slow factor ka weight badhao (`w70_30`). |
| **Good Sharpe, Low Fitness, Low Turnover (`< 12%`)** | Signal bahut slow/stale hai; alpha opportunity miss ho rahi hai. | `ts_zscore` window chhota karo (`120 -> 20..60`), `Decay` kam karo (`40 -> 15`), ya multiplicative rank hata ke `+` lagao. |
| **Sub-Universe FAIL / Concentration FAIL** | Edge sirf small-caps ya ek sector bias mein hai. | `MARKET` ki jagah `INDUSTRY` / `SUBINDUSTRY` neutralization lagao, `winsorize(2.5)` use karo, ya `bucket(rank(cap))` use karo. |
| **Self-Correlation FAIL (`> 0.70`)** | Tumhare existing portfolio se zyada overlap (jaise 55 alphas jo `-ts_delta(close, 3)` pe hain!). | **1)** `+10%` Sharpe Ladder (next rung `>= 1.10x` prev Sharpe). **2)** Factor-heavy weight **`w70_30`** (jaise **`rKNwpZpE`** aaj pass hua!). **3)** Naya second leg (`vwap_range`, `volume/adv20`, ya `rev1/rev6`). |

---

## Part 6: How to Keep Generating New Ideas Long-Term (Without Operator Soup)

Operators (`signed_power`, `ts_rank`) badalne se naye ideas nahi aate — woh sirf same signal ke variants hain. Long-term naye orthogonal alphas banane ke liye **4-Axis Idea Matrix** use karo:

1. **Axis 1 — Data Category Badlo:** Ek hi analyst/EPS family ko 10 baar tweak karne ke bajaye completely alag economic data pe jao: `Options` → `Analyst Coverage` (`SC=0.39`!) → `Analyst Dispersion` → `Short Interest` → `Institutional Holdings` → `Insider Trades` → `News/NLP`.
2. **Axis 2 — Level vs Change vs Dispersion:** Har dataset se 3 alag ideas nikalte hain:
   - *Level (Value):* `cfps / close`
   - *Change (Momentum/Revision):* `ts_delta(eps_mean, 20)`
   - *Dispersion (Disagreement/Risk):* `(cfps_high - cfps_low) / |mean|`
3. **Axis 3 — Conditioning / Regime (`trade_when`):** Kab signal kaam karta hai aur kab nahi? E.g. sirf high-volume days (`volume > adv20`) ya low-volatility regimes (`parkinson_vol` low) par trade karo.
4. **Axis 4 — Horizon & Fast-Leg Diversity:** Agar poora book 3-day close reversal (`-ts_delta(close, 3)`) pe hai, toh naye alphas mein 1-day/6-day/20-day horizons, intraday `(vwap - close)/(high - low)`, ya pure cross-factor pairs (`Factor A + Factor B`) explore karo.

---

## Part 7: Python Research Workflow & 5 Golden Tips

Agar tum Python (Jupyter Notebook / local scripts) mein research karna chahte ho, toh yeh exact pipeline follow karo:

```python
# 1. Data Check: NaN%, distribution, 1-bar volatility
print(df.isna().mean().sort_values(ascending=False).head(10))
vol_bps = df.groupby("date")["mid"].pct_change().std() * 1e4

# 2. Causal Signal (ZERO .bfill() / future leak!)
x = pd.to_numeric(df["f16"], errors="coerce").ffill()
z = (x - x.rolling(150, min_periods=10).mean()) / x.rolling(150, min_periods=10).std()

# 3. Intraday IC Check across MULTIPLE symbols/years
fwd_ret = df.groupby("date")["mid"].shift(-10) / df["mid"] - 1.0
ic = z.corr(fwd_ret, method="spearman")

# 4. Realistic Backtest (next-bar execution + fees + IS/OOS split)
pos = np.where(z > 0.5, 1, np.where(z < -0.5, -1, 0))
held = pd.Series(pos, index=df.index).groupby(df["date"]).shift(1).fillna(0)
ret = df.groupby("date")["mid"].pct_change().fillna(0)
to = held.diff().abs().fillna(held.abs())
net = held * ret - to * 0.0001  # 1 bp cost per trade
daily_pnl = net.groupby(df["date"]).sum()
sharpe = (daily_pnl.mean() / daily_pnl.std()) * np.sqrt(252)
```

### 5 Golden Python Rules:
1. **Kabhi Lookahead Mat Karo:** `StandardScaler().fit(full_df)` ya `.bfill()` kabhi mat lagao — hamesha `train` dates pe fit karo aur `val/test` dates pe test karo.
2. **Long vs Short Balance Check Karo:** Check karo `(held == 1).mean()` aur `(held == -1).mean()` balanced hai ya signal sirf 1 direction mein baitha hai (buy-and-hold drift trap!).
3. **Fees Zaroor Kaato (`1–2 bps`):** Bina fees ke har noisy signal `3.0` Sharpe dikhata hai.
4. **Parameter Plateau Test:** `win=100, 150, 200` teeno pe check karo.
5. **Har Run Log Karo (`brain_runs.csv`):** Har simulation save karo taaki duplicate sims na chalein aur automatically `+10%` Sharpe ladders ban sakein!

---

## Part 8: Interview Live Blueprint ("Open Terminal & Build an Alpha From Scratch")

Agar interviewer bole *"Abhi scratch se ek alpha bana ke dikhao aur explain karo"*, toh yeh 5 steps bolte hue execute karo:
1. **Hypothesis:** *"Main Volatility Risk Premium (`implied_vol - realized_vol`) test kar raha hoon — jab option buyers panic mein IV ko realized vol se bahut upar le jaate hain, stock mean-revert karta hai."*
2. **Data Audit:** *"Pehle check karunga `NaN%`, scale, aur numerical stability (`iv - rv` instead of `iv / rv` taaki zero-denominator issue na aaye)."*
3. **Construction:** *"Slow VRP leg ko 20-day `ts_zscore` se normalize karke, ek fast reversal leg ke saath add karunga (`rank + rank`, not multiply) taaki turnover balanced rahe."*
4. **Risk & Neutralization:** *"`industry` neutralization lagayenge taaki sector bias na rahe, aur `winsorize(2.5)` + `Decay 25–35` + `Trunc 0.06` se outliers aur single-stock weight control karenge."*
5. **Validation & Iteration:** *"Parameter plateau (`Decay 20/25/35`), 5-year consistency, Sub-Universe liquidity, Fitness >= 1.0, aur Self-Correlation <= 0.70 verify karunga. Agar TO high hua toh fast leg smooth karunga; agar SC high hua toh factor weight (`w70_30`) badhaunga."*
