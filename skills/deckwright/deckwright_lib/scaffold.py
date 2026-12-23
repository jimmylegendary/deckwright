#!/usr/bin/env -S python3 -B
"""Scaffold a self-contained, offline interactive technical presentation deck with all 8 signature slide archetypes."""
from __future__ import annotations

import argparse
import html
import json
import shutil
import sys
from pathlib import Path

sys.dont_write_bytecode = True

LIB_DIR = Path(__file__).resolve().parent
SKILL_DIR = LIB_DIR.parent
ASSETS_BUNDLE = SKILL_DIR / "assets_bundle"


def _head_html(title: str, default_theme: str = "engineering-whiteprint") -> str:
    themes = "engineering-whiteprint,tokyo-night,swiss-grid,blueprint,corporate-clean"
    esc_t = html.escape(title)
    return (
        f'<!DOCTYPE html>\n'
        f'<html lang="en" data-theme="{default_theme}" data-themes="{themes}" data-theme-base="assets/themes/">\n'
        f'<head>\n'
        f'<meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">\n'
        f'<title>{esc_t}</title>\n'
        f'<link rel="icon" href="data:,">\n'
        f'<link rel="stylesheet" href="assets/fonts.css">\n'
        f'<link rel="stylesheet" href="assets/base.css">\n'
        f'<link rel="stylesheet" href="assets/animations.css">\n'
        f'<link rel="stylesheet" id="theme-link" href="assets/themes/{default_theme}.css">\n'
        f'<link rel="stylesheet" href="assets/deck.css">\n'
        f'</head>\n'
        f'<body>\n'
        f'<svg class="dg dg-defs" width="0" height="0" style="position:absolute;width:0;height:0;overflow:hidden" aria-hidden="true" focusable="false"><!--MARKERS--></svg>\n'
        f'<div class="deck">\n'
    )


TAIL_HTML = """</div>
<script src="data/experiment-results.js"></script>
<script src="data/matrix-data.js"></script>
<script src="assets/results-renderer.js"></script>
<script src="assets/widgets.js"></script>
<script src="assets/runtime.js"></script>
</body>
</html>
"""

