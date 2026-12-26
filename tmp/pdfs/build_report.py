from pathlib import Path
import re, math, textwrap, json, html
from reportlab.pdfgen import canvas
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle
from reportlab.lib.enums import TA_JUSTIFY, TA_CENTER, TA_LEFT
from reportlab.platypus import Paragraph, Table, TableStyle
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.lib import colors
from reportlab.lib.utils import ImageReader

ROOT=Path('D:/Cyber_Master'); TMP=ROOT/'tmp/pdfs'; OUT=ROOT/'output/pdf'
OUT.mkdir(parents=True,exist_ok=True)
for name,file in [('TNR','times.ttf'),('TNRB','timesbd.ttf'),('TNRI','timesi.ttf')]:
    pdfmetrics.registerFont(TTFont(name,'C:/Windows/Fonts/'+file))
pdfmetrics.registerFontFamily('TNR',normal='TNR',bold='TNRB',italic='TNRI',boldItalic='TNRB')
W,H=A4; L=90; R=72; WIDTH=W-L-R; TOP=H-79; BOTTOM=72
BODY=ParagraphStyle('body',fontName='TNR',fontSize=12,leading=18,alignment=TA_JUSTIFY,spaceAfter=10)
HEAD=ParagraphStyle('head',fontName='TNRB',fontSize=13,leading=18,spaceAfter=8)
TITLE=ParagraphStyle('title',fontName='TNRB',fontSize=16,leading=22,alignment=TA_CENTER)
SMALL=ParagraphStyle('small',fontName='TNR',fontSize=10,leading=13,alignment=TA_LEFT)
CAP=ParagraphStyle('cap',fontName='TNR',fontSize=9,leading=12,alignment=TA_CENTER)
pages=[]
def P(text):return ('p',text)
def S(title,text):return [('h',title),P(text)]
def T(caption,headers,rows,widths=None):return ('t',caption,headers,rows,widths)
def F(caption,kind):return ('f',caption,kind)
def add(title,chapter,*items):pages.append(dict(title=title,chapter=chapter,items=list(items)))

add('INTRODUCTION','CHAPTER 1',
 *S('1.1 Background','Cyber Master is a web-based cybersecurity learning platform for students and beginners. It combines structured lessons with quizzes, guided scenarios, practice activities, and progress records. The project addresses a practical learning problem: a learner may understand a definition yet remain unsure how to respond to a suspicious message, weak password, or security incident. Cyber Master connects explanations with decisions and feedback in a single interface.'),
 *S('1.2 Problem Statement','Cybersecurity learning resources are often separated across videos, notes, standalone quizzes, and specialist tools. This makes it difficult for a beginner to follow a coherent path or demonstrate completion. Instructors must also maintain material, review participation, and communicate updates. A platform is needed that organizes learning activities, checks responses, records progress, and gives administrators a controlled way to publish content.'),
 P('The implemented solution uses HTML, CSS, and JavaScript in the browser, a Python Flask application for HTTP and JSON services, and MySQL for persistent records. Learning content and account data are separated from presentation. A learner dashboard, achievements, reports, and course certificates provide continuity between individual activities. The project focuses on education and controlled practice rather than certification of professional security competence.'))

add('PROJECT DESCRIPTION','CHAPTER 1',
 *S('1.3 System Overview','A visitor can open the landing page, register a learner account, and sign in using a username or registered email. After authentication, the learner accesses a dashboard and navigates to lessons, simulations, challenges, quizzes, and practice labs. Published activities are obtained from the backend. The service checks submitted choices and stores successful completion against the authenticated account.'),
 *S('1.4 Learning Content','Ten standalone lessons cover introductory cybersecurity, password security, phishing and social engineering, malware and ransomware, network security, web security, cryptography, data privacy, incident response, and cybersecurity best practices. The source also contains six seeded simulation scenarios: Suspicious Network Activity, Phishing Investigation, Malware Detection, Password Attack, Security Incident Response, and System Security. Actual catalog visibility depends on publication state in MySQL.'),
 *S('1.5 Administration and Accessibility','The administrator interface manages five content categories, account access, platform settings, completion reports, and change history. Content can be drafted, published, archived, or removed while preserving historical records. Read-aloud controls support listening to learning material, with bundled offline voices and device voices where available. The voice module also contains an internet-dependent translation endpoint; voice playback and translation have different availability requirements.'))

add('OBJECTIVES AND SCOPE','CHAPTER 1',
 *S('1.6 Objectives','The project aims to provide an organized starting point for cybersecurity education; reinforce concepts through guided activities; evaluate answers on the server; retain account-specific learning progress; motivate continued participation through points and badges; and allow authorized administrators to maintain content without editing every page. Account recovery, report generation, and certificate verification support the broader learning lifecycle.'),
 *S('1.7 Functional Scope','The delivered source includes account registration and login, password analysis, password recovery, lesson pages, managed activity catalogs, answer submission, progress summaries, achievements, a leaderboard, saved learning reports, and completion certificates. The separate admin panel provides content editing, publication controls, user restrictions, settings, reports, and audit events. Additional educational pages demonstrate password, URL, file, and system security concepts.'),
 *S('1.8 Boundaries','A learning activity is not a live penetration test. Browser-based practice interactions are controlled demonstrations. The system information scanner examines the host running Flask, which may differ from a remote learner device. Certificate eligibility indicates completion of the currently published activities. It does not represent independent accreditation. Database-backed behavior requires the existing MySQL schema and configuration; outbound recovery email requires SMTP.'))

add('LITERATURE SURVEY','CHAPTER 2',
 *S('2.1 Web Application Foundation','The Flask documentation describes routing, request processing, responses, and signed cookie sessions [1]. These mechanisms support the project\'s combination of static learning pages and JSON services. Cyber Master uses blueprints to divide administrative, learner, lesson, progress, practice, voice, and recovery responsibilities. This makes it possible to share one application while keeping feature-specific handling in separate modules.'),
 *S('2.2 Relational Persistence','The MySQL Connector/Python documentation explains how Python applications communicate with MySQL and execute statements with bound values [2]. Cyber Master applies relational storage to accounts, content, attempts, progress, reports, and certificates. A repository context manager commits successful operations and rolls back failed operations. This is especially relevant when one action updates several related records.'),
 *S('2.3 Recovery and Account Protection','The OWASP Forgot Password Cheat Sheet recommends consistent account responses and secure, expiring, single-use reset tokens [3]. The project applies these ideas through a generic request message, hashed token storage, expiry checks, and deletion of account reset links following a successful change. These references provide implementation guidance; this report does not claim an empirical study of learner outcomes or a completed independent security audit.'))

add('EXISTING AND PROPOSED SYSTEM','CHAPTER 3',
 P('The existing approach considered here is a common teaching workflow using separate notes, demonstrations, and manually reviewed quizzes. It is a comparison model rather than a measured survey of a particular institution. The proposed system brings those tasks into an integrated learning application.'),
 T('Table 3.1 Comparison of learning approaches',['Aspect','Separate resources','Cyber Master'],[
 ['Learning path','Learner gathers resources','Ten topic-based lessons and catalogs'],['Assessment','Independent or manual marking','Server-checked managed activities'],['Progress','Separate notes or sheets','Account-specific MySQL records'],['Content updates','Edit and redistribute files','Draft and publish through admin'],['Recognition','Manual confirmation','Badges and completion certificate'],['Administration','Scattered records','Reports and audit events']], [75,150,226]),
 *S('3.1 Proposed Workflow','The learner selects a published item, studies its content, submits responses, receives feedback, and returns to a summary of completed work. Administrators maintain the learning catalog independently. The database remains the common source for managed publication and progress, reducing the need to synchronize several separate records.'),
 P('The main limitation is that custom standalone lesson interactions remain code-based. Editing managed descriptions or question text does not rewrite an arbitrary HTML page or terminal simulation. This division must be understood when maintaining the system.'))

add('TECHNICAL FEASIBILITY','CHAPTER 4',
 *S('4.1 Available Technology','The chosen stack is suitable for a college project because the browser provides the interface runtime, Python provides readable application logic, and MySQL provides familiar relational storage. Flask serves the frontend and API from one origin in the local setup. This avoids a separate frontend build pipeline and simplifies demonstrations on one computer.'),
 *S('4.2 Implementation Feasibility','The source is already divided into frontend assets, backend routes, service functions, and tests. The repository maps five content types to existing tables instead of requiring a new storage engine. Content overrides retain flexible metadata such as publication status, ordering, points, and questions. The practice-lab module is loaded explicitly because its filename contains a hyphen. This works in the current application but is a maintainability consideration.'),
 *S('4.3 Dependencies and Constraints','Core operation requires Python, Flask, MySQL Connector/Python, python-dotenv, and a compatible MySQL database. Recovery mail additionally needs an SMTP sender. Some voice translation requests need internet connectivity and an external translation service. Basic local learning pages can be served without those optional services, but authenticated progress and managed content still need the database. Technical feasibility therefore depends on configuration as well as the presence of source code.'))

