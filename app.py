import os
from functools import wraps
from flask import Flask, flash, redirect, render_template, request, session, url_for
from models import (
    ActSection,
    CaseLaw,
    FAQ,
    GuidedQuestion,
    LegalCategory,
    LegalResource,
    LegalTopic,
    SavedTopic,
    SearchHistory,
    User,
    db,
    seed_extra_guided_questions,
    seed_more_guided_questions,
    seed_more_legal_topics,
)

app = Flask(__name__)
app.config["SECRET_KEY"] = os.environ.get("SECRET_KEY", "legalguide-dev-secret-key")

BASE_DIR = os.path.abspath(os.path.dirname(__file__))
INSTANCE_DIR = os.path.join(BASE_DIR, "instance")
os.makedirs(INSTANCE_DIR, exist_ok=True)
app.config["SQLALCHEMY_DATABASE_URI"] = "sqlite:///" + os.path.join(INSTANCE_DIR, "legalguide.db")
app.config["SQLALCHEMY_TRACK_MODIFICATIONS"] = False

db.init_app(app)


def current_user():
    user_id = session.get("user_id")
    if not user_id:
        return None
    return db.session.get(User, user_id)


@app.context_processor
def inject_globals():
    return {
        "current_user": current_user(),
        "nav_categories": LegalCategory.query.order_by(LegalCategory.name).all(),
    }


def login_required(view_func):
    @wraps(view_func)
    def wrapped(*args, **kwargs):
        if not current_user():
            flash("Please log in to access that page.", "warning")
            return redirect(url_for("login"))
        return view_func(*args, **kwargs)

    return wrapped


def admin_required(view_func):
    @wraps(view_func)
    def wrapped(*args, **kwargs):
        user = current_user()
        if not user:
            flash("Please log in to access that page.", "warning")
            return redirect(url_for("login"))
        if user.role != "admin":
            flash("Admin access is required for that page.", "danger")
            return redirect(url_for("index"))
        return view_func(*args, **kwargs)

    return wrapped


