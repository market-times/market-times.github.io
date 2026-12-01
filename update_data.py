"""Fetches latest Indian market prices and writes data.json for index.html."""
import json
import sys
import datetime as dt
import yfinance as yf

IST = dt.timezone(dt.timedelta(hours=5, minutes=30))

INDICES = [("NIFTY 50", "^NSEI"), ("SENSEX", "^BSESN"), ("BANK NIFTY", "^NSEBANK")]

# Large-cap pool used for "Key stocks" and "Nifty movers": NSE symbol -> display name
POOL = {
    "TCS": "TCS", "INFY": "Infosys", "HCLTECH": "HCL Technologies",
    "HDFCBANK": "HDFC Bank", "RELIANCE": "Reliance Industries", "HINDALCO": "Hindalco",
    "ICICIBANK": "ICICI Bank", "SBIN": "State Bank of India", "BHARTIARTL": "Bharti Airtel",
    "ITC": "ITC", "LT": "Larsen & Toubro", "HINDUNILVR": "Hindustan Unilever",
    "KOTAKBANK": "Kotak Mahindra Bank", "AXISBANK": "Axis Bank", "WIPRO": "Wipro",
    "MARUTI": "Maruti Suzuki", "SUNPHARMA": "Sun Pharma", "TITAN": "Titan",
    "BAJFINANCE": "Bajaj Finance", "TATASTEEL": "Tata Steel", "JSWSTEEL": "JSW Steel",
    "ONGC": "ONGC", "NTPC": "NTPC", "POWERGRID": "Power Grid", "ULTRACEMCO": "UltraTech Cement",
    "ASIANPAINT": "Asian Paints", "NESTLEIND": "Nestle India", "M&M": "Mahindra & Mahindra",
    "BAJAJ-AUTO": "Bajaj Auto", "COALINDIA": "Coal India", "BEL": "Bharat Electronics",
    "TECHM": "Tech Mahindra", "ADANIENT": "Adani Enterprises",
}
KEY = ["TCS", "INFY", "HCLTECH", "HDFCBANK", "RELIANCE", "HINDALCO"]


def last_two(ticker):
    """Return (latest price, previous close, latest date) or None."""
    try:
        close = yf.Ticker(ticker).history(period="7d", interval="1d")["Close"].dropna()
    except Exception as e:
        print(f"skip {ticker}: {e}", file=sys.stderr)
        return None
    if len(close) < 2:
        return None
    return float(close.iloc[-1]), float(close.iloc[-2]), close.index[-1]


def pct(p, prev):
    return (p - prev) / prev * 100


def main():
    idx_rows, idx_data = [], {}
    for name, tk in INDICES:
        r = last_two(tk)
        if r is None:
            if name == "NIFTY 50":
                sys.exit("Could not fetch NIFTY 50; keeping old data.json")
            continue
        p, prev, d = r
        idx_data[name] = (p, prev, d)
        idx_rows.append([name, round(p, 2), round(p - prev, 2), round(pct(p, prev), 2)])

    stocks = {}
    for sym in POOL:
        r = last_two(sym + ".NS")
        if r:
            stocks[sym] = (r[0], r[1], pct(r[0], r[1]))

    n_p, n_prev, n_date = idx_data["NIFTY 50"]
    n_pc = pct(n_p, n_prev)

    ranked = sorted(stocks.items(), key=lambda kv: kv[1][2], reverse=True)
    gain = [[POOL[s], round(v[2], 2)] for s, v in ranked[:5]]
    lose = [[POOL[s], round(v[2], 2)] for s, v in ranked[::-1][:5]]
    key_rows = [[POOL[s], f"NSE: {s}", round(stocks[s][0], 2), round(stocks[s][2], 2)]
                for s in KEY if s in stocks]

    com = []
    fx = last_two("USDINR=X")
    if fx:
        paise = (fx[0] - fx[1]) * 100
        word = "weaker" if paise > 0 else "stronger"
        arrow = "&#9660;" if paise > 0 else "&#9650;"
        com.append(["USD / INR", f"{fx[0]:.2f}", f"{arrow} rupee {word} by {abs(paise):.0f} paise"])
    br = last_two("BZ=F")
    if br:
        c = pct(br[0], br[1])
        com.append(["Brent crude", f"about ${br[0]:.0f} / barrel",
                    f"{'&#9650;' if c >= 0 else '&#9660;'} {abs(c):.1f}% {'higher' if c >= 0 else 'lower'} on the day"])

    up = sum(1 for v in stocks.values() if v[2] >= 0)
    dn = len(stocks) - up
    brief = []
    line = f"The Nifty 50 {'rose' if n_pc >= 0 else 'fell'} {abs(n_pc):.2f}% to {n_p:,.2f}"
    if "SENSEX" in idx_data:
        s_p, s_prev, _ = idx_data["SENSEX"]
        line += f", and the Sensex {'rose' if s_p >= s_prev else 'fell'} {abs(pct(s_p, s_prev)):.2f}% to {s_p:,.2f}"
    brief.append(line + ".")
    if ranked:
        brief.append(f"Of the {len(stocks)} large-cap stocks tracked, {up} rose and {dn} fell. "
                     f"{POOL[ranked[0][0]]} led the gainers ({ranked[0][1][2]:+.2f}%) and "
                     f"{POOL[ranked[-1][0]]} was the weakest ({ranked[-1][1][2]:+.2f}%).")

    now = dt.datetime.now(IST)
    out = {
        "asOf": f"{n_date:%A, %d %B %Y} (updated {now:%H:%M} IST)",
        "nifty": {"p": round(n_p, 2), "c": round(n_p - n_prev, 2), "pc": round(n_pc, 2)},
        "brief": brief,
        "idx": idx_rows,
        "stk": key_rows,
        "com": com,
        "gain": gain,
        "lose": lose,
    }
    with open("data.json", "w", encoding="utf-8") as f:
        json.dump(out, f, indent=2)
    print("data.json updated")


if __name__ == "__main__":
    main()
