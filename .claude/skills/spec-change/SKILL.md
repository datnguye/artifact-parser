---
name: spec-change
description: Turn a request into a proposal a person can accept, before any code - measured facts, a mockup, the spec delta and the tests. Use first for any new feature, behaviour change or new artifact family. Writes docs only.
---

# Spec change

No code in this skill. The output is a contract someone else could build from.

1. **Read** `docs/agentic/spec.md`, `ontology.md` and `decisions/README.md`. Find what the request touches.
2. **Measure.** If it depends on files a tool writes, on speed or on memory, run the `data-prober` subagent or a throwaway script first. Prototypes stay in the scratchpad or a stash.
3. **Write the proposal:** copy `docs/agentic/proposals/0000-template.md` to `<id>-<slug>.md`, where the id is `echo "$(date +%Y%m%d)-$(openssl rand -hex 2)"`. Fill every section. The mockup shows what the user types and sees, errors included.
4. **Contract:** the spec delta, new ontology terms and new decisions are written in the proposal and applied once it is accepted, so `spec.md` always describes what exists.
5. Run the `spec-reviewer` subagent on the proposal and fix what it finds.
6. Show the user the proposal and the mockup, and ask to accept. **Stop there.** Code starts with `/build` after a yes.
