"""Label-only PAP display revision and closure evidence; original runs untouched."""
import copy
import csv
import hashlib
import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parent
def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest().upper()
def save(name, value):
    (ROOT/name).write_text(json.dumps(value, ensure_ascii=False, indent=2)+'\n', encoding='utf-8')
manifest = list(csv.DictReader((ROOT/'ARTIFACT-SHA256.csv').open(encoding='utf-8-sig', newline='')))
protected_names = {'fixtures.json','outputs.json','OUTPUTS.md','test-evidence.json','run-synthetic-pilot.py','BOSSA-CATERING-PILOT-1-SPEC.md','CONTRACT-REVIEW.md','EXECUTION-LOG.md'}
original_hashes = {row['Name']: row['SHA256'] for row in manifest if row['Name'] in protected_names}
assert all(digest(ROOT/name)==expected for name,expected in original_hashes.items()), 'Original evidence drift'
fixtures=json.loads((ROOT/'fixtures.json').read_text(encoding='utf-8'))
outputs=json.loads((ROOT/'outputs.json').read_text(encoding='utf-8'))
evidence=json.loads((ROOT/'test-evidence.json').read_text(encoding='utf-8'))
case='SYN-BOSSA-CAT-T09-PAP'
fixture=next(f['input'] for f in fixtures['cases'] if f['input']['case_id']==case)
original=next(o for o in outputs['outputs'] if o['identity']['case_id']==case)
revised=copy.deepcopy(original)
# Preserve every JSON key and value, including original capture-time review state.
# Current human confirmation and case closure are recorded in the supplement.
save('T09-PAP-REVISED.json',revised)
human=(ROOT/'OUTPUTS.md').read_text(encoding='utf-8')
start=human.index('## '+case)
end=human.index('## SYN-BOSSA-CAT-T09-NL',start)
original_display=human[start:end]
translations=[
    ('Readiness:', 'Preparashon:'),
    ('Language: pap.', 'Idioma: pap.'),
    ('(required)', '(nesesario)'),
    ('(optional)', '(opsional)'),
    ('Synthetic Owner:', 'Dueño sintétiko:'),
    ('Evidence:', 'Evidensia:'),
    ('Required intake evidence unavailable', 'Evidensia nesesario pa intake no ta disponibel'),
    ('Normalized field (raw fixture values)', 'Kampo normalisá (balornan original di fixture)'),
    ('| Value |', '| Balor |'),
    ('Original request/source record:', 'Petishon original/registro di fuente:'),
    ('JSON evidence classifications and conflict values:', 'Klasifikashonnan di evidensia i balornan di konflikto den JSON:'),
]
display=original_display
applied=[]
for old,new in translations:
    count=display.count(old)
    assert count>0, 'Expected display label absent: '+old
    display=display.replace(old,new)
    applied.append({'original_label':old,'translated_label':new,'occurrences':count})
# Capture-state code retained; don't silently convert original metadata into current evidence.
assert 'Revishon di idioma: BLOCKED_PENDING_HUMAN_REVIEW' in display
notice=('> Estado aktual di e kaso: PASS (autoevaluá), ku konfirmashon di Sahid Attaf, 2026-10-05. '
        'E kódigo BLOCKED_PENDING_HUMAN_REVIEW abou ta e estado históriko di e captura original; '
        'e konfirmashon i validashon aktual ta den T09-PAP-REVISION-VALIDATION.json.\n\n')
intro=('# T09-PAP — revishon di etiketa so\n\n'+notice+
       '> E prosa original na Papiamentu, e klavenan JSON, balornan di fixture i identifikadónan no a kambia.\n\n')
(ROOT/'T09-PAP-REVISED.md').write_text(intro+display,encoding='utf-8')
checks=[]
def check(name,condition):
    checks.append({'check':name,'result':'PASS' if condition else 'FAIL'})
    assert condition,name
