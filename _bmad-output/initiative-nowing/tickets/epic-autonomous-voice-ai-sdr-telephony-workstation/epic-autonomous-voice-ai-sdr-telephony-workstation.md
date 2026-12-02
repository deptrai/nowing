---
tracker_id: ""
id: "epic-autonomous-voice-ai-sdr-telephony-workstation"
type: epic
title: "Autonomous Voice AI SDR & Telephony Workstation"
parent: "initiative-nowing"
covers: []
sources: []
companions: []
after: []
assignee: ""
status: done
refined: false
hitl: false
risk: low
---

# Autonomous Voice AI SDR & Telephony Workstation

## Description

*Status: in-progress.* Governed by `_bmad-output/planning-artifacts/research/technical-market-deep-recon-epic-38-voice-ai-sdr.md` and Architectural Decisions (AD-122 to AD-129).

## Outcome

*Status: in-progress.* Governed by `_bmad-output/planning-artifacts/research/technical-market-deep-recon-epic-38-voice-ai-sdr.md` and Architectural Decisions (AD-122 to AD-129).

## Requirements

- R133 (parent FR-112): LiveKit SIP Gateway & Kamailio SBC Low-Latency Telephony Bridge — → **E38.1 P0** (SIP Trunk G.711a to WebRTC Opus bridge, sub-5ms internal routing).
- R134 (parent FR-113): Voice Agent Worker Runtime với Silero VAD & Micro-clause Streaming — → **E38.2 P0** (Silero VAD v5 ONNX, FPT/Deepgram STT, Cartesia/Vbee TTS streaming, Local Filler < 80ms).
- R135 (parent FR-114): Anti-False-Interruption & Multi-tier Barge-in Engine — → **E38.3 P1** (Audio ducking -14dB, keyword spotting for backchannels, 400ms echo lockout).
- R136 (parent FR-115): Telephony Compliance Gate, National DNC 5656 & Curfew Scheduler — → **E38.4 P0** (Decree 91 curfew, 1 call/24h frequency cap, 5656 DNC check, DTMF 9/0 opt-out).
- R137 (parent FR-116): Telecom Signal Classifier, AMD & Dead-air Watchdog Engine — → **E38.5 P1** (AMD sub-4s hangup, dead-air re-prompt and drop before 8s, 180s hard max duration).
- R138 (parent FR-117): Dynamic DID & Voice Brandname Multi-tenant BYO-SIP Architecture — → **E38.6 P1** (Day-1 instant DID 024/028 provisioning, encrypted BYO-SIP credentials, Brandname portal).
- R139 (parent FR-118): Outbound Trigger Engine: Speed-to-Lead & Hiring Radar Integration — → **E38.7 P0** (Auto call within 5m of pitch view > 45s, hiring signal trigger, post-call Zalo handoff).
- R140 (parent FR-119): Voice Billing, Realtime Metering & QA Scorecard — → **E38.8 P0** (2.500đ/min block 6s+1s, 10s hang-up protection cap 15%, automated BANT QA scoring).

## Constraints

- Ràng buộc từ initiative; chi tiết AD/NFR trong `archive-v6/epics.md` và architecture docs.

## Done when

Tất cả stories trong epic này done; requirements liên quan verified.

## Boundaries

- Phạm vi theo stories trong epic; không mở rộng sang epic khác.

## References

- parent — _bmad-output/initiative-nowing/initiative-nowing.md
- v6 source — _bmad-output/archive-v6/epics.md (Epic 38)

## Notes

- Migrated from v6 epics.md Epic 38; stories: 8.
