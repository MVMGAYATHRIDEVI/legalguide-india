from datetime import datetime
from flask_sqlalchemy import SQLAlchemy
from werkzeug.security import generate_password_hash, check_password_hash

db = SQLAlchemy()


class User(db.Model):
    __tablename__ = "users"

    id = db.Column(db.Integer, primary_key=True)
    full_name = db.Column(db.String(120), nullable=False)
    email = db.Column(db.String(150), unique=True, nullable=False)
    password_hash = db.Column(db.String(255), nullable=False)
    role = db.Column(db.String(20), nullable=False, default="user")  # "user" or "admin"
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

    saved_topics = db.relationship("SavedTopic", backref="user", lazy=True, cascade="all, delete-orphan")
    search_history = db.relationship("SearchHistory", backref="user", lazy=True, cascade="all, delete-orphan")

    def set_password(self, password):
        self.password_hash = generate_password_hash(password)

    def check_password(self, password):
        return check_password_hash(self.password_hash, password)


class LegalCategory(db.Model):
    __tablename__ = "legal_categories"

    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100), unique=True, nullable=False)
    slug = db.Column(db.String(100), unique=True, nullable=False)
    description = db.Column(db.Text, nullable=False)
    icon = db.Column(db.String(50), nullable=False, default="scale")

    topics = db.relationship("LegalTopic", backref="category", lazy=True, cascade="all, delete-orphan")
    acts = db.relationship("ActSection", backref="category", lazy=True)
    case_laws = db.relationship("CaseLaw", backref="category", lazy=True)
    faqs = db.relationship("FAQ", backref="category", lazy=True)
    guided_questions = db.relationship("GuidedQuestion", backref="category", lazy=True)


class LegalTopic(db.Model):
    __tablename__ = "legal_topics"

    id = db.Column(db.Integer, primary_key=True)
    category_id = db.Column(db.Integer, db.ForeignKey("legal_categories.id"), nullable=False)
    title = db.Column(db.String(180), nullable=False)
    summary = db.Column(db.Text, nullable=False)
    simple_explanation = db.Column(db.Text, nullable=False)
    keywords = db.Column(db.String(300), nullable=False)
    next_steps = db.Column(db.Text, nullable=False)
    source_url = db.Column(db.String(300), nullable=False)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow)

    saved_by = db.relationship("SavedTopic", backref="topic", lazy=True, cascade="all, delete-orphan")


class ActSection(db.Model):
    __tablename__ = "acts_and_sections"

    id = db.Column(db.Integer, primary_key=True)
    category_id = db.Column(db.Integer, db.ForeignKey("legal_categories.id"), nullable=True)
    act_name = db.Column(db.String(200), nullable=False)
    year = db.Column(db.Integer, nullable=True)
    section_number = db.Column(db.String(80), nullable=False)
    title = db.Column(db.String(200), nullable=False)
    plain_summary = db.Column(db.Text, nullable=False)
    status_note = db.Column(db.String(200), nullable=False, default="Verify current status on India Code")
    source_url = db.Column(db.String(300), nullable=False)


class CaseLaw(db.Model):
    __tablename__ = "case_laws"

    id = db.Column(db.Integer, primary_key=True)
    category_id = db.Column(db.Integer, db.ForeignKey("legal_categories.id"), nullable=True)
    case_title = db.Column(db.String(220), nullable=False)
    citation_or_year = db.Column(db.String(120), nullable=False)
    court_name = db.Column(db.String(150), nullable=False)
    key_principle = db.Column(db.Text, nullable=False)
    plain_takeaway = db.Column(db.Text, nullable=False)
    source_url = db.Column(db.String(300), nullable=False)


class FAQ(db.Model):
    __tablename__ = "faqs"

    id = db.Column(db.Integer, primary_key=True)
    category_id = db.Column(db.Integer, db.ForeignKey("legal_categories.id"), nullable=True)
    question = db.Column(db.String(255), nullable=False)
    answer = db.Column(db.Text, nullable=False)
    source_url = db.Column(db.String(300), nullable=True)


class GuidedQuestion(db.Model):
    __tablename__ = "guided_questions"

    id = db.Column(db.Integer, primary_key=True)
    category_id = db.Column(db.Integer, db.ForeignKey("legal_categories.id"), nullable=False)
    prompt_text = db.Column(db.String(255), nullable=False)
    match_keywords = db.Column(db.String(300), nullable=False)
    guidance_summary = db.Column(db.Text, nullable=False)
    applicable_provisions = db.Column(db.Text, nullable=False)
    related_case_ref = db.Column(db.String(255), nullable=True)
    next_steps = db.Column(db.Text, nullable=False)
    when_to_see_lawyer = db.Column(db.Text, nullable=False)
    source_url = db.Column(db.String(300), nullable=False)


class LegalResource(db.Model):
    __tablename__ = "legal_resources"

    id = db.Column(db.Integer, primary_key=True)
    title = db.Column(db.String(200), nullable=False)
    authority = db.Column(db.String(150), nullable=False)
    description = db.Column(db.Text, nullable=False)
    url = db.Column(db.String(300), nullable=False)
    resource_type = db.Column(db.String(80), nullable=False)


class SavedTopic(db.Model):
    __tablename__ = "saved_topics"

    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey("users.id"), nullable=False)
    topic_id = db.Column(db.Integer, db.ForeignKey("legal_topics.id"), nullable=False)
    saved_at = db.Column(db.DateTime, default=datetime.utcnow)


class SearchHistory(db.Model):
    __tablename__ = "search_history"

    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey("users.id"), nullable=True)
    query_text = db.Column(db.String(255), nullable=False)
    matched_count = db.Column(db.Integer, nullable=False, default=0)
    searched_at = db.Column(db.DateTime, default=datetime.utcnow)