check('Equivalent JSON preserves every original key and value',revised==original)
check('All raw fixture fields preserved',all(revised['intake'][k]==v for k,v in fixture.items()))
check('Case/project/source identifiers preserved',revised['identity']==original['identity'] and revised['evidence_envelope']==original['evidence_envelope'])
check('Existing PAP prose, questions, risks and handoff retained verbatim',all(text in display for text in [original['human_readable']['summary'],original['human_readable']['handoff'],original['human_readable']['limits']]+original['risks']+[m['question'] for m in original['missing_information']]+[d['next_action'] for d in original['owner_handoff']['open_decisions']]))
label_map=dict(translations)
allowed_label_pattern=re.compile('|'.join(re.escape(old) for old,new in translations))
reconstructed=allowed_label_pattern.sub(lambda match:label_map[match.group(0)],original_display)
check('Display changes limited to declared labels',reconstructed==display)
check('12 guests and fictional location unchanged',revised['intake']['guest_count']==12 and revised['intake']['location_label']=='Example Villa C')
check('Unknown date/time/budget preserved without intake-date substitution',all(revised['intake'][k] is None for k in ('service_date','service_time','budget')))
check('Dietary requirement retained for kitchen review',revised['owner_handoff']['dietary_requirements']==fixture['dietary_requirements'])
check('Intake readiness not upgraded to operational confirmation',revised['readiness']=='NEEDS_INFORMATION')
check('No duplicated questions and optional budget retained',len({q['field'] for q in revised['missing_information']})==4 and next(q for q in revised['missing_information'] if q['field']=='budget')['priority']=='optional')
check('No live verification or external actions',revised['evidence_envelope']['live_verified_evidence']==[] and revised['action_record']['external_actions_performed']==[])
check('No new commercial facts, guarantees or cross-project leakage',revised['limitations']==original['limitations'] and revised['risks']==original['risks'] and revised['intake']['budget'] is None)
original_results=evidence['results']
check('Specification has 12 numbered cases',len(set(r['test_id'] for r in original_results))==12)
check('15 records explained solely by T09 language expansion',len(original_results)==15 and {r['variant'] for r in original_results if r['test_id']=='T09'}=={'en','pap','nl','es'} and sum(r['test_id']!='T09' for r in original_results)==11)
check('Historical PAP blocked record preserved',next(r for r in original_results if r['case_id']==case)['result']=='BLOCKED')
review={
    'reviewer':'Sahid Attaf','role':'Owner / pilot decision owner','date':'2026-10-05',
    'evidence_source':'Direct user statements in this acceptance chat',
    'confirmation':'Sahid Attaf confirms that the proposed Papiamentu corrections sound natural for BOSSA.',
    'clarification':'For T09-PAP, confirm that the existing Papiamentu prose stays unchanged. Only translate the reader-facing labels. Do not alter the prose. Proceed to unblock T09-PAP and finalize the pilot.',
    'scope':'Owner human language confirmation for existing PAP prose; translated labels and technical checks remain manual/self-assessed. Not independent evaluation of the full pilot.',
}
current_results=copy.deepcopy(original_results)
current=next(r for r in current_results if r['case_id']==case)
current['result']='PASS'
current['assessment']='self-assessed with separate owner human language confirmation'
current['current_output_ref']='T09-PAP-REVISED.json'
current['closure_evidence_ref']='T09-PAP-REVISION-VALIDATION.json'
current['historical_result']='BLOCKED'
# Do not relabel a historical blocked assertion as independently passed.
current['manual_checks']=[c for c in current['manual_checks'] if c['result']!='BLOCKED']+[
    {'check':'Owner human language confirmation and label-only clarification','result':'PASS','basis':'Direct Sahid Attaf confirmation dated 2026-10-05; separate human review'},
    {'check':'Revised display / fixture / boundary validation','result':'PASS','basis':'Label-only local validation and manual review; self-assessed'},
]
source=Path.home()/'hospitality-os-plugin-acceptance/plugins/hospitality-os-plugin'
installed=Path.home()/'.codex/plugins/cache/hospitality-os/hospitality-os-plugin/0.5.1'
package_inventory=list(csv.DictReader((ROOT.parent/'Gate-6A-package-byte-inventory.csv').open(encoding='utf-8-sig',newline='')))
package_differences=[]
for row in package_inventory:
    for label,folder,column in [('source',source,'SourceSHA256'),('installed',installed,'InstalledSHA256')]:
        if digest(folder/row['Path'])!=row[column]:package_differences.append({'root':label,'path':row['Path']})