add('ECONOMIC AND OPERATIONAL FEASIBILITY','CHAPTER 4',
 *S('4.4 Economic Feasibility','The core application can be demonstrated using a local computer and the project\'s existing software stack. No paid artificial intelligence API is required for the main lesson, grading, and progress workflows. Costs for a public deployment would depend on hosting, database capacity, backups, domain registration, email delivery, and maintenance. No fixed currency estimate is presented because a deployment plan and supplier quotations have not been established.'),
 *S('4.5 Operational Feasibility','Learners interact through familiar pages and forms. A consistent catalog reduces the number of places needed to find activities, while the dashboard provides a return point after completing work. Administrators can change content and publication state without making ordinary edits directly in MySQL. Initial deployment and account promotion still require a person with server access.'),
 *S('4.6 Schedule and Maintenance','A practical maintenance cycle is to prepare content in draft, review questions and explanations, publish, check the learner view, and monitor completion reports. Database backup and restoration must be managed separately from source-code copies. Before a formal demonstration, the operator should verify MySQL connectivity, account access, the intended content set, and optional SMTP configuration. This report does not present an invented development schedule or expenditure history.'))

add('TOOLS AND TECHNOLOGIES','CHAPTER 5',
 T('Table 5.1 Core technology stack',['Layer','Technology','Role'],[
 ['Presentation','HTML and CSS','Page structure, layout, and visual styling'],['Interaction','JavaScript','Events, API calls, activities, and feedback'],['Application','Python and Flask','Routing, validation, sessions, and JSON'],['Data access','MySQL Connector/Python','Database connections and SQL execution'],['Persistence','MySQL','Accounts, content, attempts, and progress'],['Configuration','python-dotenv','Load backend environment settings'],['Verification','unittest and mock','Automated validation and recovery checks']],[80,135,236]),
 *S('5.1 Browser Layer','The frontend is a collection of HTML pages with shared and feature-specific CSS and JavaScript. Scripts handle navigation, forms, rendered learning content, and asynchronous requests. This project is not implemented as a React single-page application. The HTML pages and route contracts should remain aligned when adding features.'),
 *S('5.2 Application Layer','Flask creates the application and registers blueprints. The backend receives JSON, validates inputs, checks account access, calls repository functions, and returns responses. Werkzeug security functions hash new passwords and check stored hashes. Python standard-library modules support random tokens, hashing, SMTP, JSON, and platform information.'))

add('STORAGE AND ACCESSIBILITY TECHNOLOGIES','CHAPTER 5',
 *S('5.3 Database and Configuration','Database settings are read from environment variables through database.py. The default database name is cyber_master. A five-second connection timeout prevents an unavailable server from holding a connection attempt indefinitely. Environment files contain deployment-specific values and should be kept outside published project artifacts.'),
 *S('5.4 Read Aloud and Translation','The frontend includes controls for starting, pausing or resuming, and stopping speech, as well as reading speed and language choices. Bundled eSpeak assets support offline speech. Available device voices may also be listed. A Flask translation route accepts a limited passage and a supported language code, then requests translated text from an external service. Failed translation returns an explicit unavailable response. Offline voice synthesis alone does not guarantee that translated text can be obtained offline.'),
 *S('5.5 Development Tools','The project can be edited in a source-code editor and executed with Python. Browser developer tools assist with layout, JavaScript errors, and request inspection. MySQL tools are needed to provision, inspect, back up, and restore the database. Version control tracks source changes, but it is not a substitute for database backups or a deployed-service monitoring system.'))

add('HARDWARE AND SOFTWARE REQUIREMENTS','CHAPTER 6',
 P('The following hardware values are practical recommendations for a small local demonstration. They are not measured minimums or benchmark results. Capacity for larger groups must be established by load testing.'),
 T('Table 6.1 Suggested demonstration environment',['Component','Recommended provision'],[
 ['Processor','Modern 64-bit dual-core processor or better'],['Memory','8 GB RAM for browser, Python, and MySQL'],['Storage','Space for source, dependencies, database, and backups'],['Display','1366 by 768 or larger for development'],['Audio','Speakers or headphones for read-aloud playback'],['Network','Local access; internet for external translation and SMTP']],[110,341]),
 T('Table 6.2 Software requirements',['Component','Requirement'],[
 ['Operating system','Environment able to run Python and MySQL; Windows used for the project workspace'],['Browser','A current browser supporting JavaScript and the required audio features'],['Backend packages','Flask 3.1 or later below 4; MySQL Connector/Python 9 below 10; python-dotenv 1 below 2'],['Database','Existing cyber_master MySQL schema with required tables'],['Optional services','Configured SMTP sender and internet translation access']],[110,341]))

add('USERS AND STAKEHOLDERS','CHAPTER 7',
 *S('7.1 Learner','A learner is a registered user who studies content, submits activities, checks progress, views badges and ranking, saves a learning report, and requests a completion certificate when eligible. The account links those actions across visits. Public registration always creates the learner role, even if a request tries to specify administrator access.'),
 *S('7.2 Administrator','An administrator is a trusted account authorized to maintain learning content, edit platform settings, inspect completion reports, and manage other users\' access. Administrative APIs verify the current database role and enabled state. The interface prevents self-disable and self-demotion operations, reducing the risk of accidentally removing the active administrator\'s access.'),
 *S('7.3 Visitor and Certificate Viewer','A visitor can access public pages and published learning catalogs. Managed submissions may be evaluated without saving progress when no account is signed in. A certificate viewer can use a verification code to check a certificate record through the public verification endpoint. Personal learning reports and certificate issuance are account-specific.'),
 *S('7.4 Maintainer','The maintainer configures the runtime, MySQL, SMTP, secret key, and backup process. This role is operational rather than a separate public registration choice. Content administration cannot replace server configuration or changes to code-based lesson interactions.'))

add('FUNCTIONAL REQUIREMENTS FOR LEARNING','CHAPTER 7',
 T('Table 7.1 Learner requirements',['ID','Requirement','Observable behavior'],[
 ['FR01','Register and sign in','Valid accounts can establish an authenticated session'],['FR02','View published material','Catalogs exclude unpublished and removed items'],['FR03','Study lessons','Learners can open topic pages and explanations'],['FR04','Submit activities','Server validates choices and returns feedback'],['FR05','Record completion','Passing signed-in submissions update progress'],['FR06','Avoid repeated awards','A completed activity cannot award completion twice'],['FR07','View progress','Summary includes totals, completed items, and points'],['FR08','View achievements','Badges reflect defined completion conditions'],['FR09','Save learning report','An account can retain and reopen its own report'],['FR10','Issue certificate','All currently published activities must be complete']],[40,130,281]),
 *S('7.5 Acceptance Principle','Each requirement should be evaluated using an observable response or persisted record. A button appearing on a page is insufficient evidence that the complete workflow succeeds. For example, the certificate page must agree with server eligibility; the backend must not rely only on a browser-supplied completed count.'))

add('FUNCTIONAL REQUIREMENTS FOR ADMINISTRATION','CHAPTER 7',
 T('Table 7.2 Administration and account requirements',['ID','Requirement','Expected control'],[
 ['FR11','Manage five content types','Create, edit, order, preview, publish, archive, remove'],['FR12','Validate question data','Require a prompt, valid choices, and answer index'],['FR13','Manage user access','Change another account\'s role or enabled state'],['FR14','Protect current admin','Reject self-disable and self-demotion'],['FR15','Maintain settings','Edit platform name and announcement'],['FR16','Inspect history','Record administrative changes as audit events'],['FR17','Recover password','Email an expiring single-use reset link'],['FR18','Protect private records','Restrict reports and progress to their owner'],['FR19','Read material aloud','Offer playback, stop, pause, and speed controls'],['FR20','Verify certificates','Return matching issuance details for a valid code']],[40,130,281]),
 P('Draft content is editable without being placed in the learner catalog. Publication of a non-lesson activity requires at least one question. Removal uses metadata and activity state to hide content while preserving attempts and reports. These behaviors support maintenance without discarding the history used for learning records.'))

add('NON FUNCTIONAL REQUIREMENTS','CHAPTER 7',
 *S('7.6 Security','New credentials must be stored as password hashes. Administrative changes require role checks and session verification. SQL values use bound parameters. Reset links require expiry and single use. Sensitive configuration must stay on the server. These controls do not establish that every route has undergone a complete security assessment.'),
 *S('7.7 Reliability and Integrity','Related database operations should commit together or roll back. Completion recording serializes updates per user before checking for an existing completion. Reports and certificates must refer to the authenticated account. Optional service failures should produce useful errors rather than fabricate successful results.'),
 *S('7.8 Usability and Accessibility','Pages should identify the current learning activity, make navigation understandable, and provide readable feedback. Read-aloud controls offer another way to consume content. Keyboard interaction, screen-reader behavior, contrast, and different display sizes require dedicated accessibility verification before claiming conformance.'),
 *S('7.9 Performance and Maintainability','Catalog and summary services should respond within acceptable classroom use times, but no numeric latency claim is made without measurement. Blueprints and repository helpers reduce repeated route logic. The current leaderboard computes snapshots for multiple users and may need query optimization as the dataset grows.'))

