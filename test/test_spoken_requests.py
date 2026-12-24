"""Requests as people say them, with a stand-in for the TuneIn client."""
from unittest.mock import MagicMock, patch

import pytest
from mediavocab import MediaType, Release, Signals, Work

from ovos_media_provider_tunein import TuneInMediaProvider


def search(title, lang="en-US", found=(), asked=None):
    stations = [MagicMock(to_release=lambda name=name: Release(
        work=Work(title=name, media_type=MediaType.RADIO), uri=f"http://{name}")) for name in found]
    with patch("ovos_media_provider_tunein.TuneIn.search", return_value=stations) as client:
        results = TuneInMediaProvider().search(Signals(title=title, medium=MediaType.RADIO), lang)
    if asked is not None:
        asked += [c.args[0] for c in client.call_args_list]
    return results


def sent(title, lang):
    asked = []
    search(title, lang, asked=asked)
    return asked[0] if asked else None



@pytest.mark.parametrize("lang,title,query", [
    ("en-US", "queen on tunein", "queen"),
    ("pt-PT", "queen no tunein", "queen"),
    ("es-ES", "queen en tunein", "queen"),
    ("fr-FR", "queen sur tunein", "queen"),
    ("de-DE", "queen auf tunein", "queen"),
    ("it-IT", "queen su tunein", "queen"),
    ("nl-NL", "queen op tunein", "queen"),
    ("ca-ES", "queen en tunein", "queen"),
    ("gl-ES", "queen en tunein", "queen"),
    ("da-DK", "queen på tunein", "queen"),
    ("pl-PL", "queen na tunein", "queen"),
    ("ru-RU", "queen на tunein", "queen"),
    ("en-US", "tunein", None),
    ("en-US", "queen", "queen"),
    ("en-US", "queen on tune in", "queen"),
    ("en-US", "tune in tokyo", "tune in tokyo"),
])
def test_the_name_of_the_service_is_not_searched(lang, title, query):
    assert sent(title, lang) == query


def test_the_name_of_the_station_gives_the_score():
    """The pipeline drops a result below 0.5."""
    found = ["Classic Rock", "KEXP"]
    scores = {r.work.title: r.match_confidence for r in search("kexp on tunein", found=found)}
    assert scores["KEXP"] >= 0.9
    assert scores["Classic Rock"] < 0.5


def test_it_serves_radio():
    assert TuneInMediaProvider.SERVED_MEDIA == {MediaType.RADIO}


def test_it_searches_again_with_the_name_when_nothing_fits():
    """Recorded: TuneIn finds this station only with "auf tunein" in the search."""
    answers = {"deutschlandfunk": ["Hintergrund Politik", "Weltzeit"],
               "deutschlandfunk auf tunein": ["Deutschlandfunk Nova"]}
    with patch("ovos_media_provider_tunein.TuneIn.search", side_effect=lambda query, enrich: [
            MagicMock(to_release=lambda name=name: Release(
                work=Work(title=name, media_type=MediaType.RADIO), uri=f"http://{name}"))
            for name in answers[query]]):
        found = TuneInMediaProvider().search(Signals(title="deutschlandfunk auf tunein"), "de-DE")
    assert max(found, key=lambda r: r.match_confidence).work.title == "Deutschlandfunk Nova"


def test_it_searches_one_time_when_a_station_fits():
    asked = []
    search("kexp on tunein", found=["KEXP"], asked=asked)
    assert asked == ["kexp"]


@pytest.mark.parametrize("title,best", [
    ("tunein jazz", "Tunein Jazz"),
    ("jazz on tunein", "Jazz"),
    ("jazz", "Jazz"),
    ("tunein kexp", "KEXP"),
])
def test_a_title_can_contain_the_name_of_the_service(title, best):
    found = ["Jazz", "Tunein Jazz", "KEXP"]
    results = search(title, found=found)
    assert max(results, key=lambda r: r.match_confidence).work.title == best


@pytest.mark.parametrize("lang,title", [
    ("en-US", "radio on tunein"), ("en-US", "the radio on tunein"),
    ("en-US", "a radio station on tunein"), ("en-US", "tunein radio"), ("en-US", "the radio"),
    ("ca-ES", "la ràdio en tunein"), ("ca-ES", "la radio en tunein"),
    ("da-DK", "radioen på tunein"),
    ("de-DE", "das Radio auf tunein"), ("de-DE", "einen Radiosender auf tunein"),
    ("es-ES", "la radio en tunein"), ("es-ES", "una emisora de radio en tunein"),
    ("fr-FR", "la radio sur tunein"),
    ("gl-ES", "a radio en tunein"),
    ("it-IT", "la radio su tunein"), ("it-IT", "una stazione radio su tunein"),
    ("nl-NL", "de radio op tunein"),
    ("pl-PL", "radio na tunein"), ("pl-PL", "radiostację na tunein"),
    ("pt-PT", "a rádio no tunein"), ("pt-BR", "o rádio no tunein"),
    ("ru-RU", "радио на tunein"), ("ru-RU", "радиостанцию на tunein"),
    # speech recognition can write the name of the service as two words
    ("en-US", "tune in radio"), ("en-US", "tune-in radio"),
    ("en-US", "a radio on tunein"),
    ("ca-ES", "una ràdio en tunein"), ("da-DK", "en radio på tunein"),
    ("de-DE", "ein Radio auf tunein"), ("es-ES", "una radio en tunein"),
    ("fr-FR", "une radio sur tunein"), ("it-IT", "una radio su tunein"),
    ("nl-NL", "een radio op tunein"), ("pt-PT", "uma rádio no tunein"),
])
def test_a_request_for_any_radio_does_not_search_by_name(lang, title):
    asked = []
    assert search(title, lang, found=["Radio On"], asked=asked) == []
    assert asked == []


@pytest.mark.parametrize("lang,title,query", [
    ("en-US", "radio paradise on tunein", "radio paradise"),
    ("pt-PT", "rádio comercial no tunein", "rádio comercial"),
])
def test_a_station_with_radio_in_its_name_is_searched(lang, title, query):
    assert sent(title, lang) == query