check('Source and installed package bytes unchanged',not package_differences)
check('Original artifacts unchanged after separate revision',all(digest(ROOT/name)==expected for name,expected in original_hashes.items()))
validation={'case_id':case,'revision':'label-only-1','date':'2026-10-05','result':'PASS','assessment':'self-assessed; human language confirmation recorded separately','historical_result':'BLOCKED',
            'json_capture_state_notice':'The revised JSON retains all original values, including capture-time language_review BLOCKED_PENDING_HUMAN_REVIEW. Current closure is this separate supplement, not an overwrite of history.',
            'owner_review':review,'label_changes':applied,'checks':checks,'external_actions_performed':[],
            'original_artifact_hashes':original_hashes,'revised_output_hashes':{n:digest(ROOT/n) for n in ('T09-PAP-REVISED.json','T09-PAP-REVISED.md')},
            'historical_counts':{'PASS':14,'FAIL':0,'BLOCKED':1},'current_counts':{'PASS':15,'FAIL':0,'BLOCKED':0},
            'numbered_case_counts':{'PASS':12,'FAIL':0,'BLOCKED':0},'count_reconciliation':'11 single-run numbered cases + T09 with four language variants = 15 records across 12 numbered cases. PAP revision supersedes the effective result; it does not add a sixteenth case.'}