def seed_initial_data():
    if not User.query.filter_by(email="admin@legalguide.local").first():
        admin = User(full_name="LegalGuide Admin", email="admin@legalguide.local", role="admin")
        admin.set_password("Admin@123")
        db.session.add(admin)

    if not User.query.filter_by(email="rohan@legalguide.local").first():
        student = User(full_name="Rohan Sharma", email="rohan@legalguide.local", role="user")
        student.set_password("User@123")
        db.session.add(student)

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
            "Offences, police procedure, complaint basics, and citizen protections under Indian law.",
            "shield",
        ),
        (
            "Contract Law",
            "contract-law",
            "Agreements, obligations, breach of contract, employment/wage basics, and remedies.",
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
            "cpu",
        ),
        (
            "Property Law",
            "property-law",
            "Land ownership, tenancy agreements, security deposits, and property transfers.",
            "home",
        ),
    ]

    cats_by_name = {}
    for name, slug, desc, icon in categories_data:
        cat = LegalCategory.query.filter_by(slug=slug).first()
        if not cat:
            cat = LegalCategory(name=name, slug=slug, description=desc, icon=icon)
            db.session.add(cat)
            db.session.flush()
        cats_by_name[name] = cat

    if LegalTopic.query.count() == 0:
        topics = [
            LegalTopic(
                category_id=cats_by_name["Property Law"].id,
                title="Tenant Security Deposit & Rental Agreements",
                summary="How written rental terms, receipts, and handover records protect tenants and landlords.",
                simple_explanation="A rental or lease agreement sets out monthly rent, notice period, maintenance duties, and security deposit refund conditions. Keeping written receipts and photos when moving in and out helps prevent disputes over deductions.",
                keywords="deposit, landlord, rent, lease, tenant, eviction, agreement",
                next_steps="Keep a copy of the signed agreement, record rent/deposit payments with receipts or bank references, and document property condition at move-in and move-out.",
                source_url="https://www.indiacode.nic.in/",
            ),
            LegalTopic(
                category_id=cats_by_name["Consumer Law"].id,
                title="Defective Products & Unfair Trade Practices",
                summary="Basic remedies when a seller or service provider delivers faulty goods or unfair terms.",
                simple_explanation="Under the Consumer Protection Act, 2019, consumers have statutory protections against unfair trade practices and defective goods or deficient services. Keeping bills, warranties, and written complaints is essential.",
                keywords="consumer, refund, defective, product, service, warranty, complaint",
                next_steps="Save invoices, warranty cards, order details, and written communications; raise a formal grievance first and note applicable timelines.",
                source_url="https://www.indiacode.nic.in/",
            ),
            LegalTopic(
                category_id=cats_by_name["Cyber Law"].id,
                title="Online Financial Fraud & Digital Account Misuse",
                summary="Immediate steps and statutory context for unauthorized digital records, cyber fraud, or account theft.",
                simple_explanation="Acting quickly when unauthorized transactions or account takeovers occur helps preserve audit trails and limit further loss. Always verify statutory provisions and official reporting channels.",
                keywords="cyber, fraud, upi, phishing, hacked, account, online",
                next_steps="Contact your bank or platform immediately to block compromised channels, preserve screenshots and transaction IDs, and report through official cybercrime channels.",
                source_url="https://www.indiacode.nic.in/",
            ),
            LegalTopic(
                category_id=cats_by_name["Constitutional Law"].id,
                title="Overview of Fundamental Rights in India",
                summary="Core rights guaranteed to citizens/persons under Part III of the Constitution of India.",
                simple_explanation="Part III of the Constitution outlines Fundamental Rights—such as equality, freedoms, protection against arbitrary action, and constitutional remedies—subject to reasonable restrictions and constitutional provisions.",
                keywords="constitution, rights, fundamental, equality, freedom, article",
                next_steps="Read the text of Part III on official government/constitutional portals and consult qualified legal counsel or legal aid for specific disputes.",
                source_url="https://www.indiacode.nic.in/",
            ),
        ]
        db.session.add_all(topics)

    if ActSection.query.count() == 0:
        acts = [
            ActSection(
                category_id=cats_by_name["Consumer Law"].id,
                act_name="The Consumer Protection Act",
                year=2019,
                section_number="General Overview",
                title="Consumer Rights & Redressal Framework",
                plain_summary="Provides a framework for protecting consumer interests, addressing unfair trade practices, and seeking redressal for defective goods or deficient services.",
                status_note="Verify current text and rules on India Code",
                source_url="https://www.indiacode.nic.in/",
            ),
            ActSection(
                category_id=cats_by_name["Cyber Law"].id,
                act_name="The Information Technology Act",
                year=2000,
                section_number="General Overview",
                title="Electronic Records & Cyber Offences",
                plain_summary="Addresses legal recognition of electronic records, intermediary responsibilities, and cyber-related offences.",
                status_note="Verify current amendments on India Code",
                source_url="https://www.indiacode.nic.in/",
            ),
        ]
        db.session.add_all(acts)

    if CaseLaw.query.count() == 0:
        cases = [
            CaseLaw(
                category_id=cats_by_name["Constitutional Law"].id,
                case_title="Supreme Court Constitutional Jurisprudence Reference",
                citation_or_year="Official Portal Reference",
                court_name="Supreme Court of India",
                key_principle="Constitutional rights and remedies are interpreted through binding judicial precedents and constitutional text.",
                plain_takeaway="Always verify full judgment text, facts, and current applicability on official court portals before relying on a case note.",
                source_url="https://www.sci.gov.in/",
            ),
        ]
        db.session.add_all(cases)

    if FAQ.query.count() == 0:
        faqs = [
            FAQ(
                category_id=cats_by_name["Constitutional Law"].id,
                question="Does LegalGuide provide formal legal advice?",
                answer="No. LegalGuide is an educational, rule-based legal information tool (with no AI) designed to help users explore general concepts, statutes, and official portals.",
                source_url="https://nalsa.gov.in/",
            ),
            FAQ(
                category_id=cats_by_name["Consumer Law"].id,
                question="What documents help most in a consumer or contract dispute?",
                answer="Written agreements, invoices or receipts, payment proofs, warranties or terms, and dated written correspondence.",
                source_url="https://www.indiacode.nic.in/",
            ),
        ]
        db.session.add_all(faqs)

    if GuidedQuestion.query.count() == 0:
        starter_rules = [
            GuidedQuestion(
                category_id=cats_by_name["Property Law"].id,
                prompt_text="My landlord is delaying or refusing my security deposit refund.",
                match_keywords="deposit, security deposit, landlord, rent, refund, tenant",
                guidance_summary="Security deposit refunds depend on your written tenancy/lease agreement, agreed deductions, and handover condition.",
                applicable_provisions="Check your lease agreement alongside the Transfer of Property Act, 1882 and applicable state tenancy laws on India Code.",
                related_case_ref="Verify state rent/tenancy rules and civil dispute guidance via eCourts (https://ecourts.gov.in/).",
                next_steps="Review deposit clauses in your agreement, compile payment receipts and move-out photos/messages, and send a written refund request.",
                when_to_see_lawyer="Consult a civil/property lawyer or legal aid authority if a substantial deposit is withheld or a dispute escalates.",
                source_url="https://www.indiacode.nic.in/",
            ),
            GuidedQuestion(
                category_id=cats_by_name["Consumer Law"].id,
                prompt_text="I bought a defective product and want a replacement or refund.",
                match_keywords="defective, product, refund, replacement, consumer, warranty, broken",
                guidance_summary="Buyers of goods and services have statutory protections against defective products and unfair trade practices.",
                applicable_provisions="Review provisions of the Consumer Protection Act, 2019 on India Code.",
                related_case_ref="Check consumer redressal procedures and court/commission portals.",
                next_steps="Keep the bill/invoice, photos/videos of the defect, and written complaints sent to the seller or manufacturer.",
                when_to_see_lawyer="Consult a consumer lawyer or legal aid clinic if written complaints are ignored or you plan to file a formal complaint.",
                source_url="https://www.indiacode.nic.in/",
            ),
        ]
        db.session.add_all(starter_rules)

    if LegalResource.query.count() == 0:
        resources = [
            LegalResource(
                title="India Code — Central & State Acts Repository",
                authority="Legislative Department, Govt. of India",
                description="Official repository to verify bare Acts, sections, and amendments.",
                url="https://www.indiacode.nic.in/",
                resource_type="Statutes",
            ),
            LegalResource(
                title="eCourts Services",
                authority="eCourts Project, India",
                description="Official portal for court case status, orders, and cause lists.",
                url="https://ecourts.gov.in/",
                resource_type="Court",
            ),
            LegalResource(
                title="National Legal Services Authority (NALSA)",
                authority="NALSA",
                description="Information on free legal aid eligibility and legal services authorities.",
                url="https://nalsa.gov.in/",
                resource_type="Legal Aid",
            ),
        ]
        db.session.add_all(resources)

    db.session.commit()