STARTER_DIAGRAMS: dict[str, str] = {
    "s01-hero-pipeline": """<svg class="dg" viewBox="0 0 1680 184" role="img" aria-labelledby="s01-pipe-t s01-pipe-d">
<title id="s01-pipe-t">End-to-End Quorum Replication Pipeline</title>
<desc id="s01-pipe-d">Five-stage flow from client command intake through batched WAL group commit, quorum append, linearizable ReadIndex, and snapshot compaction.</desc>
<line class="ln" x1="284" y1="92" x2="320" y2="92" marker-end="url(#dg-ah)"/>
<line class="ln" x1="612" y1="92" x2="648" y2="92" marker-end="url(#dg-ah)"/>
<line class="ln" x1="940" y1="92" x2="976" y2="92" marker-end="url(#dg-ah)"/>
<line class="ln-acc" x1="1268" y1="92" x2="1304" y2="92" marker-end="url(#dg-ah-acc)"/>
<g>
  <rect class="bx" x="4" y="16" width="276" height="148" rx="8"/>
  <text class="t-k" x="24" y="50">01 CLIENT INGRESS</text>
  <text class="t-h" x="24" y="88">Command Proposal</text>
  <text class="t-s" x="24" y="122">Idempotency token + term check</text>
</g>
<g>
  <rect class="bx-acc" x="328" y="16" width="276" height="148" rx="8"/>
  <text class="t-k" x="348" y="50">02 LOCAL DURABILITY</text>
  <text class="t-h" x="348" y="88">WAL Group Commit</text>
  <text class="t-m" x="348" y="122">fdatasync_batch &lt;= 64</text>
</g>
<g>
  <rect class="bx" x="656" y="16" width="276" height="148" rx="8"/>
  <text class="t-k" x="676" y="50">03 REPLICATION</text>
  <text class="t-h" x="676" y="88">Pipelined Quorum</text>
  <text class="t-s" x="676" y="122">Majority ACK (f + 1 nodes)</text>
</g>
<g>
  <rect class="bx" x="984" y="16" width="276" height="148" rx="8"/>
  <text class="t-k" x="1004" y="50">04 STATE APPLY</text>
  <text class="t-h" x="1004" y="88">ReadIndex &amp; Lease</text>
  <text class="t-s" x="1004" y="122">Log-free linearizable reads</text>
</g>
<g>
  <rect class="bx-acc" x="1312" y="16" width="364" height="148" rx="8"/>
  <text class="t-k" x="1332" y="50">05 LOG BOUNDING</text>
  <text class="t-h" x="1332" y="88">Snapshot Compaction</text>
  <g><rect class="pill-good" x="1332" y="108" width="144" height="30" rx="15"/><text class="t-s" x="1404" y="128" text-anchor="middle" style="fill:var(--text-1)">Core Verified</text></g>
  <g><rect class="bx-dash" x="1488" y="108" width="170" height="30" rx="15"/><text class="t-s" x="1573" y="128" text-anchor="middle">Geo-Witness Next</text></g>
</g>
</svg>""",
    "s02-axes-framework": """<svg class="dg" viewBox="0 0 1744 450" role="img" aria-labelledby="s02-ax-t s02-ax-d">
<title id="s02-ax-t">3-Axis by 3-Lens Consensus Evaluation Grid and Durability Spectrum</title>
<desc id="s02-ax-d">Left shows Safety, Operations, and Storage axes scored across T1 Consistency, T2 Operational Simplicity, and T3 Topology Flexibility; right ranks four replication designs.</desc>
<text class="t-k" x="4" y="24">A. 3 AXES x 3 LENSES -- ORTHOGONAL CONSENSUS EVALUATION GRID</text>
<g><rect class="bx-soft" x="200" y="44" width="212" height="72" rx="6"/><text class="t-b" x="216" y="74" style="font-weight:700;fill:var(--text-1)">T1 Consistency</text><text class="t-s" x="216" y="100">Safety + latency column</text></g>
<g><rect class="bx-soft" x="424" y="44" width="212" height="72" rx="6"/><text class="t-b" x="440" y="74" style="font-weight:700;fill:var(--text-1)">T2 Operability</text><text class="t-s" x="440" y="100">Simpler ops = higher</text></g>
<g><rect class="bx-soft" x="648" y="44" width="212" height="72" rx="6"/><text class="t-b" x="664" y="74" style="font-weight:700;fill:var(--text-1)">T3 Adaptability</text><text class="t-s" x="664" y="100">Dynamic membership</text></g>
<g><rect class="bx-soft" x="4" y="128" width="184" height="88" rx="6"/><text class="t-h" x="20" y="166">Safety</text><text class="t-s" x="20" y="196">Election + fencing</text></g>
<g><rect class="bx-soft" x="4" y="228" width="184" height="88" rx="6"/><text class="t-h" x="20" y="266">Throughput</text><text class="t-s" x="20" y="296">Batch + pipeline</text></g>
<g><rect class="bx-soft" x="4" y="328" width="184" height="88" rx="6"/><text class="t-h" x="20" y="366">Storage</text><text class="t-s" x="20" y="396">WAL + snapshot</text></g>
<g><rect class="bx" x="200" y="128" width="212" height="88" rx="6"/><text class="t-b" x="306" y="178" text-anchor="middle">Split-vote safety</text></g>
<g><rect class="bx" x="200" y="228" width="212" height="88" rx="6"/><text class="t-b" x="306" y="278" text-anchor="middle">Read linearizability</text></g>
<g><rect class="bx-acc" x="200" y="328" width="212" height="88" rx="6"/><text class="t-b" x="306" y="378" text-anchor="middle">Crash WAL integrity</text></g>
<g><rect class="bx" x="424" y="128" width="212" height="88" rx="6"/><text class="t-b" x="530" y="178" text-anchor="middle">Reconfig safety</text></g>
<g><rect class="bx" x="424" y="228" width="212" height="88" rx="6"/><text class="t-b" x="530" y="278" text-anchor="middle">Slow-follower catchup</text></g>
<g><rect class="bx" x="424" y="328" width="212" height="88" rx="6"/><text class="t-b" x="530" y="378" text-anchor="middle">Bounded disk usage</text></g>
<g><rect class="bx" x="648" y="128" width="212" height="88" rx="6"/><text class="t-b" x="754" y="178" text-anchor="middle">Joint consensus</text></g>
<g><rect class="bx" x="648" y="228" width="212" height="88" rx="6"/><text class="t-b" x="754" y="278" text-anchor="middle">Follower read offload</text></g>
<g><rect class="bx-acc" x="648" y="328" width="212" height="88" rx="6"/><text class="t-b" x="754" y="378" text-anchor="middle">Witness learner nodes</text></g>

<text class="t-k" x="916" y="24">B. COORDINATION SPECTRUM -- LEADER BOTTLENECK VS. RECOVERY COMPLEXITY</text>
<line class="ln-acc" x1="924" y1="92" x2="1720" y2="92" marker-end="url(#dg-ah-acc)"/>
<g><rect class="bx-acc" x="916" y="128" width="190" height="288" rx="6"/><text class="t-k" x="932" y="160">01 QUORUMLOG</text><text class="t-h" x="932" y="196">Pipelined Raft</text><text class="t-s" x="932" y="232">Pre-Vote + ReadIndex</text><text class="t-s" x="932" y="260">Batched WAL fsync</text><text class="t-acc t-s" x="932" y="388">1 RTT commit</text></g>
<g><rect class="bx" x="1120" y="128" width="190" height="288" rx="6"/><text class="t-k" x="1136" y="160">02 MULTI-PAXOS</text><text class="t-h" x="1136" y="196">Out-of-Order</text><text class="t-s" x="1136" y="232">Slot-hole compaction</text><text class="t-s" x="1136" y="260">Custom reconfig protocol</text><text class="t-s" x="1136" y="388">1 RTT steady</text></g>
<g><rect class="bx" x="1324" y="128" width="190" height="288" rx="6"/><text class="t-k" x="1340" y="160">03 EPAXOS</text><text class="t-h" x="1340" y="196">Leaderless</text><text class="t-s" x="1340" y="232">Dependency graph SCC</text><text class="t-s" x="1340" y="260">Conflict tail spikes</text><text class="t-s" x="1340" y="388">1-2 RTT var</text></g>
<g><rect class="bx" x="1528" y="128" width="208" height="288" rx="6"/><text class="t-k" x="1544" y="160">04 CHAIN REP</text><text class="t-h" x="1544" y="196">Head-to-Tail</text><text class="t-s" x="1544" y="232">External config master</text><text class="t-s" x="1544" y="260">N-hop write latency</text><text class="t-warn t-s" x="1544" y="388">N hops serial</text></g>
</svg>""",
    "s04-archmap": """<svg class="dg am-svg" viewBox="0 0 1160 660" role="group" aria-labelledby="s04-am-t s04-am-d">
<title id="s04-am-t">QuorumLog Consensus Engine Architecture Map</title>
<desc id="s04-am-d">Clickable architecture diagram spanning Client RPC Router at the top, Election/WAL/Replication modules in the core, and Durable Storage &amp; Snapshot Store at the base.</desc>
<g><rect class="bx-zone" x="4" y="20" width="1152" height="104" rx="8"/></g>
<g><rect class="pill-bg" x="20" y="6" width="210" height="26" rx="13"/><text class="t-k" x="125" y="23" text-anchor="middle">INGRESS &amp; LEASE ROUTER</text></g>
<g><rect class="bx-zone" x="4" y="158" width="1152" height="290" rx="8"/></g>
<g><rect class="pill-bg" x="20" y="144" width="236" height="26" rx="13"/><text class="t-k" x="138" y="161" text-anchor="middle">CONSENSUS &amp; REPLICATION</text></g>
<g><rect class="bx-zone" x="4" y="482" width="1152" height="156" rx="8"/></g>
<g><rect class="pill-bg" x="20" y="468" width="224" height="26" rx="13"/><text class="t-k" x="132" y="485" text-anchor="middle">STORAGE &amp; COMPACTION</text></g>

<line class="ln" x1="280" y1="108" x2="280" y2="180" marker-end="url(#dg-ah)"/>
<line class="ln" x1="880" y1="108" x2="880" y2="180" marker-end="url(#dg-ah)"/>
<path class="ln" d="M280,264 V300 H460 V334" marker-end="url(#dg-ah)"/>
<path class="ln" d="M880,264 V300 H640 V334" marker-end="url(#dg-ah)"/>
<line class="ln-dash" x1="744" y1="376" x2="852" y2="376" marker-end="url(#dg-ah-dash)"/>
<line class="ln-acc" x1="550" y1="510" x2="550" y2="420" marker-end="url(#dg-ah-acc)"/>

<g class="am-node" data-key="router" role="button" aria-label="Session &amp; ReadIndex Router">
  <rect class="box" x="24" y="40" width="1112" height="66" rx="6"/>
  <text class="nm" x="44" y="81">Session &amp; ReadIndex Router</text>
  <text class="rl" x="390" y="81">Deduplication table + leader lease + heartbeat quorum read</text>
  <g><rect class="pill-good" x="968" y="59" width="148" height="28" rx="14"/><text class="t-s" x="1042" y="78" text-anchor="middle">Implemented</text></g>
</g>
<g class="am-node" data-key="wal" role="button" aria-label="wal-group-appender">
  <rect class="box" x="24" y="182" width="500" height="82" rx="6"/>
  <text class="nm" x="44" y="216">wal-group-appender</text>
  <text class="rl" x="44" y="244">CRC32C ring batching + parallel disk append</text>
  <g><rect class="pill-good" x="416" y="194" width="88" height="26" rx="13"/><text class="t-s" x="460" y="212" text-anchor="middle">Active</text></g>
</g>
<g class="am-node" data-key="quorum" role="button" aria-label="quorum-replicator">
  <rect class="box" x="636" y="182" width="500" height="82" rx="6"/>
  <text class="nm" x="656" y="216">quorum-replicator</text>
  <text class="rl" x="656" y="244">In-flight AppendEntries pipeline + Pre-Vote</text>
  <g><rect class="pill-good" x="1028" y="194" width="88" height="26" rx="13"/><text class="t-s" x="1072" y="212" text-anchor="middle">Active</text></g>
</g>
<g class="am-node" data-key="applier" role="button" aria-label="state-applier">
  <rect class="box" x="356" y="336" width="386" height="82" rx="6"/>
  <text class="nm" x="376" y="370">state-applier</text>
  <text class="rl" x="376" y="398">Deterministic apply loop + commit index</text>
  <g><rect class="pill-good" x="634" y="348" width="90" height="26" rx="13"/><text class="t-s" x="679" y="366" text-anchor="middle">Core</text></g>
</g>
<g class="am-node design" data-key="witness" role="button" aria-label="geo-witness-tier">
  <rect class="box" x="856" y="336" width="280" height="82" rx="6"/>
  <text class="nm" x="876" y="370">geo-witness</text>
  <text class="rl" x="876" y="398">Log-only WAN tie-breaker</text>
  <g><rect class="pill-bg" x="1040" y="348" width="80" height="26" rx="13"/><text class="t-s" x="1080" y="366" text-anchor="middle">Design</text></g>
</g>
<g class="am-node" data-key="snapshot" role="button" aria-label="snapshot-compactor">
  <rect class="box" x="24" y="512" width="1112" height="96" rx="6"/>
  <text class="nm" x="44" y="554">snapshot-compactor &amp; segment-store</text>
  <text class="rl" x="44" y="586">Copy-on-write checkpointing + chunked InstallSnapshot stream + WAL truncation</text>
  <g><rect class="pill-good" x="968" y="538" width="148" height="28" rx="14"/><text class="t-s" x="1042" y="557" text-anchor="middle">Crash-Verified</text></g>
</g>
</svg>""",
    "s05-cf-all": """<svg class="dg" viewBox="0 0 1240 280" role="img" aria-labelledby="s05-cfa-t s05-cfa-d">
<title id="s05-cfa-t">All Consensus Subsystems Enabled</title>
<desc id="s05-cfa-d">Pre-Vote, WAL group commit, ReadIndex lease, and snapshot compaction operating together.</desc>
<line class="ln-acc" x1="276" y1="140" x2="332" y2="140" marker-end="url(#dg-ah-acc)"/>
<line class="ln-acc" x1="588" y1="140" x2="644" y2="140" marker-end="url(#dg-ah-acc)"/>
<line class="ln-acc" x1="900" y1="140" x2="956" y2="140" marker-end="url(#dg-ah-acc)"/>
<g><rect class="bx-acc" x="16" y="56" width="256" height="168" rx="8"/><text class="t-k" x="36" y="92">01 PRE-VOTE</text><text class="t-h" x="36" y="130">Election Guard</text><text class="t-s" x="36" y="164">Blocks partition term inflation</text><g><rect class="pill-good" x="36" y="182" width="96" height="26" rx="13"/><text class="t-s" x="84" y="200" text-anchor="middle">Active ON</text></g></g>
<g><rect class="bx-acc" x="336" y="56" width="248" height="168" rx="8"/><text class="t-k" x="356" y="92">02 BATCH WAL</text><text class="t-h" x="356" y="130">Group Commit</text><text class="t-s" x="356" y="164">Amortizes NVMe fdatasync</text><g><rect class="pill-good" x="356" y="182" width="96" height="26" rx="13"/><text class="t-s" x="404" y="200" text-anchor="middle">Active ON</text></g></g>
<g><rect class="bx-acc" x="648" y="56" width="248" height="168" rx="8"/><text class="t-k" x="668" y="92">03 READINDEX</text><text class="t-h" x="668" y="130">Quorum Reads</text><text class="t-s" x="668" y="164">Bypasses WAL write path</text><g><rect class="pill-good" x="668" y="182" width="96" height="26" rx="13"/><text class="t-s" x="716" y="200" text-anchor="middle">Active ON</text></g></g>
<g><rect class="bx-acc" x="960" y="56" width="264" height="168" rx="8"/><text class="t-k" x="980" y="92">04 COMPACT</text><text class="t-h" x="980" y="130">CoW Snapshot</text><text class="t-s" x="980" y="164">Bounds replay &amp; disk footprint</text><g><rect class="pill-good" x="980" y="182" width="124" height="26" rx="13"/><text class="t-s" x="1042" y="200" text-anchor="middle">SLA Guaranteed</text></g></g>
</svg>""",
    "s05-cf-batch": """<svg class="dg" viewBox="0 0 1240 280" role="img" aria-labelledby="s05-cfb-t s05-cfb-d">
<title id="s05-cfb-t">WAL Group Commit Disabled</title>
<desc id="s05-cfb-d">Disabling group commit forces one synchronous fdatasync per proposal, collapsing write throughput by 8x.</desc>
<line class="ln" x1="276" y1="140" x2="332" y2="140" marker-end="url(#dg-ah)"/>
<line class="ln-hot" x1="588" y1="140" x2="644" y2="140" marker-end="url(#dg-ah-hot)"/>
<line class="ln" x1="900" y1="140" x2="956" y2="140" marker-end="url(#dg-ah)"/>
<g><rect class="bx" x="16" y="56" width="256" height="168" rx="8"/><text class="t-k" x="36" y="92">01 PRE-VOTE</text><text class="t-h" x="36" y="130">Election Guard</text><text class="t-s" x="36" y="164">Leader remains stable</text></g>
<g><rect class="bx-hot" x="336" y="56" width="248" height="168" rx="8"/><text class="t-k t-warn" x="356" y="92">02 BATCH WAL - OFF</text><text class="t-h" x="356" y="130">Serial fsync</text><text class="t-s" x="356" y="164">1 NVMe flush per entry</text><g><rect class="pill-bad" x="356" y="182" width="116" height="26" rx="13"/><text class="t-s" x="414" y="200" text-anchor="middle">IOPS Bottleneck</text></g></g>
<g><rect class="bx" x="648" y="56" width="248" height="168" rx="8"/><text class="t-k" x="668" y="92">03 READINDEX</text><text class="t-h" x="668" y="130">Quorum Reads</text><text class="t-s" x="668" y="164">Wait behind stalled commit</text></g>
<g><rect class="bx-dash" x="960" y="56" width="264" height="168" rx="8"/><text class="t-k" x="980" y="92">04 COMPACT</text><text class="t-h" x="980" y="130">CoW Snapshot</text><text class="t-s" x="980" y="164">8.4x lower write throughput</text></g>
</svg>""",
    "s05-cf-readindex": """<svg class="dg" viewBox="0 0 1240 280" role="img" aria-labelledby="s05-cfr-t s05-cfr-d">
<title id="s05-cfr-t">ReadIndex Optimization Disabled</title>
<desc id="s05-cfr-d">Without ReadIndex, every linearizable read must append a no-op entry to the Raft log and fsync to disk.</desc>
<line class="ln" x1="276" y1="140" x2="332" y2="140" marker-end="url(#dg-ah)"/>
<line class="ln-dash" x1="588" y1="140" x2="644" y2="140" marker-end="url(#dg-ah-dash)"/>
<line class="ln-hot" x1="900" y1="140" x2="956" y2="140" marker-end="url(#dg-ah-hot)"/>
<g><rect class="bx" x="16" y="56" width="256" height="168" rx="8"/><text class="t-k" x="36" y="92">01 PRE-VOTE</text><text class="t-h" x="36" y="130">Election Guard</text><text class="t-s" x="36" y="164">Term stability intact</text></g>
<g><rect class="bx" x="336" y="56" width="248" height="168" rx="8"/><text class="t-k" x="356" y="92">02 BATCH WAL</text><text class="t-h" x="356" y="130">Group Commit</text><text class="t-s" x="356" y="164">Flooded by read entries</text></g>
<g><rect class="bx-hot" x="648" y="56" width="248" height="168" rx="8"/><text class="t-k t-warn" x="668" y="92">03 READINDEX - OFF</text><text class="t-h" x="668" y="130">Log-Appended Read</text><text class="t-s" x="668" y="164">Every GET writes Raft WAL</text><g><rect class="pill-bad" x="668" y="182" width="118" height="26" rx="13"/><text class="t-s" x="727" y="200" text-anchor="middle">4.6x Read Tail</text></g></g>
<g><rect class="bx-dash" x="960" y="56" width="264" height="168" rx="8"/><text class="t-k" x="980" y="92">04 COMPACT</text><text class="t-h" x="980" y="130">CoW Snapshot</text><text class="t-s" x="980" y="164">Premature WAL rollover</text></g>
</svg>""",
    "s05-cf-prevote": """<svg class="dg" viewBox="0 0 1240 280" role="img" aria-labelledby="s05-cfp-t s05-cfp-d">
<title id="s05-cfp-t">Pre-Vote Fence Disabled</title>
<desc id="s05-cfp-d">Disabling Pre-Vote allows a partitioned minority node to increment its term and force disruptive leader step-down upon healing.</desc>
<line class="ln-hot" x1="276" y1="140" x2="332" y2="140" marker-end="url(#dg-ah-hot)"/>
<line class="ln-dash" x1="588" y1="140" x2="644" y2="140" marker-end="url(#dg-ah-dash)"/>
<line class="ln-dash" x1="900" y1="140" x2="956" y2="140" marker-end="url(#dg-ah-dash)"/>
<g><rect class="bx-hot" x="16" y="56" width="256" height="168" rx="8"/><text class="t-k t-warn" x="36" y="92">01 PRE-VOTE - OFF</text><text class="t-h" x="36" y="130">Term Inflation</text><text class="t-s" x="36" y="164">Rejoining node forces stepdown</text><g><rect class="pill-bad" x="36" y="182" width="128" height="26" rx="13"/><text class="t-s" x="100" y="200" text-anchor="middle">Availability Drop</text></g></g>
<g><rect class="bx" x="336" y="56" width="248" height="168" rx="8"/><text class="t-k" x="356" y="92">02 BATCH WAL</text><text class="t-h" x="356" y="130">Group Commit</text><text class="t-s" x="356" y="164">In-flight batch aborted</text></g>
<g><rect class="bx" x="648" y="56" width="248" height="168" rx="8"/><text class="t-k" x="668" y="92">03 READINDEX</text><text class="t-h" x="668" y="130">Quorum Reads</text><text class="t-s" x="668" y="164">Lease revoked on term bump</text></g>
<g><rect class="bx-dash" x="960" y="56" width="264" height="168" rx="8"/><text class="t-k" x="980" y="92">04 COMPACT</text><text class="t-h" x="980" y="130">CoW Snapshot</text><text class="t-s" x="980" y="164">320 ms election pause spike</text></g>
</svg>""",
    "s06-flow-seq": """<svg class="dg" viewBox="0 0 1160 540" role="img" aria-labelledby="s06-fl-t s06-fl-d">
<title id="s06-fl-t">4-Stage Consensus Commit Sequence</title>
<desc id="s06-fl-d">Step-by-step lifecycle from leader log assignment and parallel local WAL + AppendEntries broadcast to majority quorum advance and state machine apply.</desc>
<g data-steps="1">
  <rect class="bx" x="24" y="24" width="1112" height="106" rx="8"/>
  <text class="t-k" x="48" y="58">STEP 1 - LOG INDEX ASSIGNMENT</text>
  <text class="t-h" x="48" y="94">Leader assigns monotonic (term, index) to client batch</text>
  <text class="t-m" x="800" y="94">entry = (T=7, idx=4096..4127)</text>
</g>
<line class="ln" x1="580" y1="130" x2="580" y2="158" marker-end="url(#dg-ah)"/>
<g data-steps="2">
  <rect class="bx" x="24" y="162" width="1112" height="106" rx="8"/>
  <text class="t-k" x="48" y="196">STEP 2 - PARALLEL WAL APPEND &amp; RPC PIPELINE</text>
  <text class="t-h" x="48" y="232">Local NVMe group fdatasync overlaps follower AppendEntries</text>
  <text class="t-m" x="800" y="232">parallel(local_wal, rpc_send)</text>
</g>
<line class="ln" x1="580" y1="268" x2="580" y2="296" marker-end="url(#dg-ah)"/>
<g data-steps="3">
  <rect class="bx" x="24" y="300" width="1112" height="106" rx="8"/>
  <text class="t-k" x="48" y="334">STEP 3 - MAJORITY QUORUM INTERSECTION</text>
  <text class="t-h" x="48" y="370">Advance commitIndex once median matchIndex &gt;= N/2 + 1</text>
  <text class="t-m" x="800" y="370">commit_idx = median(match[])</text>
</g>
<line class="ln-acc" x1="580" y1="406" x2="580" y2="434" marker-end="url(#dg-ah-acc)"/>
<g data-steps="4">
  <rect class="bx-acc" x="24" y="438" width="1112" height="88" rx="8"/>
  <text class="t-k" x="48" y="470">STEP 4 - DETERMINISTIC APPLY &amp; READINDEX RELEASE</text>
  <text class="t-h" x="48" y="504">Apply committed entries to state machine and wake pending reads</text>
  <text class="t-m" x="800" y="504">applied_idx &gt;= read_commit_idx</text>
</g>
</svg>""",
    "s08-faq-q1": """<svg class="dg" viewBox="0 0 1160 360" role="img" aria-labelledby="s08-q1-t s08-q1-d">
<title id="s08-q1-t">Q1 Clock Skew vs. ReadIndex Safety</title>
<desc id="s08-q1-d">Comparison of bounded clock-lease reads versus heartbeat-quorum ReadIndex under NTP clock jumps.</desc>
<g><rect class="bx" x="20" y="36" width="520" height="280" rx="8"/><text class="t-k" x="44" y="76">CLOCK-LEASE READS</text><text class="t-h" x="44" y="116">Local Monotonic Timer</text><text class="t-b" x="44" y="162">Zero network RTT on leader reads</text><text class="t-s" x="44" y="198">Requires bounded clock drift &lt; lease_epsilon</text><g><rect class="pill-warn" x="44" y="248" width="196" height="30" rx="15"/><text class="t-s" x="142" y="268" text-anchor="middle">VM Pause Sensitive</text></g></g>
<line class="ln-acc" x1="552" y1="176" x2="608" y2="176" marker-end="url(#dg-ah-acc)"/>
<g><rect class="bx-acc" x="620" y="36" width="520" height="280" rx="8"/><text class="t-k" x="644" y="76">HEARTBEAT READINDEX</text><text class="t-h" x="644" y="116">64-Byte Quorum Heartbeat</text><text class="t-b" x="644" y="162">Clock-free linearizability guarantee</text><text class="t-s" x="644" y="198">Coalesces 1,000+ concurrent reads per heartbeat</text><g><rect class="pill-good" x="644" y="248" width="196" height="30" rx="15"/><text class="t-s" x="742" y="268" text-anchor="middle">Default Safe Mode</text></g></g>
</svg>""",
    "s08-faq-q2": """<svg class="dg" viewBox="0 0 1160 360" role="img" aria-labelledby="s08-q2-t s08-q2-d">
<title id="s08-q2-t">Q2 Joint Consensus Membership Changes</title>
<desc id="s08-q2-d">Two-phase C_old,new joint quorum transition prevents two disjoint majorities from electing leaders concurrently.</desc>
<g><rect class="bx" x="20" y="56" width="340" height="240" rx="8"/><text class="t-k" x="44" y="96">PHASE 0 - LEARNER CATCHUP</text><text class="t-h" x="44" y="136">Non-Voting Sync</text><text class="t-num" x="44" y="186">0 Quorum Lag</text><text class="t-s" x="44" y="224">Stream snapshot before voting rights</text></g>
<line class="ln" x1="370" y1="176" x2="418" y2="176" marker-end="url(#dg-ah)"/>
<g><rect class="bx-hot" x="428" y="56" width="340" height="240" rx="8"/><text class="t-k t-warn" x="452" y="96">PHASE 1 - JOINT QUORUM</text><text class="t-h" x="452" y="136">Dual Majority C_old,new</text><text class="t-num" x="452" y="186">2 Quorums</text><text class="t-s" x="452" y="224">Both old and new majorities sign</text></g>
<line class="ln-acc" x1="778" y1="176" x2="826" y2="176" marker-end="url(#dg-ah-acc)"/>
<g><rect class="bx-acc" x="836" y="56" width="304" height="240" rx="8"/><text class="t-k" x="860" y="96">PHASE 2 - COMMIT C_new</text><text class="t-h" x="860" y="136">Clean Cutover</text><text class="t-num" x="860" y="186">Zero Split-Brain</text><text class="t-s" x="860" y="224">Old leader steps down safely</text></g>
</svg>""",
    "s08-faq-q3": """<svg class="dg" viewBox="0 0 1160 360" role="img" aria-labelledby="s08-q3-t s08-q3-d">
<title id="s08-q3-t">Q3 Live Benchmark Data Refresh Path</title>
<desc id="s08-q3-d">Swapping data/experiment-results.js updates every KPI, Pareto curve, and ranking table without editing slide HTML.</desc>
<g><rect class="bx" x="20" y="72" width="336" height="216" rx="8"/><text class="t-k" x="44" y="112">01 JEPSEN &amp; YCSB RUN</text><text class="t-h" x="44" y="152">JSON Benchmark Log</text><text class="t-s" x="44" y="192">Pinned commit SHA &amp; workload seed</text></g>
<line class="ln" x1="366" y1="180" x2="414" y2="180" marker-end="url(#dg-ah)"/>
<g><rect class="bx-acc" x="424" y="72" width="336" height="216" rx="8"/><text class="t-k" x="448" y="112">02 DATA MODULE</text><text class="t-h" x="448" y="152">experiment-results.js</text><text class="t-s" x="448" y="192">Single declarative data payload</text></g>
<line class="ln-acc" x1="770" y1="180" x2="818" y2="180" marker-end="url(#dg-ah-acc)"/>
<g><rect class="bx" x="828" y="72" width="312" height="216" rx="8"/><text class="t-k" x="852" y="112">03 3-GATE RE-AUDIT</text><text class="t-h" x="852" y="152">Charts + Browser QA</text><text class="t-s" x="852" y="192">Zero-overflow verification</text></g>
</svg>""",
    "s08-faq-q4": """<svg class="dg" viewBox="0 0 1160 360" role="img" aria-labelledby="s08-q4-t s08-q4-d">
<title id="s08-q4-t">Q4 Current Scope vs. WAN Geo-Witness Roadmap</title>
<desc id="s08-q4-d">Implemented single-region 3-to-5 node Raft engine versus upcoming cross-region witness tie-breaker contract.</desc>
<g><rect class="bx-acc" x="20" y="56" width="520" height="248" rx="8"/><text class="t-k" x="44" y="96">IMPLEMENTED - REGIONAL QUORUM</text><text class="t-h" x="44" y="136">Pipelined WAL + ReadIndex + CoW</text><text class="t-b" x="44" y="180">3-to-7 full replicas across local AZs</text><g><rect class="pill-good" x="44" y="232" width="168" height="30" rx="15"/><text class="t-s" x="128" y="252" text-anchor="middle">Production Ready</text></g></g>
<line class="ln-dash" x1="552" y1="180" x2="608" y2="180" marker-end="url(#dg-ah-dash)"/>
<g><rect class="bx-dash" x="620" y="56" width="520" height="248" rx="8"/><text class="t-k" x="644" y="96">DESIGN CONTRACT - WAN WITNESS</text><text class="t-h" x="644" y="136">Stateless Vote-Only Tie-Breaker</text><text class="t-b" x="644" y="180">2 data AZs + 1 lightweight metadata witness</text><g><rect class="pill-bg" x="644" y="232" width="184" height="30" rx="15"/><text class="t-s" x="736" y="252" text-anchor="middle">Explicitly Gated</text></g></g>
</svg>""",
}


