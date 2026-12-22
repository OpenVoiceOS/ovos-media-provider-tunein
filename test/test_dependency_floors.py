"""The dependency floors exclude the releases that this package cannot use."""
import tomllib
from pathlib import Path

import pytest
from packaging.requirements import Requirement

PYPROJECT = Path(__file__).parents[1] / "pyproject.toml"


def _declared():
    lines = tomllib.loads(PYPROJECT.read_text())["project"]["dependencies"]
    return {r.name: r.specifier for r in map(Requirement, lines)}


@pytest.mark.parametrize("name, release", [
    # has no templates.media_provider module
    pytest.param("ovos-plugin-manager", "2.7.0a1", marks=pytest.mark.xfail(
        strict=True, raises=AssertionError, reason="ovos-media-provider-tunein#7")),
])
def test_the_floor_excludes_a_release_that_does_not_work(name, release):
    assert not _declared()[name].contains(release, prereleases=True)


@pytest.mark.xfail(strict=True, raises=AssertionError, reason="ovos-media-provider-tunein#7")
def test_ovos_utils_is_declared():
    # the package imports ovos_utils.log
    assert "ovos-utils" in _declared()
