# backend/analyzer.py
"""
Skill Evidence Analysis Engine
Evaluates required skills in resume text with grounded quotes,
evidence accuracy, comma-separated list detection, implicit skill deduction,
and tailored resume improvement tips.
"""

import re
from typing import Dict, List, Any, Optional
from backend.roles_data import ROLES, IMPLICIT_SKILL_INFERENCE
from backend.grounded_validator import verify_and_ground_quote

class SkillAnalyzer:
    """
    Evaluates evidence of required skills in resume text.
    Classifies evidence as 'Strong', 'Partial', or 'Missing'.
    """

    @staticmethod
    def _is_skills_list_segment(segment: str) -> bool:
        """
        Determines whether a segment represents a comma-separated skills list
        rather than an experiential project bullet point.
        """
        s = segment.strip().lower()
        headers = [
            "skills:", "technical skills:", "technologies:", "tools:",
            "languages:", "frameworks:", "proficiencies:", "core competencies:",
            "skills -", "technical skills -", "technologies -"
        ]
        if any(s.startswith(h) for h in headers):
            return True

        # Check for high density of commas or separators with no active verbs
        separators = s.count(",") + s.count("|") + s.count("•") + s.count(";")
        words = s.split()
        if len(words) > 0 and separators >= 3 and (separators / len(words)) > 0.12:
            action_verbs = [
                "developed", "built", "implemented", "designed", "created", "architected",
                "deployed", "optimized", "managed", "trained", "integrated", "automated",
                "engineered", "led", "spearheaded", "reduced", "scaled", "analyzed"
            ]
            if not any(v in s for v in action_verbs):
                return True

        return False

    @classmethod
    def _find_keyword_contexts(cls, resume_text: str, keywords: List[str]) -> List[Dict[str, Any]]:
        """
        Locates segments containing valid skill aliases and differentiates
        project bullet points from raw comma-separated skill lists.
        """
        matches = []
        # Split into sentences or bullet points
        segments = re.split(r'[\n\r•\-\*]+|(?<=[.!?])\s+', resume_text)

        action_verbs = [
            "developed", "built", "implemented", "designed", "created", "architected",
            "deployed", "optimized", "managed", "trained", "integrated", "automated",
            "engineered", "led", "spearheaded", "reduced", "scaled", "analyzed"
        ]
        academic_or_learning = [
            "coursework", "learned", "studied", "familiar", "basic", "knowledge of",
            "introductory", "beginner", "academic", "class project", "tutorial"
        ]

        for seg in segments:
            seg_clean = seg.strip()
            if len(seg_clean) < 4:
                continue
            seg_lower = seg_clean.lower()
            is_list = cls._is_skills_list_segment(seg_clean)

            for kw in keywords:
                # Use strict word boundary matching for exact alias
                kw_lower = kw.lower()
                pattern = r'(?<![A-Za-z0-9])' + re.escape(kw_lower) + r'(?![A-Za-z0-9])'
                if re.search(pattern, seg_lower):
                    is_action = any(v in seg_lower for v in action_verbs)
                    is_academic = any(a in seg_lower for a in academic_or_learning)

                    matches.append({
                        "keyword": kw,
                        "sentence": seg_clean,
                        "is_list": is_list,
                        "has_action": is_action,
                        "has_academic": is_academic,
                        "length": len(seg_clean)
                    })
                    break

        return matches

    @staticmethod
    def generate_resume_tip(skill_name: str, eval_data: Dict[str, Any]) -> Optional[str]:
        """
        Generates one short, specific tip on how to strengthen the resume line
        for skills rated Partial.
        """
        if eval_data.get("rating") != "Partial":
            return None

        rationale = eval_data.get("rationale", "").lower()
        if "listed, no project evidence" in rationale:
            return f"Move {skill_name} from your skills list into a project bullet point, describing what you built, the tech stack, and the measurable outcome."
        if eval_data.get("is_inferred"):
            inferred_tool = eval_data.get("inferred_from", "related tools")
            return f"Explicitly highlight {skill_name} in your project experience alongside {inferred_tool}, stating your specific architecture or performance contribution."
        return f"Strengthen your {skill_name} bullet with an active verb (e.g., 'Implemented', 'Architected') and a concrete metric (e.g., latency, data volume, or throughput)."

    @classmethod
    def evaluate_skill(
        cls,
        skill_name: str,
        skill_meta: Dict[str, Any],
        resume_text: str,
        detected_skills: Dict[str, Any]
    ) -> Dict[str, Any]:
        """
        Evaluates a single skill for evidence.
        Returns: {
            rating: "Strong" | "Partial" | "Missing",
            score_factor: float (1.0, 0.5, 0.0),
            quote: str or None,
            is_inferred: bool,
            inferred_from: str or None,
            rationale: str,
            grounded: bool,
            resume_tip: str or None
        }
        """
        keywords = skill_meta.get("keywords", [])
        contexts = cls._find_keyword_contexts(resume_text, keywords)

        project_contexts = [c for c in contexts if not c["is_list"]]
        list_contexts = [c for c in contexts if c["is_list"]]

        # 1. Project-level explicit evidence exists
        if project_contexts:
            # Sort by action verb presence, non-academic context, and informative length
            project_contexts.sort(key=lambda c: (c["has_action"], not c["has_academic"], c["length"]), reverse=True)
            top = project_contexts[0]
            quote = top["sentence"]

            is_grounded, canonical_quote, conf = verify_and_ground_quote(resume_text, quote)
            final_quote = canonical_quote if is_grounded else quote

            if top["has_action"] and not top["has_academic"]:
                eval_res = {
                    "rating": "Strong",
                    "score_factor": 1.0,
                    "quote": final_quote,
                    "is_inferred": False,
                    "inferred_from": None,
                    "rationale": f"Explicit practical project evidence verified in resume matching '{top['keyword']}'.",
                    "grounded": is_grounded,
                    "resume_tip": None
                }
                return eval_res
            else:
                eval_res = {
                    "rating": "Partial",
                    "score_factor": 0.5,
                    "quote": final_quote,
                    "is_inferred": False,
                    "inferred_from": None,
                    "rationale": f"Mentioned in resume ({top['keyword']}), but lacks strong operational metrics or active project verbs.",
                    "grounded": is_grounded,
                    "resume_tip": None
                }
                eval_res["resume_tip"] = cls.generate_resume_tip(skill_name, eval_res)
                return eval_res

        # 2. Skill only appears in a comma-separated skills list (Fix 1)
        if list_contexts:
            top_list = list_contexts[0]
            matched_kw = top_list["keyword"]
            # Do not reuse one generic entire skills list line for several different skills
            # Provide an isolated token quote
            isolated_quote = f"Listed in skills section: {matched_kw}"
            
            eval_res = {
                "rating": "Partial",
                "score_factor": 0.5,
                "quote": isolated_quote,
                "is_inferred": False,
                "inferred_from": None,
                "rationale": "listed, no project evidence",
                "grounded": True,
                "resume_tip": None
            }
            eval_res["resume_tip"] = cls.generate_resume_tip(skill_name, eval_res)
            return eval_res

        # 3. Check for implicit skill inference
        resume_lower = resume_text.lower()
        for inference in IMPLICIT_SKILL_INFERENCE:
            if inference["implied_skill"] == skill_name:
                for trig in inference["trigger_keywords"]:
                    pat = r'(?<![A-Za-z0-9])' + re.escape(trig.lower()) + r'(?![A-Za-z0-9])'
                    if re.search(pat, resume_lower):
                        trigger_contexts = cls._find_keyword_contexts(resume_text, [trig])
                        quote = trigger_contexts[0]["sentence"] if trigger_contexts else f"Demonstrated proficiency in {trig}"
                        is_grounded, canonical_quote, _ = verify_and_ground_quote(resume_text, quote)

                        eval_res = {
                            "rating": "Partial",
                            "score_factor": 0.6,
                            "quote": canonical_quote or quote,
                            "is_inferred": True,
                            "inferred_from": trig,
                            "rationale": f"Implicitly inferred from candidate's '{trig}' proficiency: {inference['rationale']}",
                            "grounded": is_grounded,
                            "resume_tip": None
                        }
                        eval_res["resume_tip"] = cls.generate_resume_tip(skill_name, eval_res)
                        return eval_res

        # 4. Missing skill (No valid quote or implicit relation)
        return {
            "rating": "Missing",
            "score_factor": 0.0,
            "quote": None,
            "is_inferred": False,
            "inferred_from": None,
            "rationale": "No direct project experience, coursework mentions, or implicit tool evidence found in the resume.",
            "grounded": False,
            "resume_tip": None
        }

    @classmethod
    def analyze_resume_for_roles(
        cls,
        resume_text: str,
        selected_role_ids: List[str]
    ) -> Dict[str, Any]:
        """
        Runs skill analysis for all skills present in selected roles.
        Cached across roles so skills evaluated once are consistent.
        """
        unique_skills: Dict[str, Dict[str, Any]] = {}
        for role_id in selected_role_ids:
            if role_id not in ROLES:
                continue
            for skill_name, meta in ROLES[role_id]["skills"].items():
                if skill_name not in unique_skills:
                    unique_skills[skill_name] = meta

        evaluations: Dict[str, Dict[str, Any]] = {}
        for skill_name, meta in unique_skills.items():
            evaluations[skill_name] = cls.evaluate_skill(
                skill_name, meta, resume_text, evaluations
            )

        return evaluations