def _ch0_html(title: str, subtitle: str, kicker: str) -> str:
    return f"""<!-- ============================== 01 - COVER ============================== -->
<section class="slide cover" data-title="Cover">
  <p class="cv-kicker">{html.escape(kicker)}</p>
  <h1 class="cv-title">{html.escape(title)}</h1>
  <p class="cv-sub">{html.escape(subtitle)}</p>
  <div class="cv-meta">
    <span class="bd plain mono">Offline Single Bundle - 5 Themes - 2-Way Presenter Sync</span>
  </div>
  <figure class="fig" style="margin-top:28px"><!--#svg s01-hero-pipeline--></figure>
  <nav class="chap-strip" aria-label="Chapters" style="margin-top:32px">
    <a class="chap" href="#/2"><span class="cn">01 - S02-03</span><span class="ct">Framing &amp; Matrix</span><span class="cs">3-Axis x 3-Lens Comparison</span></a>
    <a class="chap" href="#/4"><span class="cn">02 - S04-06</span><span class="ct">Core Architecture</span><span class="cs">Map, Counterfactuals &amp; Flow</span></a>
    <a class="chap" href="#/7"><span class="cn">03 - S07-08</span><span class="ct">Results &amp; FAQ</span><span class="cs">3-View Pareto &amp; Visual Q&amp;A</span></a>
  </nav>
  <div class="keys" aria-label="Keyboard Shortcuts">
    <span class="k"><kbd>&larr;</kbd><kbd>&rarr;</kbd> Navigate</span>
    <span class="k"><kbd>S</kbd> Presenter Mode</span>
    <span class="k"><kbd>O</kbd> Overview</span>
    <span class="k"><kbd>T</kbd> Theme</span>
    <span class="k"><kbd>N</kbd> Notes</span>
  </div>
  <aside class="notes">
    <div class="script">
      <div class="script-step">
        <span class="stage-cue">Gaze: One-line thesis under the title</span>
        <p>Welcome everyone. Today we examine how a replicated consensus storage engine achieves sub-millisecond read latency and high write throughput without relaxing strict linearizability. Look at the subtitle right under the title: by combining <strong>parallel WAL group commit with log-free ReadIndex heartbeats</strong>, we remove redundant disk flushes from the critical path while keeping Raft crash safety intact.</p>
      </div>
      <div class="script-step">
        <span class="stage-cue">Gesture: Five-stage pipeline 01 to 05</span>
        <p>Follow the five boxes across the center diagram from left to right. Client proposals enter with idempotency tokens, flush once per batch into local NVMe segments while simultaneously streaming to quorum followers, and unlock <strong>copy-on-write snapshot compaction</strong> at stage five. Notice the dashed pill on the far right: cross-region witness nodes remain gated as a future contract.</p>
      </div>
    </div>
    <div class="qa">
      <p><strong>Defense Memo (Cover)</strong> -- "Does batching WAL writes delay single-client requests?" -> No. Group commit flushes immediately whenever the ring empties, so concurrency=1 latency adds zero artificial timer delay while concurrent bursts automatically coalesce into one fdatasync call.</p>
    </div>
  </aside>
</section>
"""


