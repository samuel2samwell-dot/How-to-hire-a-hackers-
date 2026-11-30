import json,re,html,argparse
from pathlib import Path
cli=argparse.ArgumentParser(description="Generate the blog without necessarily refreshing sitemap files.")
cli.add_argument("--skip-sitemaps", action="store_true", help="Generate article pages and manifest but leave all sitemap files untouched.")
args=cli.parse_args()
base="https://samuel2samwell-dot.github.io/How-to-hire-a-hackers-"
cats={
"Cybersecurity":["security baseline","incident response","account protection","risk assessment","security awareness","backup planning","access control","vulnerability management","secure configuration","threat modeling"],
"Crypto Investigations":["exchange records","transaction timeline","wallet attribution","scam evidence","blockchain explorer","case documentation","cross-chain transfers","exchange compliance","fraud reporting","transaction tracing"],
"Private Investigation":["digital evidence","public-record research","case chronology","online identity checks","due diligence","evidence preservation","investigator selection","lawful research","report writing","privacy safeguards"],
"Asset Tracing":["asset inventory","public records","ownership verification","transaction records","beneficial ownership","evidence chain","cross-border records","risk indicators","professional referrals","recovery expectations"],
"Ethical Hacking":["written authorization","scope definition","web application testing","network assessment","responsible disclosure","remediation planning","test environment","access control review","security validation","report quality"],
"Blockchain Intelligence":["public ledger analysis","wallet clustering limits","token movement","transaction fees","bridge activity","on-chain indicators","address labeling","analytics limitations","evidence snapshots","privacy considerations"],
"Online Fraud Prevention":["phishing indicators","payment verification","impersonation scams","marketplace fraud","account recovery","evidence collection","reporting fraud","social engineering","safe communications","fraud prevention plan"],
"Digital Privacy":["privacy settings","data minimization","device security","metadata awareness","secure backups","identity exposure","account recovery","consent and monitoring","data access requests","privacy review"],
"Security News":["advisory review","patch prioritization","incident lessons","vulnerability disclosure","vendor notices","threat intelligence","security metrics","business continuity","supply-chain risk","security governance"],
"Offshore Legal Topics":["jurisdiction research","company records","beneficial ownership rules","cross-border compliance","document verification","professional advice","sanctions screening","tax-residency basics","legal process","record retention"]}
angles=["A beginner guide","Common mistakes to avoid","Questions to ask a professional","How to document your findings","A risk-based approach","What records can and cannot show","Planning a responsible review","How to evaluate evidence","A step-by-step overview"]
def slug(s): return re.sub(r"[^a-z0-9]+","-",s.lower()).strip("-")
def e(s): return html.escape(s,quote=True)
def clean_title(s):
 s=re.sub(r"(?i)^(?:a\s+pr(?:i|a)ctical\s+(?:field\s+guide|checklist)|a\s+practical\s+overview)\s*[:—-]?\s*", "", s).strip()
 s=re.sub(r"(?i)\bcyber\s*security\b|\bsecurity\b", "", s)
 s=re.sub(r"\s+([—–-])", r" \1", s)
 s=re.sub(r"([—–-])\s+", r"\1 ", s)
 s=re.sub(r"\s{2,}", " ", s).strip(" —–-")
 return s
def topic_profile(topic, cat, n):
 t=topic.lower()
 scenarios=[
  "For example, if the first record conflicts with a later statement, preserve both versions and explain the date and source of each rather than silently choosing one.",
  "Where two sources disagree, check whether they describe different time periods, entities or definitions before treating the difference as evidence of misconduct.",
  "If an important record cannot be obtained lawfully, mark the gap and identify an appropriate official or professional route instead of trying to bypass access controls.",
  "When a conclusion depends on a third-party label or summary, retain the underlying reference and state that the label itself has not independently established the fact.",
  "If the available material supports more than one explanation, list the alternatives and specify what additional evidence would distinguish them."
 ]
 profiles=[
  (("incident","breach","response"),"which systems or people were affected, when the event began, and what evidence supports the current timeline","alert records, affected asset lists, authentication events, change logs, provider notices and response timestamps","compare the first alert with system logs; normalize time zones; distinguish confirmed access from attempted activity","logs may be incomplete, clocks may drift and early incident reports can contain unverified assumptions","an event timeline, affected-system register, preserved evidence list, containment decisions and unresolved questions"),
  (("wallet","blockchain","transaction","token","chain","crypto","exchange"),"which public transaction or account event needs to be explained, and which network and asset are involved","transaction hashes, block heights, token contract addresses, wallet addresses, exchange notices and dated communications","verify each identifier on the correct network; follow transaction direction and timestamps; treat address labels as leads rather than identity proof","shared services, mixers, bridges, exchange custody and incomplete labels can make attribution uncertain","a transaction table, network references, source snapshots, attribution confidence notes and a list of records only an exchange or authority can supply"),
  (("phishing","impersonation","social engineering","fraud","scam","payment"),"what representation or payment request was made, through which channel, and what action followed","original emails, message headers, sender domains, payment references, URLs, platform ticket numbers and account alerts","check the sender using a separate trusted channel; preserve original message metadata; compare payment details with independently verified recipient information","display names and screenshots can be forged; contacting the suspected sender may destroy evidence or expose the victim to further pressure","a dated contact sequence, payment reference list, preserved messages, platform reports and immediate account-protection actions"),
  (("public record","company","ownership","beneficial","property","asset","corporate"),"which legal entity or asset is being researched, in which jurisdiction, and as of what date","official registry extracts, filing numbers, property references, court records, corporate names and retrieval dates","confirm that records refer to the same legal entity; check filing status and effective dates; corroborate ownership links with another authoritative source","similar names, nominee arrangements, outdated filings and jurisdiction-specific disclosure rules can create false matches","an entity-and-asset map, source register, dated extracts, relationship caveats and questions for qualified local counsel"),
  (("identity","online identity","profile","background","due diligence"),"which identity claim must be checked and what lawful purpose justifies the check","official profile URLs, public registry references, organization disclosures, dates, aliases stated in source material and consent records where relevant","separate people with similar names; verify claims against primary sources; record what was not checked","public availability does not make every personal detail relevant or appropriate to collect; identity matches require corroboration","a claim-by-claim verification table, source links, confidence notes and a record of excluded irrelevant personal data"),
  (("access","account","permission","authentication","multifactor","password"),"which account or permission boundary is in scope, and who is authorized to approve changes","access-control lists, role assignments, sign-in history, recovery settings, application grants and change tickets","compare assigned permissions with job needs; inspect privileged roles and dormant access; test recovery procedures without exposing credentials","shared accounts, stale sessions and undocumented integrations can obscure who had access; never collect passwords or recovery codes","a permission matrix, exceptions list, approved changes, owner assignments and a safe recovery checklist"),
  (("web application","api","network","penetration","vulnerability","testing","hacker","red-team"),"which owned systems are explicitly authorized for testing, and what activity is excluded","signed authorization, target inventory, test accounts, rules of engagement, test-window approvals and reproducible request/response evidence","confirm target ownership and scope before each test; use non-destructive validation; report impact with reproducible evidence and remediation guidance","testing outside scope, destructive proof-of-concept steps and handling real user data can cause harm or violate authorization","the signed scope, test log, validated findings, severity rationale, remediation plan and retest results"),
  (("backup","recovery","continuity","resilience"),"which service or dataset must be restored, and what recovery time and data-loss limits apply","backup schedules, restore logs, retention settings, dependency maps, recovery-point objectives and incident contacts","perform a controlled restore test; verify backup integrity and access separation; measure actual recovery time rather than relying on a dashboard status","a successful backup job does not prove that data can be restored; compromised credentials may affect both production and backups","a restore-test record, measured recovery times, gaps, owners and prioritized improvements"),
  (("privacy","data minimization","metadata","device","tracking","consent"),"what personal information is collected, why it is needed, who can access it and when it should be deleted","data-flow maps, application permissions, retention schedules, consent records, privacy notices and access logs","trace data from collection through sharing and deletion; test whether optional fields are truly optional; remove information not needed for the stated purpose","metadata and copied exports can reveal more than expected; retaining data indefinitely increases exposure","a data inventory, purpose-and-access matrix, retention actions and documented privacy decisions"),
  (("advisory","patch","vendor","news","threat intelligence","disclosure","supply-chain"),"what changed, which versions or organizations are affected, and what action is supported by verified evidence","the original vendor advisory, version numbers, release notes, vulnerability identifiers, independent analysis and publication timestamps","prefer primary vendor statements; verify affected-version ranges; distinguish exploitation confirmed in the wild from theoretical impact","headlines may overstate severity and third-party summaries can omit important version or configuration conditions","a dated advisory summary, affected-version table, source links, confidence level and action owners"),
  (("jurisdiction","offshore","legal","compliance","sanctions","tax","filing"),"which jurisdiction's rule or official record applies, and what decision requires qualified advice","current legislation, regulator guidance, official registries, filing dates, court materials and advice from a locally qualified professional","check the rule's effective date and territorial reach; verify the official source; have legal interpretations reviewed by qualified counsel","rules vary by jurisdiction and change over time; a public record is not a substitute for legal advice","a jurisdiction-and-source table, effective dates, factual questions and issues referred to qualified counsel"),
  (("evidence","chronology","report","preservation","source","investigation"),"what proposition the evidence is intended to support and how the original context can be preserved","original files, source URLs, collection timestamps, file hashes where appropriate, chain-of-custody notes and case identifiers","keep originals unchanged; record collection methods; corroborate material facts; label inference separately from observation","screenshots without context, altered copies and unsupported conclusions weaken the reliability of a case file","an indexed evidence register, dated chronology, provenance notes, corroboration status and explicit limitations")
 ]
 for terms,question,records,checks,risks,deliverable in profiles:
  if any(term in t for term in terms):
   return question,records,checks,risks,deliverable,scenarios[(n-1)%len(scenarios)]
 # Category-specific fallback keeps the article grounded when no narrower profile applies.
 fallback={
  "Cybersecurity":("which business asset or control is being assessed and what risk decision depends on the result","asset inventories, configuration exports, access reviews, change records and recovery-test results","compare the observed state with an approved baseline and verify exceptions with the responsible system owner","a passing scan does not establish that a control is effective in every operating condition","an asset-specific finding, evidence reference, business impact, owner and remediation deadline"),
  "Crypto Investigations":("which transaction event is relevant and what can be established from public ledger data","transaction identifiers, network names, wallet addresses, block references and dated exchange correspondence","verify the chain and asset before interpreting a transaction and distinguish visible movement from beneficial ownership","public ledger visibility does not identify the person controlling an address","a verified transaction sequence, source references and attribution limitations"),
  "Private Investigation":("what factual question can lawfully be answered and what information is proportionate to collect","public records, original source pages, dated statements and a documented case scope","corroborate important claims and record alternative explanations before drawing conclusions","similar names and incomplete public records can lead to mistaken identity","a source-indexed chronology, verified facts, unresolved leads and privacy limits"),
  "Asset Tracing":("which asset or ownership relationship is being investigated and at what date","official company and property records, court filings, transaction documents and source retrieval dates","verify entity identity and ownership status using authoritative records from the relevant jurisdiction","a registered association or historical filing does not by itself prove current beneficial ownership","an asset lead schedule, dated source extracts, confidence notes and legal-process questions"),
  "Ethical Hacking":("which systems are authorized for testing and what safe outcome the owner expects","written permission, target lists, test accounts, rules of engagement and reproducible findings","validate scope before testing and use non-destructive methods with agreed escalation contacts","a finding outside the authorized scope must not be pursued merely to prove impact","a scoped test report, evidence, severity rationale and remediation steps"),
  "Blockchain Intelligence":("what activity is visible on the specified network and which assumptions require validation","block references, transaction hashes, contract addresses, explorer records and label provenance","recheck identifiers on the correct network and document how any cluster or label was derived","heuristic clustering and third-party labels can be wrong or outdated","a reproducible on-chain analysis with explicit confidence and attribution limits"),
  "Online Fraud Prevention":("which interaction or payment request appears suspicious and what accounts may be exposed","original messages, sender details, URLs, payment records and platform case references","verify requests through independently sourced contact details and secure affected accounts promptly","do not pay recovery agents or disclose one-time codes, seed phrases or remote-access credentials","a preserved incident record, account-protection actions and reporting references"),
  "Digital Privacy":("which personal data is involved and whether its collection or retention is necessary","privacy settings, app permissions, data exports, retention rules and access records","trace where data is shared and remove permissions or fields that are not required","data copied to third-party services may persist beyond the original device or account","a data-flow summary, minimized settings and documented retention decisions"),
  "Security News":("what the original announcement confirms and which systems or versions may be affected","vendor advisories, release notes, vulnerability identifiers and publication dates","confirm claims against primary sources and distinguish confirmed impact from speculation","news summaries can become outdated as vendors revise affected-version information","a dated summary, primary-source links and clearly scoped recommended actions"),
  "Offshore Legal Topics":("which jurisdiction and legal question apply to the facts being reviewed","official legislation, regulator guidance, registries and records with effective dates","verify current rules and refer legal interpretation to qualified local counsel","cross-border rules differ and a general article cannot determine an individual's legal position","a jurisdiction-specific source list, factual checklist and questions for counsel")
 }
 question,records,checks,risks,deliverable=fallback.get(cat,("what decision the topic is meant to inform","relevant original records and their source dates","verify key details against authoritative material and record uncertainty","incomplete or outdated information can produce misleading conclusions","a source list, concise findings, limitations and next steps"))
 scenarios=[
  "For example, if the first record conflicts with a later statement, preserve both versions and explain the date and source of each rather than silently choosing one.",
  "Where two sources disagree, check whether they describe different time periods, entities or definitions before treating the difference as evidence of misconduct.",
  "If an important record cannot be obtained lawfully, mark the gap and identify an appropriate official or professional route instead of trying to bypass access controls.",
  "When a conclusion depends on a third-party label or summary, retain the underlying reference and state that the label itself has not independently established the fact.",
  "If the available material supports more than one explanation, list the alternatives and specify what additional evidence would distinguish them."
 ]
 return question,records,checks,risks,deliverable,scenarios[(n-1)%len(scenarios)]