def evaluate_rule_engine(category_id, question_id, keywords_text):
    query_clean = (keywords_text or "").strip().lower()
    terms = [t.strip() for t in query_clean.replace(",", " ").split() if len(t.strip()) >= 2]

    selected_question = None
    if question_id:
        selected_question = db.session.get(GuidedQuestion, question_id)

    if selected_question:
        return {
            "mode": "Guided Question Match",
            "category_name": selected_question.category.name if selected_question.category else "General",
            "title": selected_question.prompt_text,
            "summary": selected_question.guidance_summary,
            "provisions": selected_question.applicable_provisions,
            "case_ref": selected_question.related_case_ref or "Verify relevant authorities and precedents on official portals.",
            "next_steps": selected_question.next_steps,
            "when_to_see_lawyer": selected_question.when_to_see_lawyer,
            "source_url": selected_question.source_url,
        }

    candidates = GuidedQuestion.query.order_by(GuidedQuestion.id).all()
    if category_id:
        filtered = [q for q in candidates if q.category_id == category_id]
        if filtered:
            candidates = filtered

    best_rule = None
    best_score = 0

    for rule in candidates:
        haystack = f"{rule.prompt_text} {rule.match_keywords} {rule.guidance_summary}".lower()
        score = 0
        if query_clean and query_clean in haystack:
            score += 5
        for term in terms:
            if term in haystack:
                score += 1
        if score > best_score:
            best_score = score
            best_rule = rule

    if best_rule and best_score > 0:
        return {
            "mode": f"Keyword Rule Match (Score: {best_score})",
            "category_name": best_rule.category.name if best_rule.category else "General",
            "title": best_rule.prompt_text,
            "summary": best_rule.guidance_summary,
            "provisions": best_rule.applicable_provisions,
            "case_ref": best_rule.related_case_ref or "Verify relevant authorities and precedents on official portals.",
            "next_steps": best_rule.next_steps,
            "when_to_see_lawyer": best_rule.when_to_see_lawyer,
            "source_url": best_rule.source_url,
        }

    cat_obj = db.session.get(LegalCategory, category_id) if category_id else None
    cat_label = cat_obj.name if cat_obj else "General Indian Law"
    return {
        "mode": "Keyword Rule Match",
        "category_name": cat_label,
        "title": keywords_text.strip() if keywords_text and keywords_text.strip() else "General Legal Guidance",
        "summary": "No exact predefined rule matched your exact words yet. Try choosing a guided question below or searching keywords like 'deposit', 'refund', 'cyber', or 'rights'.",
        "provisions": "Verify applicable Central or State Acts and sections on India Code (https://www.indiacode.nic.in/).",
        "case_ref": "Check official Supreme Court (https://www.sci.gov.in/) or eCourts (https://ecourts.gov.in/) portals.",
        "next_steps": "Browse the Legal Categories or Acts and Sections Library to explore relevant provisions.",
        "when_to_see_lawyer": "Consult a qualified advocate or Legal Services Authority (https://nalsa.gov.in/) if you have a dispute, notice, court date, or urgent legal question.",
        "source_url": "https://www.indiacode.nic.in/",
    }


