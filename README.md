# Same Topic, Different Wikipedia Editions

## Team
- [Name 1]: owns Translate and Comprehend
- [Name 2]: owns Bedrock and the Streamlit app

## App
https://[your-app-name].streamlit.app

## Problem
Do the English, German and Hungarian Wikipedia editions describe the same topic
with different sentiment, entities and framing? [Add 2-3 sentences on why this
matters.]

## Data
Intro sections (first ~2,000 characters) of Wikipedia articles in three languages:
| Topic | English | German | Hungarian |
|---|---|---|---|
| [Topic 1] | [link] | [link] | [link] |
| [Topic 2] | [link] | [link] | [link] |

## Method
- **Translate:** German and Hungarian text to English (Comprehend does not support Hungarian).
- **Comprehend:** sentiment, entities and key phrases on the English text.
- **Bedrock (`eu.amazon.nova-micro-v1:0`):** a short framing summary per edition and a comparison across editions.
- The app logs every AWS call (service, operation, request ID, latency, estimated cost) in an "Under the hood" panel.
- Analysis notebook: [link to your notebook or script]

## Results
### Table 1: Sentiment by topic and language
[paste table or screenshot]

### Chart 1: Average negative sentiment per edition
[chart image]

### Table 2: Top entities and key phrases per edition
[paste table or screenshot]

## Conclusion
[What you found: which editions are more negative, which entities differ, what the
Bedrock summaries say about framing. Mention limitations, e.g. translation can change
sentiment and small sample size.]

## Costs
- Translate, [N] characters: $[x]
- Comprehend, [N] units: $[x]
- Bedrock, [N] calls: $[x]
- **Total: $[x]** (under the $5 limit)