add('SYSTEM PERSPECTIVE','CHAPTER 8',
 P('Cyber Master follows a browser, application, and database architecture. Flask serves learning pages and receives same-origin requests. The route layer enforces the relevant validation and account rules. Repository functions coordinate reads and writes to the existing relational tables. External mail and translation services are optional dependencies for particular features.'),
 F('Fig 8.1 Cyber Master application architecture','architecture'),
 *S('8.1 Separation of Responsibilities','Presentation code renders content and gathers choices. The backend determines whether an item is published, whether submitted choices are valid, whether the account is enabled, and whether completion should be awarded. MySQL stores the record needed across sessions. The browser should display service responses rather than act as the authority for roles or scores.'),
 P('The diagram represents the mounted application and its principal dependencies. Older utility modules present in the source tree are not assumed to be exposed as live API routes merely because their files exist.'))

add('CONTEXT DIAGRAM','CHAPTER 8',
 P('The context diagram treats Cyber Master as one system and identifies the information exchanged across its boundary. The learner supplies account data and activity responses. The administrator supplies content changes and access decisions. The system returns material, feedback, records, and administrative views.'),
 F('Fig 8.2 Level 0 context diagram','context'),
 *S('8.2 External Dependencies','The email service transports password reset messages to the registered account address. The translation service returns translated passages when requested. The certificate viewer exchanges only a verification code and the associated public certificate information. MySQL is internal persistent storage and is expanded in the lower-level design rather than treated as a human actor.'),
 P('No external corporate learning management system, cloud identity provider, or threat-intelligence feed is required by the core architecture shown here. Such integrations would be future work.'))

add('DATA FLOW DESIGN','CHAPTER 8',
 P('The level 1 decomposition separates account access, content delivery, answer evaluation, progress reporting, and administration. Each process accesses the records it needs through the backend. Learning feedback can be returned to a visitor, but account-specific progress is saved only when the submission has an active authenticated user.'),
 F('Fig 8.3 Level 1 learning data flow','dfd'),
 *S('8.3 Data Integrity','Published content is filtered before delivery. Correct answers are removed from the managed catalog representation and retained for evaluation. Successful completion writes progress and, for applicable activity types, an attempt record. A saved report captures a serialized learning snapshot so the user can reopen the stored report later.'),
 P('The model distinguishes the content that an administrator maintains from the results that a learner produces. Archiving an activity changes visibility but should not destroy the historical result records linked to that activity.'))

add('MODULE DESIGN','CHAPTER 8',
 T('Table 8.1 Main implementation modules',['Module','Primary responsibility'],[
 ['app.py','Create application, register blueprints, serve frontend, handle core routes'],['routes/auth.py','Register accounts and verify credentials'],['routes/admin.py','Validate content, authorize administration, publish and grade activities'],['services/admin_repository.py','Normalize content and perform transactional database operations'],['routes/learner.py','Build learner summary, ranking, reports, and certificate records'],['routes/progress.py','Expose current learner progress and reject unsupported direct updates'],['routes/password_recovery.py','Issue reset links, validate tokens, and update password hashes'],['routes/voice.py','Validate and request translated read-aloud passages'],['frontend/js','Handle page interactions, requests, playback, and feedback']],[160,291]),
 P('Feature pages share a backend but do not all share the same implementation style. Managed activities use database content and common grading. The ten standalone lessons contain custom instructional HTML and JavaScript. Maintenance should identify which layer controls a feature before changing it.'))

add('USE CASE DESIGN','CHAPTER 9',
 F('Fig 9.1 Use case view of learner and administrator','usecase'),
 *S('9.1 Learner Use Cases','The learner signs in, studies a published activity, submits answers, views feedback, and checks progress. Report saving and certificate requests depend on authenticated access. Certificate issuance has an additional prerequisite: every currently published item must be completed.'),
 *S('9.2 Administrator Use Cases','The administrator signs in, manages content, changes publication state, reviews reports, and manages other accounts. These operations require authorization at the server. A learner who visits an admin URL must not gain administrative capabilities simply by loading its HTML.'),
 P('Password recovery is an alternative access-support flow. It does not authenticate a requester merely because the requester knows an email address; the password change requires the separately delivered valid reset token.'))

add('SEQUENCE DESIGN','CHAPTER 9',
 F('Fig 9.2 Managed activity submission sequence','sequence'),
 *S('9.3 Normal Sequence','The browser submits the selected answer indices to the activity endpoint. The backend obtains the current account, loads the content, checks publication and response shape, and compares the answers. If all answers are correct and an active account exists, the repository records completion inside the transaction. The response tells the browser whether the activity passed and whether a new completion was awarded.'),
 *S('9.4 Alternative Sequences','Malformed answer lists return an input error. Archived, deleted, or unpublished items return unavailable. A wrong answer produces explanatory feedback without a completion award. Repeating a previously completed activity can still return a passing result, while awarded is false. A guest submission may be evaluated without saving a personal record.'))

add('COLLABORATION DESIGN','CHAPTER 9',
 F('Fig 9.3 Collaboration of grading objects and services','collaboration'),
 *S('9.5 Object Responsibilities','The frontend controller collects choices and interprets feedback. The route handler coordinates the request and enforces validation. current_user resolves session identity against the current database account and enabled state. The repository loads normalized content and updates learning records. MySQL provides the transaction and per-account locking used to avoid duplicate completion awards.'),
 *S('9.6 Message Order','Messages are numbered to show the required dependency order: identity and content checks precede grading; grading precedes completion recording; the response follows the database operation. Publication changes between visits are therefore evaluated on the server at submission time rather than trusting an earlier browser view.'),
 P('This collaboration view is conceptual. The named participants correspond to functions and modules in the Python and JavaScript source rather than an additional deployed microservice infrastructure.'))

add('ACTIVITY DESIGN','CHAPTER 9',
 F('Fig 9.4 Learner activity and completion flow','activity'),
 *S('9.7 Decision Points','The learner first opens an available item and studies the material. A submission with incorrect responses returns to learning and retry. A passing submission checks whether progress can be saved for the current account. The summary then reflects newly completed items and badge conditions. A certificate can be requested when all currently published activities are complete.'),
 P('Publishing additional activities can change the completion denominator and current eligibility. The platform also retains previously issued certificate records. A future policy could bind a certificate to a fixed course version, but the current eligibility calculation is based on the live published catalog.'))

add('DATABASE RELATIONSHIPS','CHAPTER 9',
 F('Fig 9.5 Conceptual entity relationship model','er'),
 *S('9.8 Entity Relationships','A user has multiple progress records, attempts, and saved reports. A certificate belongs to a user and can have a verification record. Quiz questions belong to a quiz. Content overrides attach flexible metadata to a content kind and item identifier. Account access and reset records refer to a user; audit events identify the actor making an administrative change.'),
 P('This diagram is a conceptual model based on the application queries. It is not a replacement for an exported MySQL schema. In particular, progress and content overrides use a kind or module name with an item identifier to reference multiple content tables. Those polymorphic associations must be interpreted by the application.'))

add('DATABASE DICTIONARY','CHAPTER 9',
 T('Table 9.1 Account and learning entities',['Entity','Fields used by the application','Purpose'],[
 ['users','id, username, email, password, role','Identity and role'],['user_access','user_id, enabled','Account availability'],['lessons','id, title, content, short_description, order_number, is_active','Learning material'],['simulations','id, title, scenario, difficulty, points, is_active','Scenario catalog'],['challenges','id, title, scenario, category, hints, points','Challenge catalog'],['quizzes','id, title, total_questions, is_active','Main quiz metadata'],['quiz_questions','quiz_id, question, option_a to option_d, correct_answer, explanation','Quiz questions'],['lab_topics','id, title, content, instructions, category, order_number','Practice material']],[85,220,146]),
 P('Only fields required to explain the source interactions are summarized. Column types, keys, indexes, defaults, and migration state should be taken from the deployed database export. The application expects the existing learning schema to be provisioned; installing Python dependencies alone does not create all learning tables.'))

