import json
from pathlib import Path
from services.admin_repository import database, rows, save
# Each line: question | correct response | distractor | teaching explanation.
bank='''
[Cybersecurity Fundamentals]
Which CIA goal limits access to authorized people?|Confidentiality|Availability|Confidentiality protects information from unauthorized disclosure.
Which CIA goal protects against unauthorized changes?|Integrity|Confidentiality|Integrity concerns accuracy and unauthorized modification.
Which CIA goal keeps a service usable when needed?|Availability|Integrity|Availability supports timely access to systems and data.
What is a vulnerability?|A weakness that could be exploited|A confirmed attack in every case|A weakness creates potential exposure; it is not itself proof of an incident.
What is a threat?|A potential cause of harm|An approved backup copy|A threat could exploit a weakness and cause harm.
What does defense in depth use?|Multiple complementary safeguards|One safeguard for all risks|Layers reduce dependence on a single control.
A student reads another student's private record. Which goal failed?|Confidentiality|Availability|Unauthorized viewing exposes private information.
An attacker edits examination marks. Which goal failed?|Integrity|Availability|Unauthorized changes damage the trustworthiness of records.
A portal is unreachable during registration. Which goal is affected?|Availability|Confidentiality|The authorized users cannot access the service.
A suspicious alert appears. What should an analyst do?|Check evidence and context|Assume every alert proves a breach|Alerts require validation before conclusions are drawn.
An employee needs read-only access. What permission fits?|Read-only access to required records|Administrator access to all records|Least privilege limits access to the work required.
An organization installs a firewall. What else is needed?|Updates, access controls and user awareness|No further controls|A firewall is one part of a layered security program.
[Password Security]
Which password practice reduces cross-account compromise?|Use a unique password per account|Reuse one strong password everywhere|Unique passwords prevent one leaked secret from unlocking other accounts.
What does a password manager help create?|Unique random passwords|One shared password for a whole team|A manager can generate and store distinct passwords.
What is multi-factor authentication?|Verification using different factor types|Entering one password twice|Different factor types add protection beyond one secret.
Which is a knowledge factor?|A password|A hardware security key|A password is something you know.
What describes credential stuffing?|Trying leaked credentials on other services|Encrypting backups|Attackers exploit password reuse with known credential pairs.
How should a recovery code be handled?|Store it securely with controlled access|Publish it beside your username|Recovery codes can provide access when other factors are unavailable.
Your reused password appears in a breach. What should you change?|All accounts using that password|Only your display name|Every account sharing the exposed password is at risk.
You receive an MFA prompt you did not request. What should you do?|Deny it and report the attempt|Approve it to stop notifications|Unexpected prompts can indicate an attempted account takeover.
A caller asks for your one-time code. What should you do?|Refuse and verify through a trusted channel|Give it to anyone claiming to be support|A code may authorize access and should not be disclosed to an unexpected caller.
A team shares one administrator password. What improves accountability?|Individual accounts with appropriate permissions|A shorter shared password|Individual accounts make access attributable and easier to revoke.
An account may be compromised. Is a password reset alone always enough?|No; review and revoke active sessions too|Yes; all sessions always end automatically|Existing tokens or sessions may remain valid after a reset.
A password contains your birthday and name. What is the concern?|It may be predictable from public information|It is safe because it contains numbers|Personal details make guessing easier.
[Phishing and Social Engineering]
What is phishing primarily designed to exploit?|Trust and human decision making|Only physical disk failure|Phishing uses deceptive messages to influence actions.
What is smishing?|Phishing through text messages|A method of secure backup|Smishing uses SMS or similar text messaging.
What is vishing?|Phishing through voice calls|Encrypting a voice recording|Vishing uses spoken deception to obtain actions or information.
What is spear phishing?|A targeted deceptive message|Any routine bulk newsletter|Targeted messages may use details about a person or organization.
Does HTTPS prove that a website is trustworthy?|No; a deceptive site can also use HTTPS|Yes; every HTTPS site is legitimate|HTTPS protects the connection but does not establish honest intent.
What should you inspect in a suspicious link?|Its actual destination domain|Only its visible button text|Displayed text can conceal a different destination.
A bank email threatens closure in ten minutes. What should you do?|Use a known bank contact or official app|Sign in through the email link immediately|Independent verification avoids relying on an untrusted message.
A manager requests an unusual urgent payment. What verifies the request?|A callback using a previously known number|Replying to the same suspicious message|A separate trusted channel helps detect impersonation.
A QR code opens an unexpected login page. What should you do?|Verify the domain before entering information|Trust it because QR codes cannot hide links|QR codes can encode malicious destinations.
You entered credentials on a suspected fake site. What should you do?|Report it, reset credentials and revoke sessions|Delete the message and take no other action|Credential exposure requires account containment as well as reporting.
An unexpected attachment claims to be an invoice. What is safest?|Verify the sender through a trusted channel|Open it to discover whether it is safe|Opening unknown attachments can expose the device to malware.
A support caller asks you to install remote access software. What next?|Verify the request through official support|Install it because the caller knows your name|Public information is not reliable proof of identity.
[Malware and Ransomware]
What is malware?|Software intended for harmful or unauthorized actions|Every program that runs slowly|Malware is defined by malicious behavior or purpose.
What does ransomware commonly do?|Encrypt or block access and demand payment|Guarantee a clean backup|Ransomware disrupts access and may also involve data theft.
What is a Trojan?|Malware disguised as legitimate software|A guarantee that a download is safe|A Trojan relies on a misleading appearance or purpose.
What is spyware designed to do?|Collect information without appropriate authorization|Improve backup retention|Spyware monitors or gathers information covertly.
Why apply security updates?|To fix known weaknesses|To ensure all future attacks are impossible|Updates reduce known exposure but cannot eliminate every risk.
Why test backups?|To confirm restoration works|To make containment unnecessary|Backup usefulness depends on recoverability and integrity.
An attachment launches an unknown process. What should you do?|Report and isolate according to the response plan|Run the process again to confirm the alert|Containment limits exposure while investigators assess evidence.
A ransom message appears on a shared workstation. What is the priority?|Contain the affected system and notify responders|Keep shared drives connected for convenience|Containment helps limit further spread and damage.
A file is unsigned. Does that alone prove it is malware?|No; assess behavior and other evidence|Yes; every unsigned file is malicious|A missing signature is an indicator that needs context.
Files return to normal after a reboot. Is recovery proven?|No; check persistence and validate the system|Yes; visible symptoms are the only evidence needed|Persistence can survive a reboot and symptoms can disappear temporarily.
A clean offline backup exists. When should restoration proceed?|After containment and checks on the recovery environment|While malware is still encrypting the same destination|Restoring into an active infection risks renewed damage.
An endpoint is rebuilt. What should happen before normal use?|Validate patches, access and monitoring|Reconnect it without checks|Recovery validation reduces the chance of reintroducing the incident.
[Network Security]
What does a firewall primarily control?|Traffic according to configured rules|The truth of every email message|Firewalls allow or deny traffic using policy rules.
What does DNS do?|Resolves names to related network records|Encrypts every file on a device|DNS supports mapping domain names to addresses and other records.
What does network segmentation help limit?|Unnecessary communication and lateral movement|The need for all monitoring|Boundaries can reduce the scope of compromise.
What does a VPN protect most directly?|Traffic through its encrypted tunnel|Every action on every website|A VPN protects the tunnel but does not make destinations inherently safe.
Which protocol protects web traffic in transit?|HTTPS|Plain HTTP|HTTPS uses TLS to protect the connection.
Which Wi-Fi configuration is safer?|Modern WPA2 or WPA3 with a strong secret|An open network for private internal systems|Strong authentication and encryption reduce wireless exposure.
An unused remote administration service is internet-facing. What should you do?|Disable or restrict it after checking dependencies|Leave it exposed because it is rarely used|Unused exposed services expand the attack surface.
A guest device needs internet access. Where should it connect?|A separate guest network|The unrestricted internal server network|Guest segmentation reduces access to internal resources.
Logs show repeated failures followed by a success. What should you investigate?|Possible compromise and the successful session|Only the failures because success is always legitimate|A success after repeated failures may be significant.
A router still uses its factory administrator password. What should change?|Set a unique administrator secret|Only change its display name|A public or common default secret makes administration easier to compromise.
An unknown device joins the internal network. What should you do?|Investigate and apply the approved access policy|Ignore it until users complain|Unexpected devices may introduce unauthorized access.
A firewall rule blocks a required service. What is the best fix?|Allow only the required source, destination and port|Disable the entire firewall|Narrow rules restore needed access without removing all protection.
[Web Security]
What is authentication?|Verifying an identity|Deciding every permission after login|Authentication establishes who the user is.
What is authorization?|Checking whether an identity may perform an action|Checking password length only|Authorization enforces permissions on resources and actions.
What helps prevent SQL injection?|Parameterized database queries|Building queries by concatenating raw user input|Parameters separate values from query structure.
What helps prevent cross-site scripting?|Context-appropriate output encoding|Trusting all text received from a form|Encoding prevents data from being interpreted as executable content in that context.
What helps defend state-changing requests against CSRF?|Validated CSRF tokens with appropriate session protections|Using a hidden button alone|CSRF defenses verify requests in the context of the user's session.
What does a Secure cookie attribute do?|Restricts cookie transmission to HTTPS|Encrypts the entire database|The attribute limits transmission to secure connections.
Changing a record ID reveals another user's invoice. What is missing?|Server-side authorization on that record|A larger logo on the page|Every requested object needs an access check.
An application hides its admin button. Is that sufficient authorization?|No; the server must enforce permission checks|Yes; hidden controls cannot be bypassed|Clients can be modified or requests sent directly.
An error page exposes a database password. What should happen?|Remove the exposure and rotate the secret|Only change the page color|Exposed credentials need revocation or rotation as well as removal.
A user logs out of a sensitive application. What should the server do?|Invalidate the relevant session|Only hide the user's name|A valid server session could still authorize requests.
Where should security testing occur?|Within explicit authorization and scope|On any public website that seems vulnerable|Testing requires permission for the target and activity.
A patch fixes injection. What should be tested?|Security behavior and required application functions|Only whether the home page loads|Regression checks assess whether the fix works without breaking necessary behavior.
[Cryptography]
What is encryption designed to provide?|Confidentiality using a key|Automatic removal of malware|Encryption transforms data so access depends on appropriate key material.
What characterizes symmetric encryption?|A shared secret key for encryption and decryption|A public key with no secret material|Symmetric systems depend on securely sharing and protecting the secret.
What characterizes asymmetric cryptography?|A related public and private key pair|The same public password for everyone|Public and private keys serve different cryptographic roles.
What is a cryptographic hash?|A fixed-length digest of input data|A reversible encoding of the original file|Hashes summarize data and are not designed for reversing to the input.
Is Base64 encryption?|No; it is an encoding|Yes; it keeps data secret without a key|Encoding changes representation without providing secrecy.
What does a digital signature help verify?|Origin and integrity with a trusted key|That software contains no vulnerabilities|A valid signature does not guarantee safe behavior.
A download hash differs from a trusted publisher's hash. What should you do?|Do not run it; obtain a verified copy|Rename the file and run it|Different hashes indicate different bytes.
A private signing key is exposed. What is appropriate?|Revoke or replace it through the key-management process|Publish additional copies|An exposed signing key can enable impersonation.
A certificate warning appears on a login site. What should you do?|Stop and verify through a trusted route|Ignore it because the page looks familiar|The warning may indicate an untrusted or mismatched connection identity.
Encrypted data and its key are shared in one public post. Is secrecy preserved?|No; recipients can use the published key|Yes; ciphertext is always secret|Protection depends on controlling the key as well as the encrypted data.
Two files have the same filename. Does that prove matching contents?|No; compare verified cryptographic hashes|Yes; filenames uniquely identify file bytes|Names can remain the same while contents change.
A lost laptop stores sensitive files. Which prior measure reduces disclosure risk?|Disk encryption with protected keys|A custom desktop wallpaper|Disk encryption helps protect data at rest when its keys remain secure.
[Data Privacy]
What is personal data?|Information related to an identifiable person|Only a person's password|Many identifiers and linked records can be personal data.
What is data minimization?|Collecting only what is needed for a defined purpose|Collecting everything for possible future use|Limiting collection reduces unnecessary exposure.
How does privacy differ from security?|Privacy includes appropriate use and sharing of data|Privacy concerns only firewall rules|Security safeguards information; privacy also concerns how it is handled.
What is a retention policy for?|Keeping data only as long as required for its purpose|Keeping all personal data indefinitely|Retention rules support controlled storage and disposal.
What does least privilege mean for personal records?|Access only for authorized work needs|Access for every employee|Restricted access reduces unnecessary disclosure.
Does replacing names with IDs always anonymize data?|No; linked information may identify people|Yes; an ID can never be linked back|Pseudonymized records may remain identifiable.
A flashlight app requests contacts access. What should you do?|Question or deny permission unrelated to its purpose|Approve every request automatically|Permissions should match the functionality actually needed.
A spreadsheet of student details is public. What should happen?|Restrict access and report the exposure|Rename it while leaving public access enabled|Containment requires changing access, not merely the name.
A service only needs age eligibility. What reduces data collection?|Collect an eligibility result where appropriate|Collect a full unrelated identity profile|Minimization favors collecting the least information needed.
You share a document with an external collaborator. What is safer?|Specific recipient access with limited permissions|An unrestricted public edit link|Targeted permissions reduce unintended access and modification.
A sensitive dataset is no longer required. What should guide disposal?|Approved retention and secure deletion procedures|Leaving unused copies on shared drives|Controlled disposal reduces unnecessary long-term exposure.
An analytics table omits names but includes rare location histories. What remains possible?|Re-identification using linked information|Guaranteed anonymity|Distinctive patterns may identify people even without names.
[Incident Response]
What is the purpose of incident response?|Limit harm and restore trusted operations|Guarantee no alert will ever occur|Organized response supports effective investigation and recovery.
What supports preparation?|Roles, playbooks, contacts and tested backups|Waiting for an incident before assigning anyone|Preparation makes coordinated action faster and clearer.
What is triage?|Assessing evidence, scope and priority|Deleting all logs immediately|Triage determines what needs urgent attention and why.
Why preserve evidence?|To support investigation and defensible findings|To delay containment in every situation|Evidence supports analysis while responders manage urgent risk.
What is containment?|Limiting ongoing impact and spread|Proving all root causes are removed|Containment reduces damage while further work continues.
What is eradication?|Removing the cause and persistence of compromise|Only changing the incident title|Eradication addresses malicious components and enabling weaknesses.
A suspicious host uploads confidential data. What response fits?|Contain it under the plan and preserve relevant logs|Wait until every record is confirmed stolen|Ongoing harm can require prompt containment with evidence preservation.
An incident time is recorded. What else helps correlate logs?|Timezone and consistent clock context|Only the analyst's first name|Time context prevents errors when building a timeline.
A manager wants an exact breach count before investigation finishes. What should you communicate?|Verified facts, uncertainty and next steps|An invented precise number|Communication should distinguish confirmed findings from estimates.
A machine is restored from backup. What confirms recovery?|Validation of cleanliness, services and monitoring|The absence of a visible ransom message alone|Recovery needs evidence that threats and required operations are addressed.
An incident is resolved. What should happen next?|Review lessons and improve controls|Delete every response record|Post-incident review helps reduce repeat failures.
Two alerts share a user, host and close timestamps. What should investigators consider?|A linked incident timeline|Treating the alerts as unrelated by default|Correlation can reveal a sequence of attacker actions.
[Cybersecurity Best Practices]
What is a sound security approach?|Combine people, processes and technical controls|Depend on one product for every problem|Complementary measures address different sources of risk.
What makes patch management effective?|Prioritization, testing and timely deployment|Ignoring updates for internet-facing systems|Managed updates reduce exposure while considering operational impact.
Which backup practice is stronger?|Tested backups with protected or offline copies|One untested copy on the same exposed device|Independent recoverable copies improve resilience.
What should you do with unused accounts?|Disable or remove them through the approved process|Leave them active forever|Unused accounts create unnecessary access paths.
How should suspicious activity be handled?|Report it through the established channel|Conceal it to avoid inconvenience|Timely reporting supports a faster response.
What is a key professional testing requirement?|Explicit permission and defined scope|Testing any system that is reachable|Authorized scope separates legitimate testing from unauthorized activity.
You begin a new project handling private data. What should come first?|Define access, data needs and safeguards|Collect all available data without a purpose|Security and privacy requirements should shape the design.
A critical account supports MFA but it is disabled. What improves protection?|Enable an appropriate MFA method|Only change the account avatar|MFA adds protection against password-only compromise.
A vendor update arrives through an unexpected message. What should you do?|Verify it through the vendor's trusted channel|Run the attachment because it says update|Attackers can impersonate software update notifications.
A colleague leaves the organization. What should be reviewed?|Accounts, sessions, roles and shared access|Only the spelling of their display name|Offboarding must remove remaining access paths.
A backup restored successfully once a year ago. What is still needed?|Regular recovery tests and current backup checks|Assuming it will always work|Changes in systems and data can affect restoration.
After completing Cyber Master, how should learning continue?|Practice safely and review emerging risks through trusted sources|Assume security knowledge never needs refreshing|Ongoing practice and learning maintain useful security skills.
'''
groups=[]
for line in bank.strip().splitlines():
    if line.startswith('['): groups.append((line[1:-1],[]))
    else:
        prompt,correct,wrong,explanation=line.split('|');groups[-1][1].append((prompt,correct,wrong,explanation))
