import hmac
import math
import os
import time

import boto3
import pandas as pd
import streamlit as st
from botocore.exceptions import ClientError

st.set_page_config(page_title="Wikipedia framing across languages", layout="wide")

# ---------------------------------------------------------------- login
if not st.session_state.get("auth"):
    st.title("Login")
    u = st.text_input("Username")
    p = st.text_input("Password", type="password")
    if st.button("Log in"):
        eu = os.environ.get("APP_USERNAME", "")
        ep = os.environ.get("APP_PASSWORD", "")
        if eu and ep and hmac.compare_digest(u.encode(), eu.encode()) \
                and hmac.compare_digest(p.encode(), ep.encode()):
            st.session_state.auth = True
            st.rerun()
        else:
            st.error("Wrong username or password")
    st.stop()

# ---------------------------------------------------------------- config
REGION = "eu-west-1"
MODELS = ["eu.amazon.nova-micro-v1:0", "eu.amazon.nova-lite-v1:0"]
LANGS = {"en": "English", "de": "German", "hu": "Hungarian"}

# Price table (USD). Check the AWS pricing pages; these are estimates.
PRICES = {
    "translate_per_char": 15 / 1_000_000,          # $15 per 1M characters
    "comprehend_per_unit": 0.0001,                 # per 100 chars, min 3 units/request
    "eu.amazon.nova-micro-v1:0": (0.000035, 0.00014),  # (input, output) per 1K tokens
    "eu.amazon.nova-lite-v1:0": (0.00006, 0.00024),
}

if "calls" not in st.session_state:
    st.session_state.calls = []
    st.session_state.rows = []
    st.session_state.comparisons = {}


# ---------------------------------------------------------------- boto3 hooks
def _before(model, params, request_signer, context, **kw):
    context["t0"] = time.perf_counter()


def _after(http_response, parsed, model, context, **kw):
    ms = (time.perf_counter() - context.get("t0", time.perf_counter())) * 1000
    st.session_state.calls.append({
        "service": model.service_model.service_name,
        "operation": model.name,
        "request_id": parsed.get("ResponseMetadata", {}).get("RequestId", ""),
        "latency_ms": round(ms),
        "status": parsed.get("Error", {}).get("Code", "OK"),
        "est_cost_usd": 0.0,
    })


def client(service):
    # No keys here: boto3 reads AWS_ACCESS_KEY_ID etc. from the environment.
    c = boto3.client(service, region_name=REGION)
    c.meta.events.register("before-call.*.*", _before)
    c.meta.events.register("after-call.*.*", _after)
    return c


def set_cost(cost):
    st.session_state.calls[-1]["est_cost_usd"] = cost


def safe(fn, **kwargs):
    try:
        return fn(**kwargs)
    except ClientError as e:
        err = e.response["Error"]
        st.error(f"AWS error {err['Code']}: {err['Message']}")
        return None


# ---------------------------------------------------------------- AWS wrappers
def translate(text, lang):
    r = safe(client("translate").translate_text, Text=text,
             SourceLanguageCode=lang, TargetLanguageCode="en")
    if r:
        set_cost(len(text) * PRICES["translate_per_char"])
        return r["TranslatedText"]


def comprehend(text):
    c = client("comprehend")
    units = max(3, math.ceil(len(text) / 100))
    cost = units * PRICES["comprehend_per_unit"]
    out = {}
    s = safe(c.detect_sentiment, Text=text, LanguageCode="en")
    if not s:
        return None
    set_cost(cost)
    out["sentiment"] = s["Sentiment"]
    out["scores"] = s["SentimentScore"]
    e = safe(c.detect_entities, Text=text, LanguageCode="en")
    if e:
        set_cost(cost)
        ents = sorted(e["Entities"], key=lambda x: -x["Score"])
        out["entities"] = list(dict.fromkeys(x["Text"] for x in ents))[:6]
    k = safe(c.detect_key_phrases, Text=text, LanguageCode="en")
    if k:
        set_cost(cost)
        ph = sorted(k["KeyPhrases"], key=lambda x: -x["Score"])
        out["phrases"] = list(dict.fromkeys(x["Text"] for x in ph))[:6]
    return out


