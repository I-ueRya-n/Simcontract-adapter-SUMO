# Dependency Inventory

Status: release-candidate inventory

## Runtime Dependencies

| Package | Requirement | Purpose |
| --- | --- | --- |
| `simcontract` | `git+https://github.com/I-ueRya-n/SimContract-Core.git@simcontract-v0.4.1a1-external-evidence` | Public Core external evidence contribution and verification APIs |

## Test and Build Dependencies

| Package | Requirement | Purpose |
| --- | --- | --- |
| `pytest` | `>=8.0` | Local and CI test execution |
| `setuptools` | `>=68` | Package build backend |
| `build` | local tool if available | Wheel and sdist build command |
| `pip-audit` | local tool if available | Vulnerability audit command |

## External Runtime

| Runtime | Tested Version | Purpose |
| --- | --- | --- |
| Eclipse SUMO | `Eclipse SUMO sumo 1.27.1` | Authoritative traffic simulator process |