p=Path(__file__).with_name('content_seed.json');seed=json.loads(p.read_text(encoding='utf-8'));old=next(x for x in seed if x['kind']=='quizzes');seed=[x for x in seed if x['kind']!='quizzes']
quizzes=[]
for lesson,(topic,questions) in enumerate(groups,1):
    assert len(questions)==12
    for part in range(2):
        position=(lesson-1)*2+part+1;title=f'Lesson {lesson:02}: {topic} - '+('Knowledge Check' if part==0 else 'Applied Scenarios')
        qs=[]
        for j,(prompt,correct,wrong,explanation) in enumerate(questions[part*6:part*6+6]):
            answer=(position+j)%2;choices=[correct,wrong] if answer==0 else [wrong,correct]
            qs.append(dict(prompt=prompt,choices=choices,answer=answer,explanation=explanation))
        quizzes.append(dict(kind='quizzes',title=title,description=f'Lesson {lesson:02} - {topic}. '+('Check the core concepts.' if part==0 else 'Apply the lesson to realistic situations.'),body=f'Review Lesson {lesson:02}: {topic}, then answer all six questions. Feedback explains each answer. All six must be correct to complete this quiz.',status='published',points=60,position=position,questions=qs))
seed.extend(quizzes)
with database() as cursor:
    existing=rows(cursor,'SELECT id,title FROM quizzes ORDER BY id');ids={x['title']:x['id'] for x in existing}
    for i,item in enumerate(quizzes):
        item_id=ids.get(item['title'])
        if i==0 and item_id is None:item_id=ids.get(old['title'])
        save(cursor,item,item_id)
p.write_text(json.dumps(seed,indent=2,ensure_ascii=False)+'\n',encoding='utf-8')
print('Published 20 lesson-aligned quizzes, 6 questions each: 120 questions total.')
