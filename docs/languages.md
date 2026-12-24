# Languages

<!-- agent-hint
covers: the words that the provider reads in each language
source: ovos_media_provider_tunein/locale/
generated: no
verify: python3 docs/check_examples.py
see: docs/how-it-works.md
-->

This page lists the words that the provider reads in a request title.
It uses two word lists for each language: `tunein.voc` and `radio.voc`.

The provider removes the name of TuneIn, with the word before it.
The name can be "tunein", "tune in" or "tune-in".
The one word "tunein" is also removed without a word before it.

The title without the name of TuneIn can be equal to a phrase in the last column.
Then the request names no station.
The provider returns nothing for it.

A language tag without a folder uses the nearest folder, such as `pt-BR` with `pt-PT`.
A language with no near folder uses the English words.

| Language | Folder | Word before the name of TuneIn | Requests that name no station |
| :--- | :--- | :--- | :--- |
| pt-PT | `pt-PT` | em, no | rádio, a rádio, o rádio, estação de rádio, uma estação de rádio, uma rádio |
| pt-BR | `pt-PT` | as `pt-PT` | as `pt-PT` |
| es-CO | `es-ES` | as `es-ES` | as `es-ES` |
| fr-FR | `fr-FR` | sur, avec, dans, au, à, depuis | radio, la radio, station de radio, une station de radio, une radio |
| it-IT | `it-IT` | su, in, a, con | radio, la radio, stazione radio, una stazione radio, una radio |
| de-DE | `de-DE` | mit, auf, per, in | Radio, das Radio, Radiosender, ein Radiosender, einen Radiosender, ein Radio |
| nl-NL | `nl-NL` | in, op, bij | radio, de radio, radiostation, een radiostation, een radio |
| da-DK | `da-DK` | på, i | radio, radioen, radiostation, en radiostation, en radio |
| kab | `en-US`, no Kabyle words | as `en-US` | as `en-US` |
| hi-IN | `en-US`, no Hindi words | as `en-US` | as `en-US` |
| bn-IN | `en-US`, no Bengali words | as `en-US` | as `en-US` |
| mwr | `en-US`, no Marwari words | as `en-US` | as `en-US` |
| ca-ES | `ca-ES` | en | ràdio, la ràdio, estació de ràdio, una estació de ràdio, una ràdio |
| en-US | `en-US` | on, in, at, from | radio, a radio, the radio, some radio, radio station, a radio station, tune in radio, tune-in radio |
| es-ES | `es-ES` | en | radio, la radio, emisora de radio, estación de radio, una emisora de radio, una estación de radio, una radio |
| gl-ES | `gl-ES` | en, de | radio, a radio |
| pl-PL | `pl-PL` | na, w, przy | radio, radiostacja, radiostację |
| ru-RU | `ru-RU` | на, в | радио, радиостанция, радиостанцию |

The match of the last column ignores case, accents and punctuation.

The words are in `ovos_media_provider_tunein/locale/<folder>/`.

---

[← Prev](how-it-works.md) · [Home](index.md)
