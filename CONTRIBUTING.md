# Contributing to Faceless Viral Studio

Contributions that raise the measurable retention, CTR, or technical quality of faceless short-form video are welcome.

## Standards for Any New Skill or PR
1. **Follow the Agent Skills Open Standard**: Valid YAML frontmatter (`name`, `description`), plus clear sections for *When to use*, *Inputs*, *Workflow*, *Output format*, and *Anti-patterns*.
2. **Zero Generic Advice**: Every rule must include a concrete threshold (e.g., word counts, LUFS targets, pixel coordinates, WCAG contrast ratios, or retention percentages).
3. **Deterministic Verification**: Whenever a rule can be checked by code, ship a zero-dependency Python 3 script under `scripts/` with `--help` and `--json` support.
4. **Cross-Platform Safe**: No hardcoded macOS-only or Windows-only paths inside skills.

## Submitting a Pull Request
1. Fork the repository and create a feature branch (`git checkout -b feat/your-improvement`).
2. Test all Python scripts with `python3 <script> --help` and real sample inputs.
3. Open a Pull Request describing the exact before/after metric improvement.
