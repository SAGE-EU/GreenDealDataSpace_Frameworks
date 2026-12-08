# Expressions

Machine-readable artifacts that check GDDS rules. Each artifact carries `"dsif:sourceRule": "gdds:rule/GDDS-…"` pointing back to the rule it expresses, and the rule lists it in `expressions` with `ref` and `artifact`.

Planned subfolders, created when the first artifact is added:

| Folder | Expression type | Read by |
| --- | --- | --- |
| `odrl/` | `odrl-template` | Contract manager, connector, policy engine |
| `credential-requirements/` | `credential-requirement` | Onboarding, contract manager |
| `delegation-evidence/` | `delegation-evidence` (GDDS addition, iSHARE) | Authorisation Registry, data provider |
| `shacl/` | `shacl-shape` | Catalogue, contract manager |

The GDDS policy language (iSHARE delegation evidence or ODRL) is still open in the Technical Framework, so this folder is empty for now.