CH1_HTML = """<!-- ============================== 02 - EVALUATION AXES ============================== -->
<section class="slide s" data-title="3-Axis Evaluation Framework">
  <header class="s-head">
    <div class="s-kicker"><span class="chip">Ch 1 - Framing</span><span>Orthogonal Evaluation Protocol</span></div>
    <h2 class="s-title">3 Axes x 3 Lenses -- Separating Safety Guarantees from Tail Latency</h2>
  </header>
  <div class="s-body">
    <figure class="fig"><!--#svg s02-axes-framework--></figure>
    <div class="strip">
      <div class="c primary compact"><p class="c-k">Rule 1 - Separate Metrics</p><p class="big-p"><strong>Ordinal grades score safety</strong>; latency stays numeric</p></div>
      <div class="c primary compact"><p class="c-k">Rule 2 - Layer Isolation</p><p class="big-p"><strong>Election, replication, and WAL</strong> scored independently</p></div>
      <div class="c primary compact"><p class="c-k">Rule 3 - Shipped vs. Target</p><p class="big-p"><strong>Shipped engine and WAN target</strong> occupy separate rows</p></div>
    </div>
  </div>
  <footer class="s-foot"><span class="s-src">Source: Ongaro &amp; Ousterhout (USENIX ATC 2014) + Jepsen Consensus Rubric v2</span><span class="s-pg">{{PG}}</span></footer>
  <aside class="notes">
    <div class="script">
      <div class="script-step">
        <span class="stage-cue">Gaze: Left 3x3 evaluation grid (Panel A)</span>
        <p>Before comparing protocols, let us lock down our yardstick. On the left grid, we evaluate every consensus engine across Safety, Throughput, and Storage under <strong>three distinct lenses</strong>: T1 consistency guarantees, T2 operational simplicity, and T3 membership adaptability. Under T2, fewer moving parts earn a higher grade.</p>
      </div>
      <div class="script-step">
        <span class="stage-cue">Gaze: Right coordination spectrum 01 to 04 (Panel B)</span>
        <p>Now scan the four architectures on the right. Leaderless EPaxos eliminates a fixed leader on paper, yet dependency-graph strongly connected components trigger severe tail latency spikes whenever hot keys collide. That trade-off explains why we separate <strong>shipped single-region capabilities from future WAN targets</strong> on every comparison table.</p>
      </div>
    </div>
    <div class="qa">
      <p><strong>Defense Memo (Framing)</strong> -- "Why penalize Chain Replication on T2 Operability?" -> Chain Replication cannot reconfigure failed nodes by itself; it delegates membership changes to an external Paxos or Raft configuration master, doubling operational surface area.</p>
    </div>
  </aside>
</section>

<!-- ============================== 03 - 3-LENS MATRIX ============================== -->
<section class="slide s" data-title="3-Lens Protocol Matrix">
  <header class="s-head">
    <div class="s-kicker"><span class="chip">Ch 1 - Framing</span><span>Click any row to open primary evidence</span></div>
    <h2 class="s-title">Multi-Lens Consensus Protocol Comparison Matrix</h2>
  </header>
  <div class="s-body">
    <div class="mx-wrap" data-widget="matrix">
      <div class="mx-left">
        <div class="mx-bar">
          <div class="tabs" role="tablist" aria-label="Lens selector">
            <button class="tab" type="button" role="tab" data-lens="t1">T1 Safety &amp; Latency</button>
            <button class="tab" type="button" role="tab" data-lens="t2">T2 Operational Simplicity</button>
            <button class="tab" type="button" role="tab" data-lens="t3">T3 Topology Flexibility</button>
          </div>
          <div class="tabs" aria-label="Cohort scope">
            <button class="tab sm" type="button" data-view="core">Core Cohort</button>
            <button class="tab sm" type="button" data-view="full">Full View</button>
          </div>
        </div>
        <div class="mx-scroll tscroll" aria-live="polite"></div>
        <div class="hstack" style="justify-content:space-between">
          <p class="mx-foot fn"></p>
          <div class="glegend"><span class="gr" data-g="1">Lowest</span><span class="gr" data-g="2">Low</span><span class="gr" data-g="3">Low-Mid</span><span class="gr" data-g="4">Mid</span><span class="gr" data-g="5">Mid-High</span><span class="gr" data-g="6">High</span><span class="gr" data-g="7">Highest</span><span class="gr goal">Target</span><span class="gr na">N/A</span></div>
        </div>
      </div>
      <div class="insp c" aria-live="polite"></div>
    </div>
  </div>
  <footer class="s-foot"><span class="s-src">Source: data/matrix-data.js - Click rows to inspect published proofs and failure modes</span><span class="s-pg">{{PG}}</span></footer>
  <aside class="notes">
    <div class="script">
      <div class="script-step">
        <button type="button" class="act-cue" data-act="lens:t1">Click: T1 Safety &amp; Latency</button>
        <button type="button" class="act-cue" data-act="tool:quorumlog">Click: QuorumLog Row</button>
        <p>Here is the full landscape side by side. Selecting any row immediately populates the right-hand inspector with bar profiles and primary literature citations. Under T1, our <strong>QuorumLog shipped row</strong> scores High on election fencing, linearizable reads, and crash WAL recovery, while cross-region WAN quorum latency remains Mid until witness nodes ship.</p>
      </div>
      <div class="script-step">
        <button type="button" class="act-cue" data-act="tool:epaxos">Click: EPaxos Row</button>
        <button type="button" class="act-cue" data-act="lens:t2">Click: T2 Operability</button>
        <p>Click EPaxos and switch to T2 Operational Simplicity. Leaderless execution shines when keys are disjoint, yet recovery and dependency-cycle execution dramatically complicate production debugging.</p>
      </div>
      <div class="script-step">
        <button type="button" class="act-cue" data-act="lens:t3">Click: T3 Flexibility</button>
        <button type="button" class="act-cue" data-act="view:full">Click: Full View</button>
        <button type="button" class="act-cue" data-act="view:core">Click: Core Cohort</button>
        <p>Flip to T3 Topology Flexibility, expand Full View to include Chain Replication, and return to Core Cohort. Notice how <strong>no consensus family gets a free lunch</strong>: leader-driven logs trade single-leader write serialization for clean contiguous prefix invariants.</p>
      </div>
    </div>
    <div class="qa">
      <p><strong>Defense Memo (Matrix)</strong> -- "Why is Multi-Paxos rated lower on T2 Operability than Raft?" -> Multi-Paxos permits out-of-order log holes during leader transitions, requiring extra gap-filling phases and bespoke reconfiguration machinery.</p>
    </div>
  </aside>
</section>
"""


