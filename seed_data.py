from models import (
    db,
    User,
    LegalCategory,
    LegalTopic,
    ActSection,
    CaseLaw,
    FAQ,
    GuidedQuestion,
    LegalResource,
)


def seed_database():
    if LegalCategory.query.first() is not None:
        return

    # 1. Default Demo User & Admin (change password before any public deployment)
    admin = User(
        full_name="LegalGuide Admin",
        email="admin@legalguide.local",
        role="admin",
    )
    admin.set_password("Admin@123")

    student = User(
        full_name="Rohan Verma",
        email="rohan@legalguide.local",
        role="user",
    )
    student.set_password("User@123")

    db.session.add_all([admin, student])
    db.session.flush()

    # 2. Seven Required Legal Categories
    categories_data = [
        (
            "Constitutional Law",
            "constitutional-law",
            "Fundamental rights, duties, and basic constitutional principles in India.",
            "landmark",
        ),
        (
            "Criminal Law",
            "criminal-law",
            "Offences, police procedure, bail basics, and citizen protections under Indian law.",
            "shield",
        ),
        (
            "Contract Law",
            "contract-law",
            "Agreements, obligations, breach of contract, and rental/service terms.",
            "file-text",
        ),
        (
            "Family Law",
            "family-law",
            "Marriage, maintenance, domestic protection, and family dispute resolution.",
            "users",
        ),
        (
            "Consumer Law",
            "consumer-law",
            "Rights against defective goods, deficient services, and unfair trade practices.",
            "shopping-bag",
        ),
        (
            "Cyber Law",
            "cyber-law",
            "Online fraud, identity misuse, electronic records, and digital safety rules.",
            "lock",
        ),
        (
            "Property Law",
            "property-law",
            "Land ownership, tenancy agreements, security deposits, and property transfers.",
            "home",
        ),
    ]

    categories = {}
    for name, slug, desc, icon in categories_data:
        cat = LegalCategory(name=name, slug=slug, description=desc, icon=icon)
        db.session.add(cat)
        categories[slug] = cat

    db.session.flush()

    # 3. Sample Legal Topics
    topics = [
        LegalTopic(
            category_id=categories["property-law"].id,
            title="Tenant Security Deposit & Rental Agreements",
            summary="How written rental terms, receipts, and handover records protect tenants and landlords.",
            simple_explanation=(
                "A rental or lease agreement sets out monthly rent, notice period, maintenance duties, "
                "and security deposit refund conditions. Keeping written receipts and photos when moving in "
                "and out helps prevent disputes over deductions."
            ),
            keywords="landlord, security deposit, rent, tenant, lease, agreement, refund",
            next_steps=(
                "Review your signed rental agreement carefully, keep payment proofs, send a written "
                "request for deposit settlement, and check local rent/tenancy rules or legal aid options."
            ),
            source_url="https://www.indiacode.nic.in/",
        ),
        LegalTopic(
            category_id=categories["consumer-law"].id,
            title="Defective Products & Unfair Trade Practices",
            summary="Basic remedies when a seller or service provider delivers faulty goods or unfair terms.",
            simple_explanation=(
                "Under the Consumer Protection Act, 2019, consumers have statutory protections against "
                "unfair trade practices and defective goods or deficient services. Keeping bills, warranties, "
                "and written complaints is essential."
            ),
            keywords="consumer, refund, defective product, service deficiency, complaint, e-commerce",
            next_steps=(
                "Save your invoice, warranty card, and chat/email trail; raise a written complaint with "
                "the seller first, and check official consumer portals for grievance options."
            ),
            source_url="https://www.indiacode.nic.in/",
        ),
        LegalTopic(
            category_id=categories["cyber-law"].id,
            title="Online Financial Fraud & Digital Account Misuse",
            summary="Immediate steps and statutory context for unauthorized digital transactions or account theft.",
            simple_explanation=(
                "The Information Technology Act, 2000 addresses electronic records, cyber contraventions, "
                "and offences involving computer systems. Acting quickly and preserving transaction logs "
                "matters when unauthorized online activity occurs."
            ),
            keywords="cyber, online fraud, phishing, hacked account, otp, digital",
            next_steps=(
                "Freeze affected cards/accounts immediately, take screenshots and transaction IDs, "
                "and report through official cybercrime or police channels."
            ),
            source_url="https://www.indiacode.nic.in/",
        ),
        LegalTopic(
            category_id=categories["constitutional-law"].id,
            title="Overview of Fundamental Rights in India",
            summary="Core rights guaranteed to citizens/persons under Part III of the Constitution of India.",
            simple_explanation=(
                "Part III of the Constitution of India lists Fundamental Rights—such as equality before law "
                "and freedoms—subject to reasonable restrictions and constitutional remedies."
            ),
            keywords="constitution, fundamental rights, equality, freedom, writ, article",
            next_steps=(
                "Read the exact constitutional article on an official source rather than social media "
                "summaries, and consult a qualified advocate for specific rights enforcement."
            ),
            source_url="https://www.indiacode.nic.in/",
        ),
    ]
    db.session.add_all(topics)

    # 4. Acts and Sections (verified Act names & official India Code URL)
    acts = [
        ActSection(
            category_id=categories["consumer-law"].id,
            act_name="The Consumer Protection Act, 2019",
            year=2019,
            section_number="Chapter III / Sec. 10 & 18",
            title="Central Consumer Protection Authority & Consumer Rights Protection",
            plain_summary=(
                "Establishes the Central Consumer Protection Authority (CCPA) and framework to protect "
                "consumer rights, address unfair trade practices, and regulate misleading advertisements."
            ),
            status_note="Enacted in 2019; verify latest rules and amendments on India Code.",
            source_url="https://www.indiacode.nic.in/",
        ),
        ActSection(
            category_id=categories["cyber-law"].id,
            act_name="The Information Technology Act, 2000",
            year=2000,
            section_number="General / Electronic Offences",
            title="Legal Recognition of Electronic Records & Cyber Offences",
            plain_summary=(
                "Provides legal recognition for electronic transactions and defines penalties and offences "
                "related to computer systems and electronic data."
            ),
            status_note="Amended over time; verify current section text on India Code.",
            source_url="https://www.indiacode.nic.in/",
        ),
        ActSection(
            category_id=categories["contract-law"].id,
            act_name="The Indian Contract Act, 1872",
            year=1872,
            section_number="General Principles",
            title="Formation, Validity, and Breach of Contracts",
            plain_summary=(
                "Covers key rules on offer, acceptance, lawful consideration, free consent, and remedies "
                "when a party does not fulfill contractual obligations."
            ),
            status_note="Verify current provisions and state/central amendments on India Code.",
            source_url="https://www.indiacode.nic.in/",
        ),
    ]
    db.session.add_all(acts)

    # 5. Case Laws & Official Portals (only well-known institutional/statutory references; no invented citations)
    cases = [
        CaseLaw(
            category_id=categories["constitutional-law"].id,
            case_title="Supreme Court of India — Landmark Constitutional Jurisprudence",
            citation_or_year="Official SC Portal Reference",
            court_name="Supreme Court of India",
            key_principle=(
                "Always verify full judgment texts, bench details, and exact holdings directly from "
                "official Supreme Court or eCourts repositories before citing any case in coursework."
            ),
            plain_takeaway=(
                "Short summaries online can miss important facts or legal caveats. Check the official "
                "judgment record for complete accuracy."
            ),
            source_url="https://www.sci.gov.in/",
        ),
    ]
    db.session.add_all(cases)

    # 6. FAQs
    faqs = [
        FAQ(
            category_id=categories["constitutional-law"].id,
            question="Does LegalGuide give official legal advice?",
            answer=(
                "No. LegalGuide is a non-AI educational information project for students and general "
                "awareness. It provides general information in simple English and directs you to official "
                "sources or a qualified advocate for advice on your specific situation."
            ),
            source_url="https://nalsa.gov.in/",
        ),
        FAQ(
            category_id=categories["criminal-law"].id,
            question="Where can eligible people get free or low-cost legal aid in India?",
            answer=(
                "The National Legal Services Authority (NALSA) and State/District Legal Services Authorities "
                "coordinate legal aid services, awareness, and Lok Adalats across India."
            ),
            source_url="https://nalsa.gov.in/",
        ),
    ]
    db.session.add_all(faqs)

    # 7. Rule-Based Guided Questions (including the landlord security deposit example)
    guided_questions = [
        GuidedQuestion(
            category_id=categories["property-law"].id,
            prompt_text="My landlord is refusing to return my security deposit.",
            match_keywords="landlord, security deposit, deposit, return, refund, rent, tenant, vacate",
            guidance_summary=(
                "Security deposit disputes usually depend on what your written rental or lease agreement "
                "says about refund timelines, notice periods, unpaid rent, and damage beyond normal wear and tear."
            ),
            applicable_provisions=(
                "Check your written tenancy/lease agreement alongside applicable State rent/tenancy laws "
                "and general contract principles on India Code (https://www.indiacode.nic.in/)."
            ),
            related_case_ref="Verify relevant High Court or Supreme Court tenancy decisions on eCourts / SCI portals.",
            next_steps=(
                "1. Gather your rent agreement, deposit receipt, rent payment proof, and move-out photos.\n"
                "2. Send a polite, dated written reminder (email/message/letter) requesting an itemized account.\n"
                "3. If unresolved, consider local mediation or consult a civil/property lawyer or legal aid."
            ),
            when_to_see_lawyer=(
                "Speak with a local advocate or Legal Services Authority if the deposit amount is significant, "
                "the landlord makes disputed damage claims, or you plan to send a formal legal notice."
            ),
            source_url="https://www.indiacode.nic.in/",
        ),
        GuidedQuestion(
            category_id=categories["consumer-law"].id,
            prompt_text="I bought a defective item or received poor service and want a refund.",
            match_keywords="defective, refund, replacement, service, seller, online order, bill, consumer",
            guidance_summary=(
                "When goods have manufacturing defects or a service falls short of promised standards, "
                "consumer protection rules in India provide structured grievance channels."
            ),
            applicable_provisions=(
                "The Consumer Protection Act, 2019 (check official text and rules on India Code)."
            ),
            related_case_ref="Check consumer commission orders and official CCPA / consumer portals for current procedures.",
            next_steps=(
                "1. Keep your bill/invoice, warranty details, unboxing/defect photos, and order ID.\n"
                "2. File a written grievance with the seller or service provider first.\n"
                "3. Escalate via official consumer grievance channels if not resolved."
            ),
            when_to_see_lawyer=(
                "Consult a lawyer if you face high financial loss, complex commercial terms, or need "
                "representation before a Consumer Disputes Redressal Commission."
            ),
            source_url="https://www.indiacode.nic.in/",
        ),
    ]
    db.session.add_all(guided_questions)

    # 8. Official Legal Resources
    resources = [
        LegalResource(
            title="India Code",
            authority="Legislative Department, Government of India",
            description="Official repository of Central and State Acts, rules, and notifications in India.",
            url="https://www.indiacode.nic.in/",
            resource_type="Statutes",
        ),
        LegalResource(
            title="Supreme Court of India",
            authority="Supreme Court of India",
            description="Official website of the Supreme Court of India for cause lists, judgments, and notices.",
            url="https://www.sci.gov.in/",
            resource_type="Court",
        ),
        LegalResource(
            title="eCourts Services",
            authority="eCourts Project, India",
            description="Official portal for case status, court orders, and district/high court information.",
            url="https://ecourts.gov.in/",
            resource_type="Court",
        ),
        LegalResource(
            title="National Legal Services Authority (NALSA)",
            authority="NALSA, India",
            description="Official legal aid, awareness, and Lok Adalat information portal across India.",
            url="https://nalsa.gov.in/",
            resource_type="Legal Aid",
        ),
    ]
    db.session.add_all(resources)

    db.session.commit()