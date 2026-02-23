import streamlit as st
import yfinance as yf
import pandas_ta as ta
import plotly.graph_objects as go
from datetime import datetime

# পেজ সেটআপ
st.set_page_config(page_title="Gold AI Pro Trader", layout="wide", page_icon="📈")

st.title("💰 Gold (XAU/USD) AI Trading Pro")
st.write(f"সর্বশেষ আপডেট: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")

# ডাটা সংগ্রহের ফাংশন (Rate Limit এড়াতে threads=False ব্যবহার করা হয়েছে)
@st.cache_data(ttl=60) # প্রতি ১ মিনিট পর ডাটা আপডেট হবে
def get_data():
    try:
        df = yf.download(tickers='GC=F', period='5d', interval='15m', threads=False)
        return df
    except:
        return None

df = get_data()

if df is not None and not df.empty:
    # --- এআই এনালাইসিস ইন্ডিকেটর ---
    # ১. RSI (মার্কেট সস্তা না দামী তা বোঝার জন্য)
    df['RSI'] = ta.rsi(df['Close'], length=14)
    
    # ২. EMA 20 (মার্কেট কোন দিকে যাচ্ছে - আপট্রেন্ড না ডাউনট্রেন্ড)
    df['EMA_20'] = ta.ema(df['Close'], length=20)
    
    # ৩. Bollinger Bands (দাম কতটুকু ওঠানামা করতে পারে)
    bbands = ta.bbands(df['Close'], length=20, std=2)
    df = pd.concat([df, bbands], axis=1)

    # সর্বশেষ ডাটা পয়েন্টগুলো
    last_price = round(float(df.iloc[-1]['Close']), 2)
    last_rsi = round(float(df.iloc[-1]['RSI']), 2)
    last_ema = round(float(df.iloc[-1]['EMA_20']), 2)
    upper_band = round(float(df.iloc[-1]['BBU_20_2.0']), 2)
    lower_band = round(float(df.iloc[-1]['BBL_20_2.0']), 2)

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
    
    # BUY সিগন্যাল শর্ত: RSI ৩০ এর নিচে এবং দাম লোয়ার ব্যান্ডের কাছে
    if last_rsi < 35 and last_price < last_ema:
        signal = "STRONG BUY 🚀"
        advice = "গোল্ড এখন অনেক সস্তা এবং সাপোর্ট লেভেলে আছে। দাম বাড়ার প্রবল সম্ভাবনা!"
        st.balloons()
        
    # SELL সিগন্যাল শর্ত: RSI ৭০ এর উপরে এবং দাম আপার ব্যান্ডের কাছে
    elif last_rsi > 65 and last_price > last_ema:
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
    
    # ইন্ডিকেটরগুলো চার্টে যোগ করা
    fig.add_trace(go.Scatter(x=df.index, y=df['EMA_20'], line=dict(color='yellow', width=1), name='EMA 20'))
    
    fig.update_layout(template='plotly_dark', xaxis_rangeslider_visible=False)
    st.plotly_chart(fig, use_container_width=True)

else:
    st.error("Yahoo Finance থেকে ডাটা নিতে সমস্যা হচ্ছে। দয়া করে ১-২ মিনিট পর পেজটি রিফ্রেশ করুন।")

st.caption("Disclaimer: এই এআই টুলটি শুধুমাত্র শিক্ষার উদ্দেশ্যে তৈরি। ট্রেডিংয়ে আর্থিক ঝুঁকি থাকে, তাই বুঝে ইনভেস্ট করুন।")