CH2_HTML = """<!-- ============================== 04 - ARCHITECTURE MAP ============================== -->
<section class="slide s" data-title="Interactive Architecture Map">
  <header class="s-head">
    <div class="s-kicker"><span class="chip">Ch 2 - Architecture</span><span>Click any SVG module to inspect I/O contracts</span></div>
    <h2 class="s-title">QuorumLog Engine Map -- Ingress Router to CoW Snapshot Store</h2>
  </header>
  <div class="s-body">
    <div class="am-wrap" data-widget="select" data-initial="router">
      <figure class="fig"><!--#svg s04-archmap--></figure>
      <div class="vstack" style="min-height:0">
        <div class="c acc" data-panel="router"><h3 class="c-h">Session &amp; ReadIndex Router</h3>
          <div class="kv-row"><span class="fn">Input</span><span>Client RPC + client_seq token</span></div>
          <div class="kv-row"><span class="fn">Role</span><span>Idempotency check &amp; read batching</span></div>
          <div class="kv-row"><span class="fn">Output</span><span>Linearizable result or leader redirect</span></div>
          <div class="kv-row"><span class="fn">Boundary</span><span>Coalesces reads per heartbeat round</span></div>
          <div class="hstack" style="margin-top:10px"><span class="bd impl">Implemented</span></div></div>
        <div class="c acc" data-panel="wal" hidden><h3 class="c-h">wal-group-appender</h3>
          <div class="kv-row"><span class="fn">Input</span><span>Ordered log batch (&lt;= 64 entries)</span></div>
          <div class="kv-row"><span class="fn">Role</span><span>CRC32C framing &amp; batched fdatasync</span></div>
          <div class="kv-row"><span class="fn">Output</span><span>Durable local matchIndex advance</span></div>
          <div class="kv-row"><span class="fn">Boundary</span><span>Torn tail frame auto-truncated on boot</span></div>
          <div class="hstack" style="margin-top:10px"><span class="bd impl">Implemented</span></div></div>
        <div class="c acc" data-panel="quorum" hidden><h3 class="c-h">quorum-replicator</h3>
          <div class="kv-row"><span class="fn">Input</span><span>Log entries + peer matchIndex state</span></div>
          <div class="kv-row"><span class="fn">Role</span><span>Pipelined AppendEntries &amp; Pre-Vote</span></div>
          <div class="kv-row"><span class="fn">Output</span><span>Majority commitIndex watermark</span></div>
          <div class="kv-row"><span class="fn">Boundary</span><span>Caps in-flight window to 16 MiB/peer</span></div>
          <div class="hstack" style="margin-top:10px"><span class="bd impl">Implemented</span></div></div>
        <div class="c acc" data-panel="applier" hidden><h3 class="c-h">state-applier</h3>
          <div class="kv-row"><span class="fn">Input</span><span>Committed entries (applied..commit)</span></div>
          <div class="kv-row"><span class="fn">Role</span><span>Deterministic B-tree state transition</span></div>
          <div class="kv-row"><span class="fn">Output</span><span>Updated state + ReadIndex barrier wake</span></div>
          <div class="kv-row"><span class="fn">Boundary</span><span>Single-threaded deterministic order</span></div>
          <div class="hstack" style="margin-top:10px"><span class="bd impl">Implemented</span></div></div>
        <div class="c muted" data-panel="witness" hidden><h3 class="c-h">geo-witness (Design Contract)</h3>
          <div class="kv-row"><span class="fn">Input</span><span>Metadata-only term &amp; index headers</span></div>
          <div class="kv-row"><span class="fn">Role</span><span>3rd-AZ tie-breaker without state copy</span></div>
          <div class="kv-row"><span class="fn">Output</span><span>Quorum vote &amp; commit certificate</span></div>
          <div class="kv-row"><span class="fn">Boundary</span><span>Fails closed until v2 wire freeze</span></div>
          <div class="hstack" style="margin-top:10px"><span class="bd design">Design Contract</span></div></div>
        <div class="c acc" data-panel="snapshot" hidden><h3 class="c-h">snapshot-compactor</h3>
          <div class="kv-row"><span class="fn">Input</span><span>Applied state tree at threshold LSN</span></div>
          <div class="kv-row"><span class="fn">Role</span><span>Copy-on-write checkpoint &amp; WAL GC</span></div>
          <div class="kv-row"><span class="fn">Output</span><span>Chunked InstallSnapshot stream</span></div>
          <div class="kv-row"><span class="fn">Boundary</span><span>Throttled to 250 MB/s background I/O</span></div>
          <div class="hstack" style="margin-top:10px"><span class="bd impl">Implemented</span></div></div>
      </div>
    </div>
  </div>
  <footer class="s-foot"><span class="s-src">Source: QuorumLog Module Specification v1.4 - Six isolated state contracts</span><span class="s-pg">{{PG}}</span></footer>
  <aside class="notes">
    <div class="script">
      <div class="script-step">
        <button type="button" class="act-cue" data-act="select:router">Click: Router</button>
        <button type="button" class="act-cue" data-act="select:wal">Click: wal-group-appender</button>
        <button type="button" class="act-cue" data-act="select:quorum">Click: quorum-replicator</button>
        <p>This architecture map breaks the engine into six crisp contracts. Click each node to inspect its boundary on the right. When a write batch enters the top router, it fans out in parallel: <strong>wal-group-appender</strong> writes CRC32C-framed records to local NVMe while <strong>quorum-replicator</strong> streams pipelined AppendEntries RPCs without waiting for disk completion.</p>
      </div>
      <div class="script-step">
        <button type="button" class="act-cue" data-act="select:applier">Click: state-applier</button>
        <button type="button" class="act-cue" data-act="select:witness">Click: geo-witness</button>
        <button type="button" class="act-cue" data-act="select:snapshot">Click: snapshot-compactor</button>
        <p>Once a majority acknowledges an index, <strong>state-applier</strong> advances the deterministic B-tree and releases any waiting ReadIndex barriers. Notice the dashed box on the middle right: <strong>geo-witness</strong> is an unshipped design contract that rejects configuration attempts cleanly rather than pretending to tolerate region failures.</p>
      </div>
    </div>
    <div class="qa">
      <p><strong>Defense Memo (Architecture Map)</strong> -- "Is overlapping local WAL disk writes with follower RPCs safe if the leader crashes before fsync finishes?" -> Yes. The leader does not count its own vote toward commitIndex until local fdatasync returns, preserving the Raft Leader Completeness invariant.</p>
    </div>
  </aside>
</section>

<!-- ============================== 05 - COUNTERFACTUAL TOGGLES ============================== -->
<section class="slide s" data-title="Counterfactual Subsystem Ablation">
  <header class="s-head">
    <div class="s-kicker"><span class="chip">Ch 2 - Architecture</span><span>Toggle any switch OFF to inspect broken guarantees</span></div>
    <h2 class="s-title">Counterfactual Ablation -- What Breaks When One Mechanism Turns Off?</h2>
  </header>
  <div class="s-body">
    <div class="cols" style="grid-template-columns:420px minmax(0,1fr);flex:1 1 auto" data-widget="cf">
      <div class="vstack" role="group" aria-label="Subsystem switches">
        <button class="sw" type="button" role="switch" data-cf="batch"><span class="knob" aria-hidden="true"></span><span class="swl"><span class="swn">wal-group-commit</span><span class="sws">Batched NVMe fdatasync</span></span><span class="swst">ON</span></button>
        <button class="sw" type="button" role="switch" data-cf="readindex"><span class="knob" aria-hidden="true"></span><span class="swl"><span class="swn">readindex-quorum</span><span class="sws">Log-free linearizable GETs</span></span><span class="swst">ON</span></button>
        <button class="sw" type="button" role="switch" data-cf="prevote"><span class="knob" aria-hidden="true"></span><span class="swl"><span class="swn">pre-vote-fence</span><span class="sws">Partition term-inflation guard</span></span><span class="swst">ON</span></button>
        <p class="fn">Disable 1 switch at a time; click again to restore all ON</p>
      </div>
      <div class="vstack" style="min-height:0">
        <div class="vstack" data-variant="all">
          <figure class="fig"><!--#svg s05-cf-all--></figure>
          <div class="cols r-5-7">
            <div class="c compact"><p class="c-k">Broken Contract</p><p>None -- durability, linearizable reads, and term stability closed</p></div>
            <div class="c primary compact"><p class="c-k">Sustained Envelope</p><p><strong>142K write ops/s &amp; 0.48 ms P99 read latency across 5 nodes</strong></p></div>
          </div>
        </div>
        <div class="vstack" data-variant="batch" hidden>
          <figure class="fig"><!--#svg s05-cf-batch--></figure>
          <div class="cols r-5-7">
            <div class="c compact warn"><p class="c-k">Broken Contract</p><p>NVMe flush amortization -- serialized 1 fsync per log entry</p></div>
            <div class="c compact warn"><p class="c-k">Measured Loss</p><p>Write throughput drops 8.4x (142K -&gt; 16.9K ops/s) on NVMe</p></div>
          </div>
        </div>
        <div class="vstack" data-variant="readindex" hidden>
          <figure class="fig"><!--#svg s05-cf-readindex--></figure>
          <div class="cols r-5-7">
            <div class="c compact warn"><p class="c-k">Broken Contract</p><p>Read bypass -- every linearizable GET appends a WAL entry</p></div>
            <div class="c compact warn"><p class="c-k">Measured Loss</p><p>P99 read tail jumps 4.6x and triples SSD write wear</p></div>
          </div>
        </div>
        <div class="vstack" data-variant="prevote" hidden>
          <figure class="fig"><!--#svg s05-cf-prevote--></figure>
          <div class="cols r-5-7">
            <div class="c compact warn"><p class="c-k">Broken Contract</p><p>Term stability -- partitioned follower increments term to T+90</p></div>
            <div class="c compact warn"><p class="c-k">Measured Loss</p><p>Healing partition forces healthy leader step-down (320 ms pause)</p></div>
          </div>
        </div>
      </div>
    </div>
  </div>
  <footer class="s-foot"><span class="s-src">Source: 5-Node NVMe Cluster Ablation Suite (YCSB-A &amp; Partition Fault Injection)</span><span class="s-pg">{{PG}}</span></footer>
  <aside class="notes">
    <div class="script">
      <div class="script-step">
        <button type="button" class="act-cue" data-act="cf:batch">Click: wal-group-commit OFF</button>
        <button type="button" class="act-cue" data-act="cf:readindex">Click: readindex-quorum OFF</button>
        <p>Let us test why each optimization earns its complexity by turning them off one by one. Flip <strong>wal-group-commit OFF</strong> first: every single proposal now waits on its own NVMe fdatasync call, collapsing write throughput by 8.4x. Next, turn <strong>readindex-quorum OFF</strong>: every linearizable GET must write a dummy Raft log entry, multiplying read tail latency by 4.6x.</p>
      </div>
      <div class="script-step">
        <button type="button" class="act-cue" data-act="cf:prevote">Click: pre-vote-fence OFF</button>
        <button type="button" class="act-cue" data-act="cf:all">Click: Restore All ON</button>
        <p>Finally, disable <strong>pre-vote-fence</strong>. Everything looks fine until an isolated minority node heals back into the cluster with an inflated term number and forces a healthy leader to step down for 320 milliseconds. Restoring all three switches shows how each mechanism closes an orthogonal failure mode.</p>
      </div>
    </div>
    <div class="qa">
      <p><strong>Defense Memo (Ablation)</strong> -- "Could async WAL fsync recover the 8.4x throughput without group commit?" -> Async fsync violates durability: simultaneous power loss across two nodes can lose acknowledged commits and break state machine safety.</p>
    </div>
  </aside>
</section>

<!-- ============================== 06 - SEQUENCE STEPPER ============================== -->
<section class="slide s" data-title="Commit Lifecycle Stepper">
  <header class="s-head">
    <div class="s-kicker"><span class="chip">Ch 2 - Architecture</span><span>Step through stages 1-4 to highlight active invariants</span></div>
    <h2 class="s-title">1-RTT Pipelined Commit Lifecycle -- Proposal to Linearizable Apply</h2>
  </header>
  <div class="s-body">
    <div class="stp wide" data-widget="stepper">
      <div class="stp-flow">
        <div class="stp-rail">
          <button class="stp-dot" type="button" data-step="1"><span class="sn">1</span>Assign Index</button>
          <button class="stp-dot" type="button" data-step="2"><span class="sn">2</span>Parallel Flush</button>
          <button class="stp-dot" type="button" data-step="3"><span class="sn">3</span>Quorum Advance</button>
          <button class="stp-dot" type="button" data-step="4"><span class="sn">4</span>Apply &amp; Wake</button>
        </div>
        <figure class="fig"><!--#svg s06-flow-seq--></figure>
      </div>
      <div class="stp-panel c">
        <div class="stp-card" data-step="1"><h4>1 - Monotonic Batch Assignment</h4><div class="eq">entry = (term T, idx k..k+B-1)</div><ul class="ul"><li>Assigns contiguous log indices in memory</li><li>Stamps CRC32C and session sequence IDs</li></ul></div>
        <div class="stp-card" data-step="2" hidden><h4>2 - Overlapped Disk &amp; Network</h4><div class="eq">T_step = max(T_nvme, T_rpc_rtt)</div><ul class="ul"><li>Local NVMe group commit runs concurrently</li><li>Followers pipeline AppendEntries without stall</li></ul></div>
        <div class="stp-card" data-step="3" hidden><h4>3 - Majority Match Watermark</h4><div class="eq">commit = sorted(match)[N // 2]</div><ul class="ul"><li>Commits only entries from current leader term</li><li>Guarantees survival across any future election</li></ul></div>
        <div class="stp-card" data-step="4" hidden><h4>4 - State Apply &amp; Read Release</h4><div class="eq">applied_idx &gt;= read_barrier_idx</div><ul class="ul"><li>Applies mutations deterministically to B-tree</li><li>Unblocks all coalesced ReadIndex waiters</li></ul></div>
        <div class="stp-nav"><button class="btn" type="button" data-nav="prev">Prev</button><button class="btn" type="button" data-nav="next">Next</button><span class="cnt">1 / 4</span></div>
      </div>
    </div>
  </div>
  <footer class="s-foot"><span class="s-src">Source: Raft Figure 2 Safety Proof + Parallel Disk/RPC Overlap Optimization</span><span class="s-pg">{{PG}}</span></footer>
  <aside class="notes">
    <div class="script">
      <div class="script-step">
        <button type="button" class="act-cue" data-act="step:1">Click: Step 1 Assign Index</button>
        <button type="button" class="act-cue" data-act="step:2">Click: Step 2 Parallel Flush</button>
        <p>Walk through a single commit batch in four steps. At Step 1, the leader stamps up to 64 client proposals with contiguous indices and CRC32C checksums in memory. Step 2 is where latency drops: instead of waiting for local disk before sending RPCs, we <strong>overlap local NVMe group commit with follower network replication</strong> so step time equals the maximum rather than the sum.</p>
      </div>
      <div class="script-step">
        <button type="button" class="act-cue" data-act="step:3">Click: Step 3 Quorum Advance</button>
        <button type="button" class="act-cue" data-act="step:4">Click: Step 4 Apply &amp; Wake</button>
        <p>At Step 3, as soon as the median matchIndex across the cluster reaches our batch and belongs to the current term, commitIndex advances atomically. Step 4 applies those entries to the B-tree and <strong>releases every ReadIndex request waiting on that barrier</strong>. Next, let us look at measured throughput-efficiency frontiers across three workloads.</p>
      </div>
    </div>
    <div class="qa">
      <p><strong>Defense Memo (Stepper)</strong> -- "Why require current-term entries in Step 3 before advancing commitIndex?" -> Raft's Figure 8 corner case proves that counting replicas alone on a prior-term entry can allow an uncommitted entry to be overwritten; committing a current-term entry safely seals all earlier prefixes.</p>
    </div>
  </aside>
</section>
"""