EXTRA_GUIDED_RULES = [
    {
        "category_name": "Contract Law",
        "prompt_text": "My employer is not paying my salary or withholding wages.",
        "match_keywords": "salary, wages, unpaid, employer, delayed pay, stipend, notice pay",
        "guidance_summary": "Wage payment timelines and remedies depend on employment status, written terms, and applicable central or state labour/wage laws.",
        "applicable_provisions": "Check wage payment timelines under the Code on Wages, 2019 (and applicable state rules) along with your appointment letter or employment agreement on India Code.",
        "related_case_ref": "Verify applicable Labour Commissioner / wage authority channels and Supreme Court / High Court precedents on official portals.",
        "next_steps": "Save your appointment letter, payslips, attendance/work logs, and bank statements; send a polite written reminder asking for a clear payout date; and check relevant labour/wage dispute options.",
        "when_to_see_lawyer": "Consult a labour/employment advocate or legal aid authority if substantial wages are withheld, a dispute arises over contract terms, or you receive a legal notice.",
        "source_url": "https://www.indiacode.nic.in/",
    },
    {
        "category_name": "Contract Law",
        "prompt_text": "Someone breached a written agreement or failed to deliver paid services.",
        "match_keywords": "breach, contract, agreement, non-performance, service, advance, refund",
        "guidance_summary": "A breach of contract occurs when a party fails to perform agreed obligations without lawful excuse, raising questions of performance, damages, or refund.",
        "applicable_provisions": "Review contract formation, breach, and remedies principles under the Indian Contract Act, 1872 (and the Bharatiya Nyaya Sanhita / civil remedies where applicable) on India Code.",
        "related_case_ref": "Check relevant civil/commercial dispute guidance and judgments on eCourts (https://ecourts.gov.in/) or Supreme Court portals.",
        "next_steps": "Gather the signed agreement, payment receipts, invoices, and email/chat records; list exact deliverables missed; and send a clear written demand before escalating.",
        "when_to_see_lawyer": "Speak with a civil/contract lawyer before sending a formal legal notice or filing a claim, especially if high value or penalty/arbitration clauses are involved.",
        "source_url": "https://www.indiacode.nic.in/",
    },
    {
        "category_name": "Consumer Law",
        "prompt_text": "An online store delivered a defective item or is refusing a refund.",
        "match_keywords": "refund, e-commerce, defective, wrong item, online shopping, return, warranty",
        "guidance_summary": "Consumers buying goods or services—including online purchases—have statutory protections against defective products, deficient services, and unfair trade practices.",
        "applicable_provisions": "Review rights and grievance redressal provisions under the Consumer Protection Act, 2019 and Consumer Protection (E-Commerce) Rules, 2020 on India Code.",
        "related_case_ref": "Check consumer redressal procedures via official consumer portals and eCourts (https://ecourts.gov.in/).",
        "next_steps": "Keep the invoice, order ID, unboxing photos/videos, and return/replacement chat logs; raise a formal grievance with the seller/platform; and note complaint timelines.",
        "when_to_see_lawyer": "Consult a consumer law practitioner or legal aid clinic if the seller ignores written escalations or you plan to file a complaint before a Consumer Commission.",
        "source_url": "https://www.indiacode.nic.in/",
    },
    {
        "category_name": "Consumer Law",
        "prompt_text": "A coaching institute, hospital, or service provider charged hidden fees or gave deficient service.",
        "match_keywords": "deficient service, hidden charges, overcharging, service, hospital, coaching, billing",
        "guidance_summary": "Service deficiencies, misleading billing, or unfair contract terms may entitle a consumer to seek rectification, refund, or compensation depending on the facts.",
        "applicable_provisions": "Check definitions of deficiency in service and unfair trade practices under the Consumer Protection Act, 2019 on India Code.",
        "related_case_ref": "Verify consumer commission jurisdiction and precedents on official court/consumer portals.",
        "next_steps": "Collect receipts, fee schedules, brochures/promises made at admission or booking, and written complaints; request an itemized billing explanation in writing.",
        "when_to_see_lawyer": "Consult a lawyer or consumer helpline/legal aid if a significant amount is disputed or urgent medical/service harm occurred.",
        "source_url": "https://www.indiacode.nic.in/",
    },
    {
        "category_name": "Cyber Law",
        "prompt_text": "I lost money through UPI, phishing, or unauthorized online transactions.",
        "match_keywords": "upi, fraud, cyber, hacked, phishing, unauthorized transaction, otp, bank scam",
        "guidance_summary": "Quick reporting, preserving digital evidence, and locking compromised accounts are critical in online financial fraud and account takeovers.",
        "applicable_provisions": "Review electronic records and cyber offence provisions under the Information Technology Act, 2000 and applicable criminal law provisions on India Code.",
        "related_case_ref": "Check official cybercrime reporting channels and RBI/banking customer protection guidelines on official government portals.",
        "next_steps": "Immediately block affected cards/UPI/netbanking with your bank, take screenshots of transaction IDs and messages/URLs, and file a prompt report on the cybercrime portal.",
        "when_to_see_lawyer": "Consult a cyber law advocate or legal aid if your bank disputes liability, account freeze issues arise, or follow-up police/court action is needed.",
        "source_url": "https://www.indiacode.nic.in/",
    },
    {
        "category_name": "Cyber Law",
        "prompt_text": "Someone is impersonating me online, blackmailing me, or sharing private photos/data.",
        "match_keywords": "impersonation, fake profile, cyberbullying, extortion, privacy, leaked photos, online harassment",
        "guidance_summary": "Online impersonation, privacy violations, and digital extortion involve both platform takedown steps and potential statutory offences.",
        "applicable_provisions": "Check relevant provisions of the Information Technology Act, 2000 and the Bharatiya Nyaya Sanhita (BNS) on India Code.",
        "related_case_ref": "Check official cyber safety guidance and Supreme Court / High Court digital privacy rulings on official portals.",
        "next_steps": "Preserve URLs, profile handles, timestamps, and screenshots without deleting evidence; report the account/content on the platform; and save a copy for official reporting.",
        "when_to_see_lawyer": "Seek immediate guidance from a lawyer, cyber cell, or legal aid if you face extortion, threats, or urgent reputational/safety harm.",
        "source_url": "https://www.indiacode.nic.in/",
    },
    {
        "category_name": "Criminal Law",
        "prompt_text": "The police are refusing or delaying registering my complaint or FIR.",
        "match_keywords": "fir, police, complaint, zero fir, station, cognizable, refusal",
        "guidance_summary": "Procedures for registering information about offences depend on whether the matter is cognizable or non-cognizable and the applicable procedural rules.",
        "applicable_provisions": "Review complaint and FIR procedures under the Bharatiya Nagarik Suraksha Sanhita (BNSS) and substantive offences under the Bharatiya Nyaya Sanhita (BNS) on India Code.",
        "related_case_ref": "Check procedural safeguards and court remedies on Supreme Court / eCourts portals.",
        "next_steps": "Keep a written, factual summary of events with dates, locations, and witnesses; note any diary/acknowledgment number; and check lawful escalation options.",
        "when_to_see_lawyer": "Consult a criminal lawyer or District Legal Services Authority (NALSA / DLSA) promptly if a serious offence occurred or your complaint is not acted upon.",
        "source_url": "https://www.indiacode.nic.in/",
    },
    {
        "category_name": "Property Law",
        "prompt_text": "My landlord is threatening eviction or cutting basic utilities like water or electricity.",
        "match_keywords": "eviction, landlord, rent, water, electricity, utility, tenant, notice",
        "guidance_summary": "Tenancy rights, notice requirements, and protection of essential amenities depend on your lease terms and applicable state rent/tenancy laws.",
        "applicable_provisions": "Review your rental/lease agreement alongside the Transfer of Property Act, 1882 and applicable state tenancy/rent control statutes on India Code.",
        "related_case_ref": "Check state-specific tenancy frameworks and civil court / eCourts guidance.",
        "next_steps": "Keep your rent agreement, payment receipts, and written communications safe; document any utility disconnection with dates and photos; and avoid verbal-only agreements where possible.",
        "when_to_see_lawyer": "Consult a property/civil lawyer or legal aid authority immediately if you receive an eviction notice or face threats/forcible dispossession.",
        "source_url": "https://www.indiacode.nic.in/",
    },
    {
        "category_name": "Constitutional Law",
        "prompt_text": "How do I file an RTI to get information from a government office?",
        "match_keywords": "rti, right to information, pio, government office, public authority, appeal",
        "guidance_summary": "Citizens can request information held by public authorities under statutory RTI rules by submitting a clear application to the designated Public Information Officer (PIO).",
        "applicable_provisions": "Review application, fee, timeline, and exemption/appeal rules under the Right to Information Act, 2005 on India Code.",
        "related_case_ref": "Check official RTI portals and Information Commission guidance for central or state departments.",
        "next_steps": "Identify the exact public authority, ask specific factual questions rather than opinions, pay the prescribed fee, and keep proof of submission and date.",
        "when_to_see_lawyer": "Consult a lawyer or RTI/legal aid resource if your request involves sensitive exemptions, third-party records, or complex appellate disputes.",
        "source_url": "https://www.indiacode.nic.in/",
    },
]