add('DATABASE DICTIONARY AND TRANSACTIONS','CHAPTER 9',
 T('Table 9.2 Progress and operational entities',['Entity group','Application use'],[
 ['progress','user_id, module_name, module_id, progress_percentage, status, last_activity'],['Attempt tables','simulation_attempts, challenge_attempts, quiz_attempts, lab_attempts'],['content_overrides','JSON content keyed by kind and item_id'],['reports','user_id, report_type, title, report_data, generated_at'],['certificates','user_id, certificate_number, title, issue_date, score'],['certificate_verifications','certificate_id and verification_code'],['platform_settings','Named values for platform name and announcement'],['audit_events','Actor, action, target, and change details'],['Recovery storage','password_reset_tokens and password_reset_limits']],[145,306]),
 *S('9.9 Transaction Boundaries','The repository context manager commits on normal completion, rolls back on exceptions, and closes the cursor and connection. Completion recording locks the user row before checking existing completed progress. Certificate issuance similarly locks the user before checking whether a certificate already exists. Recovery locks a matching valid token during password replacement and removes all reset links for that account.'))

add('PROGRESS AND SCORING ALGORITHMS','CHAPTER 9',
 *S('9.10 Completion and Points','For each published item, the summary looks up progress for its module and identifier. An item counts as complete when recorded progress is at least 100 percent. Points are summed from the currently published completed items. The overall progress and the dashboard security score are both calculated from the completed item count divided by the published item count, rounded to a whole percentage.'),
 P('Overall progress = round(100 x completed published items / total published items). When there are no published items, the percentage is zero. The security score is therefore a learning completion indicator. It is not a measured estimate of device security or a prediction of real-world attack resistance.'),
 *S('9.11 Managed Activity Grading','The backend validates that the submitted list has exactly one valid index per question. Each selected index is compared with the stored correct answer. Passing requires every result to be correct. A passing response returns the activity points; persistent completion is awarded only for an active signed-in account and only once. This differs from a partial-credit quiz scoring policy.'),
 *S('9.12 Ranking and Badges','The leaderboard orders active learner accounts by points, then completed items, then username. Badges are computed from conditions such as completing a first lesson, all published lessons, or at least one challenge, simulation, quiz, or lab. These rules should be explained to users so changes in catalog publication are understandable.'))

add('AUTHENTICATION AND RECOVERY ALGORITHMS','CHAPTER 9',
 *S('9.13 Registration and Login','Registration checks the input structure, username length, email form, and password analysis score. The role is forced to user. The database layer checks for duplicate usernames and emails and stores a generated password hash. Login searches by username or email and accepts only a unique match. On success the application clears the previous session, records the user identifier, and generates a session verification token.'),
 *S('9.14 Reset Link Flow','A recovery request validates its identifier, checks limits and configuration, and locates a unique account. The service generates a random token, stores its SHA-256 digest with an expiry, and sends the raw token only in the reset link. The normal response does not disclose whether the account exists. On reset, the service checks token shape, password length and strength, rate limits, and an unexpired stored digest. A valid request replaces the password hash and deletes all reset tokens for that user.'),
 *S('9.15 Current Limitation','The authentication source retains a compatibility fallback for older plaintext passwords. New registration and recovery create hashes, but legacy credential storage should be migrated and the fallback removed before treating the installation as fully hardened. This is a source-level limitation rather than a claim that every existing account uses plaintext.'))

add('IMPLEMENTATION OVERVIEW','CHAPTER 10',
 *S('10.1 Request Integration','create_app configures Flask, points its static folder at frontend, registers the feature blueprints, and defines core routes. The root route serves index.html and a path route serves the remaining frontend files. Browser scripts call API endpoints rather than connecting directly to MySQL. The application uses HTTP-only and Strict SameSite session cookies; secure cookies can be enabled for an HTTPS deployment.'),
 *S('10.2 Managed Content','The repository normalizes lessons, simulations, challenges, quizzes, and labs into a common representation. The administrator edits fields such as title, body, difficulty, ordering, points, objectives, and questions. A whitelist maps recognized content kinds to known table names. Content metadata is stored in content_overrides, while quiz question rows use the existing quiz_questions table.'),
 *S('10.3 Source and Interface Evidence','The following interface figures show actual project pages rendered from the frontend files. They illustrate visible design and learning content. They do not demonstrate a successful live login, database update, or end-to-end administrative action. Those behaviors need service tests with the configured database. Selected source excerpts then document the backend mechanisms without reproducing the entire codebase.'))

add('LANDING AND ACCOUNT INTERFACES','CHAPTER 10',('screens',[('home','Fig 10.1 Cyber Master landing page'),('login','Fig 10.2 Learner and administrator sign in')]),
 P('The landing page introduces the platform. The sign-in form accepts a username or email and password. Successful authentication determines account access through the server; interface appearance alone does not determine a user role.'))
add('LEARNING INTERFACES','CHAPTER 10',('screens',[('password-lesson','Fig 10.3 Password security lesson'),('network-lesson','Fig 10.4 Network security lesson')]),
 P('The lesson pages use topic-based sections, illustrations, and practice questions. These standalone pages contain custom instructional content and interactions in addition to the common managed catalogs.'))
add('REGISTRATION AND INCIDENT RESPONSE','CHAPTER 10',('screens',[('register','Fig 10.5 Public account registration'),('incident-lesson','Fig 10.6 Incident response lesson')]),
 P('Public registration creates a learner account. The incident response lesson organizes detection, triage, containment, recovery, and reporting concepts into an instructional workflow.'))

add('CONTENT LIFECYCLE AND USER RECORDS','CHAPTER 10',
 *S('10.4 Publication Lifecycle','An administrator creates or edits a content item, validates its text and question fields, and selects draft, published, or archived state. The public content endpoint returns only published non-deleted items. Correct-answer fields are removed from managed catalog responses. Deleting through the editor hides the item and retains its record and metadata so historical attempts can remain meaningful.'),
 *S('10.5 Learning Reports','A signed-in learner can save a report title and a serialized snapshot of current learning data. Listing reports returns that account\'s records. Opening a report checks both the report identifier and the current user identifier. This protects against accessing another learner\'s saved report by guessing a numeric record identifier.'),
 *S('10.6 Certificate Lifecycle','The server checks completion against the published catalog before issuing a certificate. It serializes issuance per user, avoids creating another certificate when one already exists, and generates a random CM-prefixed number. A matching verification record supports the public code lookup. The returned certificate information identifies the course title, issue date, and username. The mechanism confirms a stored issuance record; it is not a digital signature over a PDF.'))

def codepart(file,start,end=None):
    text=(ROOT/file).read_text(encoding='utf-8')
    a=text.index(start)
    b=text.index(end,a+len(start)) if end else len(text)
    return text[a:b].strip()

add('APPLICATION CONFIGURATION SOURCE','CHAPTER 10',
 P('The excerpt shows how the application creates its frontend location, session secret, cookie policy, and feature registration. Environment configuration can provide a stable secret across restarts. The default random secret is appropriate for a temporary local run but invalidates prior sessions when the process restarts.'),
 ('code','Backend/app.py',codepart('Backend/app.py','def create_app():','    @app.get("/api/health")')),
 P('The full source also defines health, authentication, password analysis, scanner, and static-serving routes. A production deployment should use a production WSGI server and HTTPS rather than exposing the debug development server.'))

add('AUTHENTICATION SOURCE','CHAPTER 10',
 P('The credential lookup uses parameters for the user-supplied identifier and limits the number of matches. A single matching account is required. The selected excerpt also shows the legacy plaintext compatibility check discussed in the limitations section.'),
 ('code','Backend/routes/auth.py',codepart('Backend/routes/auth.py','def authenticate_user','        # Never send password')),
 P('After validation, the function removes the password before returning the user object and closes the cursor and connection in a finally block. The outer login route additionally checks whether the account is enabled before creating the session.'))

add('COMPLETION RECORDING SOURCE','CHAPTER 10',
 P('The completion function locks the account row, maps content kinds to their attempt tables, and checks for an existing completed progress record. The excerpt is taken from the current implementation. Long source lines are wrapped for print readability.'),
 ('code','Backend/services/admin_repository.py',codepart('Backend/services/admin_repository.py','def record_completion','\n\ndef reports')),
 P('Returning false for an existing completion allows the frontend to display a passed result without implying that another award was added. The caller runs this function inside the repository transaction.'))

add('CERTIFICATE SOURCE','CHAPTER 10',
 P('Certificate issuance is based on the server summary, not a browser flag. The source checks eligibility, serializes requests per user, and inserts the certificate and verification records only when there is no existing certificate.'),
 ('code','Backend/routes/learner.py',codepart('Backend/routes/learner.py',"@learner_bp.route('/api/learner/certificate'","@learner_bp.get('/api/certificates")),
 P('The verification endpoint accepts a bounded code and joins certificate, verification, and user records. Unknown codes return valid false. A future certificate policy could store a course version and an immutable completion snapshot alongside the issuance.'))

