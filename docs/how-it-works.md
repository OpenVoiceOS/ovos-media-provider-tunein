# How the search works

<!-- agent-hint
covers: routing by media type, search texts, score, result fields, limits
source: ovos_media_provider_tunein/__init__.py, test/test_spoken_requests.py
generated: no
verify: python3 docs/check_examples.py
see: docs/languages.md
-->

This page tells you which requests reach the provider and how it selects stations.
It helps you find why a request plays a station, or plays nothing from TuneIn.

## An example

The request title is `kexp on tunein`.
The provider sends `kexp` to TuneIn.
A result with the title `KEXP` gets the score 0.9.

## Which requests reach the provider

The provider declares one media type, radio (`SERVED_MEDIA`).
The OCP pipeline asks it in these cases:

- The pipeline classifies the request as radio.
- The pipeline classifies the request as news.
- The pipeline finds no media type in the request.

The pipeline classifies a request only as a media type that an installed provider or OCP skill serves.
When another provider or skill serves music, the pipeline can classify a request as music.
It does not ask this provider for that request.
When nothing serves movies or video, the pipeline finds no media type in a request such as "play the movie alien".
It then asks this provider.

The provider reads the request title and the language.
It does not use `supported_playback_types`, `blocked_genres`, `region` or `session_id`.

A request that names no station gets no result from this provider.
Examples are "tunein", "the radio" and "a radio station on tunein".
[Languages](languages.md) lists these words.

## The search

```mermaid
flowchart TD
    A[Request title] --> B[Remove the name of TuneIn]
    B --> C{Is a station name left?}
    C -- no --> D[Return nothing]
    C -- yes --> E[Search TuneIn and score each stream]
    E --> F{Is one score 0.5 or more?}
    F -- yes --> G[Return all streams]
    F -- no --> H[Search with the full title, if not done]
    H --> G
```

The words before the name, such as "on", tell the provider how to read the title:

| Request title | Texts that the provider sends to TuneIn |
| :--- | :--- |
| `queen` | `queen` |
| `queen on tunein` | `queen`, then `queen on tunein` if no score is 0.5 or more |
| `tune in tokyo` | `tune in tokyo` |
| `tunein jazz` | `tunein jazz` and `jazz` |

The words "tune in" and "tune-in" are removed only after a word such as "on".
The provider removes the one word "tunein" at any position.

For some station names, TuneIn finds the station only with the full title.
This is the reason for the second search in the `queen on tunein` row.

## The score

The score compares the title without the name of TuneIn with the title of the result.
It is 0.9 times the text similarity (`mediavocab.text.fuzzy_ratio`), so the highest score is 0.9.
The provider takes 0.9 and not 1.0, because a song can have the name of a station.

For a title such as `tunein jazz`, the provider compares both `tunein jazz` and `jazz`.
The score of the second text, `jazz`, is 0.01 lower.
The result keeps the higher of the two scores.
For `queen on tunein`, the provider compares only `queen`, also after the second search.

The pipeline multiplies the score by 100.
The default configuration of OpenVoiceOS sets `min_score` to 40, and the pipeline drops a result below it.
Without that key, the limit is 50.

The pipeline can also search without the media word at the start or the end of the request.
That word is a radio word for a radio request and a news word for a news request.
The pipeline takes 5 points off the results of that second search.

## What a result holds

`search` returns a list of `mediavocab.Release` objects, one for each stream URL.
A station with more than one stream gives more than one result.
The list has the order of the TuneIn reply, not the order of the score.

| Field | Value |
| :--- | :--- |
| `work.title` | The current track or show when TuneIn sends one, else the station name |
| `work.media_type` | `MediaType.RADIO` |
| `uri` | The stream URL from TuneIn, which can be a playlist file |
| `stream_mode` | `StreamMode.CONTINUOUS` |
| `image` | The station logo, when TuneIn sends one |
| `codec`, `bitrate` | The values from TuneIn |
| `match_confidence` | The score, from 0 to 0.9 |

With `enrich` set to `true`, the client asks TuneIn for the details of each station.
The details can fill the language, the genre or programme format, the call sign, the slogan and the country.
The pipeline does not copy these details into its result.
Thus `enrich` helps only code that reads the `Release` objects.

## Limits

- A broad search is slow. The client gets the streams of each station one after the other ([issue 9](https://github.com/OpenVoiceOS/ovos-media-provider-tunein/issues/9)).
- The pipeline waits 15 seconds by default (`max_timeout`). It drops the results of a search that is not complete after that time.
- The pipeline reads at most 50 results from each call to `search`. A broad search can thus lose a station with a high score.
- When TuneIn sends a current track or show, the score compares the request with that text, not with the station name.
- When a search fails, the provider writes the error to the log and returns no result.

---

[Home](index.md) · [Next →](languages.md)
