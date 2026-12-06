# Same Topic, Different Wikipedia Editions

## Team
- Olsa Fejzullahu: owns Translate and Comprehend
- Laman Huseynova: owns Bedrock and the Streamlit app

## App
https://de-assignment-olsa-laman-9kc8p7axqjmkfudj24niiv.streamlit.app/

## Problem
Do the English, German and Hungarian Wikipedia editions describe the same topic
with different sentiment, entities and framing?

Wikipedia is often treated as a neutral, shared source, but each language edition is
written and edited by a different community with its own history and stakes. For
politically or economically charged topics (such as Brexit, the euro or the
Russo-Ukrainian war), a reader's language may shape which facts, people and tone they
meet first. This project compares the lead section of six articles across the three
editions and checks three things: the overall sentiment, the entities and key phrases
that are emphasized, and how a language model summarizes the framing of each edition.

Hypothesis: sentiment differs little, and the editions differ more in emphasis.

## Data
Intro sections (first ~2,000 characters) of Wikipedia articles in three languages:
| Topic | English | German | Hungarian |
|---|---|---|---|
| Brexit | https://en.wikipedia.org/wiki/Brexit | https://de.wikipedia.org/wiki/EU-Austritt_des_Vereinigten_K%C3%B6nigreichs | https://hu.wikipedia.org/wiki/Brexit |
| Chernobyl disaster | https://en.wikipedia.org/wiki/Chernobyl_disaster | https://de.wikipedia.org/wiki/Nuklearkatastrophe_von_Tschernobyl | https://hu.wikipedia.org/wiki/Csernobili_atomer%C5%91m%C5%B1-baleset |
| European Union | https://en.wikipedia.org/wiki/European_Union | https://de.wikipedia.org/wiki/Europ%C3%A4ische_Union | https://hu.wikipedia.org/wiki/Eur%C3%B3pai_Uni%C3%B3 |
| Climate change | https://en.wikipedia.org/wiki/Climate_change | https://de.wikipedia.org/wiki/Klimawandel | https://hu.wikipedia.org/wiki/%C3%89ghajlatv%C3%A1ltoz%C3%A1s |
| Euro | https://en.wikipedia.org/wiki/Euro | https://de.wikipedia.org/wiki/Euro | https://hu.wikipedia.org/wiki/Eur%C3%B3 |
| Russo-Ukrainian war | https://en.wikipedia.org/wiki/Russo-Ukrainian_war | https://de.wikipedia.org/wiki/Russisch-Ukrainischer_Krieg | https://hu.wikipedia.org/wiki/Orosz%E2%80%93ukr%C3%A1n_h%C3%A1bor%C3%BA |