add('VALIDATION AND TRANSACTION SOURCE','CHAPTER 10',
 P('Validation rejects unknown content kinds, unsuitable titles, invalid publication states, excessive text, and out-of-range points or positions. Later checks validate the question list, choices, answer index, explanation, and complete serialized size.'),
 ('code','Backend/routes/admin.py',codepart('Backend/routes/admin.py','def validate(data):',"    questions=data.get")),
 ('code','Backend/services/admin_repository.py',codepart('Backend/services/admin_repository.py','@contextmanager','\n\ndef rows')),
 P('The context manager guarantees cursor and connection cleanup. Exceptions trigger rollback rather than leaving a partly completed write operation.'))

add('SOFTWARE TESTING STRATEGY','CHAPTER 11',
 *S('11.1 Testing Approach','Verification combines isolated automated checks, database integration checks, source review, and planned browser acceptance tests. The automated suite in Backend/tests contains validation and password recovery tests that can run with mocked persistence and mail. A separate opt-in group exercises administrative and learner workflows against MySQL with rollback-only test writes.'),
 *S('11.2 Black Box Testing','Inputs are selected from valid and invalid classes: a JSON object versus a list, a known content kind versus an unknown kind, a valid reset token versus a malformed token, and a unique account match versus an absent or ambiguous match. Boundary cases include password length, title length, answer indices, and publication state. Expected responses are defined before judging an outcome.'),
 *S('11.3 White Box Testing','Tests inspect sensitive internal effects such as hashing the reset token before storage, generating a password hash, deleting outstanding account reset links, requiring expiry conditions, and calling STARTTLS in the mocked sender. The test suite also verifies that public registration cannot create an administrator.'),
 P('Passing isolated tests provides evidence about those paths. It does not establish complete application correctness, browser compatibility, SMTP deliverability, load capacity, or resistance to every security attack.'))

add('AUTOMATED TEST EXECUTION RESULTS','CHAPTER 11',
 T('Table 11.1 Test execution summary',['Group','Discovered','Passed','Skipped','Failed / errors'],[
 ['Validation and registration','2','2','0','0 / 0'],['Password recovery','11','11','0','0 / 0'],['MySQL integration','4','0','4','0 / 0'],['Total','17','13','4','0 / 0']],[150,70,65,65,101]),
 *S('11.4 Execution Record','The existing unittest suite was executed during report preparation on 5 November 2026. Seventeen tests were discovered: thirteen passed and four were skipped. There were no failures or errors in that run. The MySQL group was skipped because the opt-in database test setting was not enabled. Consequently, no current passing integration result is asserted for that group.'),
 *S('11.5 Scope of the Evidence','Database and mail calls in the recovery tests are mocked. No real recovery email was sent by the test run. The simulated SMTP failure case intentionally records an error message while the test verifies the generic response; that message does not represent a failing test. Browser screenshots in this report are interface evidence rather than proof of the database workflows.'),
 P('Before submission, the operator should run the database group against the intended schema and accounts, record its results, and complete the browser acceptance checklist. Any failure should be resolved and retested rather than replaced with a presumed pass.'))

add('PASSWORD RECOVERY TEST CASES','CHAPTER 11',
 T('Table 11.2 Executed recovery checks',['Case','Stimulus and expected result','Result'],[
 ['TC01','Unique email: send link, store token digest only','Passed'],['TC02','Unknown account: generic response, no mail','Passed'],['TC03','Username: send to its registered email','Passed'],['TC04','Ambiguous username: no reset message sent','Passed'],['TC05','Invalid request or missing mail setup: reject','Passed'],['TC06','Valid reset: hash password and remove all links','Passed'],['TC07','Expired or used link: password stays unchanged','Passed'],['TC08','Malformed token or weak password: reject','Passed'],['TC09','Rate limit reached: HTTP 429, no mail','Passed'],['TC10','Mail failure: generic response, remove token','Passed'],['TC11','Sender: configured origin and STARTTLS used','Passed']],[45,335,71]),
 P('These cases correspond to the eleven tests in test_password_recovery.py. They use a Flask test client and mocked database and mail operations. The checks establish expected local behavior for the exercised branches, while real SMTP connectivity and database permissions remain separate integration concerns.'))

add('ADMINISTRATION AND DATABASE TEST CASES','CHAPTER 11',
 T('Table 11.3 Existing validation and integration coverage',['Case','Coverage','Run status'],[
 ['TC12','Reject invalid content payloads','Passed'],['TC13','Ignore admin role on public registration','Passed'],['TC14','Deny anonymous admin; reject malformed content','Skipped: MySQL'],['TC15','All content types: draft, publish, grade, remove, duplicate award','Skipped: MySQL'],['TC16','Settings, account restrictions, self-protection','Skipped: MySQL'],['TC17','Registration, login, progress, reports, certificate verification','Skipped: MySQL']],[45,295,111]),
 *S('11.6 Database Test Conditions','The opt-in suite requires a working database, an administrator account, another account, and the expected content tables. Test writes are held in a transaction and rolled back. The suite should be run on a suitable test database or a controlled copy before a submission demonstration. It should not be described as a clean installation test, because it expects existing schema and records.'),
 P('The covered sequence includes correct-answer hiding, unpublished-content rejection, repeat completion handling, access restrictions, saved report ownership, and duplicate certificate prevention. Until executed in the intended database environment, those checks remain planned execution work rather than recorded passes.'))

add('BROWSER ACCEPTANCE TEST PLAN','CHAPTER 11',
 T('Table 11.4 Manual acceptance checklist',['Case','Procedure and acceptance condition','Status'],[
 ['UAT01','Register, then sign in by username and email; correct dashboard opens','Pending'],['UAT02','Open ten lessons; headings, images, navigation, quizzes remain usable','Pending'],['UAT03','Complete a managed item; reload and verify progress persistence','Pending'],['UAT04','Repeat completion; points and completed count do not increase twice','Pending'],['UAT05','Publish and archive an item; learner catalog reflects its state','Pending'],['UAT06','Save and reopen a report; another account cannot read it','Pending'],['UAT07','Complete all items; issue once and verify certificate code','Pending'],['UAT08','Use a real reset email; expiry and one-time use behave correctly','Pending'],['UAT09','Test playback controls, language choices, and translation failure','Pending'],['UAT10','Check keyboard navigation and narrow-screen layout','Pending']],[45,335,71]),
 P('The screenshots establish that selected frontend pages can be rendered. The checklist above covers interactions and persistence that screenshots cannot establish. Browser names, device dimensions, dates, and actual results should be recorded when these tests are performed.'))

add('DEPLOYMENT AND CURRENT LIMITATIONS','CHAPTER 11',
 *S('11.7 Deployment Preparation','Configure the database connection, provision the learning schema, and supply a stable private session secret. Public deployment requires a production WSGI server, HTTPS, secure cookies, and a defined backup process. The source\'s direct run entry starts a local Flask debug server and is intended for development. SMTP credentials and the trusted public URL must be configured before recovery emails can work.'),
 *S('11.8 Implementation Limits','The authentication code contains a legacy plaintext fallback. The server-side system scanner reports the server host rather than a remote learner machine. URL and file demonstrations should be understood according to their implemented checks, not treated as antivirus or reputation guarantees. The current activity completion policy requires all managed questions to be correct and does not provide a configurable partial-credit threshold.'),
 *S('11.9 Further Verification','Managed submission currently lacks the explicit session-token comparison used by learner report writes and administrative changes; review consistent request protection before public hosting. Translation depends on an external endpoint and may fail or be limited. The leaderboard repeatedly builds account snapshots and needs scale testing. No measured load-test or accessibility-conformance result is claimed in this report.'))

add('CONCLUSION','CHAPTER 12',
 *S('12.1 Project Summary','Cyber Master brings cybersecurity lessons, controlled practice, assessment, and learning records into one web application. Its browser interface supports a beginner-friendly learning path, while Flask and MySQL provide shared services and persistence. The administrator panel allows common content changes and publication decisions without rewriting every instructional page.'),
 *S('12.2 Main Contributions','The implementation connects five managed activity categories with common validation and answer checking. Account-based progress supports points, badges, rankings, saved reports, and completion-based certificate issuance. Password recovery uses expiring hashed tokens, and read-aloud features provide another way to consume learning content. Transactional completion recording and soft removal preserve the integrity and continuity of learning records.'),
 *S('12.3 Evaluation','The recorded isolated test run passed thirteen checks, with four MySQL integration checks skipped. This supports the tested validation and recovery behavior while leaving database, browser, and deployment verification as distinct tasks. Cyber Master provides a substantial foundation for a college cybersecurity education project. Its next development stage should focus on consistent security controls, reproducible database setup, broader accessibility testing, and measured evaluation with learners.'))

