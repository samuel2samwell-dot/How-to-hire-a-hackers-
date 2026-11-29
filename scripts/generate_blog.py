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
    focus = focuses[(topic_index * 7 + angle_index * 3 + cycle * 5) % len(focuses)]
    case_notes = cycle_case_notes(cat, topic_index, cycle, angle_index)
    # Private Investigator articles use a case-specific editorial record rather than
    # cycling the short generic notes used by the original generator.
    if cat == "Private Investigator":
        pi_case_records = [
            [
                "The assignment begins with two people who share a common name; the working question is whether the dated business record and the public profile refer to the same individual.",
                "Collect the registry extract, the profile's original URL, the stated organization name and the dates each source was accessed; do not collect unrelated family or location details.",
                "Compare stable identifiers such as a company number and filing date before considering descriptive similarities; record every mismatch instead of treating a partial match as confirmation.",
                "A matching name can be coincidental, while a profile may be stale; the report must distinguish an identity lead from a verified identity finding.",
                "The case file should show the exact claim checked, the primary record supporting or contradicting it, the comparison date and the reason any candidate match was excluded.",
                "The client receives a narrow conclusion about the business affiliation, with unresolved identity questions listed separately from facts established by the registry."
            ],
            [
                "The central issue is a disputed sequence of online statements: the investigator must establish what was publicly visible at a particular date, not infer who controlled the account.",
                "Preserve the page address, capture date, visible publication date, surrounding context and any available platform export; keep an untouched original alongside working copies.",
                "Compare the captured material with an independent archived or issuer-controlled source and note differences in edits, reposts and time-zone display.",
                "A screenshot can omit replies or edits, and a display name does not establish authorship; conclusions must remain limited to the material actually authenticated.",
                "Prepare a chronology that links each statement to its source, capture method, time reference and corroboration status, with missing context flagged for review.",
                "The resulting report describes the sequence of public statements and explicitly avoids attributing account control without reliable independent evidence."
            ],
            [
                "This review concerns a company affiliation that appears in a commercial database but is absent from the official register currently available to the client.",
                "Obtain the database's record identifier and update date, then retrieve the relevant official filing history and any available correction notices from the registry.",
                "Trace each database assertion to its stated source; compare entity numbers, filing status and effective dates rather than relying on similar company names.",
                "Commercial datasets can lag behind official corrections or merge records from different entities, so absence from one current search is not proof that an earlier relationship never existed.",
                "Document the database version, the official extracts checked, the date range covered and the exact point on which the two sources disagree.",
                "The report classifies the affiliation as confirmed, historical, contradicted or unresolved and explains the source basis for that classification."
            ],
            [
                "A client has supplied message timestamps from devices configured in different time zones; the task is to build a defensible event order without altering the originals.",
                "Retain the native exports, device time-zone settings where lawfully available, sender and recipient fields, and the export method used for each file.",
                "Normalize displayed times to a stated reference zone while preserving original values; compare overlapping events and identify daylight-saving transitions.",
                "A converted timestamp can create false precision if the device clock was wrong or the export omitted metadata; report uncertainty rather than inventing an exact sequence.",
                "The chronology should contain original time, normalized time, source file, conversion assumption and confidence note for every material event.",
                "The client receives an event sequence with explicit clock limitations and a list of records that could resolve any remaining timing conflict."
            ],
            [
                "The investigation tests whether a document supplied by a client matches a filing issued by a public authority; it does not attempt to determine authorship from appearance alone.",
                "Record the document's reference number, issuing body, date, version and the official channel through which an authentic copy can be checked.",
                "Verify the reference against the issuing body's record or formal confirmation process and compare all pages, annexes and later amendments.",
                "A convincing layout, logo or scanned signature is not proof of authenticity; missing pages and superseded versions can materially change the meaning.",
                "Create a comparison schedule that identifies matching fields, discrepancies, missing attachments and the precise official verification route used.",
                "The finding states whether the document corresponds to an identifiable official record and reserves any legal interpretation for qualified counsel."
            ],
            [
                "A research request spans two jurisdictions with different public-record access rules; the first task is to define what can lawfully be checked in each location.",
                "List the relevant official registers, access conditions, language requirements, record dates and any formal request procedure before collecting source material.",
                "Check each jurisdiction's own entity identifiers and filing terminology; do not assume that similarly named records have equivalent legal effect.",
                "A missing online result may reflect access restrictions, indexing delay or a different filing system rather than the absence of an underlying record.",
                "The source register should identify the jurisdiction, authority, search terms, date, access limitation and whether a formal request remains outstanding.",
                "The report separates verified cross-border facts from unavailable records and sets out which questions require local professional advice."
            ],
            [
                "The client wants to know whether two reports independently support the same allegation; the review focuses on source independence rather than the number of publications.",
                "Collect the publication URLs, dates, named sources, quoted passages and any links or references each report uses to support its claims.",
                "Trace citations backwards to the earliest identifiable source and compare wording to detect copied summaries, syndicated material or common press releases.",
                "Several publications repeating one original assertion do not constitute several independent confirmations; unattributed sourcing further limits confidence.",
                "Prepare a source-lineage diagram showing original statements, derivative reporting and genuinely separate corroboration, with gaps clearly marked.",
                "The conclusion explains how many independent source paths exist and which assertions remain dependent on a single origin."
            ],
            [
                "A client requests a background check but has not explained the decision it will inform; the investigator must narrow the purpose before gathering personal information.",
                "Document the legitimate purpose, subject-matter boundaries, intended recipient, relevant period and any consent or other lawful basis required for the proposed checks.",
                "Assess each proposed source against the stated question and exclude sensitive or unrelated information that would not change the decision.",
                "Public accessibility alone does not make collection proportionate, and an expansive search can create misleading associations or unnecessary privacy exposure.",
                "Keep a scope log that records each source category included or excluded and the reason it is relevant to the defined purpose.",
                "The deliverable contains only findings necessary for the stated decision, plus a record of scope limits and excluded material."
            ],
            [
                "A source page has been removed since the client first viewed it; the investigation must establish what evidence of the earlier publication remains available.",
                "Preserve the client's original capture and URL, record when it was received, and identify any independent archive or publisher-controlled copy that can lawfully be accessed.",
                "Compare the retained capture with any independent copy and record differences in content, date, completeness and provenance.",
                "A later 404 response does not prove that the page never existed, while a private screenshot alone may not establish when or where it was captured.",
                "The evidence schedule should distinguish client-supplied material, independently retrieved copies and the current availability of the source.",
                "The report describes the historical publication evidence and its limits without speculating about why the page disappeared."
            ],
            [
                "The matter turns on whether a public-record entry was later corrected; the relevant question is which version was effective on the date under review.",
                "Retrieve the current entry, historical filing images if available, correction notice, filing receipt and the authority's stated effective-date rules.",
                "Build a version history that distinguishes submission date, acceptance date, effective date and the date the corrected entry became visible.",
                "A current register view may overwrite earlier details, and a correction does not necessarily mean the earlier filing was fraudulent or knowingly inaccurate.",
                "Record each version with its source reference and explain which date governs the factual question being examined.",
                "The finding identifies the entry applicable at the relevant time and avoids assigning intent unless separate evidence supports it."
            ],
            [
                "A proposed report contains a strong allegation based mainly on circumstantial timing; the review tests whether the inference is supported by independent facts.",
                "Separate the original observations, client interpretations, third-party statements and independently verified records before drafting the conclusion.",
                "For each proposed inference, identify at least one alternative explanation and ask what additional record would distinguish the alternatives.",
                "Temporal proximity alone does not establish coordination, motive or causation; a confident tone cannot compensate for a missing evidentiary link.",
                "Use a claim matrix with columns for proposition, supporting source, contrary material, alternative explanation and confidence level.",
                "The final report uses neutral language, states what is established and labels any remaining interpretation as provisional."
            ],
            [
                "The assignment is closing and working files contain duplicate exports, personal information outside scope and material subject to a retention instruction.",
                "Inventory the originals, working copies, transfer locations, recipient list, retention requirements and any documented preservation hold before disposition.",
                "Reconcile file hashes or other stable identifiers where appropriate, confirm which copy is authoritative and record approved deletion or return actions.",
                "Deleting a duplicate without checking preservation duties can damage the record, while retaining every working copy indefinitely increases exposure.",
                "Prepare a closure register showing each file class, custodian, retention basis, recipient and final disposition.",
                "The closure note confirms the authorized handling of case materials and identifies any records that must remain preserved under an applicable instruction."
            ]
        ]
        case_record = pi_case_records[(category_index - 1) % len(pi_case_records)]
        case_notes = [sentence.format(topic=topic, focus=focus) for sentence in case_record]
    if not case_notes or (len(case_notes) == 1 and "specific question" in case_notes[0]):
        case_notes = [
            scenario,
            f"For {topic}, compare the original record with its issuing source and retain the retrieval date.",
            f"For {cat}, document the method used to verify {focus} and what the available material cannot establish.",
            f"Where {topic} records conflict, preserve both versions and identify the precise unresolved difference.",
            f"A reviewer should be able to reproduce the check for {focus} without relying on an undocumented assumption.",
            f"The final record for {topic} should identify the source, date, decision relevance and remaining limitation."
        ]
    # Six subject-led sections replace the former shared prose blocks; each section has a distinct editorial job.
    paragraphs = [
        f"This article concentrates on {focus} within {topic}. Before collecting anything, answer this question: {question.capitalize()}. Define the relevant asset or person, the period under review and the decision the work is intended to support. {case_notes[0]}",
        f"The evidence set for {topic} should be selected for its ability to answer the defined question, not for volume. Relevant material may include {records}. For each item, preserve its issuer, identifier, retrieval date and access conditions. {case_notes[1]}",
        f"Verification of {focus} requires more than matching a name or accepting a summary. A defensible check should {checks}. Record the exact comparison performed, the result and whether another independent source supports it. {case_notes[2]}",
        f"The main analytical risk in {topic} is that {risks}. Treat missing information as a limitation, not as permission to infer an answer. Consider at least one plausible alternative explanation and state what evidence would distinguish it. {case_notes[3]}",
        f"Consider this subject-specific situation: {scenario} In the case record, identify the original observation, the source that supports it, the date it was obtained and the question it leaves open. {case_notes[4]}",
        f"A useful outcome for {focus} is not an unsupported conclusion but a decision-ready record. It should contain {deliverable}. Separate verified facts from interpretation, identify material not examined and make the next action proportionate to the evidence. {case_notes[5]}"
    ]
    headings = [
        architecture[0] + f": {topic} — {focus}",
        architecture[1] + f": {topic}",
        architecture[2] + f": {focus}",
        architecture[3] + f": {topic}",
        architecture[4] + f": {focus}",
        architecture[5] + f": {topic}"
    ]
    # The chosen editorial angle changes the central question and section ordering, not merely the article label.
    if angle_index % 3 == 1:
        headings[1], headings[2] = headings[2], headings[1]
        paragraphs[1], paragraphs[2] = paragraphs[2], paragraphs[1]
    elif angle_index % 3 == 2:
        headings[3], headings[4] = headings[4], headings[3]
        paragraphs[3], paragraphs[4] = paragraphs[4], paragraphs[3]
    intro = (f"This {cat.lower()} analysis examines {topic} through the specific issue of {focus}. "
             f"It explains the records that can answer the question, the checks that can challenge an initial interpretation, "
             f"and the limits that should remain visible in any resulting decision.")
    description = f"{topic.title()} and {focus} in {cat.lower()}: a subject-led analysis of evidence, verification, practical limits and reporting."
    if cycle:
        description += f" This edition examines a different {angle.lower()} perspective."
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
  d=blog/sl;d.mkdir(parents=True,exist_ok=True);(d/"index.html").write_text(page(title,cat,topic,sl,n,category_index=i+1),encoding="utf-8")
  if legacy_sl != sl:
   legacy=blog/legacy_sl;legacy.mkdir(parents=True,exist_ok=True);target="../"+sl+"/"
   (legacy/"index.html").write_text('<!doctype html><html lang="en"><head><meta charset="utf-8"><meta http-equiv="refresh" content="0;url='+target+'"><link rel="canonical" href="'+base+'/blog/'+sl+'/"><title>Article moved</title></head><body><p>This article has moved. <a href="'+target+'">Open the updated article</a>.</p><script>location.replace("'+target+'")</script></body></html>',encoding="utf-8")
  items.append({"title":title,"category":cat,"topic":topic,"slug":sl,"url":sl+"/","description":f"{topic.title()} for {cat.lower()}: {angles[(n-1) % len(angles)].lower()} with relevant records, practical checks and clear limitations." + (f" Edition {cycle + 1} uses a distinct subject lens." if cycle else "")})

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
        d.joinpath("index.html").write_text(page(title, cat, topic, sl, n, include_service_guidance=True, category_index=i+1), encoding="utf-8")
        items.append({
          "title": title, "category": cat, "topic": topic, "slug": sl, "url": sl + "/",
          "description": f"{topic.title()} for {cat.lower()}: {angle.lower()} with relevant records, practical checks and clear limitations." + (f" Edition {cycle + 1} uses a distinct subject lens." if cycle else "")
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