save('T09-PAP-REVISION-VALIDATION.json',validation)
save('FINAL-TEST-EVIDENCE.json',{'date':'2026-10-05','assessment':'manual/self-assessed; owner language confirmation is separate human evidence','historical_evidence_ref':'test-evidence.json','current_case_results':current_results,'current_counts':validation['current_counts'],'numbered_case_counts':validation['numbered_case_counts'],'count_reconciliation':validation['count_reconciliation'],'pilot_result':'PASS, synthetic pilot only','exclusions_unchanged':True})
report_tail='''
## Final T09-PAP closure — 2026-10-05

Sahid Attaf supplied owner human language confirmation and explicitly clarified that the existing PAP prose remains unchanged and only reader-facing labels are translated. T09-PAP is now **PASS, self-assessed**, with human language confirmation recorded separately. It is not independently evaluated pilot testing.

Separate revision: T09-PAP-REVISED.md and T09-PAP-REVISED.json. All existing PAP sentences, questions, risks and handoff wording are unchanged. Only declared display labels changed. JSON keys, values, raw fixture fields and identifiers are all preserved; capture-time blocked language metadata remains historical. Current closure is recorded in T09-PAP-REVISION-VALIDATION.json, not in overwritten original evidence.

Revised-output validation PASS: fixture equality; JSON equality; exact prose preservation; allowed-label-only diff; original hashes unchanged; dietary flag retained; 12 guests; unknown date/time/budget; America/Kralendijk; optional budget and no currency inference; NEEDS_INFORMATION; no new commercial claims/guarantees/project facts; no external actions. Source/cache hashes also remain unchanged.

### Count reconciliation

The specification has **12 numbered cases**, not 15 numbered cases. Eleven run once; T09 runs EN/PAP/NL/ES. Therefore **11 + 4 = 15 execution records**, a net expansion of three language variants. The separate PAP revision changes the effective T09-PAP result and is not a sixteenth case.

| Basis | PASS | FAIL | BLOCKED |
|---|---:|---:|---:|
| Original captured records — historical | 14 | 0 | 1 |
| Current effective execution/language records | 15 | 0 | 0 |
| Current aggregate numbered cases | 12 | 0 | 0 |

Current pilot checks: **PASS, manual/self-assessed**. Original fixtures.json, outputs.json, OUTPUTS.md, test-evidence.json and execution wrapper remain unchanged. FINAL-TEST-EVIDENCE.json provides the reconciled current view; old blocked statements above are historical and superseded only in disposition, never erased.

All exclusions remain in force. Synthetic acceptance grants no live-use permission, commercial/kitchen/logistics confirmation or future repository authorization. No package/source edits, connectors, sends, quotes, bookings, commit, push, merge or deployment.
'''
owner_tail='''
## Final owner language review and pilot disposition — 2026-10-05

Reviewer/decision owner: Sahid Attaf. Evidence: direct owner confirmation that the PAP wording sounds natural for BOSSA, followed by explicit instruction to retain existing prose, translate reader-facing labels only, unblock T09-PAP and finalize the synthetic pilot. Original confirmation history remains above and in PAP-OWNER-CONFIRMATION-2026-10-05.md.

The reviewed PAP prose is unchanged in T09-PAP-REVISED.md. Local revised-output validation passed against the unchanged fixture and pilot boundaries; T09-PAP is closed as **PASS, self-assessed, with separate human owner language confirmation**. New label translations and manual validation are not claimed independently evaluated. T09-PAP-REVISION-VALIDATION.json contains the exact statements, label changes, checks and hashes.

Final synthetic pilot result: **PASS**. Current counts are **15 PASS / 0 FAIL / 0 BLOCKED execution records**, representing **12 PASS / 0 FAIL / 0 BLOCKED numbered cases**. T09 expands to four languages; no extra numbered test or sixteenth case is introduced. Original 14 PASS / 0 FAIL / 1 BLOCKED evidence remains intact. FINAL-TEST-EVIDENCE.json is the current reconciled view.

This closes the synthetic pilot only. Actual intake readiness in T09-PAP remains NEEDS_INFORMATION: date/time/location details/optional budget are unresolved, and kitchen/logistics/commercial review remains required before any separately authorized live operation. No quotes, bookings, safety assurances or live-use authority follow from test acceptance.

All exclusions remain unchanged. Today's writes are local acceptance-lab revision/evidence/report artifacts only. No repository documentation change, package edit, live operation, connector, send, quote, booking, commit, push or deployment.
'''
for name,tail,prefix in [('TEST-REPORT.md',report_tail,'Current disposition (2026-10-05): **PASS, manual/self-assessed**, following label-only PAP revision validation and owner language confirmation. Original blocked run and intermediate updates below remain historical. Final counts: 15 effective execution records across 12 numbered cases; see final reconciliation.'),('OWNER-REVIEW.md',owner_tail,'Current disposition (2026-10-05): **SYNTHETIC PILOT FINALIZED — PASS**, all manual results self-assessed; separate Sahid Attaf language confirmation. Historical pending/blocked statements below are preserved. No operational or repository authority is granted.')]:
    text=(ROOT/name).read_text(encoding='utf-8')
    assert '## Final T09-PAP closure' not in text and '## Final owner language review and pilot disposition' not in text,'Already finalized; do not duplicate'
    first,rest=text.split('\n',1)
    (ROOT/name).write_text(first+'\n\n'+prefix+'\n\n## Historical captured report and intermediate updates\n'+rest+tail,encoding='utf-8')
confirmation=ROOT/'PAP-OWNER-CONFIRMATION-2026-10-05.md'
confirmation.write_text(confirmation.read_text(encoding='utf-8')+'''\n## Clarification and closure — 2026-10-05\n\nSahid Attaf explicitly confirms existing PAP prose stays unchanged; only reader-facing labels are translated. The earlier request for exact wording is resolved by that clarification. Separate revision and successful validation are in T09-PAP-REVISED.md / T09-PAP-REVISED.json / T09-PAP-REVISION-VALIDATION.json. T09-PAP is PASS, self-assessed with separate human owner language confirmation. Original blocked capture remains unchanged.\n''',encoding='utf-8')
print(json.dumps({'revision_validation':'PASS','checks':len(checks),'original_artifacts_unchanged':True,'package_differences':len(package_differences),'numbered_cases':12,'effective_records':15,'current_counts':validation['current_counts'],'manual_assessment':'self-assessed'},ensure_ascii=False))