CH3_HTML = """<!-- ============================== 07 - BENCHMARK & PARETO ============================== -->
<section class="slide s" data-title="Cluster Benchmarks &amp; Pareto">
  <header class="s-head">
    <div class="s-kicker"><span class="chip">Ch 3 - Evaluation</span><span>Declarative Data Engine - 3-View Pareto</span><span class="sp"></span><span class="hstack" data-results="status"></span></div>
    <h2 class="s-title">5-Node Cluster Verification &amp; Throughput-Efficiency Pareto</h2>
  </header>
  <div class="s-body" data-results="pareto-main" data-initial="mixed" style="gap:14px">
    <div class="cols c4" data-results="summary-kpis"></div>
    <div class="hstack" style="gap:16px">
      <div class="tabs" role="group" aria-label="Pareto workload view">
        <button class="tab sm" type="button" data-pview="mixed" aria-pressed="true">YCSB-A (50/50 Mixed)</button>
        <button class="tab sm" type="button" data-pview="write" aria-pressed="false">YCSB-F (Write-Heavy)</button>
        <button class="tab sm" type="button" data-pview="read" aria-pressed="false">YCSB-C (95% Read)</button>
      </div>
      <span class="pv-ratio"></span>
      <span class="sp"></span>
      <span class="fn" data-results="pareto-workload"></span>
    </div>
    <div class="pv-wrap">
      <div class="pv-left">
        <div class="hstack" style="gap:6px 16px"><div class="vlegend"><span class="key"><span class="sw1"></span>Candidate Config</span><span class="key"><span class="swb"></span>Peak Efficiency</span><span class="key"><span class="swl"></span>Local Frontier</span><span class="key"><span class="swr"></span>Global Frontier</span><span class="key"><span class="swc"></span>Other Candidates</span></div><span class="fn">Log-Log axes - Up and right dominates</span></div>
        <div class="pv-plot" aria-label="Throughput versus efficiency per core scatter plots"></div>
      </div>
      <div class="pv-side">
        <div class="pv-table"></div>
        <div class="c warn compact"><p class="c-k">Evaluation Scope &amp; Constraints</p><div class="pv-lim" data-results="pareto-limits"></div></div>
      </div>
    </div>
  </div>
  <footer class="s-foot"><span class="s-src">Source: data/experiment-results.js - Hot-swappable JSON/JS payload without editing HTML</span><span class="s-pg">{{PG}}</span></footer>
  <aside class="notes">
    <div class="script">
      <div class="script-step">
        <button type="button" class="act-cue" data-act="pview:mixed">Click: YCSB-A Mixed</button>
        <p>Every chart on screen renders from one external data file. Check the four KPI cards across the top first: zero Jepsen linearizability violations across 1,200 fault nemesis runs and sub-millisecond P99 read latency. On the 50/50 YCSB-A view, <strong>QuorumLog dominates ops per CPU core</strong> across all batch sizes.</p>
      </div>
      <div class="script-step">
        <button type="button" class="act-cue" data-act="pview:write">Click: YCSB-F Write-Heavy</button>
        <button type="button" class="act-cue" data-act="pview:read">Click: YCSB-C 95% Read</button>
        <p>Switch to Write-Heavy YCSB-F and the gap narrows to pure parallel WAL batching efficiency, then click 95% Read YCSB-C to see <strong>ReadIndex coalescing open a 2.8x lead</strong> over log-appended baselines. Read those curves alongside the four boundary notes in the amber card on the right: single-AZ 25GbE results do not extrapolate directly to transcontinental WAN links.</p>
      </div>
    </div>
    <div class="qa">
      <p><strong>Defense Memo (Pareto)</strong> -- "Why did EPaxos drop below QuorumLog under YCSB-A?" -> Our YCSB-A run uses the standard Zipfian theta=0.99 hot-key skew; conflicting commands trigger dependency-graph recovery chains that consume CPU cores and stall commit latency.</p>
    </div>
  </aside>
</section>

<!-- ============================== 08 - VISUAL FAQ ============================== -->
<section class="slide s" data-title="Visual Architecture FAQ">
  <header class="s-head">
    <div class="s-kicker"><span class="chip">Ch 3 - Conclusion</span><span>Select Q1-Q4 to swap visual defense diagrams</span></div>
    <h2 class="s-title">Four Key Questions -- Clocks, Reconfiguration, Data Updates &amp; WAN</h2>
  </header>
  <div class="s-body">
    <div class="faq-grid" data-widget="select" data-initial="q1">
      <div class="faq-list" role="tablist" aria-label="Architecture FAQ">
        <button type="button" class="faq-q" role="tab" data-key="q1"><span class="qn">Q1</span><span>Does ReadIndex rely on synchronized wall clocks across nodes?</span></button>
        <button type="button" class="faq-q" role="tab" data-key="q2"><span class="qn">Q2</span><span>How do cluster membership changes avoid split-brain leaders?</span></button>
        <button type="button" class="faq-q" role="tab" data-key="q3"><span class="qn">Q3</span><span>How are benchmark charts updated when new campaigns finish?</span></button>
        <button type="button" class="faq-q" role="tab" data-key="q4"><span class="qn">Q4</span><span>Where is the boundary between regional quorum and WAN witness?</span></button>
      </div>
      <div class="faq-stage">
        <div class="faq-panel" data-panel="q1">
          <figure class="fig"><!--#svg s08-faq-q1--></figure>
          <div class="strip">
            <div class="c compact"><p class="c-k">Lease Option</p><p class="big-p">0-RTT reads when clock drift is bounded</p></div>
            <div class="c primary compact"><p class="c-k">Default ReadIndex</p><p class="big-p"><strong>64 B heartbeat quorum -- zero clock assumptions</strong></p></div>
          </div>
        </div>
        <div class="faq-panel" data-panel="q2" hidden>
          <figure class="fig"><!--#svg s08-faq-q2--></figure>
          <div class="strip">
            <div class="c compact"><p class="c-k">Phase 0 Catchup</p><p class="big-p">New nodes sync snapshots as non-voting learners</p></div>
            <div class="c primary compact"><p class="c-k">Joint Quorum</p><p class="big-p"><strong>Dual majority C_old,new blocks disjoint elections</strong></p></div>
          </div>
        </div>
        <div class="faq-panel" data-panel="q3" hidden>
          <figure class="fig"><!--#svg s08-faq-q3--></figure>
          <div class="strip">
            <div class="c compact"><p class="c-k">Single Data Source</p><p class="big-p">Replace <code>data/experiment-results.js</code> only</p></div>
            <div class="c primary compact"><p class="c-k">3-Gate Verification</p><p class="big-p"><strong>Bundle + Anti-Slop + Headless Chrome bbox QA</strong></p></div>
          </div>
        </div>
        <div class="faq-panel" data-panel="q4" hidden>
          <figure class="fig"><!--#svg s08-faq-q4--></figure>
          <div class="strip">
            <div class="c compact"><p class="c-k">Shipped Core</p><p class="big-p">3-to-7 full replicas with CoW snapshot compaction</p></div>
            <div class="c warn compact"><p class="c-k">Next Contract</p><p class="big-p"><strong>Stateless WAN witness gated until wire v2 freeze</strong></p></div>
          </div>
        </div>
      </div>
    </div>
  </div>
  <footer class="s-foot"><span class="s-src">Source: QuorumLog Verification Protocol &amp; deckwright 3-Gate QA Suite</span><span class="s-pg">{{PG}}</span></footer>
  <aside class="notes">
    <div class="script">
      <div class="script-step">
        <button type="button" class="act-cue" data-act="select:q1">Click: Q1 Clock Safety</button>
        <button type="button" class="act-cue" data-act="select:q2">Click: Q2 Joint Consensus</button>
        <p>We close with the four questions reviewers ask most often. First, default ReadIndex does not trust wall clocks at all: it confirms leadership with a <strong>64-byte heartbeat quorum</strong> amortized across thousands of concurrent reads. Second, membership changes stream snapshots to a non-voting learner first, then step through joint consensus so two disjoint majorities can never form.</p>
      </div>
      <div class="script-step">
        <button type="button" class="act-cue" data-act="select:q3">Click: Q3 Data Refresh</button>
        <button type="button" class="act-cue" data-act="select:q4">Click: Q4 WAN Boundary</button>
        <p>Third, whenever a new Jepsen or YCSB campaign finishes, we regenerate a single JavaScript data module and re-run our three automated QA gates to verify zero layout overflow. Fourth, stateless WAN witness tie-breakers remain <strong>explicitly gated behind our v2 wire contract</strong> rather than silently falling back. Happy to open any slide for live questions.</p>
      </div>
    </div>
    <div class="qa">
      <p><strong>Defense Memo (FAQ)</strong> -- "What happens if a slow learner in Q2 never catches up during an AZ brownout?" -> Because Phase 0 learners hold zero voting rights, an arbitrary learner stall has zero impact on write quorum availability; promotion aborts cleanly on timeout.</p>
    </div>
  </aside>
</section>
"""


