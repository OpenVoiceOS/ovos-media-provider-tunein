# ovos-media-provider-tunein

<!-- agent-hint
covers: what the plugin does, install, configuration, use from Python
source: ovos_media_provider_tunein/__init__.py, pyproject.toml
generated: no
verify: python3 docs/check_examples.py
see: docs/index.md
-->

This [OpenVoiceOS](https://github.com/OpenVoiceOS) media provider plugin searches [TuneIn](https://tunein.com) for radio stations.
The OCP pipeline loads it and gets radio streams from it, for requests such as "play KEXP on TuneIn".
It replaces the `ovos-skill-tunein` skill.

## Install

```bash
uv pip install --prerelease=allow ovos-media-provider-tunein "ovos-ocp-pipeline-plugin>=1.6.0a1"
```

The `--prerelease=allow` option is necessary because this plugin, its `tunein` client and the provider support of the OCP pipeline are prereleases.

Run the command in the environment that runs OpenVoiceOS, then restart OpenVoiceOS.
The log then shows `Loaded MediaProvider plugin: tunein`.
The plugin needs internet access.
It has no setting for an account or an API key.

## Configuration

The plugin works with no configuration.
The entry point name is `tunein`, in the group `opm.media.provider`.
To change a setting, add a `tunein` block to `mycroft.conf`:

```json
{
  "intents": {
    "ovos-ocp-pipeline-plugin": {
      "media_providers": {
        "tunein": {
          "enabled": true,
          "enrich": false
        }
      }
    }
  }
}
```

| Key | Default | Effect |
| :--- | :--- | :--- |
| `enabled` | `true` | `false` stops the load of this provider. |
| `enrich` | `false` | `true` sends one more request for each station, to get its details. See [what a result holds](docs/how-it-works.md#what-a-result-holds). |

## Example

This script calls the provider without the pipeline.
It prints one line for each stream that the search returns.

```python
from mediavocab import MediaType, Signals
from ovos_media_provider_tunein import TuneInMediaProvider

provider = TuneInMediaProvider(config={"enrich": False})
query = Signals(title="kexp on tunein", medium=MediaType.RADIO)
for release in provider.search(query, lang="en-US"):
    print(release.match_confidence, release.work.title, release.uri)
```

## Documentation

| Page | What you get there |
| :--- | :--- |
| [How the search works](docs/how-it-works.md) | The requests that reach the provider, the score, the result and the limits |
| [Languages](docs/languages.md) | The words that the provider reads in each language |
| [OVOS technical manual: ovos-media](https://openvoiceos.github.io/beta-technical-manual/ovos-media/) | The media service and the media provider plugins of OpenVoiceOS |

## Credits

- [LeMetadatarr/tunein](https://github.com/LeMetadatarr/tunein) is the TuneIn client that does the requests.
- [TigreGotico/mediavocab](https://github.com/TigreGotico/mediavocab) gives the `Signals` and `Release` types.

## License

[Apache-2.0](LICENSE)