def bedrock(prompt, model):
    r = safe(client("bedrock-runtime").converse, modelId=model,
             messages=[{"role": "user", "content": [{"text": prompt}]}],
             inferenceConfig={"maxTokens": 350, "temperature": 0.2})
    if not r:
        return None
    pin, pout = PRICES[model]
    u = r["usage"]
    set_cost(u["inputTokens"] / 1000 * pin + u["outputTokens"] / 1000 * pout)
    return r["output"]["message"]["content"][0]["text"]


# ---------------------------------------------------------------- UI
st.title("Same topic, different Wikipedia editions")
st.caption("Translate -> Comprehend -> Bedrock. Paste the intro of each edition.")
model = st.sidebar.selectbox("Bedrock model", MODELS)
if st.sidebar.button("Log out"):
    st.session_state.auth = False
    st.rerun()

topic = st.text_input("Topic", "Chernobyl disaster")
texts, urls = {}, {}
cols = st.columns(3)
for col, (code, name) in zip(cols, LANGS.items()):
    with col:
        urls[code] = st.text_input(f"{name} URL", key=f"u_{code}")
        texts[code] = st.text_area(f"{name} intro (max ~2000 chars)", height=220,
                                   key=f"t_{code}")

if st.button("Analyze", type="primary"):
    if not topic or not all(t.strip() for t in texts.values()):
        st.warning("Fill in a topic and all three texts.")
    else:
        summaries = {}
        with st.spinner("Calling AWS..."):
            for code, raw in texts.items():
                raw = raw.strip()[:2000]
                en = raw if code == "en" else translate(raw, code)
                if not en:
                    continue
                res = comprehend(en[:4000])
                if not res:
                    continue
                summ = bedrock(
                    f"In 2-3 sentences, describe how this encyclopedia intro frames "
                    f"the topic '{topic}' (tone, what it emphasizes, what it leaves "
                    f"out):\n\n{en}", model)
                summaries[code] = summ or ""
                st.session_state.rows.append({
                    "topic": topic, "language": LANGS[code],
                    "sentiment": res["sentiment"],
                    "positive": res["scores"]["Positive"],
                    "negative": res["scores"]["Negative"],
                    "neutral": res["scores"]["Neutral"],
                    "mixed": res["scores"]["Mixed"],
                    "entities": "; ".join(res.get("entities", [])),
                    "key_phrases": "; ".join(res.get("phrases", [])),
                    "framing_summary": summ or "",
                })
            if len(summaries) == 3:
                joined = "\n\n".join(f"{LANGS[c]}: {s}" for c, s in summaries.items())
                cmp_ = bedrock(
                    f"Three language editions of Wikipedia describe '{topic}'. Their "
                    f"framing summaries are below. In 3-4 sentences, say how the "
                    f"framing differs between editions.\n\n{joined}", model)
                st.session_state.comparisons[topic] = cmp_ or ""

# ---------------------------------------------------------------- results
if st.session_state.rows:
    df = pd.DataFrame(st.session_state.rows)
    st.header("Results")
    st.subheader("Sentiment by topic and language")
    st.dataframe(df[["topic", "language", "sentiment", "positive", "negative",
                     "neutral", "mixed"]], use_container_width=True)
    st.subheader("Average negative sentiment per edition")
    st.bar_chart(df.groupby("language")["negative"].mean())
    st.subheader("Entities, key phrases and framing")
    st.dataframe(df[["topic", "language", "entities", "key_phrases",
                     "framing_summary"]], use_container_width=True)
    for t, c in st.session_state.comparisons.items():
        st.markdown(f"**{t}:** {c}")
    st.download_button("Download results CSV", df.to_csv(index=False),
                       "results.csv", "text/csv")

# ---------------------------------------------------------------- under the hood
st.header("Under the hood")
if st.session_state.calls:
    calls = pd.DataFrame(st.session_state.calls)
    st.dataframe(calls, use_container_width=True)
    ok = calls[calls.status == "OK"]
    st.write(f"**{len(ok)} successful calls** | estimated cost this session: "
             f"**${calls.est_cost_usd.sum():.4f}**")
    st.write(ok.groupby("service").size().rename("successful calls"))
    st.download_button("Download call log CSV", calls.to_csv(index=False),
                       "aws_calls.csv", "text/csv")
else:
    st.info("No AWS calls yet.")