MORE_GUIDED_RULES = [
    {
        "category_name": "Criminal Law",
        "prompt_text": "Someone threatened me with physical harm, violence, or property damage.",
        "match_keywords": "threat, intimidation, criminal intimidation, violence, harm, danger, safety",
        "guidance_summary": "Threats of injury to person, reputation, or property can amount to criminal offences and require immediate safety and documentation steps.",
        "applicable_provisions": "Review criminal intimidation and public safety provisions under the Bharatiya Nyaya Sanhita (BNS) and complaint procedures under the Bharatiya Nagarik Suraksha Sanhita (BNSS) on India Code.",
        "related_case_ref": "Check official police / emergency and eCourts (https://ecourts.gov.in/) portals.",
        "next_steps": "Prioritize immediate physical safety; save threatening messages, call logs, and witness details in a written timeline; and report to police or emergency services.",
        "when_to_see_lawyer": "Consult a criminal advocate or legal aid authority promptly if threats persist or involve ongoing harassment.",
        "source_url": "https://www.indiacode.nic.in/",
    },
    {
        "category_name": "Criminal Law",
        "prompt_text": "My phone, vehicle, bag, or valuables were stolen or snatched.",
        "match_keywords": "theft, stolen, snatching, robbery, phone lost, bike stolen, missing item",
        "guidance_summary": "Reporting theft or snatching quickly helps police investigation, device/document blocking, and insurance or recovery claims.",
        "applicable_provisions": "Review theft and related property offences under the Bharatiya Nyaya Sanhita (BNS) and reporting rules under the Bharatiya Nagarik Suraksha Sanhita (BNSS) on India Code.",
        "related_case_ref": "Verify local police / e-FIR procedures and eCourts (https://ecourts.gov.in/) guidance.",
        "next_steps": "Note IMEI/serial/registration numbers, purchase bills, and time/place of incident; block SIM/banking apps on a lost phone; and file a police report.",
        "when_to_see_lawyer": "Speak with a lawyer or legal aid clinic if police assistance is needed for recovery or related disputes.",
        "source_url": "https://www.indiacode.nic.in/",
    },
    {
        "category_name": "Criminal Law",
        "prompt_text": "Someone cheated me out of money using false promises or forged documents.",
        "match_keywords": "cheating, fraud, forged, fake document, scam, deception, cheated money",
        "guidance_summary": "Dishonest inducement, false representations, or forgery can carry both criminal liability and civil recovery considerations depending on the facts.",
        "applicable_provisions": "Review cheating and forgery provisions under the Bharatiya Nyaya Sanhita (BNS) alongside civil remedies on India Code.",
        "related_case_ref": "Check Supreme Court / High Court precedents and eCourts (https://ecourts.gov.in/) portals.",
        "next_steps": "Preserve payment proofs, agreements, messages, and copies of disputed documents; write down a chronological summary before approaching authorities.",
        "when_to_see_lawyer": "Consult a criminal/civil advocate before filing formal complaints or sending legal notices so facts and records are presented accurately.",
        "source_url": "https://www.indiacode.nic.in/",
    },
    {
        "category_name": "Criminal Law",
        "prompt_text": "A cheque given to me bounced due to insufficient funds or account issues.",
        "match_keywords": "cheque bounce, dishonour, bounced cheque, 138, insufficient funds, stop payment",
        "guidance_summary": "Cheque dishonour involves strict statutory notice and filing timelines, so acting within prescribed periods is crucial.",
        "applicable_provisions": "Review dishonour of cheque provisions under the Negotiable Instruments Act, 1881 on India Code.",
        "related_case_ref": "Check Supreme Court jurisprudence on cheque dishonour timelines and notices via official portals.",
        "next_steps": "Collect the original cheque, bank cheque return memo, payment agreement/invoice, and proof of delivery dates; track statutory notice timelines closely.",
        "when_to_see_lawyer": "Consult a lawyer promptly after a cheque bounce memo because statutory notice periods are time-sensitive.",
        "source_url": "https://www.indiacode.nic.in/",
    },
    {
        "category_name": "Criminal Law",
        "prompt_text": "I was involved in a road accident and need to know basic legal steps.",
        "match_keywords": "accident, road accident, hit and run, collision, injury, motor vehicle, insurance",
        "guidance_summary": "Road accidents involve medical care, police reporting, vehicle documentation, and potential motor accident compensation or offence rules.",
        "applicable_provisions": "Review the Motor Vehicles Act, 1988 (as amended) and applicable provisions of the Bharatiya Nyaya Sanhita (BNS) on India Code.",
        "related_case_ref": "Check Motor Accident Claims Tribunal (MACT) and eCourts (https://ecourts.gov.in/) information.",
        "next_steps": "Ensure medical aid first; note vehicle numbers, photos of scene/damage, and witness contacts; keep hospital bills and police report details.",
        "when_to_see_lawyer": "Consult an advocate or legal aid authority if there is serious injury, death, disputed fault, or an insurance/compensation claim.",
        "source_url": "https://www.indiacode.nic.in/",
    },
    {
        "category_name": "Criminal Law",
        "prompt_text": "I am being harassed or defamed publicly with false statements.",
        "match_keywords": "defamation, false accusation, reputation, slander, libel, harassment, false statement",
        "guidance_summary": "False statements harming reputation can involve civil remedies or criminal defamation/harassment rules depending on exact facts and exceptions.",
        "applicable_provisions": "Review defamation and criminal law provisions under the Bharatiya Nyaya Sanhita (BNS) and civil law principles on India Code.",
        "related_case_ref": "Check constitutional free speech vs. defamation rulings on Supreme Court / official portals.",
        "next_steps": "Save exact quotes, posts, dates, and context showing why the statement is false and how it affects you; avoid retaliatory public posts.",
        "when_to_see_lawyer": "Consult a civil/criminal lawyer before sending a defamation notice or initiating proceedings.",
        "source_url": "https://www.indiacode.nic.in/",
    },
    {
        "category_name": "Contract Law",
        "prompt_text": "My employer terminated me suddenly or is disputing notice period or relieving letter.",
        "match_keywords": "termination, fired, layoff, relieving letter, notice period, resignation, employment",
        "guidance_summary": "Termination terms, notice pay, and relieving formalities depend on your employment contract, role, and applicable labour/service laws.",
        "applicable_provisions": "Review your appointment/employment contract alongside applicable labour codes and state shops & establishments rules on India Code.",
        "related_case_ref": "Check labour department guidance and High Court / Supreme Court employment precedents.",
        "next_steps": "Download/save your offer letter, HR policies, emails, salary slips, and resignation/termination correspondence; request written clarification on dues and relieving.",
        "when_to_see_lawyer": "Consult an employment lawyer or legal aid if termination involves withheld dues, restrictive clauses, or allegations of misconduct.",
        "source_url": "https://www.indiacode.nic.in/",
    },
    {
        "category_name": "Contract Law",
        "prompt_text": "A client has not paid my freelance or vendor invoice after work was delivered.",
        "match_keywords": "freelance, invoice, unpaid invoice, client, vendor, payment pending, scope",
        "guidance_summary": "Non-payment for completed work turns on agreed scope, deliverables, acceptance records, and payment terms in your contract or emails.",
        "applicable_provisions": "Review contract performance, consideration, and breach remedies under the Indian Contract Act, 1872 on India Code.",
        "related_case_ref": "Check commercial/civil dispute procedures on eCourts (https://ecourts.gov.in/).",
        "next_steps": "Compile the statement of work/emails, final delivered files/timestamps, invoices, and payment reminders; send a clear itemized payment follow-up.",
        "when_to_see_lawyer": "Speak with a civil/commercial lawyer if overdue amounts are significant or the client raises disputed quality/scope claims.",
        "source_url": "https://www.indiacode.nic.in/",
    },
    {
        "category_name": "Contract Law",
        "prompt_text": "I want to cancel or exit a contract, subscription, or lock-in agreement early.",
        "match_keywords": "cancel contract, exit agreement, lock-in, termination clause, penalty, refund advance",
        "guidance_summary": "Early exit rights, notice periods, or cancellation fees depend on the written terms, whether a breach occurred, and fairness rules.",
        "applicable_provisions": "Review termination, penalty/liquidated damages, and agreement terms under the Indian Contract Act, 1872 on India Code.",
        "related_case_ref": "Check contract interpretation principles on official legal portals.",
        "next_steps": "Read the termination, lock-in, and refund clauses carefully; check if the other party breached any term first; and put cancellation requests in writing.",
        "when_to_see_lawyer": "Consult a lawyer before breaking a high-value contract or paying steep exit penalties.",
        "source_url": "https://www.indiacode.nic.in/",
    },
    {
        "category_name": "Contract Law",
        "prompt_text": "My business partner is misusing funds or violating our partnership terms.",
        "match_keywords": "partnership, business partner, profit share, accounts, partnership deed, misuse",
        "guidance_summary": "Partner duties, profit sharing, access to accounts, and exit/dissolution rules depend on your partnership deed and statute.",
        "applicable_provisions": "Review the Indian Partnership Act, 1932 (or LLP Act, 2008 if an LLP) and the Indian Contract Act, 1872 on India Code.",
        "related_case_ref": "Check commercial/civil dispute resources on eCourts (https://ecourts.gov.in/).",
        "next_steps": "Gather the partnership deed/LLP agreement, bank statements, accounting records, and written decisions; keep communications factual and documented.",
        "when_to_see_lawyer": "Consult a corporate/civil lawyer early when financial trust breaks down or dissolution/accounting is needed.",
        "source_url": "https://www.indiacode.nic.in/",
    },
    {
        "category_name": "Contract Law",
        "prompt_text": "Someone signed or agreed under pressure, threat, or misleading information.",
        "match_keywords": "coercion, undue influence, misrepresentation, fraud contract, forced to sign, consent",
        "guidance_summary": "Free consent is essential to a valid contract; agreements obtained through coercion, undue influence, fraud, or misrepresentation may be voidable.",
        "applicable_provisions": "Review free consent, coercion, undue influence, fraud, and misrepresentation under the Indian Contract Act, 1872 on India Code.",
        "related_case_ref": "Check contract validity precedents on official court portals.",
        "next_steps": "Record all facts and evidence showing pressure, threats, or false statements right away; keep copies of everything signed.",
        "when_to_see_lawyer": "Consult a civil lawyer promptly because voiding or challenging a contract has strict factual and legal requirements.",
        "source_url": "https://www.indiacode.nic.in/",
    },
    {
        "category_name": "Family Law",
        "prompt_text": "How do marriage registration and basic marital rights work in India?",
        "match_keywords": "marriage registration, wedding certificate, marriage act, spouse rights, solemnization",
        "guidance_summary": "Marriage registration procedures and personal law rules depend on the applicable statute, community/civil choice, and state registration rules.",
        "applicable_provisions": "Check relevant marriage statutes (such as the Special Marriage Act, 1954 or applicable personal/community marriage acts) and state registration rules on India Code.",
        "related_case_ref": "Verify state marriage registration portals and Supreme Court / High Court guidance.",
        "next_steps": "Check identity, age, address, witness, and ceremony/notice requirements for your state and applicable Act before applying.",
        "when_to_see_lawyer": "Consult a family lawyer if there are cross-jurisdictional issues, prior marriage records, or contested legal questions.",
        "source_url": "https://www.indiacode.nic.in/",
    },
    {
        "category_name": "Family Law",
        "prompt_text": "I need information on maintenance or financial support in a family dispute.",
        "match_keywords": "maintenance, alimony, financial support, spouse maintenance, child support, family dispute",
        "guidance_summary": "Maintenance and financial support depend on statutory eligibility, needs of the claimant, and the other party's income and obligations.",
        "applicable_provisions": "Review maintenance provisions under the Bharatiya Nagarik Suraksha Sanhita (BNSS) and applicable personal/family statutes on India Code.",
        "related_case_ref": "Check Supreme Court guidelines on maintenance affidavits and family court procedures.",
        "next_steps": "Gather records of income, expenses, marriage/birth certificates, and financial dependence; keep a calm, factual record of events.",
        "when_to_see_lawyer": "Consult a family law advocate or legal aid authority for accurate guidance on forums and documentation.",
        "source_url": "https://www.indiacode.nic.in/",
    },
    {
        "category_name": "Family Law",
        "prompt_text": "Someone is facing domestic abuse, violence, or household harassment.",
        "match_keywords": "domestic violence, domestic abuse, protection order, household abuse, cruelty, shelter",
        "guidance_summary": "Individuals experiencing physical, verbal, emotional, or economic abuse in a domestic relationship have legal protection and support options.",
        "applicable_provisions": "Review the Protection of Women from Domestic Violence Act, 2005 and applicable provisions of the Bharatiya Nyaya Sanhita (BNS) on India Code.",
        "related_case_ref": "Check NALSA / State Legal Services Authority and Protection Officer resources.",
        "next_steps": "Prioritize immediate safety; keep emergency contacts handy; safely store copies of IDs, medical notes, and incident records outside an unsafe environment.",
        "when_to_see_lawyer": "Reach out immediately to a lawyer, legal aid authority, or designated protection/support services for urgent safety and legal options.",
        "source_url": "https://www.indiacode.nic.in/",
    },
    {
        "category_name": "Family Law",
        "prompt_text": "Parents are disputing child custody or visitation after separation.",
        "match_keywords": "child custody, visitation, parenting, minor child, guardian, separation, welfare of child",
        "guidance_summary": "In custody and visitation matters, courts prioritize the welfare and best interests of the child above parental preferences.",
        "applicable_provisions": "Review guardianship and custody principles under the Guardians and Wards Act, 1890 and applicable personal/family laws on India Code.",
        "related_case_ref": "Check Family Court and Supreme Court / High Court child welfare principles.",
        "next_steps": "Focus on the child's routine, schooling, health, and emotional stability; keep records of caregiving and communication without involving the child in disputes.",
        "when_to_see_lawyer": "Consult a family lawyer or mediation/legal aid service promptly in custody or visitation disagreements.",
        "source_url": "https://www.indiacode.nic.in/",
    },
    {
        "category_name": "Family Law",
        "prompt_text": "How do divorce, mutual consent separation, or family mediation work?",
        "match_keywords": "divorce, mutual consent, separation, mediation, family court, marriage breakdown",
        "guidance_summary": "Divorce and separation processes—whether mutual consent or contested—depend on the governing marriage statute, grounds, and court procedures.",
        "applicable_provisions": "Check the applicable marriage statute (such as the Hindu Marriage Act, 1955, Special Marriage Act, 1954, or other applicable personal laws) on India Code.",
        "related_case_ref": "Check Family Court / mediation centre procedures via eCourts (https://ecourts.gov.in/).",
        "next_steps": "Organize marriage certificate, residence proof, financial details, and any settlement points; consider structured mediation where safe and appropriate.",
        "when_to_see_lawyer": "Consult a family law advocate to understand statutory waiting periods, rights, and settlement terms before signing anything.",
        "source_url": "https://www.indiacode.nic.in/",
    },
    {
        "category_name": "Cyber Law",
        "prompt_text": "My email, social media, or messaging account was hacked or taken over.",
        "match_keywords": "account hacked, email hacked, instagram hacked, whatsapp hacked, takeover, two factor",
        "guidance_summary": "Fast account recovery, password/session revocation, and warning contacts help limit damage from an account takeover.",
        "applicable_provisions": "Review computer/account misuse provisions under the Information Technology Act, 2000 on India Code.",
        "related_case_ref": "Check official cybercrime reporting portals and platform security recovery guides.",
        "next_steps": "Use official platform recovery links, log out of all active sessions, enable two-factor authentication, change reused passwords, and screenshot recovery/alert emails.",
        "when_to_see_lawyer": "Consult a cyber lawyer or cyber cell if the attacker uses your account for fraud, extortion, or impersonation.",
        "source_url": "https://www.indiacode.nic.in/",
    },
    {
        "category_name": "Cyber Law",
        "prompt_text": "I am getting threatened or blackmailed over a video call or loan app.",
        "match_keywords": "sextortion, loan app harassment, blackmail video, digital arrest, cyber threat, scam call",
        "guidance_summary": "Online extortion schemes—including fake 'digital arrest' calls, video call traps, or predatory app threats—rely on fear and urgency to extract money.",
        "applicable_provisions": "Review extortion, cheating, and cyber provisions under the Bharatiya Nyaya Sanhita (BNS) and the Information Technology Act, 2000 on India Code.",
        "related_case_ref": "Check official cybercrime advisories and police / cyber cell channels.",
        "next_steps": "Do not pay under threat or share more money/details; block numbers/handles after saving screenshots, call logs, and UPI/payment references; and report promptly.",
        "when_to_see_lawyer": "Seek immediate help from a lawyer, cyber police, or legal aid if threats or contact-list harassment begin.",
        "source_url": "https://www.indiacode.nic.in/",
    },
    {
        "category_name": "Cyber Law",
        "prompt_text": "My personal data, Aadhaar/PAN details, or photos were leaked or misused online.",
        "match_keywords": "data leak, personal data, aadhaar misuse, pan misuse, privacy breach, leaked info, doxxing",
        "guidance_summary": "Exposure or misuse of personal identifiers and private data calls for immediate monitoring, access protection, and formal reporting.",
        "applicable_provisions": "Review data protection/privacy and IT provisions under the Information Technology Act, 2000 and applicable data protection laws on India Code.",
        "related_case_ref": "Check official government / cyber / privacy portals for current compliance and reporting channels.",
        "next_steps": "Monitor bank/credit alerts, lock or secure relevant accounts/credentials, preserve evidence of where data appeared, and submit platform/cyber reports.",
        "when_to_see_lawyer": "Consult a cyber/privacy lawyer if financial identity theft or serious harm occurs.",
        "source_url": "https://www.indiacode.nic.in/",
    },
    {
        "category_name": "Cyber Law",
        "prompt_text": "I was tricked by a fake job offer, investment scheme, or online trading scam.",
        "match_keywords": "job scam, investment fraud, trading scam, crypto scam, task scam, fake offer, advance fee",
        "guidance_summary": "Online job, task, or investment scams often ask for upfront fees, deposits, or 'tax/release' payments that never pay out.",
        "applicable_provisions": "Review cheating and cyber offence provisions under the Bharatiya Nyaya Sanhita (BNS) and the Information Technology Act, 2000 on India Code.",
        "related_case_ref": "Check official cybercrime and financial regulator investor-awareness portals.",
        "next_steps": "Stop sending money immediately; save bank/UPI statements, chat transcripts, website URLs, and payment IDs; and report to your bank and cybercrime channels.",
        "when_to_see_lawyer": "Consult a lawyer or legal aid if substantial funds were lost or you need guidance on recovery/complaint steps.",
        "source_url": "https://www.indiacode.nic.in/",
    },
    {
        "category_name": "Cyber Law",
        "prompt_text": "Someone copied or posted my original photo, code, writing, or creative work online.",
        "match_keywords": "copyright, copied work, plagiarism, stolen photo, intellectual property, takedown, dmca",
        "guidance_summary": "Unauthorized copying or public posting of original creative works can implicate copyright and intermediary takedown mechanisms.",
        "applicable_provisions": "Review the Copyright Act, 1957 and intermediary rules under the Information Technology Act, 2000 on India Code.",
        "related_case_ref": "Check official Copyright Office and IP / court portals.",
        "next_steps": "Collect proof of your authorship and creation dates, capture URLs and screenshots of the infringing post, and use platform copyright/IP reporting forms.",
        "when_to_see_lawyer": "Consult an IP/cyber lawyer for formal infringement notices or commercial disputes.",
        "source_url": "https://www.indiacode.nic.in/",
    },
    {
        "category_name": "Consumer Law",
        "prompt_text": "A builder or real estate seller delayed possession or failed to deliver promised amenities.",
        "match_keywords": "builder delay, possession delay, flat, real estate, rera, amenities, booking amount",
        "guidance_summary": "Delayed property possession or unfulfilled project commitments may involve real estate regulatory rules, agreement terms, or consumer remedies.",
        "applicable_provisions": "Review the Real Estate (Regulation and Development) Act, 2016 (RERA), your sale/allotment agreement, and the Consumer Protection Act, 2019 on India Code.",
        "related_case_ref": "Check your state RERA portal and consumer/civil precedents.",
        "next_steps": "Keep the allotment/sale agreement, payment receipts, payment schedule, and written builder updates; verify project registration details on your state RERA portal.",
        "when_to_see_lawyer": "Consult a real estate or consumer advocate before sending formal notices or claiming refund/interest/compensation.",
        "source_url": "https://www.indiacode.nic.in/",
    },
    {
        "category_name": "Consumer Law",
        "prompt_text": "My health, motor, or travel insurance claim was rejected or short-settled.",
        "match_keywords": "insurance claim, rejected claim, claim settled less, health insurance, cashless, policy",
        "guidance_summary": "Insurance claim denials or deductions depend on policy wording, exclusions, disclosures, and formal insurer grievance channels.",
        "applicable_provisions": "Review your policy terms alongside the Consumer Protection Act, 2019 and insurance laws/regulations on India Code.",
        "related_case_ref": "Check official insurance grievance / ombudsman and consumer commission guidance.",
        "next_steps": "Obtain the written rejection/settlement letter with reasons, policy schedule/terms, medical/repair bills, and claim submission records; file a written insurer grievance.",
        "when_to_see_lawyer": "Consult a consumer/insurance lawyer if a valid claim is wrongfully denied or reduced.",
        "source_url": "https://www.indiacode.nic.in/",
    },
    {
        "category_name": "Consumer Law",
        "prompt_text": "A company sent misleading ads, fake discounts, or dark patterns to get me to buy.",
        "match_keywords": "misleading ad, false advertisement, dark pattern, fake discount, bait, unfair trade",
        "guidance_summary": "Misleading advertisements and deceptive online interface design ('dark patterns') are regulated under consumer protection rules.",
        "applicable_provisions": "Review misleading advertisement and unfair trade practice provisions under the Consumer Protection Act, 2019 and related guidelines on India Code.",
        "related_case_ref": "Check official consumer protection portals and guidelines.",
        "next_steps": "Save screenshots/recordings of the ad, checkout flow, pricing terms, and receipt; raise a complaint with the seller/platform first.",
        "when_to_see_lawyer": "Consult a consumer lawyer or legal aid if you suffered direct financial loss and wish to seek redressal.",
        "source_url": "https://www.indiacode.nic.in/",
    },
    {
        "category_name": "Property Law",
        "prompt_text": "How do I verify property title, encumbrances, or sale deed before buying?",
        "match_keywords": "property title, sale deed, encumbrance, land record, registry, buying plot, mutation",
        "guidance_summary": "Thorough title and record verification before paying large sums helps reduce risks of prior claims, liens, or defective ownership.",
        "applicable_provisions": "Review transfer and registration rules under the Transfer of Property Act, 1882 and the Registration Act, 1908 (plus state land/revenue rules) on India Code.",
        "related_case_ref": "Check state registration / land record portals and eCourts (https://ecourts.gov.in/).",
        "next_steps": "Request copies of prior title deeds, encumbrance/record extracts, tax receipts, and approvals; check official state land/registration records.",
        "when_to_see_lawyer": "Always have an independent property lawyer conduct a title check before signing a sale agreement or paying major advances.",
        "source_url": "https://www.indiacode.nic.in/",
    },
    {
        "category_name": "Property Law",
        "prompt_text": "Someone is encroaching on my land or blocking access/right of way.",
        "match_keywords": "encroachment, trespassing land, boundary dispute, right of way, easement, plot dispute",
        "guidance_summary": "Land encroachment or blocked access involves property boundaries, possession/title proof, and civil or local authority remedies.",
        "applicable_provisions": "Review property and easement principles under the Transfer of Property Act, 1882 and the Indian Easements Act, 1882 on India Code.",
        "related_case_ref": "Check civil court / survey procedures via eCourts (https://ecourts.gov.in/) and state revenue portals.",
        "next_steps": "Gather title/survey documents, boundary measurements, photos/videos with dates, and witness details; avoid taking the law into your own hands.",
        "when_to_see_lawyer": "Consult a civil/property advocate promptly if boundary encroachment or access blockage occurs.",
        "source_url": "https://www.indiacode.nic.in/",
    },
    {
        "category_name": "Property Law",
        "prompt_text": "How do inheritance, a will, or family property partition work?",
        "match_keywords": "inheritance, will, succession, ancestral property, partition, legal heir, property share",
        "guidance_summary": "Inheritance and property partition depend on whether the property is self-acquired or ancestral, whether a valid will exists, and applicable succession laws.",
        "applicable_provisions": "Review succession and property laws (such as the Hindu Succession Act, 1956, Indian Succession Act, 1925, or applicable personal laws) on India Code.",
        "related_case_ref": "Check Supreme Court succession rulings and legal heir / court procedures.",
        "next_steps": "Collect death certificates, property papers, existing wills/family records, and family tree details; keep discussions constructive where possible.",
        "when_to_see_lawyer": "Consult a family/property lawyer to determine exact shares, documentation, and partition options.",
        "source_url": "https://www.indiacode.nic.in/",
    },
    {
        "category_name": "Constitutional Law",
        "prompt_text": "My fundamental rights or equality/freedom guarantees feel violated by state action.",
        "match_keywords": "fundamental rights, article 14, article 19, article 21, equality, freedom, state action",
        "guidance_summary": "Fundamental Rights under Part III protect against certain state actions and arbitrary conduct, subject to constitutional scope and reasonable restrictions.",
        "applicable_provisions": "Review Part III (Fundamental Rights) and constitutional remedies in the Constitution of India on official portals.",
        "related_case_ref": "Check landmark Supreme Court / High Court constitutional judgments on official court portals.",
        "next_steps": "Write down the exact government/authority action, dates, orders/notices, and how a specific right is affected.",
        "when_to_see_lawyer": "Consult a constitutional/High Court advocate or legal aid authority for writ or constitutional remedy questions.",
        "source_url": "https://www.indiacode.nic.in/",
    },
    {
        "category_name": "Constitutional Law",
        "prompt_text": "How can I get free legal aid if I cannot afford a lawyer?",
        "match_keywords": "free legal aid, legal services authority, nalsa, dlsa, lawyer cost, poor, eligible legal aid",
        "guidance_summary": "Eligible citizens can access free or subsidized legal representation, advice, and Lok Adalat/mediation support through statutory legal services authorities.",
        "applicable_provisions": "Review legal aid provisions under the Legal Services Authorities Act, 1987 and NALSA guidelines on official portals.",
        "related_case_ref": "Check National Legal Services Authority (https://nalsa.gov.in/) and State/District Legal Services Authorities.",
        "next_steps": "Visit or check NALSA / your District Legal Services Authority (DLSA) or court legal aid clinic with ID, brief case facts, and eligibility documents.",
        "when_to_see_lawyer": "Apply through your local Legal Services Authority / DLSA as soon as a dispute, notice, or court matter arises.",
        "source_url": "https://nalsa.gov.in/",
    },
    {
        "category_name": "Constitutional Law",
        "prompt_text": "How does Lok Adalat or alternative dispute resolution help settle disputes?",
        "match_keywords": "lok adalat, mediation, settlement, dispute resolution, compromise, court settlement",
        "guidance_summary": "Lok Adalats and mediation help parties resolve pending or pre-litigation disputes amicably with lower cost and faster closure.",
        "applicable_provisions": "Review Lok Adalat and dispute resolution provisions under the Legal Services Authorities Act, 1987 on India Code.",
        "related_case_ref": "Check NALSA and eCourts (https://ecourts.gov.in/) Lok Adalat schedules and guidance.",
        "next_steps": "Gather key documents and note a realistic settlement range; check upcoming Lok Adalat dates or court mediation referrals.",
        "when_to_see_lawyer": "Consult a lawyer or legal aid counsel before signing any final settlement or award so terms are clear.",
        "source_url": "https://nalsa.gov.in/",
    },
]