def cycle_case_notes(cat, topic_index, cycle, angle_index=0):
 # Six different editorial case details keep later editions substantively distinct by section.
 banks = {
  "Private Investigator": [
   ["A client supplies two profile URLs with the same display name; compare only relevant public claims and leave identity unresolved without independent corroboration.","A client disputes a business affiliation; verify the legal entity number and filing dates rather than relying on a search-result snippet.","A message export omits its time zone; preserve the original timestamp and document the conversion method before ordering events.","A public registry corrects an earlier filing; cite both versions and explain which one was current on the research date.","A screenshot lacks the surrounding conversation; request an original export where lawful and narrow the finding to what the image actually shows.","Two reports repeat the same press release; trace their citations to the common origin instead of treating them as separate confirmation.","A commercial database returns a possible match; test it against the originating public record and note the database's update limitations.","A client requests unrelated personal details; document the legitimate question and exclude information that is not necessary."],
   ["An assignment changes from identity verification to location research; pause collection and obtain revised written authority before proceeding.","A source is unavailable in one jurisdiction; record the search boundary and identify the proper official process rather than bypassing access controls.","A subject's name resembles another person's record; retain the near-match as excluded and explain why attribution was insufficient.","A report draft uses the word 'confirmed' for an uncorroborated claim; replace it with precise language describing the source's assertion.","A third-party correction appears after collection; identify affected statements and distinguish the original research date from the later update.","A recipient needs only a limited finding; prepare a proportionate report copy that excludes unrelated personal information.","A client asks to retain working files indefinitely; apply the agreed retention schedule and document any lawful preservation exception.","A referral requires specialist legal interpretation; hand over factual source references while leaving legal conclusions to qualified counsel."],
   ["A final review finds an inference based on timing alone; remove it unless independent evidence supports the proposed connection.","A public page has changed; retain dated copies and avoid speculating about who made the change or why.","An unsuccessful search is described as proof that no record exists; correct it to state exactly which sources and dates were searched.","A case file contains duplicated copies; preserve the authoritative original and document the relationship between working copies.","A client requests a stronger conclusion than the sources support; explain the evidentiary gap and offer a narrower factual statement.","A report is shared with a new recipient; verify authority, minimize personal data and record the distribution.","A source uses an ambiguous term; quote or summarize its definition before comparing it with another record.","Closure requires access removal; inventory storage locations and record the disposition of retained and deleted material."]
  ],
  "Hire a Hacker": [
   ["A proposed test target resolves to a vendor-owned hostname; stop and obtain explicit authorization from the actual system owner before any probing.","A written scope lists a domain but not its staging subdomains; treat unlisted hosts as excluded until the owner approves them.","A test account has broader privileges than expected; pause the test and ask the owner to confirm the intended role and safe test data.","A finding can be reproduced only with destructive input; document the risk and use a non-destructive validation agreed with the owner.","A scan identifies a third-party service; record the dependency and refer it to the service owner instead of testing beyond the contract.","A test window overlaps a production release; agree a new window and emergency contact before continuing.","A report contains a secret in a screenshot; redact the value and rotate it through the owner's approved process.","A remediation changes the application behavior; retest the original condition and check for regressions in adjacent controls."],
   ["An authorization expires during testing; stop activity until the owner renews the approval in writing.","A rate limit protects a production endpoint; respect the limit and coordinate any controlled validation with the system owner.","A proof of concept exposes real customer data; stop, minimize handling and notify the designated contact using the agreed channel.","A vulnerability scanner reports a suspected issue; verify it manually with a safe method before assigning severity.","A cloud permission appears inherited from an organization policy; trace the policy owner and avoid changing shared configuration.","A developer asks for a retest outside the approved target list; obtain a scope amendment before testing the additional asset.","A finding depends on a specific software version; record the exact build and configuration so the owner can reproduce it.","A retest passes in staging but not production; describe the environment difference rather than claiming universal remediation."],
   ["An engagement includes social engineering but no approved audience or script; exclude that activity until the rules of engagement are explicit.","A test may affect availability; define stop thresholds and monitoring with the operations owner before running it.","A credential is accidentally captured; do not reuse it, minimize access and follow the agreed secure notification and deletion process.","A dependency has a known vulnerability but is not reachable in the tested configuration; report the version and exposure evidence separately.","A report severity is disputed; tie the rating to demonstrated impact, prerequisites and the owner's threat model.","A test artifact remains in a shared folder; inventory it, restrict access and follow the agreed cleanup process.","A third-party assessor requests raw logs; confirm data-sharing authority and redact unrelated user information.","A remediation owner cannot reproduce the issue; provide minimal safe steps, timestamps and environment details."]
  ],
  "Asset Tracing": [
   ["Two companies share a trading name; compare registration numbers and jurisdictions before associating their filings.","A property extract is several years old; obtain a current official record and state the effective date of the earlier document.","A filing lists a director but not beneficial ownership; describe the recorded role without implying ultimate control.","A court document refers to an asset through an alias; verify the identifier against the underlying schedule before adding it to the asset map.","A registry changes its entity status; preserve the dated extract and explain whether the status is current or historical.","A cross-border lead depends on a translated company name; retain the original legal name and document the translation source.","A transaction record shows a transfer but not the recipient's beneficial interest; keep movement and ownership as separate findings.","A recovery intermediary promises a guaranteed result; record the claim as unverified and direct the client to qualified legal advice."],
   ["A similar address appears in two jurisdictions; verify parcel or registry identifiers rather than relying on street text alone.","An ownership chain includes an inactive entity; trace the dated filings and avoid assuming the former structure remains in force.","A beneficial-ownership register has access restrictions; use the lawful official process and record unavailable information as a limitation.","A company filing is amended; compare submission and effective dates before reconstructing the ownership timeline.","A court record is indexed under a party name; verify the case number and document context before linking it to an asset.","A nominee relationship is alleged but not documented; label it as an allegation and identify what evidence would be needed.","A source uses a local currency and valuation date; preserve both and avoid comparing amounts without a stated conversion basis.","A proposed asset match rests on one shared name; require another independent identifier before treating it as a credible lead."],
   ["A registry extract is unavailable for the relevant date; state the gap and do not substitute an undated aggregator entry as authoritative.","An asset is jointly held; distinguish the recorded interest from the whole asset value in any summary.","A corporate reorganization changes entity names; preserve predecessor and successor identifiers with effective dates.","A filing lists a secured interest; describe the registration and refer priority or enforceability questions to local counsel.","A lead is outside the agreed jurisdiction; seek a scope amendment and appropriate local expertise before expanding research.","A report recipient asks for a definitive recovery estimate; explain that records alone cannot establish collectability or guarantee recovery.","A source's beneficial-owner field is self-reported; note its provenance and seek corroboration where lawfully available.","A final asset schedule contains duplicate leads; consolidate only after verifying that identifiers refer to the same legal asset."]
  ],
  "Crypto Investigations": [
   ["A transaction hash is searched on the wrong network; verify the chain identifier and contract before interpreting the transfer.","A wallet label comes from an analytics vendor; trace its provenance and describe it as a lead rather than proof of identity.","A bridge transaction has separate source and destination events; record both hashes and avoid treating them as one ordinary transfer.","An exchange deposit address is shared or custodial; do not infer that the named customer controlled the address from the public ledger alone.","A token contract has multiple similarly named assets; verify the contract address and network before calculating movements.","A transaction timestamp is compared across explorers; record block time and retrieval time as different fields.","A scammer offers paid recovery after a loss; warn that upfront recovery guarantees are a common risk and preserve the solicitation.","A cluster heuristic groups addresses; explain the heuristic and its false-positive limitations rather than asserting common ownership."],
   ["A token transfer is routed through a liquidity pool; distinguish the pool interaction from a direct person-to-person payment.","A transaction is pending or replaced; preserve the final confirmed transaction and document the earlier attempt separately.","An exchange requests a transaction reference; provide the exact hash, network and date through its official support channel.","A screenshot omits the network selector; obtain the underlying transaction reference before making a chain-specific claim.","A wallet receives funds from a service address; describe the visible flow without identifying an individual recipient.","A bridge explorer updates its labels; retain the retrieval date and cite the underlying transaction events.","A fee spike affects transaction timing; distinguish network congestion from evidence about the sender's intent.","A token contract changes; verify whether the asset migrated and avoid combining old and new contract activity without explanation."],
   ["An attribution report cites a label without its source; add the label provider, retrieval date and confidence caveat.","A transaction graph is truncated; state the hop limit and avoid implying the omitted path was fully examined.","An exchange account record is needed; explain that only the platform or lawful process can supply non-public customer data.","A transfer passes through a mixer; document observable transactions and acknowledge that attribution may not be possible.","A victim shares a seed phrase with a recovery service; advise immediate wallet-security steps without repeating or storing the phrase.","A cross-chain amount differs because of fees and timing; reconcile each leg and show the calculation basis.","A block explorer is unavailable; use another reliable source and preserve the query details for reproducibility.","A report confuses an address with a person; revise the wording to describe only the on-chain identifier and observed activity."]
  ],
  "News": [
   ["A vendor revises its advisory after publication; compare versions and identify which claims changed.","A headline describes active exploitation but the primary notice says exploitation is unconfirmed; follow the primary notice and state the distinction.","An affected-version range excludes a locally deployed build; verify the exact version and configuration before recommending an urgent patch.","A news article repeats a researcher claim; link to the original disclosure and distinguish independent confirmation from repetition.","An incident report lacks a publication time zone; preserve the displayed time and note the uncertainty in event ordering.","A regulator publishes a later clarification; update the chronology and mark the earlier statement as superseded where appropriate.","A vulnerability identifier is assigned after initial reporting; connect the identifier to the correct advisory and affected product.","A vendor mitigation is temporary; distinguish mitigation from a complete fixed release."],
   ["A security claim circulates on social media without primary evidence; label it unverified and avoid repeating it as fact.","A breach notification describes exposed records but not confirmed misuse; distinguish exposure from demonstrated downstream harm.","A patch is available only for supported branches; identify unsupported versions and refer readers to vendor lifecycle guidance.","A threat report uses a confidence score; explain the provider's method and do not present the score as a probability unless defined.","A supply-chain notice names a component; check whether the affected version is actually present in the organization's dependency inventory.","A public incident timeline changes; cite dated updates rather than merging all reports into one unsupported sequence.","A proof-of-concept appears after disclosure; distinguish public demonstration from confirmed exploitation in customer environments.","A regulator deadline depends on jurisdiction; identify the applicable rule and refer legal interpretation to qualified counsel."],
   ["A vendor marks a vulnerability disputed; include the vendor's rationale and the researcher's evidence separately.","A mitigation has operational side effects; explain prerequisites and direct administrators to test in a controlled environment.","A news summary omits a product configuration requirement; verify the original advisory before describing exposure.","A report counts affected accounts differently from affected records; preserve the source's unit of measurement.","A third-party blog republishes an old advisory; check the publication and revision dates before calling it current.","A security incident involves a service provider; distinguish provider-confirmed facts from customer assumptions.","A patch release is withdrawn; report the withdrawal and point to the current vendor guidance.","A developing story contains conflicting figures; attribute each figure to its source and avoid presenting one as settled."]
  ]
 }
 banks.update({
  "Cybersecurity": [
   ["A laptop fleet includes devices that missed the latest baseline; separate the unmanaged population from devices that failed a control check.","Compare identity-provider sign-in events with endpoint alerts and preserve the common time window before attributing an incident.","A backup dashboard reports success but no restore test exists; schedule a controlled recovery and record the measured result.","A vulnerability scan covers only internet-facing hosts; map internal assets separately and state the scan boundary.","A staff account retains administrator rights after a role change; confirm the owner and remove excess privilege through change control.","A policy says logs are retained for a year but storage settings show less; record the mismatch and assign an accountable remediation owner."],
   ["An alert is duplicated by two monitoring products; correlate event identifiers before counting separate incidents.","A configuration exception was approved for a legacy service; verify its expiry date and compensating controls.","A restore exercise meets the recovery-time target but loses more data than allowed; report both recovery objectives separately.","A vendor patch requires a reboot; identify affected service owners and plan deployment around operational dependencies.","A threat model omits a recently added integration; update the data-flow diagram before scoring the exposure.","A privileged role is inherited through a group; trace the group membership rather than reviewing only direct assignments."]
  ],
  "Ethical Hacking": [
   ["A hostname redirects to a supplier's platform; exclude the destination until the supplier grants written authorization.","A test account exposes production customer records; stop the test and notify the agreed owner without copying the data.","A scanner flags an outdated component that is not reachable; verify exploitability and document the configuration evidence.","A test window ends while a request is still running; stop activity and record the incomplete validation.","A proof of concept changes stored data; replace it with a safe reproduction that demonstrates the issue without altering records.","A remediation is deployed to one region only; record the environment boundary and avoid claiming a global fix."],
   ["A wildcard scope entry could include unrelated tenant domains; clarify the exact owned assets before testing.","A rate limit protects a production API; coordinate a safe test profile instead of trying to evade the control.","A finding depends on a specific role; reproduce it with the approved test account and preserve the permission context.","A third-party library is vulnerable but unused in the deployed path; distinguish component presence from reachable risk.","A retest uses a different software build; record the version difference before comparing results.","A client requests password spraying; decline unless explicit authorization, safe test identities and strict limits are documented."]
  ],
  "Blockchain Intelligence": [
   ["A cluster is inferred from a shared-input heuristic; explain the heuristic and list plausible false-positive causes.","A token ticker matches several contracts; identify the chain and contract address before joining transaction records.","A wallet label was added after the event date; distinguish current label availability from what was known at collection time.","A bridge has a lock event and a mint event; pair the two transaction references and explain the cross-chain relationship.","An explorer omits internal calls; note the data view used and avoid describing it as a complete execution trace.","A transaction is reorged or replaced; cite the confirmed block and preserve the earlier observation separately."],
   ["A service address is used by many customers; report the service interaction without attributing control to one user.","A token migration changes contract addresses; keep pre-migration and post-migration balances distinct.","A clustering model changes its output after an update; retain the model version and retrieval date.","A transaction label comes from a community submission; identify the source class and lower the confidence accordingly.","A graph truncates after a fixed number of hops; state the limit and do not infer what lies beyond it.","A chain uses a different timestamp convention; verify block time against the chain's own documentation."]
  ],
  "Online Fraud Prevention": [
   ["A caller claims to be a bank employee; end the call and verify through the number printed on the bank card or official site.","A marketplace buyer sends an overpayment screenshot; verify settlement in the actual account before releasing goods.","A message asks for a one-time code; treat the request as a credential theft attempt and never disclose the code.","A recovery agent requests an upfront fee; preserve the message and independently verify the service before any payment.","A payment recipient changes bank details by email; confirm the change through a previously trusted channel.","A fake support page appears in search results; navigate to the service using a known official address instead."]
  ],
  "Digital Privacy": [
   ["A mobile app requests contacts access for a feature that does not need it; deny the permission and test whether the feature still works.","A cloud backup includes old device exports; review retention and remove unnecessary copies through the provider's controls.","A shared document link is set to anyone-with-link; restrict access to named recipients and check prior sharing history.","A browser extension can read all site data; compare the permission with its function and remove extensions that are not needed.","An account recovery email is outdated; update it through the official account settings and review active sessions.","A data export includes unrelated personal details; minimize the copy before sharing it with a service provider."]
  ],
  "Security News": [
   ["A vendor revises its affected-version list; cite the current advisory and record the revision date.","A headline says 'breach' while the primary notice says 'security incident'; use the source's exact confirmed terminology.","A patch is released for only one supported branch; state which deployed versions remain outside the fix.","A researcher demonstrates a proof of concept; distinguish the demonstration from evidence of exploitation in real environments.","A regulator issues a clarification after publication; update the timeline and mark superseded statements.","A reported figure counts accounts rather than individuals; retain the source's unit and avoid converting it into a different metric."]
  ],
  "Offshore Legal Topics": [
   ["A company register changes its filing format; verify the current official search method and preserve the extract date.","A rule has a future commencement date; distinguish publication from the date the obligation takes effect.","Two jurisdictions define beneficial ownership differently; quote the applicable local threshold and avoid combining definitions.","A regulator guidance note is updated; compare the revision history before relying on an older summary.","A filing is available only through a formal request; use the official procedure and document the access limitation.","A tax-residency question depends on individual facts; identify the relevant rule and refer its application to qualified local counsel."]
  ]
 });
 if cat not in banks:
  return ["Record the specific question, source, date and unresolved point before drawing a conclusion."] * 6
 bank = banks[cat]
 return [bank[section % len(bank)][(topic_index + angle_index + cycle - 1) % len(bank[section % len(bank)])] for section in range(6)]


