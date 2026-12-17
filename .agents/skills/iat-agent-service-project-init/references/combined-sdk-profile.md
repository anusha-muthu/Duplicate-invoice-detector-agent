# Combined SDK Compatibility Profile

The current combined IAT Agent SDK and Service SDK bootstrap profile supports Python
`>=3.11,<3.14`.

Use that exact range for a new Poetry project unless current IAT documentation
approves a narrower range within it. Do not use `^3.11`: Poetry expands it through
Python 3.x, including versions outside this profile.

Resolve the current Agent SDK and Service SDK dependency requirements and package
source through `toolkitdocs` before bootstrap. Update this profile with the skills
release whenever the published SDK compatibility range changes.