@app.route("/")
def index():
    categories = LegalCategory.query.order_by(LegalCategory.id).all()
    featured_topics = LegalTopic.query.order_by(LegalTopic.id.desc()).limit(4).all()
    return render_template("index.html", categories=categories, featured_topics=featured_topics)


@app.route("/login", methods=["GET", "POST"])
def login():
    if current_user():
        return redirect(url_for("dashboard"))

    if request.method == "POST":
        email = (request.form.get("email") or "").strip().lower()
        password = request.form.get("password") or ""
        user = User.query.filter_by(email=email).first()
        if user and user.check_password(password):
            session["user_id"] = user.id
            flash(f"Welcome back, {user.full_name}!", "success")
            if user.role == "admin":
                return redirect(url_for("admin_dashboard"))
            return redirect(url_for("dashboard"))
        flash("Invalid email or password.", "danger")

    return render_template("login.html")


@app.route("/register", methods=["GET", "POST"])
def register():
    if current_user():
        return redirect(url_for("dashboard"))

    if request.method == "POST":
        full_name = (request.form.get("full_name") or "").strip()
        email = (request.form.get("email") or "").strip().lower()
        password = request.form.get("password") or ""

        if not full_name or not email or not password:
            flash("All fields are required.", "danger")
            return render_template("register.html")

        if User.query.filter_by(email=email).first():
            flash("An account with that email already exists.", "warning")
            return render_template("register.html")

        user = User(full_name=full_name, email=email, role="user")
        user.set_password(password)
        db.session.add(user)
        db.session.commit()
        session["user_id"] = user.id
        flash("Account created successfully!", "success")
        return redirect(url_for("dashboard"))

    return render_template("register.html")


@app.route("/logout")
def logout():
    session.pop("user_id", None)
    flash("You have been logged out.", "info")
    return redirect(url_for("index"))


@app.route("/dashboard")
@login_required
def dashboard():
    user = current_user()
    saved_entries = SavedTopic.query.filter_by(user_id=user.id).order_by(SavedTopic.saved_at.desc()).all()
    searches = SearchHistory.query.filter_by(user_id=user.id).order_by(SearchHistory.searched_at.desc()).limit(15).all()
    return render_template("dashboard.html", user=user, saved_entries=saved_entries, searches=searches)


@app.route("/save-topic/<int:topic_id>", methods=["POST"])
@login_required
def save_topic(topic_id):
    topic = db.session.get(LegalTopic, topic_id)
    if not topic:
        flash("Topic not found.", "warning")
        return redirect(url_for("search"))

    user = current_user()
    existing = SavedTopic.query.filter_by(user_id=user.id, topic_id=topic.id).first()
    if existing:
        db.session.delete(existing)
        db.session.commit()
        flash("Removed topic from saved list.", "info")
    else:
        db.session.add(SavedTopic(user_id=user.id, topic_id=topic.id))
        db.session.commit()
        flash("Topic saved to your dashboard.", "success")

    return redirect(request.referrer or url_for("dashboard"))


@app.route("/category/<slug>")
def category_detail(slug):
    category = LegalCategory.query.filter_by(slug=slug).first_or_404()
    topics = LegalTopic.query.filter_by(category_id=category.id).all()
    acts = ActSection.query.filter_by(category_id=category.id).all()
    cases = CaseLaw.query.filter_by(category_id=category.id).all()
    faqs = FAQ.query.filter_by(category_id=category.id).all()

    user = current_user()
    saved_topic_ids = set()
    if user:
        saved_topic_ids = {s.topic_id for s in SavedTopic.query.filter_by(user_id=user.id).all()}

    return render_template(
        "category.html",
        category=category,
        topics=topics,
        acts=acts,
        cases=cases,
        faqs=faqs,
        saved_topic_ids=saved_topic_ids,
    )


