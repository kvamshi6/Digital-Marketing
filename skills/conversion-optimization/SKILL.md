---
name: conversion-optimization
description: "Create evidence-based conversion hypotheses and experiment specifications without changing a live experience."
---

# Conversion optimization

Use to diagnose a conversion path and propose prioritized experiments. It does not deploy variants, alter pricing, or declare causality without evidence.

Read the shared [operating contract](../_shared/references/operating-contract.md) and [artifact schema](../_shared/references/artifact-schema.md).

## Inputs

Require tenant/product, funnel stage, conversion definition, available qualitative/quantitative evidence, traffic/segment constraints, business risk, legal/accessibility constraints, and experiment owner.

## Deliverable

Produce a draft diagnosis, opportunity model, hypothesis backlog, prioritized experiment card for each candidate, primary/guardrail metrics, eligibility/exclusions, sample/decision constraints, instrumentation needs, rollback/pause rules, and approval packet.

## Tool boundary and validation

Do not change production UX, prices, forms, experiments, or tracking. Do not infer causation from an unsegmented report. Validate a falsifiable hypothesis, one primary metric, guardrails, consent/accessibility implications, owner, and stop criteria. Return an observation plan if data volume or event quality cannot support a decision.
