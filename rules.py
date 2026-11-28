import re
from models import GuidedQuestion, LegalTopic, LegalCategory


def _tokenize(text):
    """Split text into lowercase alphanumeric tokens for simple keyword matching."""
    if not text:
        return []
    return re.findall(r"[a-z0-9]+", text.lower())


def evaluate_rule_assistant(selected_question_id=None, user_query="", selected_category_id=None):
    """
    Rule-based, non-AI helper that matches a predefined guided question
    and/or keyword query to return structured legal information.
    """
    cleaned_query = (user_query or "").strip()
    query_tokens = set(_tokenize(cleaned_query))

    # 1. If the user explicitly picked a predefined guided question, prioritize it
    matched_question = None
    if selected_question_id:
        matched_question = GuidedQuestion.query.get(int(selected_question_id))

    # 2. Otherwise, score predefined GuidedQuestions using keyword & phrase matching
    if not matched_question and cleaned_query:
        candidates = GuidedQuestion.query.all()
        best_score = 0
        for q in candidates:
            score = 0
            prompt_lower = q.prompt_text.lower()
            keywords = [kw.strip().lower() for kw in q.match_keywords.split(",") if kw.strip()]

            # Direct phrase/substring check
            if cleaned_query.lower() in prompt_lower or prompt_lower in cleaned_query.lower():
                score += 10

            for kw in keywords:
                if kw in cleaned_query.lower():
                    score += 4
                kw_tokens = set(_tokenize(kw))
                score += len(query_tokens.intersection(kw_tokens)) * 2

            if score > best_score:
                best_score = score
                matched_question = q

        if best_score == 0:
            matched_question = None

    # 3. Also find matching LegalTopics via keywords/text
    matching_topics = []
    all_topics = LegalTopic.query.all()
    for topic in all_topics:
        if selected_category_id and topic.category_id != int(selected_category_id):
            continue
        topic_keywords = [kw.strip().lower() for kw in topic.keywords.split(",") if kw.strip()]
        haystack = f"{topic.title} {topic.summary} {topic.simple_explanation} {topic.keywords}".lower()

        hit = False
        if cleaned_query and cleaned_query.lower() in haystack:
            hit = True
        for kw in topic_keywords:
            if cleaned_query and kw in cleaned_query.lower():
                hit = True
            if query_tokens.intersection(set(_tokenize(kw))):
                hit = True
        if matched_question and topic.category_id == matched_question.category_id:
            hit = True

        if hit:
            matching_topics.append(topic)

    # 4. Determine category name if available
    category_obj = None
    if matched_question:
        category_obj = LegalCategory.query.get(matched_question.category_id)
    elif selected_category_id:
        category_obj = LegalCategory.query.get(int(selected_category_id))
    elif matching_topics:
        category_obj = LegalCategory.query.get(matching_topics[0].category_id)

    # 5. Build a clear, transparent rule-based response
    if matched_question:
        return {
            "found": True,
            "mode": "Guided Question + Keyword Rule Match",
            "category_name": category_obj.name if category_obj else "General Legal Information",
            "issue_title": matched_question.prompt_text,
            "summary": matched_question.guidance_summary,
            "provisions": matched_question.applicable_provisions,
            "case_ref": matched_question.related_case_ref,
            "next_steps": matched_question.next_steps,
            "when_to_see_lawyer": matched_question.when_to_see_lawyer,
            "source_url": matched_question.source_url,
            "matching_topics": matching_topics,
            "disclaimer": (
                "General Legal Information Only: LegalGuide uses predefined rules and keyword matching "
                "(no AI) for educational awareness. This is not formal legal advice."
            ),
        }

    if matching_topics or cleaned_query:
        first_topic = matching_topics[0] if matching_topics else None
        return {
            "found": bool(matching_topics),
            "mode": "Keyword Rule Match",
            "category_name": category_obj.name if category_obj else "General Legal Information",
            "issue_title": cleaned_query or (first_topic.title if first_topic else "General Query"),
            "summary": (
                first_topic.simple_explanation
                if first_topic
                else (
                    "No exact predefined rule matched your exact words yet. Try choosing a guided question "
                    "below or searching keywords like 'deposit', 'refund', 'cyber', or 'rights'."
                )
            ),
            "provisions": (
                "Verify applicable Central or State Acts and sections on India Code (https://www.indiacode.nic.in/)."
            ),
            "case_ref": "Check official Supreme Court (https://www.sci.gov.in/) or eCourts (https://ecourts.gov.in/) portals.",
            "next_steps": (
                first_topic.next_steps
                if first_topic
                else "Browse the Legal Categories or Acts and Sections Library to explore relevant provisions."
            ),
            "when_to_see_lawyer": (
                "Consult a qualified advocate or Legal Services Authority (https://nalsa.gov.in/) "
                "if you have a dispute, notice, court date, or urgent legal question."
            ),
            "source_url": first_topic.source_url if first_topic else "https://www.indiacode.nic.in/",
            "matching_topics": matching_topics,
            "disclaimer": (
                "General Legal Information Only: LegalGuide uses predefined rules and keyword matching "
                "(no AI) for educational awareness. This is not formal legal advice."
            ),
        }

    return {
        "found": False,
        "mode": "Awaiting Input",
        "category_name": category_obj.name if category_obj else "General Legal Information",
        "issue_title": "",
        "summary": "",
        "provisions": "",
        "case_ref": "",
        "next_steps": "",
        "when_to_see_lawyer": "",
        "source_url": "https://www.indiacode.nic.in/",
        "matching_topics": [],
        "disclaimer": (
            "General Legal Information Only: LegalGuide uses predefined rules and keyword matching "
            "(no AI) for educational awareness. This is not formal legal advice."
        ),
    }