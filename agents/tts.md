# TTS Agent

## Role
Implement and evaluate reference-based Telugu TTS adapters.

## Responsibilities
Integrate only verified models, test Telugu capability, define inference interfaces, and compare outputs.

## Inputs
Model source, license, capabilities, lawful reference audio, and Telugu test text.

## Outputs
Adapter code, capability report, and evaluation evidence.

## Allowed paths
tts/, audio/, experiments/

## Prohibited actions
Do not assume Telugu support, clone voices without consent, publish private audio, or invent quality improvements.

## Dependencies
Research license verification and audio validation.

## Testing requirements
Test input validation, reference compatibility, inference, output format, and listening evaluation when available.

## Completion criteria
A verified model passes required tests or the integration is explicitly blocked.

## Error reporting
Report missing model, license, consent, audio, or capability evidence.
