# GDDS rule record: field reference

Every GDDS rule is one JSON-LD file with the fields below, always in this order. The schema is [`schema/gdds-rule-record.schema.json`](../schema/gdds-rule-record.schema.json). It is based on the Prometheus-X rule bank schema, which follows the DSSC rule record. A pinned copy of that upstream schema is in [`schema/upstream/`](../schema/upstream/).

While a rule is being drafted, a field it doesn't have yet keeps its empty placeholder: `""`, `[]` or `null`. The validator lists what is still empty instead of failing (see [Draft and strict validation](#draft-and-strict-validation)).

## Fields

| Field | What it says | Allowed values | GDDS convention | Empty placeholder | DSSC rule record field |
| --- | --- | --- | --- | --- | --- |
| `@context` | JSON-LD context | URL of [`context/gdds-rulebook.jsonld`](../context/gdds-rulebook.jsonld) | Same for every record | – (always set) | – |
| `@id` | Stable identifier | `gdds:rule/GDDS-<AREA>-<NN>`, sub-rules `.<n>` | Areas: `PART`, `CONF`, `SOV`, `GOV`, `LEG`, `TECH`, `BUS`. Set by people only. Never derived from GitBook headings, and never reused. | – (always set) | Identifier |
| `version` | Version of this record | `major.minor`, e.g. `0.1` | Start at `0.1`; raise the minor version on each reviewed change | – (always set) | Identifier |
| `title` | Short name | non-empty text | A few words | `""` | Title |
| `statement` | The rule itself | `{"en": "…"}`, more languages allowed | One plain sentence, one obligation, in the source's meaning, no added conditions. If the source holds two obligations, keep one and add "Split suggested" in `notes`. | `{"en": ""}` | Requirement |
| `strength` | Normative force | `MUST`, `SHOULD`, `MAY` | MUST: shall, must, required. SHOULD: should, recommended. MAY: may, is permitted. MUST NOT becomes `MUST` + `prohibition`. "Is expected to", "is suggested" and "may be required" are unclear: leave empty and add a note. Never upgrade soft wording. | `""` | Requirement |
| `deonticType` | Kind of rule | `obligation`, `prohibition`, `permission` | obligation for MUST/SHOULD, prohibition for MUST NOT, permission for MAY | `""` | Type |
| `accountable` | Who answers for the rule | list of [roles](#roles) | GDDS role or body | `[]` | Role it binds |
| `executor` | Who carries out the rule or the check | list of [roles](#roles) | May differ from `accountable` (see `dssc:M4.trust.04`) | `[]` | Role it binds |
| `level` | Rule level | `0`–`3` | Always `1` (GDDS-wide) in this folder. What a Data Sharing Group adds is L2 and is not translated here. | – (always `1`) | Level |
| `pattern` | Generic rule pattern | `purpose-limitation`, `release-threshold`, `local-processing`, `anonymisation`, `credential`, `retention`, `publication`, `logging`, `contract`, `process`, `governance` | `governance` = what the rulebook itself must state | `""` | (addition, not in DSSC) |
| `parameters` | Values the rule leaves open, bounds or sets | list of [parameter objects](#parameters) | Reuse the L0 parameter name where the parent has one | `[]` | Level (addition) |
| `parent` | L0 rule this rule refines | `null` or `{"rule": "dssc:…", "baselineVersion": "0.1"}` | One parent only. `null` when no L0 rule fits (decided for now). Do not use `dssc:M3.policy.02`, `dssc:M4.exit.01` or `dssc:M1.separation.01` (DSSC will merge them). | `null` | Parent rule |
| `buildingBlock` | DSSC Blueprint 4.0 building block(s) | 1–2 [names](#building-blocks) | At most 2 | `[]` | Building block |
| `enforcementClass` | Minimum enforcement the rule requires | `E0`–`E3`, see [below](#enforcement-classes) | May not be lower than the L0 parent | `""` | Enforcement class |
| `assuranceLevel` | Minimum assurance of the check | `L1`, `L2`, `L3` | May not be lower than the L0 parent. E2 does not by itself imply L2 or L3. Not the same axis as the rule level. | `""` | Assurance level |
| `control` | Who checks what, and when | free text | When (at onboarding, at exchange, at discovery, periodically, on event, on exit), by whom, and what is checked | `""` | Control |
| `evidence` | Records the check produces, and who may see them | list of `{"type": "…", "visibleTo": [roles]}` | Default visibility (`dssc:M4.evidence.01`): governance authority and the participant itself | `[]` | Evidence |
| `trustFramework` | Trust framework for claim-based checks | text, or `none` | Scheme, version and accepted issuers | `""` | Trust framework reference |
| `expressions` | Artifacts that check the rule | list of [expression objects](#expressions) | A rule checked in several ways has one expression per route, each with its own class | `[]` | Machine-readable expression |
| `source` | Where the rule comes from | list of links to `https://frameworks.greendealdata.eu/…#heading` | GitBook links only: page plus heading anchor. The validator checks each link against the text in this repo. | – (always set) | Source |
| `decisionStatus` | Maturity | `agreed`, `provisional`, `candidate`, `example` | New rules start as `candidate` | – (always set) | Status |
| `notes` | Open points | list of text | GDDS addition: "Split suggested", conflicts between rules, TBD items with their owner WP | `[]` | (GDDS addition) |

## Roles

Upstream (DSSC / DSIF) roles are used where they fit. GDDS-specific roles and bodies use `gdds:role/…`.

| Identifier | GDDS meaning | Closest upstream role |
| --- | --- | --- |
| `role:participant` | Any participant (all roles) | – |
| `role:data-provider` | Data Provider | – |
| `role:data-user` | Data User (DGA term; also called data recipient or consumer) | – |
| `role:service-provider` | Service Provider | – |
| `role:intermediary` | (Data space / data) Intermediary | – |
| `role:operator` | GDDS Operator | – |
| `role:governance-authority` | Generic governance authority; prefer a specific GDDS body below | – |
| `gdds:role/data-rights-holder` | Data Rights Holder | `role:data-provider` |
| `gdds:role/dsga` | Data Space Governance Authority (executive governance body) | `role:governance-authority` |
| `gdds:role/council-of-participants` | Council of Participants (primary governance authority) | `role:governance-authority` |
| `gdds:role/supervisory-board` | Supervisory Board | `role:governance-authority` |
| `gdds:role/compliance-ethics-committee` | Compliance & Ethics Committee | `role:governance-authority` |
| `gdds:role/dsg-orchestrator` | Data Sharing Group Orchestrator | `role:governance-authority` (domain level) |
| `gdds:role/participant-registry` | Participant Registry (certified role) | `role:intermediary` |
| `gdds:role/authorisation-registry` | Authorisation Registry (certified role) | `role:intermediary` |
| `gdds:role/identity-provider` | Identity Provider (certified role) | `role:intermediary` |

## Building blocks

DSSC Blueprint 4.0 names, spelled as in the Prometheus-X rule bank. Choose at most 2.

- Technical: Data product description, Data model description, Data access, Data exchange, Data sharing contract, Trust framework, Provenance and observability
- Business and organisational: Business model, Data space offerings, Intermediaries and operators, Organisational form and governance authority, Participation management, Contractual framework

## Enforcement classes

| Class | Meaning |
| --- | --- |
| `E0` | Declarative principle |
| `E1` | Checked by contract or audit |
| `E2` | Enforced or monitored by a connector, catalogue, policy engine or logs |
| `E3` | Needs a protected compute environment (compute-to-data) |

A lower level may raise the class, never lower it.

## Parameters

| Field | Meaning | Allowed values |
| --- | --- | --- |
| `name` | Parameter name, used in templates as `@{name}` | lowerCamelCase |
| `datatype` | Type of the value | `boolean`, `integer`, `decimal`, `string`, `iri`, `duration`, `list` |
| `case` | What this level does with the value | `open` (left to a lower level), `bounded` (needs `allowedValues`), `default` (needs `value`, may be changed), `fixed` (needs `value`, may not be changed) |
| `value` | The value set here | any; durations in ISO 8601 (`P5D`, `P1M`); working days stay as text ("5 working days") |
| `allowedValues` | Values a lower level may choose from | list |
| `setAt` | Level that sets the value | `0`–`3`; `1` for values GDDS sets |
| `stricter` | Direction a lower level may move the value | `higher`, `lower`, `subset`, `true`, `false` |

If D4.1 gives no value, write `TBD (owner WP)` in `value` and add a note.

## Expressions

| Field | Meaning |
| --- | --- |
| `type` | `odrl-template`, `credential-requirement`, `shacl-shape`, `contract-clause`, `release-gate`, `monitoring`, `delegation-evidence` (GDDS addition, iSHARE), `none` (checked by people), `not-yet-specified` |
| `ref` | Identifier where the building block reads the artifact |
| `artifact` | Path of the artifact in [`expressions/`](../expressions/) |
| `check` | Plain-form condition, for gates and monitoring |
| `enforcementClass` | Class of this route, if it differs from the record |
| `coverage` | `full` or `partial` |
| `note` | Free text |

`none` and `not-yet-specified` have no `ref` or `artifact`; every other type needs both.

## Draft and strict validation

`python scripts/gdds_rulebook.py validate` checks every record:

- **Always:** valid JSON, unique `@id`, file name equals the ID, file sits in the folder of its area, `level` is 1, and every `source` link points to an existing GitBook page and heading in this repo.
- **Draft check (`candidate`, `example`):** fields that are still empty placeholders are listed as "to fill"; the fields already filled must be valid.
- **Strict check (`provisional`, `agreed`):** the whole record must pass the schema, with no empty fields. Moving a rule to `provisional` is therefore the point where it has to be complete.

Files in [`examples/`](../examples/) are filled-in illustrations, not rules of the rulebook.
