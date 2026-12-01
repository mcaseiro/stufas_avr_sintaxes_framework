# Project doctrine extensions

Place dated Markdown extensions here. Files are processed in lexical order after core, global, development and project doctrines. Use unique uppercase rule identifiers:

```markdown
---
supersedes: DEFAULT_FORMAT
---
- DEFAULT_FORMAT: project-specific format
- PROJECT_ONLY_RULE: project-specific requirement
```

Only explicitly named structured rules can be superseded. Immutable core rules cannot be superseded. General prose remains binding and is not semantically interpreted by the resolver. Use a new dated document for changes rather than silently rewriting historical decisions. Review every effective rule before accepting a project extension.
