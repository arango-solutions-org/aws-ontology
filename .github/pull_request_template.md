## Summary

<!-- What does this change and why? Link AWS documentation for modelling changes. -->

## Checklist

- [ ] Edited `ontology/aws.ttl` (not `aws.owl`) and ran `tools/sync_formats.py ttl-to-owl`
- [ ] New classes/properties have `rdfs:label`, `rdfs:comment`, and a single domain/range
- [ ] Examples use placeholder account `123456789012` and fictional names
- [ ] `uv run pytest` passes
- [ ] `CHANGELOG.md` updated under `[Unreleased]`
- [ ] If I don't work for Arango: I have signed Arango's [Contributor License Agreement](https://arango.ai/contributor-license) and emailed it to cla@arangodb.com, or my employer has signed the [corporate one](https://arango.ai/corporate-cla).