add('FUTURE ENHANCEMENTS','CHAPTER 13',
 *S('13.1 Course Versions and Richer Assessment','Store an explicit course version with certificates and learning reports so later publication changes do not alter the meaning of an earlier award. Add configurable pass thresholds, partial credit, attempts history, and per-question learning analytics. These changes should distinguish a practice retry from a formally assessed attempt.'),
 *S('13.2 Hardening and Deployment','Migrate older passwords to hashes and remove plaintext compatibility. Apply a consistent mutation-protection policy across APIs, add reviewed database migrations, and improve production deployment instructions. Extend automated integration coverage using isolated, reproducible database fixtures and verify backup restoration.'),
 *S('13.3 Accessibility and Language','Review keyboard focus, labels, text contrast, and assistive-technology behavior. Improve pronunciation and passage segmentation in read-aloud. Consider reviewed translations stored with lessons so language access is not fully dependent on a third-party endpoint. A dedicated multilingual content review process would improve accuracy.'),
 *S('13.4 Learning Evaluation and Scale','Conduct an authorized learner study with a defined sample, pre- and post-assessment, and feedback on usability. Optimize summary and leaderboard queries after measuring real usage. Additional safe scenarios can extend the curriculum while retaining clear boundaries between educational simulation and real system testing.'))

add('BIBLIOGRAPHY','APPENDIX A',
 P('[1] Pallets. Flask Documentation, Quickstart. Official documentation for routes, requests, responses, and sessions. https://flask.palletsprojects.com/en/stable/quickstart/'),
 P('[2] Oracle. MySQL Connector/Python Developer Guide. Official documentation for Python connections, cursor execution, and transactions. https://dev.mysql.com/doc/connector-python/en/'),
 P('[3] OWASP Foundation. Forgot Password Cheat Sheet. Guidance on reset messages, token generation, token storage, and expiry. https://cheatsheetseries.owasp.org/cheatsheets/Forgot_Password_Cheat_Sheet.html'),
 *S('A.1 Project Source Material','Cyber Master application source: Backend/app.py; database.py; routes/auth.py; routes/admin.py; routes/learner.py; routes/progress.py; routes/password_recovery.py; routes/voice.py; services/admin_repository.py; the frontend HTML, CSS, and JavaScript files; and the existing unittest files. The source is the basis for the implementation descriptions, conceptual diagrams, and selected code excerpts.'),
 P('The online references listed above were consulted on 5 November 2026. The implementation descriptions refer to the project source available for this report. Official documentation explains the underlying tools; the source excerpts identify how those tools are applied in Cyber Master.'))

add('USER MANUAL FOR INSTALLATION','APPENDIX B',
 *S('B.1 Prepare the Environment','Install a compatible Python runtime and MySQL. Obtain the project files and the required cyber_master schema or database export. Install the packages listed in Backend/requirements.txt. Configure database host, username, password, and database name in the backend environment. Keep credentials private and do not include the environment file in a public submission archive.'),
 *S('B.2 Start the Application','Start MySQL, then run Backend/app.py from the project environment. Open http://127.0.0.1:5000/login.html in the browser for the documented local setup. The health endpoint /api/health can confirm that Flask is responding, but a healthy Flask response does not confirm that MySQL is configured correctly.'),
 *S('B.3 Prepare Content and Administration','Use an existing administrator account. If required, a maintainer can promote a registered account using Backend/manage_admin.py with the intended account identifier. Review the published content set in the admin panel. Backend/sync_simulations.py can add missing default scenarios without replacing existing edits or archived entries. Source-code copies do not contain a live database backup.'),
 *S('B.4 Optional Services','Configure SMTP and a trusted public URL using the recovery environment example before testing real reset mail. External translation needs internet access. Voice synthesis and translation should be tested separately because offline voices do not supply offline translated lesson text.'))

add('USER MANUAL FOR LEARNERS','APPENDIX B',
 *S('B.5 Register and Sign In','Open the registration page, enter a username, email, and suitable password, and submit. Return to login and use the username or registered email. If the account is disabled, contact the platform administrator. Forgotten passwords are handled through the Forgot password page when the installation has working mail configuration.'),
 *S('B.6 Study and Practice','Use the lesson overview to select a topic. Read the explanations and use the available interactions. Open simulations, challenges, quizzes, or practice labs from the navigation. For managed activities, answer every question and submit. Review the explanation after a wrong answer and retry. Stay signed in when personal progress should be saved.'),
 *S('B.7 Review Learning Records','Open progress and achievements to inspect completion and badges. The leaderboard compares active learner accounts using the implemented point and completion rules. Save a report with a meaningful title when a snapshot is needed. When all published activities are complete, request the course certificate. Use its verification code to confirm the stored issuance record.'),
 *S('B.8 Listen to Content','Choose Read aloud and select an available voice or language. Use pause or resume, stop, and the speed control as needed. If translated speech is unavailable, check connectivity and the displayed error. Never treat speech output as a substitute for checking the accuracy of security instructions.'))

add('USER MANUAL FOR ADMINISTRATORS','APPENDIX B',
 *S('B.9 Maintain the Catalog','Sign in using an administrator account and open the separate admin interface. Select a content category, create or edit an item, enter the material, and check the questions and answer choices. Save as draft for review. Publish when ready, then verify the learner view. Archive material that should no longer appear. Removing an item preserves the historical records while hiding it from catalogs.'),
 *S('B.10 Manage Access and Records','Use account controls carefully to change another account\'s role or enabled state. Review completion reports and audit history after significant changes. The current administrator cannot disable or demote their own account through the interface. Backups and database restoration are maintained outside the content editor.'),
 T('Table B.1 Troubleshooting guide',['Symptom','Action'],[
 ['Learning database unavailable','Check MySQL, connection settings, permissions, and schema'],['Session verification failed','Reload and sign in again; use the current session'],['Recovery unavailable','Check SMTP setup and the trusted public URL'],['Certificate not eligible','Complete every currently published activity'],['Content missing','Check publication state, archive status, and ordering'],['Speech or translation fails','Check audio controls, voice availability, and internet']],[155,296]))

# Give each captured interface its own readable page.
interface_notes={
 'home':('BEST PRACTICES LESSON INTERFACE','The final lesson brings together password safety, multi-factor authentication, phishing protection, updates, network security, data protection, backups, and incident reporting. This page supports revision after the preceding topics. Its questions help a learner review everyday decisions. The figure illustrates the instructional interface rather than proving a stored learning result.'),
 'login':('SIGN IN INTERFACE','The sign-in form accepts a username or registered email and password. The backend verifies credentials and the enabled state before creating a session. The recovery link supports forgotten passwords when mail is configured. A separate registration link supports new learners. Roles come from the server account, not the appearance of the page.'),
 'password-lesson':('PASSWORD LESSON INTERFACE','The password lesson connects explanations of credential risks with safe habits, a checker, and questions. Read-aloud controls offer voice choice, playback, and reading speed. The page includes password attacks, passphrases, password managers, and multi-factor authentication. It is a custom standalone instructional page rather than a generic database editor view.'),
 'network-lesson':('NETWORK LESSON INTERFACE','The network security lesson covers fundamentals, devices, network models, threats, firewalls, Wi-Fi, protocols, and incident handling. Illustrative assets help explain topology and packet movement. The material is followed by a topic quiz. These educational diagrams do not establish that the platform has tested or secured the network used by the learner.'),
 'register':('REGISTRATION INTERFACE','Public registration collects account details needed for sign-in and persistent learning records. The backend checks the username, email, password, and duplicate accounts. It forces the role to user, including when a request attempts to specify an administrator role. A full acceptance test must also verify persistence, password hashing, and subsequent sign-in.'),
 'incident-lesson':('INCIDENT RESPONSE LESSON INTERFACE','The incident response lesson organizes preparation, detection, triage, evidence preservation, containment, eradication, recovery, communication, and reporting. Its case study connects the lifecycle with a recognizable security event. The material explains decisions and escalation; the page does not conduct a live incident investigation on behalf of the learner.')}
expanded=[]
for pg in pages:
    shot=next((it for it in pg['items'] if it[0]=='screens'),None)
    if not shot:
        expanded.append(pg);continue
    for name,caption in shot[1]:
        if name=='home':caption='Fig 10.1 Cybersecurity best practices lesson'
        title,note=interface_notes[name]
        expanded.append(dict(title=title,chapter=pg['chapter'],items=[('screens',[(name,caption)]),P(note)]))
pages=expanded

# Drawing helpers and deterministic academic page layout.
def para(c,text,y,style=BODY,x=L,width=WIDTH):
    p=Paragraph(text,style);_,h=p.wrap(width,1000)
    if y-h<BOTTOM:raise ValueError('Page overflow: '+text[:90]+' at '+str(y-h))
    p.drawOn(c,x,y-h);return y-h-style.spaceAfter