@app.route("/search")
def search():
    q = (request.args.get("q") or "").strip()
    cat_slug = (request.args.get("category") or "").strip()
    categories = LegalCategory.query.order_by(LegalCategory.name).all()

    topics = []
    acts = []
    cases = []
    faqs = []
    total_matches = 0

    if q or cat_slug:
        pattern = f"%{q}%" if q else "%%"
        topic_query = LegalTopic.query
        act_query = ActSection.query
        case_query = CaseLaw.query
        faq_query = FAQ.query

        if cat_slug:
            selected_cat = LegalCategory.query.filter_by(slug=cat_slug).first()
            if selected_cat:
                topic_query = topic_query.filter(LegalTopic.category_id == selected_cat.id)
                act_query = act_query.filter(ActSection.category_id == selected_cat.id)
                case_query = case_query.filter(CaseLaw.category_id == selected_cat.id)
                faq_query = faq_query.filter(FAQ.category_id == selected_cat.id)

        if q:
            topic_query = topic_query.filter(
                db.or_(
                    LegalTopic.title.ilike(pattern),
                    LegalTopic.summary.ilike(pattern),
                    LegalTopic.simple_explanation.ilike(pattern),
                    LegalTopic.keywords.ilike(pattern),
                )
            )
            act_query = act_query.filter(
                db.or_(
                    ActSection.act_name.ilike(pattern),
                    ActSection.section_number.ilike(pattern),
                    ActSection.title.ilike(pattern),
                    ActSection.plain_summary.ilike(pattern),
                )
            )
            case_query = case_query.filter(
                db.or_(
                    CaseLaw.case_title.ilike(pattern),
                    CaseLaw.key_principle.ilike(pattern),
                    CaseLaw.plain_takeaway.ilike(pattern),
                )
            )
            faq_query = faq_query.filter(
                db.or_(FAQ.question.ilike(pattern), FAQ.answer.ilike(pattern))
            )

        topics = topic_query.all()
        acts = act_query.all()
        cases = case_query.all()
        faqs = faq_query.all()
        total_matches = len(topics) + len(acts) + len(cases) + len(faqs)

        if q:
            user = current_user()
            db.session.add(
                SearchHistory(
                    user_id=user.id if user else None,
                    query_text=q[:255],
                    matched_count=total_matches,
                )
            )
            db.session.commit()

    user = current_user()
    saved_topic_ids = {s.topic_id for s in SavedTopic.query.filter_by(user_id=user.id).all()} if user else set()

    return render_template(
        "search.html",
        q=q,
        cat_slug=cat_slug,
        categories=categories,
        topics=topics,
        acts=acts,
        cases=cases,
        faqs=faqs,
        total_matches=total_matches,
        saved_topic_ids=saved_topic_ids,
    )


@app.route("/assistant", methods=["GET", "POST"])
def assistant():
    categories = LegalCategory.query.order_by(LegalCategory.name).all()
    guided_questions = GuidedQuestion.query.order_by(GuidedQuestion.id).all()

    selected_category_id = request.form.get("category_id", type=int) if request.method == "POST" else None
    selected_question_id = request.form.get("question_id", type=int) if request.method == "POST" else None
    keywords_input = (request.form.get("keywords") or "") if request.method == "POST" else ""

    if request.method == "POST":
        sample_type = request.form.get("sample")
        if sample_type == "deposit":
            keywords_input = "security deposit refund landlord"
            selected_question_id = None
        elif sample_type == "defective":
            keywords_input = "defective product refund"
            selected_question_id = None

        result = evaluate_rule_engine(selected_category_id, selected_question_id, keywords_input)
    else:
        result = None

    return render_template(
        "assistant.html",
        categories=categories,
        guided_questions=guided_questions,
        selected_category_id=selected_category_id,
        selected_question_id=selected_question_id,
        keywords_input=keywords_input,
        result=result,
    )


@app.route("/acts")
def acts_library():
    acts = ActSection.query.order_by(ActSection.act_name, ActSection.id).all()
    return render_template("acts.html", acts=acts)


@app.route("/cases")
@app.route("/case-laws", endpoint="case_laws")
def cases_library():
    cases = CaseLaw.query.order_by(CaseLaw.id.desc()).all()
    return render_template("cases.html", cases=cases)