MORE_LEGAL_TOPICS = [
    {
        "category_name": "Criminal Law",
        "title": "FIR, Police Complaints & Basic Criminal Procedure",
        "summary": "How cognizable vs. non-cognizable offences differ and how complaint records are kept.",
        "simple_explanation": "Criminal procedure under the Bharatiya Nagarik Suraksha Sanhita (BNSS) sets out how offences are reported, investigated, and tried alongside substantive offences under the Bharatiya Nyaya Sanhita (BNS). Keeping accurate facts, dates, and acknowledgment details helps at every stage.",
        "keywords": "fir, police, complaint, criminal, bns, bnss, theft, threat",
        "next_steps": "Write down a clear, factual timeline of events, preserve evidence and witness names, note any reference/diary number, and verify procedures on India Code.",
        "source_url": "https://www.indiacode.nic.in/",
    },
    {
        "category_name": "Criminal Law",
        "title": "Cheque Dishonour & Financial Cheating Basics",
        "summary": "Key steps and statutory context for bounced cheques or deceptive financial loss.",
        "simple_explanation": "Bounced cheques involve statutory notice timelines under the Negotiable Instruments Act, 1881, while dishonest inducement or forgery may implicate provisions of the Bharatiya Nyaya Sanhita (BNS). Missing timelines can affect remedies, so early documentation matters.",
        "keywords": "cheque, bounce, dishonour, cheating, fraud, scam, notice",
        "next_steps": "Keep the original cheque, bank return memo, payment agreement or invoice, and proof of delivery/dates; consult a lawyer promptly where statutory windows apply.",
        "source_url": "https://www.indiacode.nic.in/",
    },
    {
        "category_name": "Contract Law",
        "title": "Breach of Contract, Invoices & Payment Remedies",
        "summary": "What happens when an agreed obligation, service, or payment is not fulfilled.",
        "simple_explanation": "Under the Indian Contract Act, 1872, a valid agreement creates mutual obligations. When a party fails to perform without lawful excuse, remedies can involve performance, refund, or damages depending on the contract terms and facts.",
        "keywords": "contract, breach, agreement, invoice, freelance, salary, wages",
        "next_steps": "Gather the written agreement, emails or chats, invoices, and proof of work or payment; send a clear written summary of what is pending.",
        "source_url": "https://www.indiacode.nic.in/",
    },
    {
        "category_name": "Contract Law",
        "title": "Employment Terms, Notice Period & Wage Timelines",
        "summary": "Practical documentation for salary delays, termination, and relieving formalities.",
        "simple_explanation": "Employment disputes often turn on appointment letters, company policies, payment records, and applicable central or state wage/labour statutes. Clear written records prevent misunderstandings over dues and notice periods.",
        "keywords": "employer, salary, wages, termination, notice period, relieving, employment",
        "next_steps": "Save your offer/appointment letter, payslips, work/attendance records, and HR emails; request written clarification on pending dues or relieving steps.",
        "source_url": "https://www.indiacode.nic.in/",
    },
    {
        "category_name": "Family Law",
        "title": "Marriage Registration, Maintenance & Family Support",
        "summary": "Overview of marriage registration, maintenance principles, and court/mediation forums.",
        "simple_explanation": "Family law matters—such as marriage registration, maintenance/financial support, or divorce—depend on the governing statute, personal/civil law rules, and court procedures. Accurate records and calm documentation help clarify options.",
        "keywords": "marriage, maintenance, alimony, divorce, family, custody, support",
        "next_steps": "Keep marriage/birth certificates, identity and address proofs, and income/expense records organized; check Family Court or legal aid resources.",
        "source_url": "https://www.indiacode.nic.in/",
    },
    {
        "category_name": "Family Law",
        "title": "Domestic Protection & Child Welfare Principles",
        "summary": "Safety, protection options, and child-focused custody considerations.",
        "simple_explanation": "Legal frameworks for domestic protection address physical, verbal, emotional, and economic abuse, while custody and visitation decisions focus on the child's welfare and best interests.",
        "keywords": "domestic violence, protection, child custody, visitation, guardian, family",
        "next_steps": "Prioritize personal safety first, keep important documents and emergency contacts accessible, and consult a family advocate or Legal Services Authority.",
        "source_url": "https://nalsa.gov.in/",
    },
]


