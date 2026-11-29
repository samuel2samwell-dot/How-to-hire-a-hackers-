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

def private_investigator_page(title, topic, article_slug, n, article_number=None):
 local_n = n - 2000
 topic_list = extra_series["Private Investigator"]["topics"]
 topic_index = (local_n - 1) % len(topic_list)
 angle_index = ((local_n - 1) // len(topic_list)) % len(extra_angles)
 cycle = (local_n - 1) // (len(topic_list) * len(extra_angles))
 angle = extra_angles[angle_index]
 question, records, checks, risks, deliverable, scenario = topic_profile(topic, "Private Investigator", local_n)
 lenses = [
  "Start with the client's precise factual question and write down what would count as a reliable answer before collecting any material.",
  "Separate a person's identity from a profile, username or business name; a matching label is a lead, not proof that two records concern the same person.",
  "Build the chronology from original timestamps and retain the source time zone, because a sequence can change when platforms display dates differently.",
  "Treat public-record research as jurisdiction-specific: identify the registry, record type, filing date and legal meaning before drawing a conclusion.",
  "Preserve the original context of digital material, including the page address, collection date and surrounding conversation where lawfully available.",
  "Use corroboration deliberately: seek an independent source that could disprove the working theory, not only sources that appear to support it.",
  "Keep the scope proportionate to the client's legitimate purpose and exclude unrelated personal details even when they are publicly visible.",
  "Distinguish direct observation, a source's own claim and the investigator's interpretation in every note and report.",
  "Check whether a record is current, superseded, corrected or associated with a similarly named person or organization.",
  "Record unsuccessful searches and unavailable records so that absence of evidence is not incorrectly described as evidence of absence.",
  "Use a source register that another reviewer can follow without needing access to the investigator's private notes or accounts.",
  "Explain confidence in plain language and state what additional lawful evidence would raise or lower that confidence.",
  "Avoid contacting a subject or third party where doing so could create a safety risk, compromise a lawful process or disclose confidential information.",
  "Verify that a proposed research method does not require impersonation, unauthorized account access, covert tracking or bypassing technical controls.",
  "When a client supplies screenshots, ask for the original file or export where possible and note what the screenshot cannot establish.",
  "Check the provenance of third-party databases and explain their update frequency, coverage limits and possible matching errors.",
  "For cross-border questions, identify which jurisdiction holds the relevant record and refer legal interpretation to qualified local counsel.",
  "Use neutral language in working notes; avoid turning suspicion, association or an unverified allegation into a statement of fact.",
  "Keep sensitive working material access-limited, encrypted where appropriate and retained only for the agreed period.",
  "Before accepting an assignment, confirm the lawful purpose, authority to instruct, scope, deliverables, fees and stop conditions.",
  "If two credible sources conflict, preserve both, compare their dates and definitions, and describe the discrepancy without forcing a conclusion.",
  "Do not infer someone's location, relationships, health, beliefs or private activities from weak digital signals or unrelated public data.",
  "Separate a lead that may justify further lawful inquiry from a finding that is sufficiently corroborated to include in a final report.",
  "Use a documented handoff when a matter requires a lawyer, licensed investigator, forensic examiner or law-enforcement channel.",
  "Review every proposed conclusion against the actual source material and remove claims that depend on an unsupported assumption.",
  "Give the client a clear account of what was searched, what was not searched and why particular information was excluded.",
  "Plan the end of the assignment at the beginning: define secure delivery, access removal, retention and verified deletion of working copies.",
  "Make the report useful to a decision-maker by connecting each verified fact to the original question while preserving uncertainty and context.",
  "Before closing the file, conduct a relevance review: remove unrelated details, confirm every citation and state the limits of any unresolved question."
 ]
 lens = lenses[angle_index]
 cycle_note = f" This is installment {cycle + 1} in the subject series; it uses a separate case lens and should be read on its own rather than as a finding about any real person." if cycle else ""
 description = f"{topic.title()} — {angle.lower()}: a focused private-investigation guide covering lawful scope, source selection, verification, privacy limits and reporting."
 if cycle:
  description += f" Installment {cycle + 1} examines a different case-planning lens."
 headings = [
  f"{topic.title()}: define the question and the boundary",
  f"{angle}: select records that can answer the question" + (f" · series installment {cycle + 1}" if cycle else ""),
  f"{topic.title()}: test identity, date and source reliability",
  f"{angle}: protect privacy and manage uncertainty" + (f" · series installment {cycle + 1}" if cycle else ""),
  f"{topic.title()}: apply the method to a case file",
  f"{angle}: prepare a report that can be checked" + (f" · series installment {cycle + 1}" if cycle else "")
 ]
 paragraphs = [
  f"For {topic}, begin by translating the client's concern into a narrow, answerable question. {question.capitalize()}. The {angle.lower()} perspective is useful here because it makes the purpose, relevant time period and decision that follows explicit. {lens}",
  f"The source plan for {topic} may include {records}. For each item, record who issued it, where it was obtained, its date and any restriction on use. Under a {angle.lower()} approach, prioritize sources that directly address the question and explain why secondary summaries are included. {lens}",
  f"Verification should be repeatable: {checks}. Compare identifiers and dates before treating two records as connected. For {topic}, note whether the material is first-hand, independently corroborated or merely a lead; the {angle.lower()} lens should make that distinction visible to the next reviewer. {lens}",
  f"Important limits for {topic} include {risks}. A responsible investigator does not fill gaps with inference, use intrusive methods to obtain restricted information or collect irrelevant personal details. The {angle.lower()} approach requires recording uncertainty and the reason a source was not pursued. {lens}",
  f"{scenario} Applied to {topic}, this example shows why a case note should identify the question, the original source, the observation, the date and the remaining uncertainty. The {angle.lower()} lens adds a separate check: explain what evidence could contradict the current interpretation before it is accepted. {lens}",
  f"A useful report on {topic} should provide {deliverable}. Organize it so a client can trace each material statement to its source, distinguish fact from interpretation and see what remains unresolved. For this {angle.lower()} edition, include a short methodology note, excluded material and proportionate next steps. {lens}"
 ]
 if cycle:
  # The repeat edition adds topic-specific case analysis rather than a cosmetic part number.
  edition_cases = ["Trace a disputed profile by preserving its exact public URL and collection date, then compare relevant statements with an independent organizational source. Treat a matching display name as an unresolved lead rather than proof of identity.","Resolve conflicting registry extracts by checking filing numbers, effective dates and correction notices. Report historical appointments separately from current status so the chronology does not imply present control.","Separate account ownership, public association and verified legal identity into three distinct questions. Compare only relevant public disclosures and exclude unrelated personal information from the findings.","Reconstruct a cross-platform timeline using original exports and source time zones. Preserve both displayed and normalized timestamps, including daylight-saving adjustments, instead of forcing an artificial sequence.","Trace a repeated allegation to its earliest accessible publication and inspect its cited primary evidence. Multiple websites repeating one source do not amount to independent corroboration.","Assess supplied screenshots against original exports where lawfully available. Record missing context and avoid claiming that an image alone proves authorship, completeness or the surrounding conversation.","Disambiguate similarly named companies using registration numbers, jurisdiction, filing dates and address history. Keep near-matches in an excluded-leads note rather than combining their records.","Build a neutral statement matrix for a payment dispute, recording each account, date, communication channel and corroborating document. Describe contradictions without inferring intent from inconsistency alone.","Audit every material report sentence against its source register. Remove unsupported conclusions and label observations, interpretations and unresolved questions separately.","Distinguish public-record entries for people with similar names using only relevant, lawful identifiers. Exclude records that cannot be confidently attributed instead of assembling a misleading composite profile.","Test a commercial database against a sample of originating public records and document its coverage and update cycle. Use the vendor's index to locate sources, not as the final authority.","Prepare an evidence handoff for a receiving professional by agreeing the questions, source references and file format in advance. Refer legal conclusions and specialist interpretations to qualified advisers.","Preserve successive versions of a changing public profile with separate collection dates. Do not infer who changed the page or why without platform records that establish that fact.","Check a questionable scanned document through the issuing body's verification process and seek a certified copy where available. Describe visible anomalies without treating appearance alone as proof of forgery.","Document the exact databases, jurisdictions and date ranges searched when a record is not found. State that it was not located in the sources searched, not that the event never occurred.","Confirm the instructing party's authority, legitimate purpose and intended use before collecting information. Pause or decline the assignment if authority remains unclear.","Narrow an overbroad background request to the specific business or safety question. Exclude unrelated family, lifestyle and sensitive details and document why they are disproportionate.","Map citation dependencies when two documents appear to corroborate one another. If both rely on the same press release, count the origin once and seek an independent record.","Investigate clock discrepancies by recording device time, server time, offset and available synchronization details. Preserve original values and explain plausible causes without selecting an unsupported one.","For a cross-border matter, identify each jurisdiction's registry, record type and access rules. Separate factual extracts from legal-effect questions referred to qualified local counsel.","Authenticate an anonymous post before relying on it by examining provenance and seeking independent corroboration. If it cannot be verified, retain it only as an unconfirmed lead.","Reject offers to obtain restricted account data through informal access or credential sharing. Direct the client to lawful platform, regulatory or legal processes instead.","Pause collection when the client changes the assignment question and document the revised purpose. Obtain written scope approval before gathering new data categories or continuing under altered instructions.","Record a source correction published after the research date and identify which statements it affects. Distinguish information available at the time from later corrections.","Prepare role-appropriate report copies for different recipients, removing unnecessary personal information from each. Record distribution, access expectations and retention responsibilities.","Close a case by inventorying approved storage locations, removing unnecessary collaborator access and applying documented retention instructions. Record verified deletion or the lawful reason material remains preserved."]
  edition_case = edition_cases[topic_index]
  paragraphs = [p + " Case-file analysis: " + edition_case + cycle_note for p in paragraphs]
 body = '<p class="article-intro">'+e(f"This guide examines {topic} through the lens of {angle.lower()}. It addresses a distinct investigative planning question, explains which sources can help answer it and sets out how to document limits without overstating what the evidence proves." + cycle_note)+'</p>'
 body += "".join("<h2>"+e(h)+"</h2><p>"+e(p)+"</p>" for h,p in zip(headings,paragraphs))
 canonical = base + "/blog/" + article_slug + "/"
 schema = json.dumps({"@context":"https://schema.org","@type":"Article","headline":title,"description":description,"author":{"@type":"Organization","name":"Zenith Hackers"},"mainEntityOfPage":canonical},ensure_ascii=False)
 return """<!doctype html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>"""+e(title)+""" | Zenith Hackers</title><meta name="description" content=\""""+e(description)+"""\"><meta name="robots" content="index,follow"><link rel="canonical" href=\""""+canonical+"""\"><script type="application/ld+json">"""+schema+"""</script><style>body{margin:0;background:#0b1220;color:#e9eef8;font:17px/1.75 system-ui}header,main,footer{max-width:850px;margin:auto;padding:24px}a{color:#63e6be}header{border-bottom:1px solid #26334a}h1{font-size:clamp(2rem,5vw,3.3rem);line-height:1.15}h2{margin-top:2em;color:#a7f3d0}article{background:#111b2e;border:1px solid #26334a;border-radius:18px;padding:clamp(20px,4vw,42px)}.cta{background:#142c35;border:1px solid #2c7467;border-radius:14px;padding:22px;margin-top:28px}</style></head><body><header><a href="../../">ZENITH HACKERS · INTELLIGENCE</a><p><a href="../../">Home</a> / <a href="../../blog/">Blog</a> / Private Investigator</p></header><main><article><p><strong>Private Investigator</strong> · Article """+str(article_number if article_number is not None else local_n)+"""</p><h1>"""+e(title)+"""</h1><p>"""+e(description)+"""</p>"""+body+"""<div class="cta"><h2>Need help with a lawful investigation?</h2><p>Discuss the lawful purpose, scope, privacy boundaries and reporting requirements before any work begins. Never send passwords, recovery codes or private account credentials.</p><p><a href="../../#contact">Request a consultation</a> · <a href="mailto:support@zenithhackers.com">support@zenithhackers.com</a></p></div></article><section class="public-comments"><h2>Public comments &amp; reviews</h2><p>Comments are public. Sign in with GitHub if prompted; please never post passwords, recovery codes or private account credentials.</p><script src="https://utteranc.es/client.js" repo="samuel2samwell-dot/How-to-hire-a-hackers-" issue-term="pathname" label="public-feedback" theme="github-dark" crossorigin="anonymous" async></script></section></main><footer><a href="../../#contact">Contact</a> · <a href="../../blog/">All articles</a> · Educational information only.</footer></body></html>"""


def distinct_category_page(title, cat, topic, article_slug, category_index, include_service_guidance=False, article_number=None):
 topic_list = extra_series[cat]["topics"] if include_service_guidance else cats[cat]
 angle_list = extra_angles if include_service_guidance else angles
 angle_index = ((category_index - 1) // len(topic_list)) % len(angle_list)
 cycle = (category_index - 1) // (len(topic_list) * len(angle_list))
 angle = angle_list[angle_index]
 question, records, checks, risks, deliverable, scenario = topic_profile(topic, cat, category_index)
 lens = f"For this {angle.lower()} treatment of {topic}, keep the assignment's purpose, source date, verification method and unresolved questions visible to the reader."
 cycle_note = f" Edition {cycle + 1} addresses a separate case-planning perspective." if cycle else ""
 description = f"{topic.title()} in {cat.lower()}: {angle.lower()} with relevant source records, verification steps, privacy boundaries and reporting limits.{cycle_note}"
 headings = [
  f"{cat}: frame the {topic} question",
  f"{topic.title()}: choose relevant records for {angle.lower()}",
  f"{cat}: verify dates, identifiers and source context",
  f"{topic.title()}: recognize limitations and uncertainty",
  f"{cat}: apply the method to a realistic decision",
  f"{topic.title()}: document findings and next steps"
 ]
 if cycle:
  headings = [h + f" · edition {cycle + 1}" for h in headings]
 paragraphs = [
  f"In {cat.lower()}, a review of {topic} should begin with a specific decision rather than an open-ended search. {question.capitalize()}. The {angle.lower()} approach defines what is in scope, which period matters and who is authorized to use the result. {lens}{cycle_note}",
  f"Within {cat}, relevant material for {topic} can include {records}. Record the issuing source, retrieval date, reference identifier and any access restriction. Prefer primary records, and explain why a secondary source is needed when an original record is unavailable. {lens}{cycle_note}",
  f"Within {cat}, a repeatable verification process for {topic} should {checks}. Compare dates, identifiers and definitions before linking records. State whether each point is directly observed, independently corroborated or still only a lead. {lens}{cycle_note}",
  f"The limits of a {cat.lower()} review of {topic} include {risks}. Avoid treating a database match, automated label or incomplete record as a proven conclusion. If a lawful source is unavailable, record the gap instead of trying to bypass a restriction. {lens}{cycle_note}",
  f"{scenario} In a {angle.lower()} review of {topic}, document the original question, the record examined, the observation and the alternative explanations considered. This makes it possible for another reviewer to understand both the finding and the uncertainty. {lens}{cycle_note}",
  f"Within {cat}, a useful deliverable for {topic} should provide {deliverable}. Separate verified observations from interpretation, identify the material not reviewed and assign proportionate next steps to an accountable owner. {lens}{cycle_note}"
 ]
 if include_service_guidance:
  service_notes = {
   "Hire a Hacker":"Confirm written authorization, named targets, permitted techniques, test windows and stop conditions before any security testing. Never test systems outside the approved scope.",
   "Asset Tracing":"Distinguish an asset lead, a registered association and evidence of current ownership or control. Jurisdiction-specific legal conclusions require qualified local counsel.",
   "Crypto Investigations":"Public ledger data can show visible transaction movements, but it does not by itself identify the person controlling an address or guarantee asset recovery.",
   "News":"Use dated primary announcements, identify the affected versions or organizations and distinguish confirmed facts from preliminary reporting.",
   "Private Investigator":"Confirm lawful purpose, scope, privacy boundaries, source restrictions and retention requirements before investigative work begins."
  }
  note = service_notes.get(cat, "Use proportionate methods, preserve source context and refer specialist legal or technical questions to an appropriately qualified professional.")
  paragraphs.append(f"Category-specific safeguard for {topic}: {note} For this {angle.lower()} edition, connect that safeguard to the exact question, records and limits described above. {lens}{cycle_note}")
  headings.append(f"{cat}: apply a subject-specific safeguard")
 body = '<p class="article-intro">'+e(f"This {cat.lower()} guide examines {topic} from the perspective of {angle.lower()}. It explains the decision to be made, the records that can support it, the checks needed to test the material and the limits that should appear in a responsible report.{cycle_note}")+'</p>'
 body += "".join("<h2>"+e(h)+"</h2><p>"+e(p)+"</p>" for h,p in zip(headings,paragraphs))
 canonical = base + "/blog/" + article_slug + "/"
 schema = json.dumps({"@context":"https://schema.org","@type":"Article","headline":title,"description":description,"author":{"@type":"Organization","name":"Zenith Hackers"},"mainEntityOfPage":canonical},ensure_ascii=False)
 return """<!doctype html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>"""+e(title)+""" | Zenith Hackers</title><meta name="description" content=\""""+e(description)+"""\"><meta name="robots" content="index,follow"><link rel="canonical" href=\""""+canonical+"""\"><script type="application/ld+json">"""+schema+"""</script><style>body{margin:0;background:#0b1220;color:#e9eef8;font:17px/1.75 system-ui}header,main,footer{max-width:850px;margin:auto;padding:24px}a{color:#63e6be}header{border-bottom:1px solid #26334a}h1{font-size:clamp(2rem,5vw,3.3rem);line-height:1.15}h2{margin-top:2em;color:#a7f3d0}article{background:#111b2e;border:1px solid #26334a;border-radius:18px;padding:clamp(20px,4vw,42px)}.cta{background:#142c35;border:1px solid #2c7467;border-radius:14px;padding:22px;margin-top:28px}</style></head><body><header><a href="../../">ZENITH HACKERS · INTELLIGENCE</a><p><a href="../../">Home</a> / <a href="../../blog/">Blog</a> / """+e(cat)+"""</p></header><main><article><p><strong>"""+e(cat)+"""</strong> · Article """+str(article_number if article_number is not None else category_index)+"""</p><h1>"""+e(title)+"""</h1><p>"""+e(description)+"""</p>"""+body+"""<div class="cta"><h2>Need help with a lawful, authorized engagement?</h2><p>Discuss the purpose, scope, privacy boundaries and reporting requirements before any work begins. Never send passwords, recovery codes, seed phrases or private account credentials.</p><p><a href="../../#contact">Request a consultation</a> · <a href="mailto:support@zenithhackers.com">support@zenithhackers.com</a></p></div></article><section class="public-comments"><h2>Public comments &amp; reviews</h2><p>Comments are public. Sign in with GitHub if prompted; never post passwords, recovery codes, seed phrases or private account credentials.</p><script src="https://utteranc.es/client.js" repo="samuel2samwell-dot/How-to-hire-a-hackers-" issue-term="pathname" label="public-feedback" theme="github-dark" crossorigin="anonymous" async></script></section></main><footer><a href="../../#contact">Contact</a> · <a href="../../blog/">All articles</a> · Educational information only.</footer></body></html>"""


def page(title,cat,topic,article_slug,n,include_service_guidance=False,category_index=None):
 category_index = category_index if category_index is not None else n
 if cat == "Private Investigator":
  return private_investigator_page(title, topic, article_slug, category_index, n)
 return distinct_category_page(title, cat, topic, article_slug, category_index, include_service_guidance, n)
 question,records,checks,risks,deliverable,scenario=topic_profile(topic,cat,n)
 angle=angles[(n-1)%len(angles)]
 sections=[
  ("The question this topic should answer",f"For {topic}, first decide {question}. The answer should be tied to a defined purpose, a relevant time period and a named decision-maker. Avoid expanding the review simply because additional information is easy to find."),
  ("Sources and records to examine",f"Depending on the assignment, useful material can include {records}. Record the issuing organization, retrieval date, reference number and any access restrictions. Prefer original records over copied summaries, and collect only what is relevant to the stated purpose."),
  ("How to verify the material",f"A sound check for {topic} should {checks}. Record the method and the result so another reviewer can repeat the check. Where the source is incomplete, say so rather than filling the gap with an assumption."),
  ("Limitations and common errors",f"One important limitation is that {risks}. Also check for stale records, inconsistent dates, lookalike identifiers and missing context. A lead, indicator or automated score should not be presented as a proven fact without corroboration."),
  ("A practical worked situation",f"{scenario} In this topic area, write down the question, the source examined, the observation and the confidence level separately. This creates a useful record without overstating what the material establishes."),
  ("What a useful report should contain",f"A report about {topic} should provide {deliverable}. It should separate verified observations from interpretation, identify the sources used, state what was not checked and give proportionate next steps. Avoid promises of a particular result.")
 ]
 # Rotate the order of the middle sections to make the reading structure follow the subject's angle.
 if n%3==1: sections[1],sections[2]=sections[2],sections[1]
 if n%3==2: sections[3],sections[4]=sections[4],sections[3]
 body='<p class="article-intro">'+e(f"This {cat} article focuses on {topic}. It is written as {angle.lower()} and explains the specific questions, records and checks that matter for this subject.")+'</p>'
 body+="".join("<h2>"+e(h)+"</h2><p>"+e(p)+"</p>" for h,p in sections)
 service_notes={
  "Hire a Hacker":"For an authorized testing engagement, agree the targets, permitted techniques, test window, emergency contact and reporting route in writing before any activity begins. Stop if a system appears outside scope.",
  "Private Investigator":"For investigative work, agree the lawful purpose, sources, privacy boundaries, deliverables and retention period. A public-source lead should be independently corroborated before it is relied upon.",
  "News":"For developing stories, use dated primary announcements and distinguish confirmed facts from preliminary reports. Update the analysis when the original source changes or new evidence becomes available.",
  "Asset Tracing":"Asset research should distinguish a record showing an association from evidence of current ownership or control. Jurisdiction-specific conclusions should be reviewed by qualified counsel.",
  "Crypto Investigations":"Public blockchain analysis can describe visible transaction flows but cannot, by itself, identify the person controlling an address or guarantee recovery. Preserve transaction identifiers and report suspected fraud to relevant platforms and authorities."
 }
 if include_service_guidance:
  body+="<h2>Category-specific considerations</h2><p>"+e(service_notes.get(cat,"Choose a lawful method, document permission and source limitations, and obtain qualified professional advice where the issue requires it."))+"</p>"
 canonical=base+"/blog/"+article_slug+"/"
 schema=json.dumps({"@context":"https://schema.org","@type":"Article","headline":title,"description":f"{topic.title()} in {cat.lower()}: {angle.lower()} with subject-specific sources, checks and limitations.","author":{"@type":"Organization","name":"Zenith Hackers"},"mainEntityOfPage":canonical},ensure_ascii=False)
 description=f"{topic.title()} in {cat.lower()}: {angle.lower()} with subject-specific sources, checks and limitations."
 return """<!doctype html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>"""+e(title)+""" | Zenith Hackers</title><meta name="description" content=\""""+e(description)+"""\"><meta name="robots" content="index,follow"><link rel="canonical" href=\""""+canonical+"""\"><script type="application/ld+json">"""+schema+"""</script><style>body{margin:0;background:#0b1220;color:#e9eef8;font:17px/1.75 system-ui}header,main,footer{max-width:850px;margin:auto;padding:24px}a{color:#63e6be}header{border-bottom:1px solid #26334a}h1{font-size:clamp(2rem,5vw,3.3rem);line-height:1.15}h2{margin-top:2em;color:#a7f3d0}article{background:#111b2e;border:1px solid #26334a;border-radius:18px;padding:clamp(20px,4vw,42px)}.cta{background:#142c35;border:1px solid #2c7467;border-radius:14px;padding:22px;margin-top:28px}</style></head><body><header><a href="../../">ZENITH HACKERS · INTELLIGENCE</a><p><a href="../../">Home</a> / <a href="../../blog/">Blog</a> / """+e(cat)+"""</p></header><main><article><p><strong>"""+e(cat)+"""</strong> · Guide """+str(n)+"""</p><h1>"""+e(title)+"""</h1><p>"""+e(description)+"""</p>"""+body+"""<div class="cta"><h2>Need help with a lawful investigation?</h2><p>Contact Zenith Hackers to discuss lawful research and authorized security work. Never send passwords, seed phrases, private keys or one-time codes.</p><p><a href="../../#contact">Request a consultation</a> · <a href="mailto:support@zenithhackers.com">support@zenithhackers.com</a></p></div></article><section class="public-comments"><h2>Public comments &amp; reviews</h2><p>Comments are public. Sign in with GitHub if prompted; please never post passwords, seed phrases or private keys.</p><script src="https://utteranc.es/client.js" repo="samuel2samwell-dot/How-to-hire-a-hackers-" issue-term="pathname" label="public-feedback" theme="github-dark" crossorigin="anonymous" async></script></section></main><footer><a href="../../#contact">Contact</a> · <a href="../../blog/">All articles</a> · Educational information only.</footer></body></html>"""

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