def box(c,x,y,w,h,text,size=10):
    c.setStrokeColor(colors.black);c.setLineWidth(.7);c.setFillColor(colors.white);c.rect(x,y,w,h,fill=1)
    style=ParagraphStyle('box',fontName='TNR',fontSize=size,leading=size+3,alignment=TA_CENTER)
    p=Paragraph(text,style);_,ph=p.wrap(w-12,h);p.drawOn(c,x+6,y+(h-ph)/2)
    c.setFillColor(colors.black)

def arrow(c,a,b,label=''):
    x1,y1=a;x2,y2=b;c.setLineWidth(.7);c.line(x1,y1,x2,y2)
    ang=math.atan2(y2-y1,x2-x1);s=5
    c.line(x2,y2,x2-s*math.cos(ang-.5),y2-s*math.sin(ang-.5));c.line(x2,y2,x2-s*math.cos(ang+.5),y2-s*math.sin(ang+.5))
    if label:c.setFont('TNR',8);c.drawCentredString((x1+x2)/2,(y1+y2)/2+5,label)

def diagram(c,kind,y):
    h=265 if kind not in ('sequence','activity','er') else 310
    ox=L;oy=y-h
    c.saveState();c.translate(ox,oy);c.scale(WIDTH/451,1)
    if kind=='architecture':
        box(c,45,215,360,40,'Browser<br/>HTML CSS JavaScript')
        box(c,45,135,360,42,'Flask application<br/>Routes Validation Sessions')
        box(c,45,55,210,40,'MySQL<br/>Content Accounts Learning Records')
        box(c,285,55,120,40,'SMTP and<br/>Translation')
        arrow(c,(225,215),(225,177),'HTTP and JSON');arrow(c,(145,135),(145,95),'SQL');arrow(c,(345,135),(345,95),'Optional services')
    elif kind=='context':
        box(c,145,110,160,55,'0<br/>CYBER MASTER',12)
        for x,yy,w,tx in [(0,185,110,'Learner'),(340,185,110,'Administrator'),(0,20,110,'Email service'),(340,20,110,'Certificate viewer')]:box(c,x,yy,w,40,tx)
        arrow(c,(110,200),(145,150),'Study / answers');arrow(c,(340,200),(305,150),'Content / access');arrow(c,(160,110),(110,55),'Reset link');arrow(c,(340,55),(300,110),'Code lookup')
        box(c,170,15,120,35,'Translation service');arrow(c,(225,110),(225,50),'Passage / text')
    elif kind=='dfd':
        for x,yy,tx in [(0,205,'1 Account access'),(160,205,'2 Content delivery'),(320,205,'3 Answer checking'),(0,85,'4 Progress reports'),(160,85,'5 Administration'),(320,85,'MySQL records')]:box(c,x,yy,130,40,tx)
        arrow(c,(130,225),(160,225));arrow(c,(290,225),(320,225));arrow(c,(385,205),(385,125),'Results');arrow(c,(290,105),(320,105),'Changes');arrow(c,(65,205),(65,125),'Identity')
        c.line(385,85,385,45);c.line(385,45,65,45);arrow(c,(65,45),(65,85));c.setFont('TNR',8);c.drawCentredString(225,50,'Learning records')
        c.setFont('TNR',9);c.drawCentredString(225,15,'Learner requests enter processes 1 to 4; admin changes enter process 5')
    elif kind=='usecase':
        box(c,100,15,255,240,'')
        c.setFont('TNRB',11);c.drawCentredString(227,238,'Cyber Master')
        box(c,0,115,75,50,'Learner');box(c,375,115,75,50,'Admin')
        for yy,tx in [(185,'Study and submit'),(135,'View progress and reports'),(85,'Request certificate'),(35,'Manage content and access')]:
            c.setFillColor(colors.white);c.ellipse(120,yy,335,yy+32,fill=1);c.setFillColor(colors.black);c.setFont('TNR',10);c.drawCentredString(227.5,yy+12,tx)
        for yy in (201,151,101):arrow(c,(75,140),(120,yy))
        arrow(c,(375,140),(335,51));arrow(c,(375,145),(335,151))
    elif kind=='sequence':
        xs=[40,160,280,410];names=['Browser','Flask route','Repository','MySQL']
        for x,n in zip(xs,names):box(c,x-37,265,74,30,n);c.setDash(3,3);c.line(x,255,x,15);c.setDash()
        for a,b,yy,tx in [(0,1,235,'1 Submit answers'),(1,2,200,'2 Load content'),(2,3,165,'3 Read and lock'),(3,2,130,'4 Content / progress'),(2,3,95,'5 Record if new'),(1,0,45,'6 Feedback and award status')]:arrow(c,(xs[a],yy),(xs[b],yy),tx)
    elif kind=='collaboration':
        box(c,0,180,140,45,'Browser controller');box(c,300,180,145,45,'Route handler')
        box(c,0,40,140,45,'Current account');box(c,300,40,145,45,'Repository / MySQL')
        arrow(c,(140,202),(300,202),'1 answers');arrow(c,(300,185),(140,70),'2 resolve identity');arrow(c,(370,180),(370,85),'3 load 4 grade 5 record');arrow(c,(300,220),(140,220),'6 feedback')
    elif kind=='activity':
        c.setFillColor(colors.black);c.circle(225,303,4,fill=1);arrow(c,(225,299),(225,285))
        box(c,100,255,250,30,'Select and study a published item');arrow(c,(225,255),(225,235))
        box(c,100,205,250,30,'Submit and validate responses');arrow(c,(225,205),(225,190))
        p=c.beginPath();p.moveTo(225,190);p.lineTo(260,165);p.lineTo(225,140);p.lineTo(190,165);p.close();c.drawPath(p)
        c.setFont('TNR',9);c.drawCentredString(225,162,'Correct?');c.drawString(165,171,'No')
        c.line(190,165,60,165);c.line(60,165,60,270);arrow(c,(60,270),(100,270))
        arrow(c,(225,140),(225,125));c.drawString(235,134,'Yes')
        box(c,100,95,250,30,'Save once for an active account');arrow(c,(225,95),(225,75))
        box(c,100,45,250,30,'Review progress and certificate eligibility');arrow(c,(225,45),(225,30));c.circle(225,23,6);c.circle(225,23,3,fill=1)
    elif kind=='er':
        for x,yy,w,tx in [(160,245,130,'USERS<br/>id'),(0,145,130,'PROGRESS / ATTEMPTS<br/>user_id, module, item'),(160,145,130,'REPORTS<br/>user_id, report_data'),(320,145,130,'CERTIFICATES<br/>user_id, number'),(0,40,130,'CONTENT TABLES<br/>id, kind'),(160,40,130,'OVERRIDES<br/>kind, item_id'),(320,40,130,'VERIFICATIONS<br/>certificate_id, code')]:box(c,x,yy,w,45,tx,9)
        arrow(c,(200,245),(65,190),'1 to many');arrow(c,(225,245),(225,190),'1 to many');arrow(c,(250,245),(385,190),'1 to many');arrow(c,(385,145),(385,85),'1 to many');arrow(c,(65,145),(65,85),'Logical link');arrow(c,(130,62),(160,62),'Metadata')
    c.restoreState();return y-h-8

def table(c,item,y):
    _,caption,headers,rows,widths=item
    if caption.startswith('Table 3.1'):widths=[100,130,221]
    y=para(c,html.escape(caption),y,CAP)
    style=ParagraphStyle('cell',fontName='TNR',fontSize=10,leading=13)
    data=[[Paragraph(html.escape(str(v)),style) for v in row] for row in [headers]+rows]
    widths=[v*WIDTH/sum(widths) for v in widths] if widths else [WIDTH/len(headers)]*len(headers)
    tbl=Table(data,colWidths=widths)
    tbl.setStyle(TableStyle([('GRID',(0,0),(-1,-1),.5,colors.HexColor('#D9D9D9')),('BACKGROUND',(0,0),(-1,0),colors.HexColor('#E9E9E9')),('VALIGN',(0,0),(-1,-1),'MIDDLE'),('LEFTPADDING',(0,0),(-1,-1),7),('RIGHTPADDING',(0,0),(-1,-1),7),('TOPPADDING',(0,0),(-1,-1),6),('BOTTOMPADDING',(0,0),(-1,-1),6)]))
    _,h=tbl.wrap(WIDTH,1000)
    if y-h<BOTTOM:raise ValueError('Table overflow '+caption)
    tbl.drawOn(c,L,y-h);return y-h-15

def code(c,item,y):
    _,file,src=item;y=para(c,html.escape(file),y,SMALL)
    lines=[]
    for ln in src.splitlines():
        if not ln.strip():continue
        lines+=textwrap.wrap(ln,width=84,expand_tabs=False,replace_whitespace=False,drop_whitespace=False,subsequent_indent='    ') or ['']
    font=8.4;leading=11
    if len(lines)*leading>y-BOTTOM:font=7.7;leading=10
    if len(lines)*leading>y-BOTTOM:raise ValueError('Code overflow '+file+' '+str(len(lines)))
    c.setFont('Courier',font)
    for ln in lines:c.drawString(L,y-leading,ln);y-=leading
    return y-15

