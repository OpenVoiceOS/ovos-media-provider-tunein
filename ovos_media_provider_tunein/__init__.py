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
from typing import ClassVar, List, Optional, Set

from ovos_spec_tools.resources import LocaleResources
from ovos_utils.log import LOG
from ovos_utils.parse import MatchStrategy, fuzzy_match

from mediavocab import MediaType, Release, Signals

from ovos_plugin_manager.templates.media_provider import MediaProvider

from tunein import TuneIn

from ovos_media_provider_tunein.version import __version__  # noqa: F401


def _confidence(query: str, title: str, artist: str = "") -> float:
    """How well ``query`` matches a title, an artist, or both together, 0.0-1.0.

    A title or an artist alone gets 0.9 at most: many songs have the name of something else.
    """
    query, title, artist = query.lower(), (title or "").lower(), (artist or "").lower()
    score = 0.9 * fuzzy_match(query, title)
    if artist:
        score = max(score, 0.9 * fuzzy_match(query, artist),
                    fuzzy_match(query, f"{title} {artist}",
                                strategy=MatchStrategy.TOKEN_SORT_RATIO))
    return score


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

    def _without_service(self, title: str, lang: str) -> str:
        """``title`` without the name of the service: "queen on tunein" -> "queen"."""
        # a language without the file uses the English one: it is a brand name
        voc_lang = lang if self._locale.voc_list("tunein", lang) else "en-US"
        return " ".join(self._locale.remove_voc(title, "tunein", voc_lang).split())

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
        """
        query = self._without_service(signals.title or "", lang)
        if not query:
            return []

        releases: List[Release] = []
        try:
            for station in TuneIn.search(query, enrich=self.enrich):
                try:
                    release = station.to_release()
                    release.match_confidence = _confidence(query, release.work.title)
                    releases.append(release)
                except Exception:
                    LOG.exception("Failed to convert TuneIn station to Release")
        except Exception:
            LOG.exception(f"TuneIn search failed for query: {query!r}")
            return []
        return releases