CATEGORY_ARCHITECTURES = {
 "Cybersecurity": ["Define the asset and security decision","Map the control boundary","Examine operational evidence","Test exposure and failure modes","Prioritize remediation by impact","Record ownership and retest criteria"],
 "Crypto Investigations": ["Identify the chain, asset and transaction question","Reconstruct the on-chain movement","Separate address activity from identity","Assess attribution and evidence gaps","Preserve transaction-level references","Prepare a bounded investigative finding"],
 "Private Investigation": ["Set the lawful question and scope","Choose proportionate source material","Resolve identity and chronology carefully","Test competing explanations","Protect privacy throughout collection","Write findings with traceable sources"],
 "Asset Tracing": ["Define the asset and relevant ownership date","Establish the legal-entity identity","Follow recorded interests and transfers","Test the strength of each asset lead","Separate ownership from recovery prospects","Prepare a jurisdiction-aware asset schedule"],
 "Ethical Hacking": ["Confirm authority and rules of engagement","Map the approved attack surface","Validate findings safely","Measure practical impact","Coordinate remediation with system owners","Document retesting and closure"],
 "Blockchain Intelligence": ["Specify the network and analytical question","Verify transaction and contract identifiers","Interpret graph and clustering signals","Evaluate labels and attribution confidence","Preserve reproducible on-chain evidence","Explain analytical limits in the report"],
 "Online Fraud Prevention": ["Identify the suspicious request or interaction","Preserve original communication evidence","Verify payment and account events","Contain further exposure","Use official reporting and recovery channels","Build a prevention checklist from the incident"],
 "Digital Privacy": ["Identify the data and purpose","Map collection and sharing paths","Review permissions and account exposure","Reduce unnecessary retention","Check recovery and deletion controls","Document proportionate privacy choices"],
 "Security News": ["Locate the primary announcement","Establish the publication and revision timeline","Verify affected products and versions","Separate confirmed facts from claims","Assess operational relevance","Publish a dated and sourced summary"],
 "Offshore Legal Topics": ["Identify the jurisdiction and legal question","Locate the current primary rule","Verify the relevant entity or filing","Compare effective dates and local definitions","Identify questions requiring local advice","Prepare a source-led compliance note"],
 "Hire a Hacker": ["Define the authorized security objective","Confirm target ownership and scope","Select non-destructive validation methods","Assess evidence and severity","Agree remediation and retesting","Close the engagement securely"],
 "Private Investigator": ["Frame the client's factual question","Select lawful and relevant records","Verify identity, dates and provenance","Evaluate uncertainty and alternative explanations","Protect sensitive information","Prepare a source-indexed report"],
 "News": ["Find the originating report or notice","Build a dated event sequence","Check names, figures and affected parties","Distinguish verified facts from developing claims","Explain the significance and uncertainty","Update the record as evidence changes"]
}

