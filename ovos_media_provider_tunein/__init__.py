"""TuneIn MediaProvider plugin for OVOS.

Wraps the :mod:`tunein` client and exposes TuneIn radio search to the OCP
pipeline as a
:class:`~ovos_plugin_manager.templates.media_provider.MediaProvider`.
Replaces the deprecated OCP search skill ``ovos-skill-tunein``.

``tunein`` already emits :class:`mediavocab.Release` objects: each
``TuneInStation`` returned by ``TuneIn.search`` exposes a ``to_release()``
mapping a live linear radio stream into a ``mediavocab.Release`` with
``MediaType.RADIO`` / ``StreamMode.CONTINUOUS``. This provider is a thin
routing/filtering shim over that public search API.
"""
from os.path import dirname, join
from typing import ClassVar, Dict, List, Optional, Set

from ovos_spec_tools.resources import LocaleResources
from ovos_utils.log import LOG

from mediavocab import MediaType, Release, Signals
from mediavocab.text import fuzzy_ratio

from ovos_plugin_manager.templates.media_provider import MediaProvider

from tunein import TuneIn

from ovos_media_provider_tunein.version import __version__  # noqa: F401


# the pipeline drops a result below this one
MIN_CONFIDENCE = 0.5


class TuneInMediaProvider(MediaProvider):
    """Search TuneIn and return playable radio :class:`Release` objects."""

    name: ClassVar[str] = "tunein"

    # the pipeline ranks a provider that declares no type last
    SERVED_MEDIA: ClassVar[Set[MediaType]] = {MediaType.RADIO}

    def __init__(self, config: Optional[dict] = None):
        super().__init__(config)
        self._locale = LocaleResources(join(dirname(__file__), "locale"))
        # opt into the per-station Describe.ashx enrichment call (genre,
        # language, country, call-sign, ...). Off by default to keep search
        # cheap; overridable via plugin config.
        self.enrich: bool = bool(self.config.get("enrich", False))

    def _queries(self, title: str, lang: str) -> List[str]:
        """The texts to compare with a result: "queen on tunein" gives ["queen"].

        Without a preposition the name can be a part of the title, so "tunein jazz"
        gives itself and "jazz". Nothing for the name alone, or for a request that names
        no station, as "the radio on tunein".
        """
        # a language without the file uses the English one: it is a brand name
        voc_lang = lang if self._locale.voc_list("tunein", lang) else "en-US"
        title = " ".join(title.split())
        short = " ".join(self._locale.remove_voc(title, "tunein", voc_lang).split())
        with_preposition = tuple(f" {s}" for s in self._locale.voc_list("tunein", voc_lang)
                                 if s != "tunein")
        if self._locale.voc_match(short, "radio", voc_lang, exact=True):
            return []
        if not short or title.lower().endswith(with_preposition):
            return [short] if short else []
        return list(dict.fromkeys((title, short)))

    def search(self, signals: Signals, lang: str = "en-us", *,
               supported_playback_types: Optional[Set[str]] = None,
               blocked_genres: Optional[Set[str]] = None,
               region: Optional[str] = None,
               session_id: Optional[str] = None) -> List[Release]:
        """Search TuneIn for ``signals.title`` and return candidate radio
        :class:`Release` objects.

        Each ``TuneInStation`` yielded by ``TuneIn.search`` carries a
        ``to_release()`` mapping the live stream into a ``mediavocab.Release``;
        a station can expose several stream URLs (bitrates/protocols), so a
        single query may yield multiple releases.

        When no result fits, the search runs again with the name of the service in it:
        for some names TuneIn finds the station only then.
        """
        queries = self._queries(signals.title or "", lang)
        if not queries:
            return []

        found: Dict[str, Release] = {}
        try:
            for text in dict.fromkeys((*queries, " ".join(signals.title.split()))):
                for station in TuneIn.search(text, enrich=self.enrich):
                    try:
                        release = station.to_release()
                        # not 1.0: a song can have the name of a station
                        # one point less for the second text: on a tie the full title wins
                        release.match_confidence = max(
                            0.0, *(0.9 * fuzzy_ratio(q, release.work.title) - i / 100
                                   for i, q in enumerate(queries)))
                        found.setdefault(release.uri, release)
                    except Exception:
                        LOG.exception("Failed to convert TuneIn station to Release")
                if text == queries[-1] and any(
                        r.match_confidence >= MIN_CONFIDENCE for r in found.values()):
                    break
        except Exception:
            LOG.exception(f"TuneIn search failed for {signals.title!r}")
            return []
        return list(found.values())
