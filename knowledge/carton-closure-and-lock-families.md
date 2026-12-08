---
id: "carton-closure-and-lock-families"
title: "Structural Comparison of Carton Closures, Bags, and Zero-Glue Locks"
domain: "packaging-engineering"
description: "Compares FEFCO corrugated shippers, tuck/1-2-3/crash-lock folding cartons, gusseted retail bags, and zero-glue origami envelopes with clean-room parametric boundaries."
when:
  - "Choosing a structural packaging family"
  - "Selecting closure mechanics (tuck, 1-2-3 lock, crash-lock, zero-glue tab)"
  - "Enforcing clean-room parametric geometry boundaries"
quarantine: false
version: "1.0.0"
---

## Purpose
Maps structural packaging families across standard FEFCO corrugated containers, folding carton closures, gusseted bags, rigid set-up boxes, and zero-glue interlocking origami envelopes while maintaining clean-room geometric provenance.

## When to Use / When NOT
- **ALLOWED**: selecting an implemented parametric CAD generator family or classifying structural closure mechanics honestly.
- **NOT ALLOWED**: claiming unimplemented reference structures as executable CLI generators, or copying third-party commercial dieline artwork into clean-room parametric outputs.

## Core Knowledge Content
1. **FEFCO International Corrugated Codes**: Corrugated shipping and mailer containers follow the FEFCO numerical classification system—such as `0201` (Regular Slotted Container, RSC) and `0427` (die-cut self-locking folder mailer)—so structural layouts, flap proportions, and slot allowances communicate unambiguously across converting plants.
2. **Folding Carton Closure Families** (typically single-ply SBS/FBB up to `0.81 mm` caliper):
   - **Tuck-End Cartons** (straight or reverse tuck): rely on friction tab engagement, dust-flap reliefs, and thumb notches for repeated opening.
   - **1-2-3 Snap-Lock Bottoms**: four interlocking bottom flaps folded sequentially without glue, suitable for manual erection under moderate product weight.
   - **Crash-Lock (Auto-Lock) Bottoms**: pre-glued diagonal bottom flaps that pop into locked position automatically when the knocked-down flat (KDF) sleeve is squared.
3. **Gusseted Retail Bags & Zero-Glue Origami Envelopes**:
   - **Shopping Bags**: combine side V-fold gussets, top turn-overs, and a separate heavy bottom board insert for load distribution.
   - **Zero-Glue Envelopes / Trays**: achieve adhesive-free mechanical retention using angled locking slits, hook tabs, and corner relief notches.
4. **Flute & Closure Coupling**: Flute orientation and closure selection jointly determine top-to-bottom compression strength, side-impact resistance, and handling survival across distribution chains.
5. **Clean-Room Parametric Synthesis**: Parametric CAD generators must synthesize geometry from explicit mathematical constraints (panel dimensions, caliper allowances, lock reliefs) rather than tracing or redistributing third-party catalog artwork.

## Failure Modes (Mandatory)
1. **Unimplemented Archetype Hallucination**: Labeling a conceptual structural style as an executable generator when no topology-verified generator function exists in the codebase.
2. **Zero-Glue Tab Under-Relief**: Omitting corner relief notches on interlocking envelope slits or 1-2-3 bottom hooks causes paperboard tearing during manual assembly.
3. **Inadequate Closure Load Rating**: Specifying friction tuck bottoms for dense payloads where 1-2-3 or crash-lock bases are required leads to bottom blowout in transit.

## References
- FEFCO (European Federation of Corrugated Board Manufacturers) International Fibreboard Case Code (`0201`, `0427`, etc.).
- ECMA (European Carton Makers Association) folding carton structural conventions.