CATEGORY_FOCUSES = {
 "Cybersecurity": ["asset inventory drift","privileged access changes","backup restoration evidence","endpoint coverage gaps","identity-provider configuration","supplier dependency exposure","logging retention mismatches","cloud permission inheritance","patch deployment exceptions","incident timeline conflicts","network segmentation evidence","control-owner accountability"],
 "Crypto Investigations": ["network-specific transaction tracing","custodial exchange deposits","cross-chain bridge activity","token contract verification","wallet-label provenance","transaction fee reconciliation","pending and replaced transfers","service-address attribution limits","block timestamp interpretation","analytics-cluster confidence","exchange record requests","victim evidence preservation"],
 "Private Investigation": ["similar-name disambiguation","dated profile preservation","source independence","public-record correction history","cross-platform chronology","database provenance","scope proportionality","report language review","recipient-specific disclosure","unavailable-record reporting","cross-border source limits","case closure and retention"],
 "Asset Tracing": ["legal-entity disambiguation","historical property extracts","beneficial ownership disclosures","secured-interest records","corporate predecessor mapping","cross-border filing dates","joint ownership interests","registry status changes","valuation-date consistency","nominee allegations","asset lead confidence","recovery expectation limits"],
 "Ethical Hacking": ["scope boundary verification","third-party hosted assets","test-account privilege levels","non-destructive proof of concept","production rate limits","test-window coordination","scanner false positives","environment-specific retesting","secret exposure handling","cloud policy inheritance","dependency reachability","authorization expiry"],
 "Blockchain Intelligence": ["contract address disambiguation","shared-service address activity","bridge event pairing","cluster heuristic provenance","explorer data completeness","token migration mapping","label revision history","block reorganization handling","graph hop limits","internal call visibility","community label reliability","timestamp conventions"],
 "Online Fraud Prevention": ["spoofed support contact","marketplace payment confirmation","one-time-code requests","recovery-fee solicitation","changed payment instructions","lookalike login pages","account takeover signals","invoice substitution","remote-access pressure","evidence before platform reports","trusted-channel verification","post-incident safeguards"],
 "Digital Privacy": ["overbroad mobile permissions","public document links","browser extension access","cloud backup retention","account recovery details","third-party data exports","active session review","location sharing defaults","metadata in shared files","consent records","deletion verification","least-privilege settings"],
 "Security News": ["vendor advisory revisions","affected-version boundaries","researcher disclosure timelines","confirmed exploitation status","withdrawn patches","regulatory clarification","third-party component exposure","incident metric definitions","mitigation side effects","unsupported product branches","primary-source corrections","conflicting reported figures"],
 "Offshore Legal Topics": ["registry filing format changes","rule commencement dates","local ownership thresholds","regulator guidance revisions","formal record-access procedures","tax-residency fact patterns","entity status terminology","cross-border document authentication","sanctions-list update dates","retention obligations","local counsel referral points","jurisdiction-specific definitions"],
 "Hire a Hacker": ["written authorization detail","asset ownership confirmation","staging and production boundaries","safe test data","proof-of-concept constraints","third-party service exclusions","severity evidence","remediation validation","test artifact cleanup","emergency stop conditions","scope amendments","secure report delivery"],
 "Private Investigator": ["identity claim corroboration","source citation chains","time-zone normalization","registry extract corrections","screenshot context","commercial database testing","unrelated-data exclusion","neutral report wording","authority to instruct","unavailable source boundaries","cross-border legal referral","secure file closure"],
 "News": ["primary-source attribution","revision chronology","affected-version checks","incident terminology","independent corroboration","date and time normalization","superseded statements","measurement definitions","vendor response status","regulatory updates","confidence attribution","follow-up verification"]
}

