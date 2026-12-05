# Custom parsers

Teach `parse` a file from another tool by registering a parser for it:

```python
from artifact_parser import ArtifactParser, BaseArtifactModel, parse, registry


class Report(BaseArtifactModel):
    title: str


class ReportParser(ArtifactParser):
    name = "report"

    def can_parse(self, artifact: dict) -> bool:
        return artifact.get("kind") == "report"

    def parse(self, artifact: dict) -> Report:
        return Report(**artifact)


registry.register(ReportParser())
print(parse({"kind": "report", "title": "Q4"}).title)
```

The first registered parser that recognises a file wins, so keep `can_parse` picky. To add one to this package, see [CONTRIBUTING.md](../../CONTRIBUTING.md).
