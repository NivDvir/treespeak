# the-growing-tree

The live repo-as-plant viewer: a Claude Code plugin that draws a git repository as a growing plant — directories as branches, files as leaves sized by written lines, hotspots by churn, growth rendered since a start date. Ships as a skill plus an MCP server for architecture-facts queries (fat files, thin or fat directories, hotspots, growth since start).

## Install

```
claude plugin marketplace add /Users/guydvir/the-growing-tree
claude plugin install the-growing-tree@the-growing-tree-marketplace
```

## Run the viewer by hand

```
python3 plugin/server/tree_watch.py --repo <path> --port 8770
```

`--repo` arrives in a later commit; today the script derives the repo from its own location.

## Design record

- [docs/surveys/tree_survey_2026-09-06.md](docs/surveys/tree_survey_2026-09-06.md)
- [docs/surveys/tree_survey_academic_2026-09-06.md](docs/surveys/tree_survey_academic_2026-09-06.md)
- [docs/surveys/botany_survey_2026-09-07.md](docs/surveys/botany_survey_2026-09-07.md)