## Method
- **Translate:** German and Hungarian text to English (Comprehend does not support Hungarian).
- **Comprehend:** sentiment, entities and key phrases on the English text.
- **Bedrock (`eu.amazon.nova-micro-v1:0`):** a short framing summary per edition and a comparison across editions.
- The app logs every AWS call (service, operation, request ID, latency, estimated cost) in an "Under the hood" panel.
- Analysis notebook: (https://github.com/olsafejzullahu1/DE-assignment-olsa-laman/blob/main/streamlit_app.py)

## Results
### Table 1: Sentiment by topic and language
| topic | language | sentiment | positive | negative | neutral | mixed |
|---|---|---|---|---|---|---|
| Brexit | English | NEUTRAL | 0.0 | 0.002 | 0.998 | 0.0 |
| Brexit | German | NEUTRAL | 0.0 | 0.0 | 0.999 | 0.0 |
| Brexit | Hungarian | NEUTRAL | 0.001 | 0.003 | 0.995 | 0.001 |
| Chernobyl disaster | English | NEUTRAL | 0.001 | 0.483 | 0.514 | 0.002 |
| Chernobyl disaster | German | NEUTRAL | 0.005 | 0.135 | 0.859 | 0.0 |
| Chernobyl disaster | Hungarian | NEUTRAL | 0.0 | 0.039 | 0.96 | 0.0 |
| Climate change | English | NEUTRAL | 0.003 | 0.037 | 0.947 | 0.013 |
| Climate change | German | NEUTRAL | 0.001 | 0.001 | 0.998 | 0.0 |
| Climate change | Hungarian | NEUTRAL | 0.001 | 0.001 | 0.998 | 0.0 |
| Euro | English | NEUTRAL | 0.0 | 0.0 | 1.0 | 0.0 |
| Euro | German | NEUTRAL | 0.001 | 0.0 | 0.999 | 0.0 |
| Euro | Hungarian | NEUTRAL | 0.0 | 0.0 | 0.999 | 0.0 |
| European Union | English | NEUTRAL | 0.001 | 0.0 | 0.999 | 0.0 |
| European Union | German | NEUTRAL | 0.0 | 0.0 | 1.0 | 0.0 |
| European Union | Hungarian | NEUTRAL | 0.001 | 0.0 | 0.999 | 0.0 |
| Russo-Ukrainian war | English | NEUTRAL | 0.001 | 0.014 | 0.982 | 0.003 |
| Russo-Ukrainian war | German | NEUTRAL | 0.0 | 0.004 | 0.994 | 0.001 |
| Russo-Ukrainian war | Hungarian | NEUTRAL | 0.001 | 0.005 | 0.994 | 0.0 |v

### Chart 1: Average negative sentiment per edition
![alt text](image-2.png)

### Table 2: Top entities and key phrases per edition
| topic | language | entities | key_phrases |
|---|---|---|---|
| Brexit | English | 1 January 1973; European Communities; EC; European Union; EU; UK | treaties; the withdrawal; other countries; the UK; the European Union; January 1973 |
| Brexit | German | January 31, 2020; January 1, 2021; December 31, 2020; January 24, 2020; 29 March 2017; June 23, 2016 | January 1, 2021; January 31, 2020; January 24, 2020; December 31, 2020; the Withdrawal Agreement; participants |
| Brexit | Hungarian | 31 January 2020; European Union; 31 December 2020; English; each country; two | each country; the European Union; events; this transitional period; the possibility; a transitional period |
| Chernobyl disaster | English | 26 April 1986; Pripyat; more than 500,000 personnel; Chernobyl; about $85 billion; 2026 | dozens; the Soviet Union; Pripyat; the environment; Japan; the establishment |
| Chernobyl disaster | German | Ukraine; Belarus; Earth; Russia; seven-stage; April 25, 23:23 CEST | nuclear events; a result; the nuclear reactor; nuclear energy; radionuclides; the Ukrainian city |
| Chernobyl disaster | Hungarian | April 26, 1986; Belarus; Europe; Hungary; 70 percent; Pripyat | the Iberian Peninsula; the accident; the exception; Belarus; a result; Hungary |
| Climate change | English | Earth; millions of years; both; Industrial Revolution; 50% more; end of the pre-industrial era | Earth; years; the pre-industrial era; the end; the Earth; previous long-term changes |
| Climate change | German | Earth | an atmosphere; time; the climate; different periods; a worldwide change; An important distinguishing feature |
| Climate change | Hungarian | Earth; Sun; decades | natural processes; a result; the climate; continents; This change; average temperature |
| Euro | English | European Union; two; 21; four; 100 cents; Each euro | their currency; the European Union; This group; the official currency; states; 21 |
| Euro | German | European Economic and Monetary Union; European Central Bank; European Union; Greek; EU; European | the world; the US dollar; Articles; the euro; the currency; a common official currency |
| Euro | Hungarian | European Union; 21; six; European Central Bank; 2009; around 337 million people | an independent currency; the country; the euro; several other currencies; The euro; Countries |
| European Union | English | 2026; 2025; Europe; 4,233,255 km2; EU; European Union | Europe; a total area; 4,233,255 km2; an estimated population; 2026; The European Union |
| European Union | German | Europe; Asia; 26; English; European Union; Cyprus | the continent; Asia; a total; several overseas territories; Cyprus; The most common languages |
| European Union | Hungarian | 1 November 1993; Maastricht Treaty; EU; 7 February 1992; European Union; 27 | The organization; its own legal capacity; the European Union; the European Economic Community; the Maastricht Treaty; the Functioning |
| Russo-Ukrainian war | English | February 2022; 2018; February 2014; Europe; World War II.; first eight years | Ukraine; Russia; the region; a full-scale invasion; The Russo-Ukrainian war; The war |
| Russo-Ukrainian war | German | February 2015; Russian; September 2014; eastern Ukraine; Minsk Agreements; Russia | Crimea; the local conflict; The annexation; the Ukrainian peninsula; international assistance; the Russian-separatist side |
| Russo-Ukrainian war | Hungarian | February 24, 2022; 7 years; February 2014; Donbass; 2014; Russia | an armed uprising; Ukraine; power; Russia; the territory; a full-scale invasion |

## Conclusion
Sentiment barely differs between the three Wikipedia editions, because encyclopedic
lead sections are overwhelmingly neutral. Comprehend labeled all 18 texts (6 topics x
3 editions) as NEUTRAL. Four of the six topics (Brexit, Euro, European Union and, for
German and Hungarian, Climate change) scored below 0.01 negative in every edition.

The only clear exception is the Chernobyl disaster, where the English edition scored
0.483 negative (neutral 0.514), against 0.135 for German and 0.039 for Hungarian.
English also had the highest negative score on Climate change (0.037) and the
Russo-Ukrainian war (0.014). Averaged over the six topics, the English edition was
the most negative (about 0.089), followed by German (0.023) and Hungarian (0.008).

This does **not** support my hypothesis that editions closer to a topic are more
negative: the English edition, which is furthest from Chernobyl and the Russo-Ukrainian
war, scored highest. Where the editions differ in sentiment, the cause is more likely
the wording of the lead (for example how much it stresses deaths and damage) than
national perspective. 

Limitations: the sample is small (6 topics, 18 texts) and only the lead section was
analyzed. German and Hungarian were machine-translated before the sentiment analysis,
while English was not, which may have flattened emotional wording and could partly
explain why English scores highest. Most differences are also tiny (below 0.05), and
Comprehend's sentiment model is not built for neutral encyclopedic prose, so they
should not be over-interpreted. The Bedrock summaries come from a small model
(Nova Micro) and show how it reads the text, not an objective measure of bias.

## Costs
Estimated from the app's price table and the "Under the hood" call log (`data/aws_calls*.csv`, summarized by `analysis.py`). Test runs and one lost session are not in the logs, so I added a margin.

- Translate, 12 calls on ~9,800 characters (German and Hungarian intros, 6 topics): $0.15
- Comprehend, 54 calls (sentiment, entities and key phrases on 18 texts, ~447 units): $0.05
- Bedrock (`eu.amazon.nova-micro-v1:0`), 24 calls (18 framing summaries, 6 comparisons): < $0.01
- **Total: about $0.25** (well under the $5 limit; logged calls alone were $0.19)