def screens(c,item,y):
    for name,cap in item[1]:
        p=TMP/'screens'/f'{name}.png'
        if not p.exists():raise FileNotFoundError(p)
        ir=ImageReader(str(p));iw,ih=ir.getSize();hh=WIDTH*ih/iw
        c.drawImage(ir,L,y-hh,width=WIDTH,height=hh);y-=hh+7;y=para(c,cap,y,CAP);y-=8
    return y

prelims=10
pdf=OUT/'Cyber_Master_Project_Report.pdf'
c=canvas.Canvas(str(pdf),pagesize=A4,pageCompression=1)
c.setTitle('Cyber Master Project Report');c.setAuthor('');c.setSubject('Bachelor of Computer Applications project report')
def footer(num,front=False):
    c.setLineWidth(.4);c.line(L,H-52,W-R,H-52);c.line(L,53,W-R,53)
    c.setFont('TNR',9);c.drawString(L,39,'Department of Computer Science, Seshadripuram College, Bengaluru 20')
    c.setFont('TNR',10);c.drawString(L,H-45,'CYBER MASTER');c.drawRightString(W-R,H-45,str(num))
def fronttitle(title):return para(c,title,TOP,TITLE)-24
def center(text,y,size=12,leading=18):
    st=ParagraphStyle('center',fontName='TNR',fontSize=size,leading=leading,alignment=TA_CENTER)
    return para(c,text,y,st)
college='SESHADRIPURAM COLLEGE'
address='27, Nagappa Street, Seshadripuram, Bengaluru 560 020<br/>Affiliated to Dr. Manmohan Singh Bengaluru City University<br/>ISO 9001:2015 Certified<br/>Recognized under Sections 2(f) and 12(B) of the UGC Act, 1956<br/>AICTE Approved  |  NAAC Grade A++<br/>www.spmcollege.ac.in  |  www.pg.spmcollege.ac.in'
for outer in [True,False]:
    y=TOP-12;y=center('<b>CYBER MASTER</b>',y,20,26);y=center('CYBERSECURITY LEARNING AND AWARENESS PLATFORM',y-3,13,18)
    y=center('A project report submitted in partial fulfillment of the requirements<br/>for the award of the degree of',y-24)
    y=center('<b>BACHELOR OF COMPUTER APPLICATIONS</b>',y-9,14,20)
    y=center('of<br/>Dr. Manmohan Singh Bengaluru City University',y-4)
    y=center('By<br/><br/>Student Name ______________________________<br/>USN ______________________________',y-23)
    y=center('Under the Guidance of<br/><br/>Guide Name ______________________________<br/>Designation ______________________________',y-17)
    y=center('<b>'+college+'</b>',y-27,16,22);y=center(address,y-2,10,14);center('2026 27',y-15,12,18);c.showPage()

y=fronttitle('CERTIFICATE');y=center('<b>'+college+'</b>',y,15,21);y=center(address,y,10,14)
y=para(c,'This is to certify that ______________________________, bearing USN ____________________, has completed the project work entitled <b>CYBER MASTER</b> in partial fulfillment of the requirements for the award of the degree of Bachelor of Computer Applications of Dr. Manmohan Singh Bengaluru City University during the academic year 2026 27 under the supervision of the internal guide.',y-30)
y=para(c,'Internal Guide ____________________<br/>Head of the Department ____________________<br/>Principal ____________________',y-40)
para(c,'External Examiner ____________________<br/>Internal Examiner ____________________<br/><br/>Place Bengaluru<br/>Date ____________________',y-35);footer('i',True);c.showPage()
y=fronttitle('DECLARATION')
y=para(c,'I, ______________________________, student of Bachelor of Computer Applications at Seshadripuram College, bearing USN ____________________, declare that the project entitled <b>CYBER MASTER</b> has been carried out by me under the supervision of ______________________________, ______________________________, and is submitted in partial fulfillment of the requirements for the award of the degree of Bachelor of Computer Applications of Dr. Manmohan Singh Bengaluru City University during the academic year 2026 27.',y)
y=para(c,'I declare that this report has not been submitted to another organization or university for the award of any degree or certificate.',y)
para(c,'Place Bengaluru<br/>Date ____________________<br/><br/><br/>Student Name ____________________<br/>Signature ____________________',y-35);footer('ii',True);c.showPage()
y=fronttitle('ACKNOWLEDGEMENT')
for t in ['I express my sincere gratitude to the Principal of Seshadripuram College and the Head of the Department of Computer Science for the opportunity and facilities provided to undertake this project.','I thank my project guide, ______________________________, for guidance, feedback, and encouragement during the development of Cyber Master and preparation of this report.','I also thank the faculty members of the Department of Computer Science for their academic support, and my family and friends for their encouragement. I acknowledge the developers and documentation contributors of the open-source technologies used in this project.']:
    y=para(c,t,y)
para(c,'Student Name ____________________<br/>USN ____________________',y-30);footer('iii',True);c.showPage()
y=fronttitle('ABSTRACT')
abstract='Cyber Master is a web-based cybersecurity learning and awareness platform designed to help students and beginners connect security concepts with guided practice. The platform brings together ten topic-based lessons, simulations, challenges, quizzes, and practice activities. Its learning content covers password safety, phishing, malware, network and web security, cryptography, privacy, incident response, and everyday protective habits.'
abstract2='The application uses HTML, CSS, and JavaScript for the browser interface, Python Flask for application services, and MySQL for persistent storage. Learners can register, sign in, study published activities, submit answers, and review feedback. The backend validates managed submissions and records successful completion against an active account. Progress summaries support points, badges, rankings, saved reports, and course completion certificates with verification codes. A separate administrative interface manages content publication, account access, platform settings, reports, and change history.'
abstract3='Additional features include password recovery through expiring single-use email links and read-aloud controls for learning content. Transactional database operations and duplicate-completion checks support record integrity. Verification combines automated validation and recovery checks with a defined database and browser test plan. The recorded isolated test run passed thirteen checks, while four MySQL integration checks were skipped. Cyber Master provides an integrated foundation for cybersecurity education, with further work identified in security hardening, accessibility, course versioning, and measured learner evaluation.'
for t in [abstract,abstract2,abstract3]:y=para(c,t,y)
footer('iv',True);c.showPage()

# Two contents pages with verified deterministic page references.
for part,(a,b) in enumerate([(0,26),(26,len(pages))]):
    y=fronttitle('TABLE OF CONTENTS' if part==0 else 'TABLE OF CONTENTS CONTINUED')
    for i in range(a,b):
        text=pages[i]['title'].title();style=ParagraphStyle('toc',fontName='TNR',fontSize=10.5,leading=14)
        p=Paragraph(text,style);_,h=p.wrap(WIDTH-35,100)
        p.drawOn(c,L,y-h);c.setFont('TNR',10.5);c.drawRightString(W-R,y-11,str(i+1));y-=max(h,14)+7
    footer(['v','vi'][part],True);c.showPage()

figs=[];tabs=[]
for i,pg in enumerate(pages):
    for item in pg['items']:
        if item[0]=='f':figs.append((item[1],i+1))
        if item[0]=='t':tabs.append((item[1],i+1))
        if item[0]=='screens':figs.extend((cap,i+1) for _,cap in item[1])
for label,entries,num in [('LIST OF FIGURES',figs,'vii'),('LIST OF TABLES',tabs,'viii')]:
    y=fronttitle(label)
    for title,n in entries:
        st=ParagraphStyle('index',fontName='TNR',fontSize=11,leading=15)
        p=Paragraph(title,st);_,h=p.wrap(WIDTH-35,100);p.drawOn(c,L,y-h);c.setFont('TNR',11);c.drawRightString(W-R,y-11,str(n));y-=h+10
    footer(num,True);c.showPage()

for i,pg in enumerate(pages):
    footer(i+1);c.bookmarkPage('p'+str(i+1));c.addOutlineEntry(pg['title'],'p'+str(i+1),0)
    y=TOP;y=para(c,pg['chapter'],y,TITLE)-5;y=para(c,pg['title'],y,TITLE)-20
    for item in pg['items']:
        kind=item[0]
        if kind=='p':y=para(c,html.escape(item[1]),y)
        elif kind=='h':y=para(c,html.escape(item[1]),y,HEAD)
        elif kind=='t':y=table(c,item,y)
        elif kind=='f':y=diagram(c,item[2],y);y=para(c,item[1],y,CAP)-10
        elif kind=='code':y=code(c,item,y)
        elif kind=='screens':y=screens(c,item,y)
    c.showPage()
c.save()
print(json.dumps({'pdf':str(pdf),'body_pages':len(pages),'total_pages':len(pages)+prelims,'figures':len(figs),'tables':len(tabs)}))
