# backend/prioritizer.py
"""
Multi-Role Match Scoring & Synergistic Cross-Role Prioritizer
Computes per-role match percentages and ranks cross-role skill gaps
according to weighted necessity, multi-role leverage, and deficiency depth.
"""

from typing import Dict, List, Any
from backend.roles_data import ROLES, get_resource_for_skill

class Prioritizer:
    """
    Computes per-role match percentages (0-100%) and
    ranks cross-role skill gaps according to weighted necessity and cross-role leverage.
    """

    @classmethod
    def calculate_role_scores(
        cls,
        selected_role_ids: List[str],
        skill_evaluations: Dict[str, Dict[str, Any]]
    ) -> Dict[str, Any]:
        """
        Calculates individual match scores for each chosen role.
        Score = sum(weight * score_factor) / sum(weight) * 100
        """
        role_results = {}

        for role_id in selected_role_ids:
            if role_id not in ROLES:
                continue

            role_def = ROLES[role_id]
            total_weight = 0.0
            earned_weight = 0.0
            breakdown = []

            for skill_name, skill_meta in role_def["skills"].items():
                weight = skill_meta["weight"]
                total_weight += weight

                eval_data = skill_evaluations.get(skill_name, {
                    "rating": "Missing",
                    "score_factor": 0.0,
                    "quote": None,
                    "is_inferred": False,
                    "rationale": "Not evaluated",
                    "resume_tip": None
                })

                factor = eval_data.get("score_factor", 0.0)
                contribution = weight * factor
                earned_weight += contribution

                breakdown.append({
                    "skill": skill_name,
                    "category": skill_meta.get("category", "General"),
                    "weight": weight,
                    "effort_hours": skill_meta.get("effort_hours", 8),
                    "rating": eval_data.get("rating", "Missing"),
                    "score_factor": factor,
                    "earned": round(contribution, 1),
                    "quote": eval_data.get("quote"),
                    "is_inferred": eval_data.get("is_inferred", False),
                    "rationale": eval_data.get("rationale"),
                    "resume_tip": eval_data.get("resume_tip")
                })

            match_pct = round((earned_weight / total_weight * 100), 1) if total_weight > 0 else 0.0

            role_results[role_id] = {
                "role_id": role_id,
                "title": role_def["title"],
                "icon": role_def["icon"],
                "description": role_def["description"],
                "match_percentage": match_pct,
                "earned_weight": round(earned_weight, 1),
                "total_weight": total_weight,
                "breakdown": breakdown
            }

        return role_results

    @classmethod
    def rank_cross_role_gaps(
        cls,
        selected_role_ids: List[str],
        skill_evaluations: Dict[str, Dict[str, Any]]
    ) -> List[Dict[str, Any]]:
        """
        Calculates the cross-role priority of missing or partial skills.
        Priority Score = (Sum of role weights) * (Roles needing skill) * Deficiency
        Where Deficiency = (1.0 - score_factor).
        """
        skill_usage: Dict[str, Dict[str, Any]] = {}

        for role_id in selected_role_ids:
            if role_id not in ROLES:
                continue

            role_def = ROLES[role_id]
            for skill_name, skill_meta in role_def["skills"].items():
                if skill_name not in skill_usage:
                    skill_usage[skill_name] = {
                        "skill": skill_name,
                        "category": skill_meta.get("category", "General"),
                        "effort_hours": skill_meta.get("effort_hours", 8),
                        "roles_needing": [],
                        "total_weight": 0.0,
                    }

                skill_usage[skill_name]["roles_needing"].append({
                    "role_id": role_id,
                    "role_title": role_def["title"],
                    "weight": skill_meta["weight"]
                })
                skill_usage[skill_name]["total_weight"] += skill_meta["weight"]

        ranked_gaps = []

        for skill_name, usage in skill_usage.items():
            eval_data = skill_evaluations.get(skill_name, {
                "rating": "Missing",
                "score_factor": 0.0,
                "quote": None,
                "is_inferred": False,
                "resume_tip": None
            })

            factor = eval_data.get("score_factor", 0.0)
            deficiency = 1.0 - factor

            # Only include if there is a gap (Missing or Partial)
            if deficiency <= 0.0:
                continue

            role_count = len(usage["roles_needing"])
            total_weight = usage["total_weight"]

            priority_score = round(total_weight * role_count * deficiency, 2)
            is_linchpin = role_count >= 2

            # Formulate the exact calculation string for the tooltip (Part 1 Fix 3)
            pts_val = int(total_weight) if total_weight.is_integer() else total_weight
            roles_word = "role" if role_count == 1 else "roles"
            gap_pct = int(round(deficiency * 100))
            score_val = int(priority_score) if priority_score.is_integer() else priority_score
            priority_calculation = f"{pts_val} pts × {role_count} {roles_word} × {gap_pct}% gap = {score_val}"

            # Fetch curated learning resources & mini project
            resources_data = get_resource_for_skill(skill_name)
            effort_hours = usage.get("effort_hours") or resources_data.get("effort_hours", 8)

            ranked_gaps.append({
                "skill": skill_name,
                "category": usage["category"],
                "effort_hours": effort_hours,
                "current_rating": eval_data.get("rating", "Missing"),
                "score_factor": factor,
                "deficiency": deficiency,
                "role_count": role_count,
                "roles_needing": usage["roles_needing"],
                "total_weight": total_weight,
                "priority_score": priority_score,
                "priority_calculation": priority_calculation,
                "is_linchpin": is_linchpin,
                "linchpin_badge": f"Linchpin · unlocks {role_count} roles" if is_linchpin else None,
                "quote": eval_data.get("quote"),
                "is_inferred": eval_data.get("is_inferred", False),
                "rationale": eval_data.get("rationale"),
                "resume_tip": eval_data.get("resume_tip"),
                "learning": resources_data
            })

        # Sort descending by priority score
        ranked_gaps.sort(key=lambda x: x["priority_score"], reverse=True)

        for idx, item in enumerate(ranked_gaps, 1):
            item["rank"] = idx

        return ranked_gaps
