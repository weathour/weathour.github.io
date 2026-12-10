# Published blog repository

This nested Git repository is the publication surface of the parent blog workspace.
Read `../AGENTS.md` for workspace policy before making changes.
For article production, substantive revision, bilingual adaptation or publication,
also read `../docs/ARTICLE_WORKFLOW.md` and `docs/WRITING_PUBLISHING.md`.

- Keep article decisions and release state in `../drafts/<slug>/article-packet.md`.
- Chinese articles must pass `$yxj-chinese-expression` `scripts/prose_radar.py --strict` and `scripts/prosody_check.py` before F3 freeze.
- Run `pnpm verify` for affected site or public-content changes.
- Push only under the user's explicit publication/synchronization authorization.
- After an authorized push, run `pnpm verify:push` for the exact commit and check
  the affected public routes and media before claiming publication.
