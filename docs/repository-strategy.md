# Repository strategy

## Decision

Atlas uses one repository per independently deployable application plus this system repository.

## Why

The separation demonstrates service ownership, versioned integration contracts, independent CI,
and local data autonomy. It also lets one service be studied without loading the entire platform.

## Constraint

Separate repositories are not an excuse to duplicate domain code blindly. Wire contracts stay
small and stable. A shared package is introduced only when multiple consumers need identical code
and can tolerate coordinated versioning; until then, each consumer validates the fields it uses.