@app.route("/faqs")
def faqs_page():
    faqs = FAQ.query.order_by(FAQ.id).all()
    return render_template("faqs.html", faqs=faqs)


@app.route("/resources")
def resources_page():
    resources = LegalResource.query.order_by(LegalResource.id).all()
    return render_template("resources.html", resources=resources)


@app.route("/admin", methods=["GET", "POST"])
@admin_required
def admin_dashboard():
    categories = LegalCategory.query.order_by(LegalCategory.name).all()

    if request.method == "POST":
        form_type = request.form.get("form_type")

        if form_type == "add_topic":
            cat_id = request.form.get("category_id", type=int)
            title = (request.form.get("title") or "").strip()
            summary = (request.form.get("summary") or "").strip()
            simple_explanation = (request.form.get("simple_explanation") or "").strip()
            keywords = (request.form.get("keywords") or "").strip()
            next_steps = (request.form.get("next_steps") or "").strip()
            source_url = (request.form.get("source_url") or "https://www.indiacode.nic.in/").strip()

            if cat_id and title and summary and simple_explanation and keywords and next_steps:
                db.session.add(
                    LegalTopic(
                        category_id=cat_id,
                        title=title,
                        summary=summary,
                        simple_explanation=simple_explanation,
                        keywords=keywords,
                        next_steps=next_steps,
                        source_url=source_url,
                    )
                )
                db.session.commit()
                flash("Legal topic added.", "success")
            else:
                flash("Please fill in all required topic fields.", "danger")

        elif form_type == "add_act":
            cat_id = request.form.get("category_id", type=int) or None
            act_name = (request.form.get("act_name") or "").strip()
            year = request.form.get("year", type=int)
            section_number = (request.form.get("section_number") or "General").strip()
            title = (request.form.get("title") or "").strip()
            plain_summary = (request.form.get("plain_summary") or "").strip()
            source_url = (request.form.get("source_url") or "https://www.indiacode.nic.in/").strip()

            if act_name and title and plain_summary:
                db.session.add(
                    ActSection(
                        category_id=cat_id,
                        act_name=act_name,
                        year=year,
                        section_number=section_number,
                        title=title,
                        plain_summary=plain_summary,
                        source_url=source_url,
                    )
                )
                db.session.commit()
                flash("Act / Section added.", "success")
            else:
                flash("Please fill in all required Act fields.", "danger")

        elif form_type == "add_rule":
            cat_id = request.form.get("category_id", type=int)
            prompt_text = (request.form.get("prompt_text") or "").strip()
            match_keywords = (request.form.get("match_keywords") or "").strip()
            guidance_summary = (request.form.get("guidance_summary") or "").strip()
            applicable_provisions = (request.form.get("applicable_provisions") or "").strip()
            related_case_ref = (request.form.get("related_case_ref") or "").strip()
            next_steps = (request.form.get("next_steps") or "").strip()
            when_to_see_lawyer = (request.form.get("when_to_see_lawyer") or "").strip()
            source_url = (request.form.get("source_url") or "https://www.indiacode.nic.in/").strip()

            if (
                cat_id
                and prompt_text
                and match_keywords
                and guidance_summary
                and applicable_provisions
                and next_steps
                and when_to_see_lawyer
            ):
                db.session.add(
                    GuidedQuestion(
                        category_id=cat_id,
                        prompt_text=prompt_text,
                        match_keywords=match_keywords,
                        guidance_summary=guidance_summary,
                        applicable_provisions=applicable_provisions,
                        related_case_ref=related_case_ref,
                        next_steps=next_steps,
                        when_to_see_lawyer=when_to_see_lawyer,
                        source_url=source_url,
                    )
                )
                db.session.commit()
                flash("Guided rule added.", "success")
            else:
                flash("Please fill in all required rule fields.", "danger")

        return redirect(url_for("admin_dashboard"))

    stats = {
        "users": User.query.count(),
        "topics": LegalTopic.query.count(),
        "acts": ActSection.query.count(),
        "questions": GuidedQuestion.query.count(),
        "searches": SearchHistory.query.count(),
    }

    return render_template("admin.html", categories=categories, stats=stats)


with app.app_context():
    db.create_all()
    seed_initial_data()
    seed_extra_guided_questions()
    seed_more_guided_questions()
    seed_more_legal_topics()


if __name__ == "__main__":
    app.run(debug=True)