import streamlit as st
import yfinance as yf
import pandas_ta as ta
import plotly.graph_objects as go
import pandas as pd
from datetime import datetime

# পেজ সেটআপ
st.set_page_config(page_title="Gold AI Pro Trader", layout="wide", page_icon="📈")

st.title("💰 Gold (XAU/USD) AI Trading Pro")
st.write(f"সর্বশেষ আপডেট: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")

# ডাটা সংগ্রহের ফাংশন (Rate Limit এড়াতে cache এবং backup symbol ব্যবহার করা হয়েছে)
@st.cache_data(ttl=60) 
def get_data():
    try:
        # প্রথমে গোল্ড ফিউচারস (GC=F) চেষ্টা করবে
        df = yf.download(tickers='GC=F', period='5d', interval='15m', progress=False)
        
        # যদি GC=F ডাটা না দেয়, তবে GLD (Gold ETF) চেষ্টা করবে
        if df is None or df.empty:
            df = yf.download(tickers='GLD', period='5d', interval='15m', progress=False)
        
        return df
    except Exception as e:
        return None

df = get_data()

if df is not None and not df.empty:
    # ডাটা প্রসেসিং
    # অনেক সময় yfinance মাল্টি-ইনডেক্স কলাম দেয়, সেটা ঠিক করা
    if isinstance(df.columns, pd.MultiIndex):
        df.columns = df.columns.get_level_values(0)

    # --- এআই এনালাইসিস ইন্ডিকেটর ---
    df['RSI'] = ta.rsi(df['Close'], length=14)
    df['EMA_20'] = ta.ema(df['Close'], length=20)
    
    # Bollinger Bands
    bbands = ta.bbands(df['Close'], length=20, std=2)
    df = pd.concat([df, bbands], axis=1)

    # সর্বশেষ ডাটা পয়েন্টগুলো
    last_price = round(float(df['Close'].iloc[-1]), 2)
    last_rsi = round(float(df['RSI'].iloc[-1]), 2)
    last_ema = round(float(df['EMA_20'].iloc[-1]), 2)

    # --- ড্যাশবোর্ড ডিসপ্লে ---
    col1, col2, col3 = st.columns(3)
    col1.metric("Current Price", f"${last_price}")
    col2.metric("RSI (Strength)", last_rsi)
    col3.metric("Trend (EMA 20)", f"${last_ema}")

    st.divider()

    # --- অ্যাডভান্সড এআই সিগন্যাল লজিক ---
    st.subheader("🤖 AI Smart Signal")
    
    signal = "NEUTRAL ⚖️"
    advice = "মার্কেট এখন মাঝামাঝি অবস্থায় আছে। কোনো স্পষ্ট সিগন্যাল নেই।"
    
    # BUY সিগন্যাল শর্ত: RSI ৩৫ এর নিচে
    if last_rsi < 35:
        signal = "STRONG BUY 🚀"
        advice = "গোল্ড এখন সস্তা (Oversold) এবং সাপোর্ট লেভেলে আছে। দাম বাড়ার সম্ভাবনা বেশি!"
        st.balloons()
        
    # SELL সিগন্যাল শর্ত: RSI ৬৫ এর উপরে
    elif last_rsi > 65:
        signal = "STRONG SELL 📉"
        advice = "গোল্ড এখন দামী (Overbought)। এখান থেকে দাম কমার সম্ভাবনা বেশি।"

    # সিগন্যাল বক্স দেখানো
    if "BUY" in signal:
        st.success(f"**SIGNAL: {signal}**\n\n{advice}")
    elif "SELL" in signal:
        st.error(f"**SIGNAL: {signal}**\n\n{advice}")
    else:
        st.warning(f"**SIGNAL: {signal}**\n\n{advice}")

    # --- ক্যান্ডেলস্টিক চার্ট ---
    st.subheader("📊 Live Technical Chart")
    fig = go.Figure(data=[go.Candlestick(x=df.index,
                open=df['Open'], high=df['High'],
                low=df['Low'], close=df['Close'], name='Price')])
    
    fig.add_trace(go.Scatter(x=df.index, y=df['EMA_20'], line=dict(color='yellow', width=1.5), name='EMA 20'))
    
    fig.update_layout(template='plotly_dark', xaxis_rangeslider_visible=False, height=600)
    st.plotly_chart(fig, use_container_width=True)

else:
    st.error("Yahoo Finance থেকে ডাটা পাওয়া যাচ্ছে না। এটি মার্কেট বন্ধ থাকার কারণে বা টেকনিক্যাল সমস্যার কারণে হতে পারে। ১-২ মিনিট পর রিফ্রেশ দিন।")

st.caption("Disclaimer: এটি একটি এআই টুল। গোল্ড ট্রেডিং ঝুঁকিপূর্ণ, তাই সাবধানে ট্রেড করুন।")