STARTER_MATRIX_JS = """/* Multi-lens comparison matrix dataset (window.DECK_MATRIX). */
(function () {
  var g = typeof window !== 'undefined' ? window : globalThis;
  g.DECK_MATRIX = {
    col_class_label: 'Family',
    col_tool_label: 'Protocol',
    col_tool_sub: 'Baseline',
    note_labels: { w: 'Safety', k: 'Throughput', s: 'Storage' },
    classes: [
      { id: 'leader', name: 'Leader-Driven Log', sub: 'Contiguous prefix quorum' },
      { id: 'slot', name: 'Slot / Out-of-Order', sub: 'Per-slot quorum instances' },
      { id: 'dag', name: 'Leaderless / Chain', sub: 'Graph or pipeline order' }
    ],
    lenses: {
      t1: {
        short: 'T1 Safety & Tail Latency',
        text: 'Commit Path & P99 Profile',
        foot: 'Grades score protocol guarantees; empirical latency appears in the commit column.',
        grades: [
          ['w1', 'Election', 'Fencing'],
          ['w2', 'Read Path', 'Linearizable'],
          ['k', 'Write Pipe', 'Batching'],
          ['s1', 'WAL Crash', 'Recovery'],
          ['s2', 'WAN Geo', 'Quorum']
        ]
      },
      t2: {
        short: 'T2 Operational Simplicity (Higher = Simpler)',
        text: 'Reconfiguration & Recovery Model',
        foot: 'Higher grades indicate fewer external dependencies and simpler invariant debugging.',
        grades: [
          ['w', 'Reconfig', 'Online'],
          ['k', 'Catch-Up', 'Snapshot'],
          ['s', 'Debuggability', 'Trace']
        ]
      },
      t3: {
        short: 'T3 Topology Flexibility',
        text: 'Read Scaling & Asymmetric Nodes',
        foot: 'Compares follower read offload, witness tie-breakers, and multi-leader locality.',
        grades: [
          ['w', 'Follower Read', 'Offload'],
          ['k', 'Multi-Writer', 'Locality'],
          ['s', 'Witness Tier', 'Light Node']
        ]
      }
    },
    tools: [
      {
        id: 'multipaxos', cls: 'slot', core: true, name: 'Multi-Paxos', when: 'Lamport 2001 / Chubby',
        t1: { m: 'Per-slot ballot + out-of-order commit', acc: '1 RTT write / hole-fill on leader change', w1: 'High', w2: 'Mid-High', k: 'High', s1: 'Mid-High', s2: 'Mid', n: { w: 'Out-of-order log gaps require no-op compaction on failover', k: 'High steady-state pipeline concurrency' } },
        t2: { m: 'Custom gap-fill + bespoke membership protocol', w: 'Low-Mid', k: 'Mid', s: 'Low-Mid' },
        t3: { m: 'Flexible slot window; leader-centric writes', w: 'Mid', k: 'Low-Mid', s: 'Mid-High' },
        insp: {
          facts: ['Allows concurrent out-of-order slot commits across wide window', 'New leader must fill uncommitted gaps with no-op decrees before serving'],
          trade: 'Strong steady-state throughput at the cost of complex failover and reconfiguration state',
          caveat: ['Log gaps complicate deterministic snapshot boundaries'],
          src: 'Chandra et al., Paxos Made Live (PODC 2007)'
        }
      },
      {
        id: 'epaxos', cls: 'dag', core: true, name: 'EPaxos', when: 'SOSP 2013 - Leaderless',
        t1: { m: 'Fast-quorum dependency graph + SCC execution', acc: '1 RTT conflict-free / 2 RTT + spike on hot keys', w1: 'High', w2: 'Mid', k: 'Mid-High', s1: 'Mid', s2: 'High', n: { w: 'Any replica proposes locally in 1 WAN RTT when keys commute', k: 'Zipfian hot keys trigger dependency cycles' } },
        t2: { m: 'Distributed dependency SCC resolution + recovery', w: 'Low', k: 'Low-Mid', s: 'Lowest' },
        t3: { m: 'Symmetric multi-region writers without fixed leader', w: 'Mid-High', k: 'Highest', s: 'Low' },
        insp: {
          facts: ['Commits commuting commands in 1 RTT from nearest replica without global leader', 'Conflicting keys fall back to 2-RTT Paxos phase and SCC topological sort'],
          trade: 'Optimal wide-area latency under low contention, severe tail spikes under Zipfian skew',
          caveat: ['Subtle recovery corner cases analyzed in Tollman et al. (NSDI 2021)'],
          src: 'Moraru et al., There Is More Consensus in Egalitarian Parliaments (SOSP 2013)'
        }
      },
      {
        id: 'chainrep', cls: 'dag', core: false, name: 'Chain Replication', when: 'OSDI 2004 - Head/Tail',
        t1: { m: 'Head-to-tail serial write pipeline + tail reads', acc: 'N-hop write latency / 0-RTT tail read', w1: 'Mid', w2: 'Highest', k: 'Mid', s1: 'Mid-High', s2: 'Low' },
        t2: { m: 'Requires external Paxos/Raft configuration master', w: 'Low-Mid', k: 'Mid-High', s: 'Mid-High' },
        t3: { m: 'Tail serves strong reads; rigid linear write chain', w: 'High', k: 'Lowest', s: 'Impossible' },
        insp: {
          facts: ['All writes enter Head, traverse chain sequentially, and become visible at Tail', 'Tail node serves linearizable reads locally without quorum messages'],
          trade: 'Ultra-fast tail reads, but write latency scales linearly with chain length and fails without external master',
          src: 'van Renesse & Schneider, Chain Replication (OSDI 2004)'
        }
      },
      {
        id: 'quorumlog', cls: 'leader', core: true, primary: true, badge_impl: 'Shipped v1.4', name: 'QuorumLog (Current)', when: '2026 - Pipelined Raft',
        t1: { m: 'Parallel WAL group commit + ReadIndex + Pre-Vote', acc: '142K write ops/s - 0.48 ms P99 GET - 0 Jepsen faults', w1: 'Highest', w2: 'High', k: 'High', s1: 'Highest', s2: 'Mid', n: { w: 'Pre-Vote blocks disruptive partitions; ReadIndex skips WAL on GETs', k: 'Overlaps local NVMe fdatasync with follower AppendEntries RPCs', s: 'CoW snapshots + torn-frame CRC32C truncation' } },
        t2: { m: 'Contiguous log prefix + learner-staged joint consensus', w: 'High', k: 'High', s: 'Highest' },
        t3: { m: 'Follower ReadIndex offload; WAN witness gated', w: 'High', k: 'Low-Mid', s: 'Mid' },
        insp: {
          facts: ['Contiguous log prefix invariant eliminates out-of-order slot holes during failover', 'Coalesces 1,000+ linearizable reads onto a single 64-byte heartbeat round'],
          trade: 'Serializes writes through one regional leader in exchange for clean recovery and sub-ms reads',
          caveat: ['Stateless WAN witness tie-breaker is gated behind wire v2'],
          src: 'QuorumLog 5-Node NVMe Evaluation & Jepsen Report'
        }
      },
      {
        id: 'quorumlog_next', cls: 'leader', core: true, goal: true, badge_goal: 'Target v2.0', name: 'QuorumLog (+Geo-Witness)', when: 'Roadmap - 2-AZ + Witness',
        t1: { m: 'Stateless metadata witness for 2-AZ + 1 tie-break', w1: { goal: 'Highest' }, w2: { goal: 'Highest' }, k: { goal: 'High' }, s1: { goal: 'Highest' }, s2: { goal: 'High' } },
        t2: { m: 'Zero snapshot copy to witness tie-breaker node', w: { goal: 'High' }, k: { goal: 'Highest' }, s: { goal: 'Highest' } },
        t3: { m: 'Regional follower leases + asymmetric witness', w: { goal: 'Highest' }, k: { goal: 'Mid' }, s: { goal: 'Highest' } },
        insp: {
          facts: ['Replaces 3rd full replica with a metadata-only vote/term witness node', 'Cuts cross-AZ storage and bandwidth cost by 33% while tolerating 1 AZ outage'],
          trade: 'Explicitly separated from v1.4 row until formal TLA+ witness proof closes',
          src: 'QuorumLog v2.0 Wire & TLA+ Design Contract'
        }
      }
    ]
  };
})();
"""