def article_page(title, cat, topic, article_slug, category_index, include_service_guidance=False, article_number=None):
    topic_list = extra_series[cat]["topics"] if include_service_guidance else cats[cat]
    topic_index = (category_index - 1) % len(topic_list)
    angle_index = ((category_index - 1) // len(topic_list)) % len(extra_angles if include_service_guidance else angles)
    angle_list = extra_angles if include_service_guidance else angles
    angle = angle_list[angle_index]
    cycle = (category_index - 1) // (len(topic_list) * len(angle_list))
    question, records, checks, risks, deliverable, scenario = topic_profile(topic, cat, category_index)
    architecture = CATEGORY_ARCHITECTURES.get(cat, CATEGORY_ARCHITECTURES["Cybersecurity"])
    focuses = CATEGORY_FOCUSES.get(cat, CATEGORY_FOCUSES["Cybersecurity"])
    # Assign each edition a rotating, category-specific editorial focus.
    # Topic + focus + angle form a broad subject space before any edition repeats.
    focus = focuses[(category_index - 1) % len(focuses)]
    question = f"whether {focus} is established for {topic} during the relevant period, and what evidence would distinguish the observed condition from a plausible alternative"
    records = f"{records}; in particular, source material that can verify {focus} in the context of {topic}"
    checks = f"test {focus} for {topic} by applying this comparison: {checks}; record the input, result and any unresolved discrepancy"
    risks = f"the available material may not establish {focus} for {topic} because {risks}"
    deliverable = f"a topic-specific {cat.lower()} finding on {focus}, including {deliverable}"
    case_notes = cycle_case_notes(cat, topic_index, cycle, angle_index)
    # Build a 1,000-entry Private Investigator series from distinct investigative
    # questions and evidence pathways; do not cycle a small set of generic case notes.
    if cat == "Private Investigator":
        pi_questions = [
            "whether a corporate officer's stated appointment matches the official filing history",
            "whether two online profiles can be reliably distinguished without collecting unrelated personal details",
            "when a public statement first appeared and whether later copies preserve its original context",
            "whether a supplied document corresponds to a record held by the named issuing authority",
            "whether separate publications rely on genuinely independent sources or repeat one original claim",
            "whether a property reference identifies the same parcel across historical registry extracts",
            "whether a chronology remains reliable when source devices use different clock settings",
            "whether a claimed professional credential appears in the relevant issuing body's register",
            "whether an apparent business connection is current, historical, corrected or unresolved",
            "whether a missing online record reflects removal, access limits or an incomplete search",
            "whether a proposed investigative step is proportionate to the client's documented purpose",
            "whether a report's conclusion is supported by the cited records and competing explanations"
        ]
        pi_sources = [
            "company-numbered registry filings and dated officer appointment notices",
            "original profile URLs, archived page captures and issuer-controlled biographies",
            "native message exports, visible publication dates and platform-generated activity records",
            "document reference numbers, issuing-authority indexes and formal verification responses",
            "article citations, named source statements, press releases and publication revision histories",
            "land registry title numbers, parcel identifiers, deed references and search certificates",
            "original device exports, time-zone settings, email headers and collection logs",
            "professional register entries, certificate identifiers and published renewal conditions",
            "historical company extracts, correction notices and effective-date statements",
            "client-supplied URLs, archive retrieval results and official access-procedure notices",
            "the written instruction, intended decision, relevant period and permitted source categories",
            "the draft report, cited source register, contrary records and reviewer comments"
        ]
        pi_methods = [
            "match the stable entity number first, then compare appointment dates and filing status rather than relying on similar names",
            "compare only attributes relevant to the defined question and record why each candidate match was accepted or excluded",
            "preserve the earliest available copy, trace reposts to their origin and keep displayed dates separate from capture dates",
            "verify the reference through the authority's own search or formal confirmation route and compare every annex",
            "trace each article's citations backwards and count a claim once when all versions lead to the same origin",
            "reconcile title and parcel identifiers before comparing owner names, transfer dates or recorded interests",
            "retain original timestamps, state the conversion zone and flag clock drift or daylight-saving uncertainty",
            "check the register's status date, scope and renewal rules before describing a credential as current",
            "separate submission, acceptance, correction and effective dates in a version-by-version chronology",
            "record the exact search route and distinguish a negative result from a source that was not accessible",
            "test each proposed source against necessity, relevance, lawful access and the intended recipient's need",
            "map each material sentence to its supporting record and identify evidence that points in another direction"
        ]
        pi_risks = [
            "a matching personal name can create a false identity link when the underlying entity identifier differs",
            "public profile details may be stale, copied or self-described and do not independently establish account control",
            "a screenshot can omit edits, replies or surrounding context and may not establish when it was captured",
            "a familiar logo or signature image does not authenticate a document or establish that it remains in force",
            "repetition across websites can look like corroboration even when every report depends on one unattributed source",
            "historical property descriptions may change and a street address alone may identify more than one parcel",
            "time conversion can create false precision when the original device clock or export settings are unknown",
            "a directory entry may be incomplete or out of date and may not represent a regulated qualification",
            "a later correction does not by itself establish that an earlier statement was knowingly false",
            "an absent search result may reflect indexing, access restrictions, spelling variants or retention rules",
            "information can be publicly visible yet irrelevant or excessive for the purpose the client documented",
            "confident wording can conceal a missing evidentiary link or an untested alternative explanation"
        ]
        pi_outputs = [
            "an officer-appointment table with entity number, filing date, effective date and source reference",
            "a claim-by-claim identity comparison that records mismatches and excludes irrelevant personal data",
            "a publication chronology showing original source, capture method, repost relationship and date uncertainty",
            "a document-authentication schedule listing reference checks, missing pages and authority responses",
            "a source-lineage map separating independent reporting from derivative repetition",
            "a parcel schedule that records title identifiers, historical descriptions and unresolved boundary questions",
            "a normalized event timeline that retains every original timestamp and conversion assumption",
            "a credential status note tied to the register's retrieval date and the issuing body's own terminology",
            "a version history identifying which filing applied on the material date and what later changed",
            "a search log showing sources checked, access barriers and the limits of any negative finding",
            "a scope register explaining why each information category was included or excluded",
            "a proposition matrix separating established facts, contrary evidence, inference and open questions"
        ]
        pi_actions = [
            "ask the registry for the underlying filing image if the online summary omits the appointment date",
            "leave the identity unresolved when stable identifiers do not support a defensible match",
            "seek a native export or independent archive before making a claim about authorship or timing",
            "refer legal effect or suspected forgery to the appropriate qualified professional or authority",
            "describe the claim as single-source reporting until independent corroboration is located",
            "obtain the relevant historical title plan before drawing conclusions from an address match",
            "request the original system export when the time-zone or clock assumptions materially affect sequence",
            "contact the issuing professional body through independently verified details if the register is ambiguous",
            "preserve both filing versions and explain their dates instead of silently replacing the earlier record",
            "use the formal records request process where permitted rather than attempting to bypass access controls",
            "narrow the collection plan and remove information that cannot change the stated decision",
            "rewrite the conclusion at the confidence level supported by the records actually examined"
        ]
        idx = category_index - 1
        # Encode the article index across independent editorial dimensions.
        # The first three base-12 digits alone provide 1,728 distinct
        # question/source/method combinations for the 1,000-article series.
        q = pi_questions[idx % 12]
        src = pi_sources[(idx // 12) % 12]
        method = pi_methods[(idx // 144) % 12]
        risk = pi_risks[(idx // 1728) % 12]
        output = pi_outputs[(idx // 20736) % 12]
        action = pi_actions[(idx // 248832) % 12]
        secondary = pi_questions[(idx // 3 + 5) % 12]
        case_notes = [
            f"The assignment is framed around a precise factual proposition: {q}. The investigator records the client's stated purpose, relevant date range and intended recipient before selecting sources. This prevents a broad request from turning into an open-ended search.",
            f"The primary evidence pathway for this question uses {src}. Each item is logged with its issuer, stable identifier, retrieval date, access route and the specific proposition it may support. Material outside the defined question is excluded from the working file.",
            f"The verification procedure is to {method}. The working notes preserve the actual comparison, the source version and any mismatch found; a conclusion is not upgraded merely because several secondary pages repeat the same wording.",
            f"The principal limitation is that {risk}. The investigator tests the alternative explanation that {secondary}, then records what additional primary record would resolve the uncertainty. If that record is unavailable, the gap remains explicit.",
            f"The case deliverable is {output}. It should allow a reviewer to retrace the source path without relying on an undocumented search, an unexplained confidence score or a personal assumption about the subject.",
            f"If the evidence remains incomplete, the proportionate next step is to {action}. The closing note distinguishes completed checks from requests still outstanding and states which conclusions must remain provisional."
        ]
        pi_headings = [
            f"Define the factual proposition: {q}",
            f"Identify the primary records: {src}",
            f"Apply a reproducible check: {method}",
            f"Test the limitation: {risk}",
            f"Prepare the case deliverable: {output}",
            f"Set a proportionate next step: {action}"
        ]
        pi_intro = f"This Private Investigator article addresses a defined case question: {q}. It follows the evidence path through {src}, explains how to {method}, and identifies why {risk}. The purpose is to produce a bounded finding that can be reviewed without collecting unrelated personal information."
        pi_description = f"Private Investigator: {q}. Reviews {src}, a reproducible verification method and the limitation that {risk}."
    if not case_notes or (len(case_notes) == 1 and "specific question" in case_notes[0]):
        case_notes = [
            scenario,
            f"For {topic}, compare the original record with its issuing source and retain the retrieval date.",
            f"For {cat}, document the method used to verify {focus} and what the available material cannot establish.",
            f"Where {topic} records conflict, preserve both versions and identify the precise unresolved difference.",
            f"A reviewer should be able to reproduce the check for {focus} without relying on an undocumented assumption.",
            f"The final record for {topic} should identify the source, date, decision relevance and remaining limitation."
        ]
    # Make the selected case detail operationally specific to this article's subject
    # and focus, rather than allowing a short case-note bank to stand alone.
    case_notes = [
        f"{note} For this {topic} article, the point under examination is {focus}; explain how the case fact changes the source choice, verification or decision."
        for note in case_notes
    ]
    # A varied editorial grammar gives each article a different argument structure.
    # The variants change the reasoning sequence and the evidence being discussed;
    # they are not article-number suffixes or filler sentences.
    variant = (category_index - 1) % 12
    section_frames = [
        [
            f"Start with {topic}: {case_notes[0]} The decision to resolve is {question}; define the date range and the exact proposition before collecting anything.",
            f"The first issue in {topic} is {case_notes[0]} This matters because the scope question is {question}; record the intended decision and exclude unrelated material.",
            f"Treat {topic} as a bounded inquiry. {case_notes[0]} The working question is {question}, not a broader attempt to explain every surrounding circumstance.",
            f"A defensible review of {topic} begins with the case boundary: {case_notes[0]} State who needs the answer, what period matters and what would count as a relevant result.",
            f"Before examining {topic}, resolve this framing issue: {case_notes[0]} The investigation should answer {question} and no wider question without a revised scope.",
            f"The central case distinction for {topic} is set out here: {case_notes[0]} It determines how to approach {question} without assuming the conclusion."
        ],
        [
            f"For {topic}, the source set should be selected around {records}. {case_notes[1]} Record issuer, reference, retrieval date and access route for each item.",
            f"Evidence selection for {topic} is not a search for the largest volume of material. Use {records}; {case_notes[1]} explains which provenance details must accompany each record.",
            f"The records that can answer the {topic} question include {records}. The key source-quality issue is {case_notes[1]} Preserve original context rather than relying on copied summaries.",
            f"Build the {topic} file from traceable material: {records}. In this case, {case_notes[1]} Each record should be tied to the proposition it can actually support.",
            f"A useful source register for {topic} distinguishes {records}. {case_notes[1]} Note gaps explicitly; an inaccessible source is not a negative finding.",
            f"Source choice changes the strength of a {topic} finding. Compare {records} and apply this case-specific caution: {case_notes[1]}"
        ],
        [
            f"The verification task for {focus} is to {checks}. {case_notes[2]} Preserve the observed result, not merely the intended test.",
            f"To evaluate {focus}, perform the comparison described here: {checks}. {case_notes[2]} A reviewer should be able to reproduce the check from the recorded inputs.",
            f"Do not treat {focus} as established by assertion. Test it by doing the following: {checks}. The case-specific verification issue is {case_notes[2]}",
            f"The strongest check available for {focus} is a repeatable one: {checks}. {case_notes[2]} Distinguish an unsuccessful test from a test that could not be completed.",
            f"For this {topic} problem, verify {focus} through the following evidence test: {checks}. {case_notes[2]} Record discrepancies and the source version examined.",
            f"An evidence-led assessment of {focus} requires more than a matching search result. {checks}. {case_notes[2]}"
        ],
        [
            f"The principal uncertainty is {risks}. In this case, {case_notes[3]} Identify what observation would support a competing explanation before assigning confidence.",
            f"Interpretation of {topic} must account for {risks}. {case_notes[3]} Keep the alternative explanation visible until the relevant primary evidence has been checked.",
            f"A limitation that changes the conclusion is {risks}. The case detail is important: {case_notes[3]} State whether the gap is resolvable and by which lawful route.",
            f"Do not overstate what the material proves. {risks}. {case_notes[3]} Separate missing information, contradictory information and evidence that affirmatively supports a different account.",
            f"The uncertainty test for {topic} begins with {risks}. {case_notes[3]} Explain which part of the conclusion depends on an assumption and what could disprove it.",
            f"Before drawing a conclusion about {focus}, account for this constraint: {risks}. {case_notes[3]} The report should show how the limitation affected the result."
        ],
        [
            f"The {angle.lower()} approach produces a useful result only when it addresses {focus}. {case_notes[4]} The required work product is {deliverable}.",
            f"For a {angle.lower()} treatment of {topic}, the practical question is how to make {focus} reviewable. {case_notes[4]} Use {deliverable} to show the source path and remaining uncertainty.",
            f"The decision value of this {topic} review lies in its treatment of {focus}, not in the amount of material collected. {case_notes[4]} The output should be {deliverable}.",
            f"Translate the evidence about {focus} into a decision-ready record. {case_notes[4]} A suitable deliverable is {deliverable}; it should distinguish fact from interpretation.",
            f"This {angle.lower()} perspective is relevant because {case_notes[4]} For {topic}, the report should contain {deliverable} and identify any unresolved source gap.",
            f"The reviewer needs to see how the evidence about {focus} supports a decision. {case_notes[4]} Prepare {deliverable} without implying that it proves matters outside its scope."
        ],
        [
            f"Close the {topic} review with a proportionate next step: {case_notes[5]} The record should state what is complete, what remains open and who can lawfully resolve it.",
            f"The next action depends on the evidence gap, not on pressure to reach a definite answer. {case_notes[5]} The final {cat.lower()} record should include {deliverable}.",
            f"If the available sources do not resolve {question}, use the bounded follow-up described here: {case_notes[5]} Do not convert an outstanding request into a factual conclusion.",
            f"A responsible close-out for {topic} records the remaining work: {case_notes[5]} Retain the source references and identify which conclusions remain provisional.",
            f"The final decision note should connect {focus} to an accountable action. {case_notes[5]} Record the owner, authority, expected evidence and any reason the matter is closed without resolution.",
            f"End by stating the limit of the finding and the appropriate route forward. {case_notes[5]} This keeps the {topic} record useful without promising an outcome the evidence cannot support."
        ]
    ]
    paragraphs = [section_frames[s][(variant + (category_index // 12) + s * 2) % len(section_frames[s])] for s in range(6)]
    editorial_context = [
        f"For this {angle.lower()} treatment of {topic}, the evidence about {focus} must be tested against the case fact: {case_notes[0]}",
        f"The {angle.lower()} lens changes the source decision for {topic}; the records about {focus} must be read in light of {case_notes[1]}",
        f"In this {topic} review, {focus} is not established by a general rule: the relevant case-specific check is {case_notes[2]}",
        f"The limit on this {angle.lower()} conclusion is specific to {topic}: {case_notes[3]} It affects the weight assigned to {focus}",
        f"For {topic}, the decision value of {focus} depends on the deliverable and the case detail: {case_notes[4]}",
        f"The next step for {topic} under the {angle.lower()} approach follows from {case_notes[5]} and must address {focus} without extending beyond the evidence"
    ]
    paragraphs = [paragraph + " " + editorial_context[index] for index, paragraph in enumerate(paragraphs)]
    headings = [
        f"{architecture[0]} — {angle}: {topic} / {focus}",
        f"{architecture[1]} — {topic}: {angle.lower()} evidence route",
        f"{architecture[2]} — {focus}: {topic} verification",
        f"{architecture[3]} — {angle.lower()} limits for {topic}",
        f"{architecture[4]} — {focus}: decision use in {topic}",
        f"{architecture[5]} — {topic}: {angle.lower()} next steps"
    ]
    # The chosen editorial angle changes the central question and section ordering, not merely the article label.
    if angle_index % 3 == 1:
        headings[1], headings[2] = headings[2], headings[1]
        paragraphs[1], paragraphs[2] = paragraphs[2], paragraphs[1]
    elif angle_index % 3 == 2:
        headings[3], headings[4] = headings[4], headings[3]
        paragraphs[3], paragraphs[4] = paragraphs[4], paragraphs[3]
    intro = (
        f"This {angle.lower()} article in {cat} examines {topic} through the specific issue of {focus}. "
        f"The question is {question}. The case evidence begins with {case_notes[0]} and follows this source route: {case_notes[1]} "
        f"The verification is to {checks}; the limitation is {risks}. The appropriate work product is {deliverable}. "
        f"The next action is {case_notes[5]}"
    )
    description = (
        f"{cat} | {topic} | {angle}: {question.capitalize()} Focus: {focus}. "
        f"Case evidence: {case_notes[0]} Source route: {case_notes[1]} "
        f"Verification: {case_notes[2]} Limitation: {case_notes[3]} Output: {deliverable}."
    )
    body = '<p class="article-intro">' + e(intro) + '</p>'
    body += "".join("<h2>" + e(h) + "</h2><p>" + e(p) + "</p>" for h, p in zip(headings, paragraphs))
    canonical = base + "/blog/" + article_slug + "/"
    schema = json.dumps({"@context":"https://schema.org","@type":"Article","headline":title,"description":description,"author":{"@type":"Organization","name":"Zenith Hackers"},"mainEntityOfPage":canonical}, ensure_ascii=False)
    cta_heading = "Need help with an authorized security review?" if cat in ("Hire a Hacker", "Ethical Hacking", "Cybersecurity") else "Need help with a lawful, evidence-led engagement?"
    cta_text = "Confirm system ownership, written authorization, testing boundaries and stop conditions before any technical activity." if cat in ("Hire a Hacker", "Ethical Hacking", "Cybersecurity") else "Agree the legitimate purpose, source boundaries, privacy safeguards and reporting requirements before any research begins."
    return """<!doctype html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>""" + e(title) + """ | Zenith Hackers</title><meta name="description" content=\"""" + e(description) + """\"><meta name="robots" content="index,follow"><link rel="canonical" href=\"""" + canonical + """\"><script type="application/ld+json">""" + schema + """</script><style>body{margin:0;background:#0b1220;color:#e9eef8;font:17px/1.75 system-ui}header,main,footer{max-width:850px;margin:auto;padding:24px}a{color:#63e6be}header{border-bottom:1px solid #26334a}h1{font-size:clamp(2rem,5vw,3.3rem);line-height:1.15}h2{margin-top:2em;color:#a7f3d0}article{background:#111b2e;border:1px solid #26334a;border-radius:18px;padding:clamp(20px,4vw,42px)}.cta{background:#142c35;border:1px solid #2c7467;border-radius:14px;padding:22px;margin-top:28px}</style></head><body><header><a href="../../">ZENITH HACKERS · INTELLIGENCE</a><p><a href="../../">Home</a> / <a href="../../blog/">Blog</a> / """ + e(cat) + """</p></header><main><article><p><strong>""" + e(cat) + """</strong> · Article """ + str(article_number if article_number is not None else category_index) + """</p><h1>""" + e(title) + """</h1><p>""" + e(description) + """</p>""" + body + """<div class="cta"><h2>""" + e(cta_heading) + """</h2><p>""" + e(cta_text) + """ Never send passwords, recovery codes, seed phrases or private account credentials.</p><p><a href="../../#contact">Request a consultation</a> · <a href="mailto:support@zenithhackers.com">support@zenithhackers.com</a></p></div></article><section class="public-comments"><h2>Public comments &amp; reviews</h2><p>Comments are public. Sign in with GitHub if prompted; never post passwords, recovery codes, seed phrases or private account credentials.</p><script src="https://utteranc.es/client.js" repo="samuel2samwell-dot/How-to-hire-a-hackers-" issue-term="pathname" label="public-feedback" theme="github-dark" crossorigin="anonymous" async></script></section></main><footer><a href="../../#contact">Contact</a> · <a href="../../blog/">All articles</a> · Educational information only.</footer></body></html>"""

def private_investigator_page(title, topic, article_slug, n, article_number=None):
    return article_page(title, "Private Investigator", topic, article_slug, n, True, article_number)

def distinct_category_page(title, cat, topic, article_slug, category_index, include_service_guidance=False, article_number=None):
    return article_page(title, cat, topic, article_slug, category_index, include_service_guidance, article_number)

def page(title, cat, topic, article_slug, n, include_service_guidance=False, category_index=None):
    category_index = category_index if category_index is not None else n
    return article_page(title, cat, topic, article_slug, category_index, include_service_guidance, n)

from pathlib import Path
blog=Path("blog");blog.mkdir(exist_ok=True); items=[];n=0
for cat,topics in cats.items():
 count=100
 for i in range(count):
  n+=1;topic=topics[i%len(topics)];angle=angles[(i//len(topics))%len(angles)];cycle=i//(len(topics)*len(angles));base_title=clean_title(topic.title()+" — "+cat);original_title=clean_title(angle+": "+topic.title()+" — "+cat);title=angle+": "+base_title+(" · Security News" if cat == "Security News" else "")+(f" (Edition {cycle+1})" if cycle else "");legacy_sl=slug(original_title+" "+str(n));sl=slug(base_title+" "+str(n))
  d=blog/sl;d.mkdir(parents=True,exist_ok=True);article_html=page(title,cat,topic,sl,n,category_index=i+1);(d/"index.html").write_text(article_html,encoding="utf-8");description_match=re.search(r'<meta name="description" content="([^"]*)"',article_html);article_description=html.unescape(description_match.group(1)) if description_match else ""
  if legacy_sl != sl:
   legacy=blog/legacy_sl;legacy.mkdir(parents=True,exist_ok=True);target="../"+sl+"/"
   (legacy/"index.html").write_text('<!doctype html><html lang="en"><head><meta charset="utf-8"><meta http-equiv="refresh" content="0;url='+target+'"><link rel="canonical" href="'+base+'/blog/'+sl+'/"><title>Article moved</title></head><body><p>This article has moved. <a href="'+target+'">Open the updated article</a>.</p><script>location.replace("'+target+'")</script></body></html>',encoding="utf-8")
  items.append({"title":title,"category":cat,"topic":topic,"slug":sl,"url":sl+"/","description":article_description})

# Additional section-specific series requested for the homepage. The original 1,000 guides above remain intact.
extra_series = {
 "Hire a Hacker": {
  "count": 1000,
  "topics": ["authorized penetration testing","web application security review","network security assessment","cloud configuration review","API security testing","identity and access review","vulnerability validation","red-team exercise planning","security remediation roadmap","penetration-test reporting","rules of engagement","safe test environments","responsible disclosure","multifactor authentication review","external attack-surface review","secure configuration testing","security regression testing","third-party security assessment","incident-readiness review","ethical hacker selection","data protection during testing","critical finding escalation","test evidence handling","post-remediation retesting","business risk prioritization"]
 },
 "Private Investigator": {
  "count": 1000,
  "topics": ["lawful digital evidence research","public-record investigation","online identity verification","case chronology building","open-source intelligence review","evidence preservation planning","business due diligence","fraud indicator documentation","investigation report writing","privacy-aware research","source reliability assessment","cross-border research coordination","digital impersonation research","document authenticity checks","missing-information analysis","investigator engagement planning","lawful background research","evidence corroboration","timeline inconsistency review","professional referral coordination","confidentiality safeguards","case scope definition","public profile verification","record retention planning","investigative limitations","responsible client communication"]
 },
 "News": {
  "count": 1500,
  "topics": ["ethical hacking trends","security advisory analysis","responsible vulnerability disclosure","phishing campaign indicators","data breach lessons","privacy and digital evidence","incident response readiness","ransomware prevention practices","cloud security misconfigurations","identity theft prevention","blockchain scam warnings","cybersecurity governance","software patch prioritization","supply-chain security","multifactor authentication adoption","digital forensics fundamentals","public blockchain transparency","online fraud reporting","security testing standards","AI-enabled scam awareness","account takeover prevention","small-business security","vendor risk management","security awareness programs","evidence preservation after scams","safe incident communications","data minimization practices","authorized penetration testing","regulatory reporting preparation","security metrics for leaders"]
 },
 "Asset Tracing": {
  "count": 900,
  "topics": ["public-record asset research","corporate ownership records","beneficial ownership leads","court record review","property record verification","business affiliation analysis","lawful asset intelligence","cross-border records research","source corroboration","asset timeline construction","entity name matching","ownership uncertainty assessment","fraud-related record preservation","due diligence workflows","public filing interpretation","asset research report writing","evidence chain documentation","professional recovery referrals","research scope planning","asset recovery expectation setting","corporate registry checks","legal process coordination","record freshness verification","transaction record organization","risk indicator analysis"]
 },
 "Crypto Investigations": {
  "count": 800,
  "topics": ["public blockchain transaction tracing","wallet address evidence","crypto scam documentation","transaction timeline analysis","exchange reporting preparation","cross-chain movement review","blockchain attribution limitations","wallet clustering caveats","transaction identifier preservation","token transfer analysis","bridge transaction review","crypto impersonation scams","fraud communications preservation","public ledger research","on-chain evidence snapshots","exchange compliance referrals","crypto recovery scam warnings","case chronology for digital assets","transaction fee interpretation","blockchain analytics quality checks","wallet label verification","lawful evidence sharing","crypto incident response","address reuse indicators","digital asset investigation reports"]
 }
}
extra_angles = [
 "A responsible workflow","Questions to ask before starting",
 "Common pitfalls and safer alternatives","How to assess the evidence","A checklist for decision-makers",
 "What professionals should explain","A step-by-step planning guide","How to document findings",
 "A risk-based approach","How to protect privacy","What the records can establish",
 "How to prepare a useful report","A guide for organizations","A guide for individuals",
 "How to compare service providers","What to verify independently","A guide to scope and limitations",
 "How to plan next steps","A quality-control checklist","A guide to lawful assistance",
 "How to avoid unsupported conclusions","A guide to preserving context","What responsible practice looks like",
 "How to organize a case file","A guide to clear communication","How to evaluate uncertainty",
 "A guide to practical safeguards","What to discuss in a consultation","How to build a defensible timeline"
]
for cat, cfg in extra_series.items():
    topics = cfg["topics"]
    for i in range(cfg["count"]):
        n += 1
        topic = topics[i % len(topics)]
        angle = extra_angles[(i // len(topics)) % len(extra_angles)]
        cycle = i // (len(topics) * len(extra_angles))
        base_title = clean_title(f"{topic.title()} — {cat}" + (f" (Part {cycle + 2})" if cycle else ""))
        title = f"{angle}: {base_title}" + (f" · {cat}" if cat == "Security News" else "")
        sl = slug(base_title + " " + str(n))
        d = blog / sl
        d.mkdir(parents=True, exist_ok=True)
        article_html = page(title, cat, topic, sl, n, include_service_guidance=True, category_index=i+1)
        d.joinpath("index.html").write_text(article_html, encoding="utf-8")
        description_match = re.search(r'<meta name="description" content="([^"]*)"', article_html)
        article_description = html.unescape(description_match.group(1)) if description_match else ""
        items.append({
          "title": title, "category": cat, "topic": topic, "slug": sl, "url": sl + "/",
          "description": article_description
        })

(blog/"articles.json").write_text(json.dumps(items,ensure_ascii=False),encoding="utf-8")
options='<option value="Services">Services</option>'+"".join('<option>'+e(c)+'</option>' for c in list(cats) + list(extra_series))
(blog/"index.html").write_text("""<!doctype html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>Blog | Zenith Hackers</title><meta name="description" content="Browse our guides on ethical hacking, investigations, news, asset tracing, crypto and privacy."><meta name="robots" content="index,follow"><link rel="canonical" href="https://samuel2samwell-dot.github.io/How-to-hire-a-hackers-/blog/"><style>body{margin:0;background:#0b1220;color:#e9eef8;font:16px/1.6 system-ui}header,main,footer{max-width:1100px;margin:auto;padding:24px}a{color:#63e6be}h1{font-size:clamp(2.5rem,6vw,4rem)}input,select,button{padding:12px;border-radius:9px;border:1px solid #35445c;background:#111b2e;color:white}.controls{display:flex;gap:10px;flex-wrap:wrap}.controls input{flex:1;min-width:220px}#results{display:grid;grid-template-columns:repeat(auto-fit,minmax(260px,1fr));gap:16px;margin:26px 0}.card{padding:20px;background:#111b2e;border:1px solid #26334a;border-radius:14px}.pager{display:flex;gap:12px;justify-content:center}footer{color:#aab7ca}</style></head><body><header><a href="../" aria-label="Return to Zenith Hackers homepage">← Zenith Hackers home</a><h1>Insights & Guides</h1><p>Educational articles across fifteen categories.</p></header><main><div class="controls"><input id="q" type="search" placeholder="Search articles"><select id="cat"><option value="">All categories</option>"""+options+"""</select></div><p id="count"></p><div id="results"></div><div class="pager"><button id="prev">Previous</button><span id="page"></span><button id="next">Next</button></div></main><footer>Educational information only. Contact <a href="mailto:support@zenithhackers.com">Zenith Hackers</a>. Never share passwords or crypto recovery phrases.</footer><script src="blog.js"></script></body></html>""",encoding="utf-8")
(blog/"blog.js").write_text("""(async function(){const data=await fetch('articles.json').then(r=>r.json());const q=document.querySelector('#q'),cat=document.querySelector('#cat'),res=document.querySelector('#results'),count=document.querySelector('#count'),label=document.querySelector('#page'),prev=document.querySelector('#prev'),next=document.querySelector('#next');const params=new URLSearchParams(window.location.search);const requestedCategory=params.get('category');if(requestedCategory&&Array.from(cat.options).some(o=>o.value===requestedCategory))cat.value=requestedCategory;let page=1;function render(){const term=q.value.trim().toLowerCase(),arr=data.filter(a=>(!cat.value||(cat.value==='Services'?['Hire a Hacker','Private Investigator','Asset Tracing','Crypto Investigations','Ethical Hacking','Private Investigation','Cybersecurity','Blockchain Intelligence'].includes(a.category):a.category===cat.value))&&(!term||(a.title+' '+a.category+' '+a.topic+' '+a.description).toLowerCase().includes(term))),pages=Math.max(1,Math.ceil(arr.length/18));page=Math.min(page,pages);res.innerHTML=arr.slice((page-1)*18,page*18).map(a=>'<article class="card"><small>'+a.category+'</small><h2><a href="'+a.url+'">'+a.title+'</a></h2><p>'+a.description+'</p><a href="'+a.url+'">Read guide →</a></article>').join('')||'<p>No matching articles.</p>';count.textContent=arr.length+' articles found';label.textContent='Page '+page+' of '+pages;prev.disabled=page<=1;next.disabled=page>=pages}q.addEventListener('input',()=>{page=1;render()});cat.addEventListener('change',()=>{page=1;render()});prev.onclick=()=>{page--;render();scrollTo(0,0)};next.onclick=()=>{page++;render();scrollTo(0,0)};render()})().catch(()=>document.querySelector('#results').textContent='Articles temporarily unavailable. Reload the page.')""",encoding="utf-8")
urls=[base+"/",base+"/blog/"]+[base+"/blog/"+a["slug"]+"/" for a in items]
# Publish standards-compliant sitemap files in chunks, plus a real sitemap index.
if args.skip_sitemaps:
    print("Generated", len(items), "articles; sitemap files were left untouched.")
else:
    # Keeping each child sitemap small makes fetch and processing more reliable.
    sitemap_dir = Path(".")
    chunk_size = 1000
    sitemap_files = []
    for start in range(0, len(urls), chunk_size):
        part = urls[start:start + chunk_size]
        filename = "sitemap-"+str(start // chunk_size + 1)+".xml"
        child_xml = '<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n'+"\n".join("  <url><loc>"+html.escape(u)+"</loc></url>" for u in part)+"\n</urlset>\n"
        (sitemap_dir / filename).write_text(child_xml, encoding="utf-8")
        sitemap_files.append(filename)
    index_xml = '<?xml version="1.0" encoding="UTF-8"?>\n<sitemapindex xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n'+"\n".join("  <sitemap><loc>"+base+"/"+name+"</loc></sitemap>" for name in sitemap_files)+"\n</sitemapindex>\n"
    Path("sitemap.xml").write_text(index_xml, encoding="utf-8")
    # Keep the previously submitted alias valid, but make it a real sitemap index too.
    Path("sitemap-index.xml").write_text(index_xml, encoding="utf-8")
    # Plain-text sitemap fallback: one canonical URL per line, supported by Google.
    Path("sitemap.txt").write_text("\n".join(urls) + "\n", encoding="utf-8")
    Path("robots.txt").write_text("User-agent: *\nAllow: /\nDisallow: /supabase/\nSitemap: "+base+"/sitemap.xml\n", encoding="utf-8")
if not args.skip_sitemaps:
    print("Generated", len(items), "articles in", len(cats), "categories and", len(sitemap_files), "child sitemaps.")