def _seed_rules_from_list(rules_list):
    categories_by_name = {c.name: c for c in LegalCategory.query.all()}
    added = False

    for item in rules_list:
        cat = categories_by_name.get(item["category_name"])
        if not cat:
            continue
        exists = GuidedQuestion.query.filter_by(prompt_text=item["prompt_text"]).first()
        if not exists:
            db.session.add(
                GuidedQuestion(
                    category_id=cat.id,
                    prompt_text=item["prompt_text"],
                    match_keywords=item["match_keywords"],
                    guidance_summary=item["guidance_summary"],
                    applicable_provisions=item["applicable_provisions"],
                    related_case_ref=item["related_case_ref"],
                    next_steps=item["next_steps"],
                    when_to_see_lawyer=item["when_to_see_lawyer"],
                    source_url=item["source_url"],
                )
            )
            added = True

    if added:
        db.session.commit()


def seed_extra_guided_questions():
    _seed_rules_from_list(EXTRA_GUIDED_RULES)


def seed_more_guided_questions():
    _seed_rules_from_list(MORE_GUIDED_RULES)


def seed_more_legal_topics():
    categories_by_name = {c.name: c for c in LegalCategory.query.all()}
    added = False

    for item in MORE_LEGAL_TOPICS:
        cat = categories_by_name.get(item["category_name"])
        if not cat:
            continue
        exists = LegalTopic.query.filter_by(title=item["title"]).first()
        if not exists:
            db.session.add(
                LegalTopic(
                    category_id=cat.id,
                    title=item["title"],
                    summary=item["summary"],
                    simple_explanation=item["simple_explanation"],
                    keywords=item["keywords"],
                    next_steps=item["next_steps"],
                    source_url=item["source_url"],
                )
            )
            added = True

    if added:
        db.session.commit()