STARTER_RESULTS_JS = """/* Declarative hot-swappable benchmark & Pareto dataset (window.DECK_RESULTS). */
(function () {
  var g = typeof window !== 'undefined' ? window : globalThis;
  g.DECK_RESULTS = {
    schema: 'deckwright-results/v1',
    status: 'campaign_final',
    status_labels: {
      campaign_preview: 'Baseline Preview',
      campaign_partial: 'Partial Run',
      campaign_final: 'Verified Campaign'
    },
    generated_at: '2026-12-20',
    slots: {
      'summary-kpis': {
        kind: 'kpis',
        compact: true,
        items: [
          { label: 'Sustained Quorum Writes', value: '142', unit: 'K ops/s', sub: '5-node NVMe - batch <= 64', badge: 'YCSB-F', tooltip: '5-node c6id.4xlarge NVMe cluster with CRC32C fdatasync enabled' },
          { label: 'Linearizable Read P99', value: '0.48', unit: 'ms', sub: '64 B ReadIndex heartbeat', badge: 'clock-free', tooltip: '99th-percentile GET latency at 180K reads/s without clock lease' },
          { label: 'Jepsen Nemesis Faults', value: '0', unit: '/ 1,200 runs', sub: 'Partitions + kill -9 + torn WAL', badge: 'verified', tooltip: 'Zero stale reads or lost commits across 1,200 automated fault schedules' },
          { label: 'Failover Recovery Time', value: '185', unit: 'ms P99', sub: 'Pre-Vote + pipelined catch-up', badge: '5-node AZ', tooltip: 'Leader kill detection to first new-term write commit' }
        ]
      },
      'pareto-main': {
        kind: 'pareto',
        cols: 2,
        x_unit: 'K ops/s',
        y_unit: 'K ops/s/core',
        views: ['mixed', 'write', 'read'],
        view_labels: { mixed: 'YCSB-A (50/50)', write: 'YCSB-F (Write)', read: 'YCSB-C (95% Read)' },
        workload_slot: 'pareto-workload',
        workload_label: '5 Nodes - 1 KB Payload - Zipfian 0.99 - fdatasync ON',
        limits_slot: 'pareto-limits',
        limits: [
          'Single-region 3-AZ topology (0.35 ms RTT, 25 GbE)',
          'Zipfian theta=0.99 hot-key skew penalizes leaderless SCC resolution',
          'All engines configured with strict durable fdatasync per batch',
          'Transcontinental WAN (>40 ms RTT) requires separate evaluation'
        ],
        candidates: [
          { slug: 'quorumlog', short: 'QuorumLog', label: 'QuorumLog v1.4', sub: 'Parallel WAL + ReadIndex' },
          { slug: 'multipaxos', short: 'Multi-Paxos', label: 'Multi-Paxos Slot', sub: 'Window=32 + fsync' },
          { slug: 'epaxos', short: 'EPaxos', label: 'EPaxos FastQuorum', sub: 'Leaderless SCC' },
          { slug: 'naive-raft', short: 'SyncRaft', label: 'Unbatched Raft', sub: 'Log-Appended Reads' }
        ],
        points: [
          { cand: 0, meta: ['Batch 16 - 8 cores', 'P99 0.72 ms - ReadIndex ON'], views: { mixed: [96, 12.0], write: [78, 9.75], read: [195, 24.4] } },
          { cand: 0, meta: ['Batch 32 - 8 cores', 'P99 0.94 ms - ReadIndex ON'], views: { mixed: [148, 18.5], write: [118, 14.8], read: [285, 35.6] } },
          { cand: 0, meta: ['Batch 64 - 8 cores', 'P99 1.35 ms - ReadIndex ON'], views: { mixed: [184, 23.0], write: [142, 17.8], read: [340, 42.5] } },
          { cand: 1, meta: ['Window 16 - 8 cores', 'P99 1.05 ms - Lease OFF'], views: { mixed: [74, 9.25], write: [72, 9.0], read: [112, 14.0] } },
          { cand: 1, meta: ['Window 32 - 8 cores', 'P99 1.42 ms - Lease OFF'], views: { mixed: [112, 14.0], write: [108, 13.5], read: [156, 19.5] } },
          { cand: 1, meta: ['Window 64 - 8 cores', 'P99 1.95 ms - Lease OFF'], views: { mixed: [134, 16.8], write: [128, 16.0], read: [182, 22.8] } },
          { cand: 2, meta: ['Clients 32 - 8 cores', 'Zipf 0.99 SCC contention'], views: { mixed: [62, 7.75], write: [54, 6.75], read: [105, 13.1] } },
          { cand: 2, meta: ['Clients 64 - 8 cores', 'Zipf 0.99 SCC contention'], views: { mixed: [84, 10.5], write: [68, 8.5], read: [138, 17.3] } },
          { cand: 3, meta: ['Batch 1 - 8 cores', 'Serial WAL + Log GET'], views: { mixed: [19, 2.38], write: [16.9, 2.11], read: [24, 3.0] } },
          { cand: 3, meta: ['Batch 8 - 8 cores', 'Log-Appended GET'], views: { mixed: [48, 6.0], write: [44, 5.5], read: [62, 7.75] } }
        ]
      }
    }
  };
})();
"""


def _readme_md(title: str) -> str:
    return f"""# {title} -- Interactive Technical Presentation Deck

Self-contained offline `1920x1080` fixed-canvas technical presentation compiled with **deckwright** (`0` CDN requests, `0` external fonts, `0` parent `../` paths).

## 1. Serve Locally

```bash
python3 -B -m http.server 8731 --bind 127.0.0.1
```

## 2. Keyboard Shortcuts

| Key | Action |
|---|---|
| `ArrowLeft` / `ArrowRight` (`Space`, `PageDown`, `Enter`) | Previous / Next slide (`#/N` hash deep-linking supported) |
| `S` | **4-Card Presenter View** -- live `CURRENT` & `NEXT` previews, spoken script + Q&A defense memos, and timer. Green `.act-cue` chips remotely drive audience widgets in real time |
| `N` | Toggle high-contrast bottom notes drawer (`>= 4.5:1` WCAG AA) |
| `O` | Toggle full-deck thumbnail overview grid (`Esc` to close) |
| `T` | Cycle 5 contrast-audited themes (`engineering-whiteprint`, `tokyo-night`, `swiss-grid`, `blueprint`, `corporate-clean`) |
| `F` | Toggle fullscreen |

## 3. Rebuild & Run Verification Gates

```bash
python3 -B tools/build_deck.py
python3 -B tools/export_script_md.py
python3 -B tools/verify_deck.py
python3 -B tools/audit_script_unslop.py
```
"""


def scaffold_deck(
    target_dir: Path,
    title: str = "QuorumLog: Low-Latency Replicated Consensus Architecture",
    subtitle: str = "Overlapping Batched NVMe Group Commit with Log-Free ReadIndex Heartbeats",
    kicker: str = "SYSTEMS ARCHITECTURE DEEP-DIVE - DISTRIBUTED STORAGE",
    default_theme: str = "engineering-whiteprint",
    force: bool = False,
) -> dict:
    root = target_dir.resolve()
    if root.exists() and any(root.iterdir()) and not force:
        raise FileExistsError(f"target directory is not empty (pass --force to overwrite): {root}")

    (root / "assets" / "themes").mkdir(parents=True, exist_ok=True)
    (root / "assets" / "diagrams").mkdir(parents=True, exist_ok=True)
    (root / "data").mkdir(parents=True, exist_ok=True)
    (root / "src" / "slides").mkdir(parents=True, exist_ok=True)
    (root / "src" / "diagrams").mkdir(parents=True, exist_ok=True)
    (root / "tools").mkdir(parents=True, exist_ok=True)

    for name in ("fonts.css", "base.css", "animations.css", "deck.css", "widgets.js", "results-renderer.js", "runtime.js"):
        shutil.copy2(ASSETS_BUNDLE / name, root / "assets" / name)
    for th in (ASSETS_BUNDLE / "themes").glob("*.css"):
        shutil.copy2(th, root / "assets" / "themes" / th.name)

    shutil.copy2(LIB_DIR / "builder.py", root / "tools" / "build_deck.py")
    shutil.copy2(LIB_DIR / "exporter.py", root / "tools" / "export_script_md.py")
    shutil.copy2(LIB_DIR / "verifier.py", root / "tools" / "verify_deck.py")
    shutil.copy2(LIB_DIR / "script_auditor.py", root / "tools" / "audit_script_unslop.py")

    (root / "src" / "head.html").write_text(_head_html(title, default_theme), encoding="utf-8")
    (root / "src" / "tail.html").write_text(TAIL_HTML, encoding="utf-8")
    (root / "src" / "slides" / "ch0.html").write_text(_ch0_html(title, subtitle, kicker), encoding="utf-8")
    (root / "src" / "slides" / "ch1.html").write_text(CH1_HTML, encoding="utf-8")
    (root / "src" / "slides" / "ch2.html").write_text(CH2_HTML, encoding="utf-8")
    (root / "src" / "slides" / "ch3.html").write_text(CH3_HTML, encoding="utf-8")

    for dname, svg_body in STARTER_DIAGRAMS.items():
        (root / "src" / "diagrams" / f"{dname}.svg").write_text(svg_body.strip() + "\n", encoding="utf-8")

    (root / "data" / "matrix-data.js").write_text(STARTER_MATRIX_JS, encoding="utf-8")
    (root / "data" / "experiment-results.js").write_text(STARTER_RESULTS_JS, encoding="utf-8")

    cfg = {
        "schema": "deckwright-config/v1",
        "title": title,
        "language": "en",
        "default_theme": default_theme,
        "expected_slides": 8,
        "dense_slides": [1],
        "body_char_limit": 620,
        "dense_body_char_limit": 860,
        "min_diagrams": 8,
        "forbidden_patterns": [],
        "footnote_slides": {},
        "required_acts": {
            "3": ["lens:t1", "tool:quorumlog", "tool:epaxos", "lens:t2", "lens:t3", "view:full", "view:core"],
            "4": ["select:router", "select:wal", "select:quorum", "select:applier", "select:witness", "select:snapshot"],
            "5": ["cf:batch", "cf:readindex", "cf:prevote", "cf:all"],
            "6": ["step:1", "step:2", "step:3", "step:4"],
            "7": ["pview:mixed", "pview:write", "pview:read"],
            "8": ["select:q1", "select:q2", "select:q3", "select:q4"],
        },
        "tech_allow_abstract_nouns": [],
    }
    (root / "deck.config.json").write_text(json.dumps(cfg, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    (root / "README.md").write_text(_readme_md(title), encoding="utf-8")

    from deckwright_lib import builder, exporter

    b_res = builder.build_deck(root)
    e_res = exporter.export_script_md(root)
    return {"deck_dir": str(root), "build": b_res, "script_export": e_res}


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description="Scaffold a new offline interactive technical presentation deck.")
    ap.add_argument("target_dir", help="Target directory for the new presentation deck")
    ap.add_argument("--title", default="QuorumLog: Low-Latency Replicated Consensus Architecture", help="Presentation title")
    ap.add_argument("--subtitle", default="Overlapping Batched NVMe Group Commit with Log-Free ReadIndex Heartbeats", help="Cover subtitle")
    ap.add_argument("--kicker", default="SYSTEMS ARCHITECTURE DEEP-DIVE - DISTRIBUTED STORAGE", help="Cover mono kicker")
    ap.add_argument("--theme", default="engineering-whiteprint", help="Default theme")
    ap.add_argument("--force", action="store_true", help="Overwrite into a non-empty directory")
    ap.add_argument("--json", action="store_true", help="Emit JSON output")
    args = ap.parse_args(argv)

    res = scaffold_deck(
        target_dir=Path(args.target_dir),
        title=args.title,
        subtitle=args.subtitle,
        kicker=args.kicker,
        default_theme=args.theme,
        force=args.force,
    )
    if args.json:
        print(json.dumps(res, ensure_ascii=False, indent=2))
    else:
        print(f"scaffolded {res['deck_dir']} | slides: {res['build']['slides']} | bytes: {res['build']['bytes']}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
