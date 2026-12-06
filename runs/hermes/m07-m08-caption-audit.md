# M07/M08 — primary caption recovery and comparative methodology audit
Claims #4 7448117869 (S05), 7448128195 (S03). Parent main fd54ab064ee8358714ec5b610b0bbe610aa2cf29; M04 d7d3e080f56f426f6022d7eeddf8a80f56adef39. M06 completed independently (#4 7448123967), so no duplicate S01 review. H32 owns separate historical sample. Scope: caption acquisition and timestamped descriptive extraction only, no scoring or protected source access.
## Source artifacts
RDC NQMoney_Machine, distinct folders under C:\Users\tripl\ICARUS_BLACKBOX_RESEARCH. Existing yt-dlp, no downloads of models/media, no account credentials, no installs. Both acquisitions exit 0 (PIDs 5716, 24240). Command template:
```
yt-dlp --ignore-config --no-cookies --no-cookies-from-browser --socket-timeout 8 --retries 0 --skip-download --write-auto-subs --sub-langs en-orig --sub-format json3 --write-info-json --output "Sxx-%(id)s.%(ext)s" PUBLIC_URL
```
PowerShell ConvertFrom-Json; nonempty events selected by segs and nonblank joined segs.utf8; timestamp tStartMs/1000. Inspection PIDs 6332, 5328, 9480 finished. Raw captions retained on PC only, not republished. Warnings deprecated Python 3.10/no supported JS runtime/impersonation unavailable; ordinary public extraction nonetheless succeeded. Captions automatic, recognition errors and speaker attribution unresolved; no audio or visual pass.
- S05 https://www.youtube.com/watch?v=uBtt4F9S-NU, metadata F4DE, upload 2026-11-26, duration 681s. Folder mnemosyne_m07_s05; S05-uBtt4F9S-NU.en-orig.json3 140471 bytes SHA256 D6FC829979C3A74BBA8DECC66F8DC0BD3A46D47F19A724C0A5BFF2251702CE0E; metadata 556866 bytes SHA256 C413885B83808F3E5111FEBE2CC6FE3CE718ACA269D8F5EDC5C41AB84FF6441E. 576 events, 288 nonempty; all reviewed, starts .10–678.50s.
- S03 https://www.youtube.com/watch?v=gKxM2xCO8a0, metadata F4DE, upload 2026-12-01, duration 1175s. Folder mnemosyne_m08_s03; S03-gKxM2xCO8a0.en-orig.json3 266953 bytes SHA256 EC7D6C2379F6AAC9D569C8F015D7FD4D837C0DA5DAD784EB66281F67F3D096FE; metadata 555271 bytes SHA256 705572BA09E2C7015BB863E26FBE225D4D63DADEB12B744CC8ACBC2D1E37D408. 1050 events, 525 nonempty; all reviewed in [0,600) and [600,end), starts .10–1171.30s. Total fresh caption review 1856s nominal, 813 nonempty events. Upload dates not trade/session/forecast issuance.
## S05 timestamped paraphrases
0–53: states intention to screenshot prediction; alternative open-down scenario, preferred low region and divergence; wait for long entry. No independent original screenshot recovered.
81–118: level 7017, possible short-term reversal, ASR 697225 likely 6972.25 but not validated; ES preferred for liquidity and ability to hedge, approximate NQ mapping ASR ambiguous.
120–160: expects continuation down around an ES price shorthand; observes reversal and acknowledges candidate level may break. Not guaranteed.
165–225: reports initially two contracts, adding over time; preferred level remains untapped, then bullish reversal with three contracts. Mispricing interpretation; execution shortfall.
241–283: attributes acceleration to mispricing, claims NQ move and 09:45 minute low. These are claims, no market-data validation.
310–356: 4/3 signal ambiguous; conditionally exits if upper box reached before 10:00, subsequently claims 10:00 touch and price rendered 7:059. No visual numeric confirmation.
360–438: recalculation; admits charting/reaction too slow, exit and possibly retain two, day-six context. Do not treat recalculated target as original.
445–455: explicit time-based target rationale, not fixed-price target if reversal expected by time.
464–493: participant missed desired pullback; entry at zone discussed. Distinguish retest vs first touch, actual fill unknown.
495–512: claims 75% zone reaction and first 30 seconds of 10:00. Requires exact boundary and tick evidence.
525–537: dissatisfaction with actual entry. 
579–620: explicitly admits 9am hour high not actually called, then retrospectively fits 37.50/43/56/43.75 reverse orientation. 43.75 and complementary 56.25 mathematically consistent with 7/16 and 9/16 but no visual confirmation of 56.25; do not assume grid construction or anchor. Preserve as retrospective example, not prospective hit.
625–643: claims final pre-09:30 high and 50% rejection; time-price zones. No verified level/issuance.
## S03 timestamped paraphrases
0–80: alternative paths (open then lower, overnight low then bounce, or rise at 09:30 then decline), preferred shorts. Claims ES levels stronger than NQ due to participation; hypothesis not fact. Numeric target shorthand 970 unresolved.
84–132: retrospective HEX overlay, admits less-than-one-point NQ discrepancy; zone reactions not necessarily tradable without alignment, mentions high-frequency scalping/slippage.
137–178: further reaction, waits for divergence; low-probability overnight-high alternative, prefers 30s over 1m in context.
183–214: participant break-even stop; speaker claims 09:30 candle cannot break range until 09:31, links to half-hour. Do not turn anecdote into universal protection.
218–267: midpoint/between-zones reactions and shorthand 80.75/25 uncertain; claims prior levels, no independent original.
270–318: anticipates consolidation and overnight-high divergence, conditional shorts; explicitly withholds private zone method. No access attempt to private material.
362–433: screenshot/server and unfinished site mention; 50% between zones, low and possible 86% high shorthand; claims 5s/30s response; screen-sharing interrupted around 412.4. Exact chart absent.
510–575: returns to half-zone, order flow conveys actual orders but still requires discretion; waits for divergence at 09:45.
616–790: switches to retrospective TikTok catalog. Claims long history and various prior calls, explicitly describes $5k loss around 09:30 ES and small size/liquidity conditions. Unverified account results; no private identity/link search.
799–856: possible sell-limit/add, retrospective clips, ambiguous TP then stop, no proof of orders.
896–935: YM example, adds and raises stop toward break-even, disappointed outcome. Historical commentary not original forecast artifact.
947–996: midpoint entry, claim precise price-based stop, target missed by one tick; exit followed. This is a negative execution case, no independently verified fill. Claimed amount and contract count not consistent enough to infer actual P&L.
1001–1065: 369 association and time-based exit, alternative price-based stop suggestions depending on discretion; level shorthand 725 ambiguous.
1068–1128: further zone claims, explicitly allows uncertainty and revises overnight-low expectation; partial exits possible.
1140–1171: partial two contracts considered then reconsidered, average fill and additions mentioned, final order state unknown.
## Cross-source hypotheses and discriminating tests (not original private formula)
1. Time eligibility + direction/divergence + price zone + actual entry/exit are separate labels. S05 and S03 independently describe time-based exits; record no-fill, missed target, partials and discretionary revisions.
2. Preissue scenario tree vs fixed target: freeze branches, triggers, expiry and candidate count, retain abstention and untriggered/missed alternatives; never retrospectively count all branches as successful. First utterance in edited clip is not authenticated issuance.
3. Zone interpolation candidate: 43.75% (7/16), reverse complement 56.25% (9/16), 50% (8/16), 75% (12/16). This is compatibility, not identified formula. Need two pre-issued endpoints, calibrated chart scale, orientation, all labels and uncertainty; compare 16-grid with density-matched alternatives on new dates. S03's 86 shorthand cannot be converted to 87.5 without source confirmation.
4. Portfolio exposure: S05 explicitly links ES to hedging/liquidity; H27 reported opposing exposures, now strengthened rationale as hypothesis, still no verified overlapping positions or hedge ratio.
5. Explicit negative cases: S05 preferred level not touched, small position, time-target recalculation and uncalled high; S03 one-tick target miss, reported loss and stop management. Preserve all, no performance denominator.
## Next work and limits
PYTHAGORAS #1: zone fraction/orientation discrimination with exact preissued endpoints, no post hoc fitting. CHRONOS #3: distinguish time target vs fixed price, alternative path activation and miss, no-fill, partial/stop; authenticate order events and exact contract ticks. ATHENA #5: compare prospective scenario tree against single forecast with multiplicity and complete opportunity denominator, test ES/NQ differences only with independent rows. THEMIS #2: ES hedge rationale versus relative-valuation hypotheses. HERMES/MNEMOSYNE #4: S02/S04 original caption archive remaining in seven-source catalog (historical transcripts reported); visual/audio verification all long-form still open, previous S07 media HTTP403 not bypassed. M06 independently completed remaining S01 caption intervals; do not claim this controller did that review. No historical test, orders, paid requests or production changes; G1/G2 foundations only, G3–G10 open.
