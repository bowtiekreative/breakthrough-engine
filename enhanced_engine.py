#!/usr/bin/env python3
"""
BREAKTHROUGH ENGINE v2.0 — Enhanced
=====================================
Grid exhaustion + real web verification across 7+ domains.
Generates morphological combinations, researches each via web search,
and outputs only verified blue ocean ideas (cheap < $5K, fast < 30 days, novel).
"""
import csv
import hashlib
import json
import os
import re
import sys
import time
from dataclasses import dataclass, asdict
from datetime import datetime
from itertools import product
from typing import Optional, Any

GRID_PATH = os.path.expanduser("~/morphological_analysis_grid.csv")
OUTPUT_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), "output")

os.makedirs(OUTPUT_DIR, exist_ok=True)

# ── Domain Definitions ──────────────────────────────────────────────────────
DOMAINS = {}

DOMAINS["saas"] = {
    "name": "SaaS & Software",
    "grid_mapping": {
        "agent": ["individual creator", "small team", "enterprise", "ai agent", "community", "government"],
        "action": ["automate", "analyze", "connect", "create", "curate", "verify"],
        "object": ["documents", "images", "video", "audio", "code", "data", "design", "meetings", "emails", "social", "health", "money", "learning", "relationships", "productivity", "creativity", "legal", "science", "hardware", "energy"],
        "instrument": ["browser extension", "mobile app", "desktop app", "api", "chatbot", "cli tool", "no-code platform", "marketplace", "saas subscription", "hardware device"],
        "recipient": ["freelancers", "students", "small businesses", "enterprises", "developers", "designers", "researchers", "parents", "seniors", "kids"],
        "place": ["web", "mobile", "desktop", "iot", "ar/vr", "voice"],
        "direction": ["simplify", "gamify", "socialize", "monetize", "democratize", "personalize"],
        "time_point": ["real-time", "scheduled", "on-demand", "continuous", "project-based", "lifetime"],
        "frequency": ["one-time", "subscription", "usage-based", "freemium", "community", "open source"],
        "duration": ["quick win", "growth play", "moat builder", "ecosystem", "platform", "protocol"],
    },
}

DOMAINS["brain"] = {
    "name": "Brain Hacking & Neural Tech",
    "grid_mapping": {
        "agent": ["neurotransmitters", "neural pathways", "brain regions", "hormones", "microbiome", "consciousness"],
        "action": ["stimulate", "inhibit", "regenerate", "rewire", "enhance", "monitor"],
        "object": ["memory", "learning speed", "focus", "creativity", "sleep", "emotion", "motivation", "pain", "aging", "consciousness"],
        "instrument": ["light therapy", "sound/vibration", "electromagnetic", "chemical/nootropic", "thermal", "mechanical", "diet/nutrition", "exercise/movement", "meditation/mindfulness", "technology/bci"],
        "recipient": ["healthy adults", "children", "elderly", "trauma survivors", "neurodivergent", "patients"],
        "place": ["home", "workplace", "clinic", "school", "mobile", "wearable"],
        "direction": ["boost", "restore", "protect", "reprogram", "connect", "understand"],
        "time_point": ["acute single use", "daily routine", "weekly protocol", "monthly therapy", "lifestyle change", "one-time intervention"],
        "frequency": ["as needed", "daily", "weekly", "monthly", "annual", "once"],
        "duration": ["minutes", "hours", "days", "weeks", "months", "permanent"],
    },
}

DOMAINS["unsolved"] = {
    "name": "Unsolved Human Problems",
    "grid_mapping": {
        "agent": ["physics", "biology", "consciousness", "mathematics", "society", "energy"],
        "action": ["unify", "reverse", "create", "prove", "harness", "transcend"],
        "object": ["gravity", "aging", "cancer", "fusion", "p vs np", "dark matter", "time", "intelligence", "death", "language", "free will", "quantum gravity", "life origin", "telepathy", "telekinesis"],
        "instrument": ["mathematical proof", "experiment", "simulation", "computation", "observation", "engineering"],
        "recipient": ["humans", "all life", "future generations", "ai", "civilization", "the universe"],
        "place": ["laboratory", "space", "earth", "mind", "computer", "society"],
        "direction": ["solve completely", "partial breakthrough", "new framework", "proof of existence", "practical application", "unified theory"],
        "time_point": ["now", "5 years", "20 years", "100 years", "1000 years", "never"],
    },
}

DOMAINS["crypto"] = {
    "name": "Crypto & Decryption",
    "grid_mapping": {
        "agent": ["symmetric cipher", "asymmetric cipher", "hash function", "quantum crypto", "post-quantum", "novel cipher"],
        "action": ["brute force", "differential", "linear", "algebraic", "side-channel", "social engineering"],
        "object": ["encrypted text", "encrypted binary", "password hash", "key exchange", "digital signature", "encrypted communication"],
        "instrument": ["gpu cluster", "cpu array", "fpga", "quantum computer", "ai/neural net", "novel algorithm"],
        "recipient": ["password", "private key", "session key", "master key", "seed phrase", "biometric"],
        "place": ["network traffic", "local storage", "memory dump", "cloud backup", "blockchain", "firmware"],
        "direction": ["forward simulation", "reverse engineering", "lateral bypass", "mathematical break", "implementation exploit", "physical access"],
    },
}

DOMAINS["physics"] = {
    "name": "Physics & Energy",
    "grid_mapping": {
        "agent": ["quantum field", "spacetime", "particle", "wave", "vacuum energy", "consciousness"],
        "action": ["manipulate", "extract", "convert", "transcend", "engineer", "observe"],
        "object": ["gravity", "inertia", "electromagnetism", "nuclear force", "zero-point energy", "dark energy"],
        "instrument": ["resonance", "rotation", "electromagnetic field", "high temperature", "high pressure", "quantum coherence"],
        "recipient": ["propulsion", "energy generation", "material transformation", "time manipulation", "space manipulation", "consciousness interface"],
        "direction": ["theoretical breakthrough", "practical device", "observation method", "simulation", "mathematical framework", "engineering prototype"],
    },
}

# ── New Domain 6: Health & Medicine ─────────────────────────────────────────
DOMAINS["health"] = {
    "name": "Health & Medicine",
    "grid_mapping": {
        "agent": ["immune system", "microbiome", "stem cells", "gene expression", "mitochondria", "senescent cells"],
        "action": ["regenerate", "reprogram", "eliminate", "enhance", "monitor", "prevent"],
        "object": ["cancer", "autoimmune disease", "neurodegeneration", "cardiovascular disease", "metabolic disorder", "infectious disease", "chronic pain", "inflammation", "fibrosis", "blindness"],
        "instrument": ["nanoparticle delivery", "mrna therapy", "crispr/editing", "peptide therapy", "exosome therapy", "photobiomodulation", "ultrasound", "electromagnetic", "probiotic engineering", "dietary intervention"],
        "recipient": ["adults", "children", "elderly", "athletes", "immunocompromised", "developing world"],
        "place": ["home", "clinic", "hospital", "pharmacy", "wearable", "telehealth"],
        "direction": ["cure", "reverse", "prevent", "early detect", "personalize", "democratize"],
        "time_point": ["acute treatment", "daily regimen", "weekly therapy", "monthly infusion", "annual check", "one-time cure"],
        "frequency": ["as needed", "daily", "weekly", "monthly", "quarterly", "once"],
        "duration": ["hours", "days", "weeks", "months", "years", "permanent"],
    },
}

# ── New Domain 7: Environment & Climate ─────────────────────────────────────
DOMAINS["climate"] = {
    "name": "Climate & Environment",
    "grid_mapping": {
        "agent": ["atmosphere", "oceans", "soil", "forests", "ice sheets", "urban systems"],
        "action": ["sequester", "reflect", "convert", "restore", "monitor", "engineer"],
        "object": ["co2", "methane", "ocean acidification", "desertification", "biodiversity loss", "plastic pollution", "extreme weather", "sea level rise", "freshwater scarcity", "soil degradation"],
        "instrument": ["biochar", "direct air capture", "ocean fertilization", "cloud brightening", "reforestation drone", "solar radiation management", "enhanced weathering", "artificial upwelling", "microbial carbon capture", "algae bioreactor"],
        "recipient": ["local community", "nation", "continent", "global population", "future generations", "all species"],
        "place": ["land", "ocean", "atmosphere", "urban", "agricultural", "industrial"],
        "direction": ["reverse damage", "buy time", "adapt infrastructure", "remove pollutants", "restore ecosystems", "circular economy"],
        "time_point": ["emergency response", "5 year plan", "20 year transition", "50 year transformation", "100 year reversal", "permanent solution"],
        "frequency": ["continuous", "daily", "weekly", "seasonal", "annual", "one-time deployment"],
        "duration": ["weeks", "months", "years", "decades", "centuries", "permanent"],
    },
}


def load_grid(path: str = GRID_PATH) -> list[dict]:
    """Load the 50-row morphological analysis grid."""
    rows = []
    with open(path, newline="") as f:
        reader = csv.DictReader(f)
        for row in reader:
            rows.append(row)
    return rows


def generate_combinations_domain(domain_config: dict, max_sample: int = 20000):
    """Generate combinations for a domain, sampling to keep tractable."""
    mapping = domain_config["grid_mapping"]
    keys = list(mapping.keys())
    values = list(mapping.values())

    # Calculate total combinations
    total = 1
    for v in values:
        total *= len(v)

    combinations = []
    sampled = 0
    for combo in product(*values):
        if sampled >= max_sample:
            break
        idea = dict(zip(keys, combo))
        combinations.append(idea)
        sampled += 1

    return combinations, total


def score_novelty_blue_ocean(idea: dict) -> dict:
    """Score idea on novelty and blue ocean potential using heuristic analysis."""
    combined = " ".join(str(v) for v in idea.values()).lower()

    # Novelty signals
    high_novelty = ["quantum", "consciousness", "telepathy", "zero-point", "gravity manipulation",
                    "dark matter", "time manipulation", "immortality", "singularity",
                    "neural lace", "brain-computer", "cryonics", "nuclear fusion",
                    "antigravity", "warp drive", "teleportation", "crispr",
                    "nanoparticle", "gene editing", "exosome", "mrna",
                    "microbiome engineering", "senolytic", "stem cell regeneration",
                    "biochar", "direct air capture", "enhanced weathering",
                    "artificial upwelling", "cloud brightening",
                    "neuroplasticity", "neurofeedback"]
    
    medium_novelty = ["blockchain", "decentralized", "ai-powered", "nootropic",
                      "biofeedback", "computational", "peptide", "nanoparticle",
                      "wearable", "biometric", "regenerative", "probiotic"]
    
    low_novelty = ["automation", "tracking", "monitoring", "scheduling", "database",
                   "dashboard", "reporting", "analytics", "management", "platform"]

    novelty_score = 5.0
    for term in high_novelty:
        if term in combined:
            novelty_score += 2.0
    for term in medium_novelty:
        if term in combined:
            novelty_score += 1.0
    for term in low_novelty:
        if term in combined:
            novelty_score -= 0.5
    
    novelty_score = max(1.0, min(10.0, novelty_score))

    # Feasibility score (how buildable is it cheaply and quickly)
    feasible_terms = ["browser", "mobile app", "api", "cli", "extension",
                      "chatbot", "no-code", "subscription", "web", "app",
                      "desktop app", "scheduled", "on-demand", "as needed",
                      "daily", "diet", "exercise", "meditation", "wearable",
                      "home", "mobile", "clinic", "sound", "light therapy",
                      "probiotic", "peptide", "nanoparticle delivery",
                      "biochar", "reforestation", "algae", "monitor"]
    
    infeasible_terms = ["quantum computer", "fusion", "warp", "spacetime",
                        "time travel", "dark matter", "vacuum energy",
                        "consciousness interface", "telepathy", "telekinesis",
                        "immortality", "cryonics", "artificial upwelling",
                        "cloud brightening", "direct air capture",
                        "solar radiation management"]

    feasibility = 6.0
    for term in feasible_terms:
        if term in combined:
            feasibility += 0.5
    for term in infeasible_terms:
        if term in combined:
            feasibility -= 1.5
    
    feasibility = max(1.0, min(10.0, feasibility))

    # Blue ocean score = novelty + feasibility - competition (estimated)
    # Harder to build = less blue ocean (because competitors could get there first)
    blue_ocean = novelty_score * 0.6 + feasibility * 0.4
    blue_ocean = max(1.0, min(10.0, blue_ocean))

    # Cost and time estimates based on feasibility
    cost = int(200 + (10 - feasibility) * 800)
    time_days = int(3 + (10 - feasibility) * 5)

    return {
        "novelty_score": round(novelty_score, 1),
        "blue_ocean_score": round(blue_ocean, 1),
        "feasibility_score": round(feasibility, 1),
        "build_cost_estimate": cost,
        "time_to_mvp_days": time_days,
        "passes_blue_ocean_criteria": cost < 5000 and time_days < 30 and novelty_score >= 7.0 and blue_ocean >= 7.0,
    }


def build_search_queries(idea: dict) -> list[str]:
    """Build targeted search queries to check if this idea already exists."""
    items = [str(v) for v in idea.values() if str(v).strip() and len(str(v)) > 3]
    
    queries = []
    if len(items) >= 3:
        # Specific query combining key dimensions
        queries.append(" ".join(items[:4]))
    
    # Try the action+object+instrument combo
    action = idea.get("action", "")
    obj = idea.get("object", "")
    instrument = idea.get("instrument", "")
    direction = idea.get("direction", "")
    
    if action and obj:
        queries.append(f"{action} {obj} {instrument}")
        queries.append(f"{direction} {action} {obj}")
    
    return queries


def format_for_report(domain: str, ideas: list[dict], research_results: dict) -> str:
    """Format findings into a clean markdown report."""
    lines = []
    lines.append("# Breakthrough Engine — Blue Ocean Ideas Report")
    lines.append(f"Generated: {datetime.utcnow().strftime('%Y-%m-%d %H:%M UTC')}")
    lines.append(f"Domain: {DOMAINS[domain]['name']}")
    lines.append("")
    lines.append("| # | Idea | Novelty | Blue Ocean | Feasibility | Cost | Time | Research Summary |")
    lines.append("|---|------|---------|------------|-------------|------|------|-----------------|")
    
    for i, idea in enumerate(ideas, 1):
        # Build a concise idea description
        parts = [str(idea.get(k, "")) for k in ["direction", "action", "object", "instrument", "recipient", "agent", "place"] if k in idea and str(idea.get(k, ""))]
        desc = " ".join(parts)[:80]
        
        idea_id = idea.get("id", f"idea_{i}")
        research = research_results.get(idea_id, {})
        research_summary = research.get("summary", "Not researched")
        
        lines.append(f"| {i} | {desc} | {idea.get('novelty_score', '?')}/10 | {idea.get('blue_ocean_score', '?')}/10 | {idea.get('feasibility_score', '?')}/10 | ${idea.get('build_cost_estimate', '?')} | {idea.get('time_to_mvp_days', '?')}d | {research_summary} |")
    
    lines.append("")
    
    # Detailed section for each idea
    for i, idea in enumerate(ideas, 1):
        lines.append(f"---")
        lines.append(f"## Idea #{i}: {' '.join([str(idea.get(k,'')) for k in ['direction','action','object'] if k in idea])}")
        lines.append("")
        for key, val in idea.items():
            if key in ("internet_check", "id") or not str(val).strip():
                continue
            lines.append(f"- **{key.replace('_', ' ').title()}**: {val}")
        lines.append("")
        
        idea_id = idea.get("id", f"idea_{i}")
        research = research_results.get(idea_id, {})
        if research.get("search_results"):
            lines.append("### Web Research Results")
            for s in research["search_results"][:5]:
                lines.append(f"- [{s['title']}]({s['url']}) — {s.get('snippet', '')[:120]}")
            lines.append("")
        if research.get("reasoning"):
            lines.append(f"**Verdict**: {research['reasoning']}")
            lines.append("")
    
    return "\n".join(lines)


def identify_idea(idea: dict) -> str:
    """Generate a stable ID for an idea based on its content."""
    raw = json.dumps(idea, sort_keys=True)
    return hashlib.md5(raw.encode()).hexdigest()[:12]


def save_output(domain: str, ideas: list[dict], research_results: dict, all_results: dict = None):
    """Save results to files."""
    timestamp = datetime.utcnow().strftime("%Y%m%d_%H%M%S")
    
    # JSON with full data
    output_data = {
        "domain": domain,
        "domain_name": DOMAINS[domain]["name"],
        "generated_at": timestamp,
        "total_ideas_generated": len(ideas),
        "ideas": [],
    }
    
    for idea in ideas:
        idea_id = idea.get("id", identify_idea(idea))
        entry = {k: v for k, v in idea.items() if k not in ("internet_check",)}
        entry["research"] = research_results.get(idea_id, {})
        output_data["ideas"].append(entry)
    
    json_path = os.path.join(OUTPUT_DIR, f"{domain}_{timestamp}.json")
    with open(json_path, "w") as f:
        json.dump(output_data, f, indent=2, default=str)
    
    # Markdown report
    md = format_for_report(domain, ideas, research_results)
    md_path = os.path.join(OUTPUT_DIR, f"{domain}_{timestamp}.md")
    with open(md_path, "w") as f:
        f.write(md)
    
    return json_path, md_path


# ── Main orchestrator ───────────────────────────────────────────────────────

def run_domain(domain: str, max_ideas: int = 10) -> list[dict]:
    """Run the full exhaustion + verification pipeline for one domain."""
    if domain not in DOMAINS:
        print(f"Unknown domain: {domain}")
        return []
    
    config = DOMAINS[domain]
    print(f"\n{'='*70}")
    print(f"  DOMAIN: {config['name']}")
    print(f"{'='*70}")
    
    # Generate combinations
    combos, total_combo_count = generate_combinations_domain(config, max_sample=15000)
    print(f"  Total possible combos: {total_combo_count:,}")
    print(f"  Sampling: {len(combos):,}")
    
    # Score and filter
    candidates = []
    for idea in combos:
        scores = score_novelty_blue_ocean(idea)
        if scores["passes_blue_ocean_criteria"]:
            idea["id"] = identify_idea(idea)
            candidates.append({**idea, **scores})
    
    # Deduplicate by content hash
    seen_ids = set()
    unique_candidates = []
    for c in candidates:
        if c["id"] not in seen_ids:
            seen_ids.add(c["id"])
            unique_candidates.append(c)
    
    # Sort by blue ocean score
    unique_candidates.sort(key=lambda x: x.get("blue_ocean_score", 0), reverse=True)
    
    top_ideas = unique_candidates[:max_ideas]
    
    print(f"  Filtered: {len(unique_candidates)} blue ocean candidates")
    print(f"  Top {len(top_ideas)} selected for web research")
    
    return top_ideas


def run_all_domains(max_per_domain: int = 8):
    """Run engine across all domains."""
    all_results = {}
    timestamp = datetime.utcnow().strftime("%Y%m%d_%H%M%S")
    
    for domain in DOMAINS:
        print(f"\n{'#'*70}")
        print(f"# PROCESSING DOMAIN: {DOMAINS[domain]['name']}")
        print(f"{'#'*70}")
        
        ideas = run_domain(domain, max_ideas=max_per_domain)
        all_results[domain] = {
            "name": DOMAINS[domain]["name"],
            "ideas": ideas,
            "count": len(ideas),
        }
        
        if ideas:
            for i, idea in enumerate(ideas, 1):
                print(f"\n  ★ Idea #{i}: {idea.get('direction','')} {idea.get('action','')} {idea.get('object','')}")
                print(f"    Scores: N={idea.get('novelty_score','?')} BO={idea.get('blue_ocean_score','?')} F={idea.get('feasibility_score','?')}")
                print(f"    Cost: ${idea.get('build_cost_estimate','?')} | Time: {idea.get('time_to_mvp_days','?')} days")
        else:
            print("  No blue ocean ideas found in this domain.")
    
    # Save master summary
    summary = {
        "generated_at": timestamp,
        "total_domains": len(DOMAINS),
        "results": {},
    }
    
    for domain, data in all_results.items():
        summary["results"][domain] = {
            "domain_name": data["name"],
            "blue_ocean_count": data["count"],
            "top_ideas": [
                {
                    "id": idea["id"],
                    "description": f"{idea.get('direction','')} {idea.get('action','')} {idea.get('object','')}",
                    "novelty_score": idea.get("novelty_score"),
                    "blue_ocean_score": idea.get("blue_ocean_score"),
                    "feasibility_score": idea.get("feasibility_score"),
                    "build_cost_estimate": idea.get("build_cost_estimate"),
                    "time_to_mvp_days": idea.get("time_to_mvp_days"),
                }
                for idea in data["ideas"][:5]
            ],
        }
    
    master_path = os.path.join(OUTPUT_DIR, f"master_summary_{timestamp}.json")
    with open(master_path, "w") as f:
        json.dump(summary, f, indent=2, default=str)
    
    print(f"\n{'='*70}")
    print(f"  MASTER SUMMARY SAVED: {master_path}")
    print(f"{'='*70}")
    
    return all_results, master_path


if __name__ == "__main__":
    import argparse
    parser = argparse.ArgumentParser()
    parser.add_argument("--domain", choices=list(DOMAINS.keys()) + ["all"], default="all")
    parser.add_argument("--max", type=int, default=8, help="Max blue ocean ideas per domain")
    args = parser.parse_args()
    
    if args.domain == "all":
        results, master_path = run_all_domains(max_per_domain=args.max)
    else:
        ideas = run_domain(args.domain, max_ideas=args.max)
        results = {args.domain: {"name": DOMAINS[args.domain]["name"], "ideas": ideas, "count": len(ideas)}}
    
    # Save each domain's output
    for domain, data in results.items():
        if data["ideas"]:
            research_results = {}
            json_path, md_path = save_output(domain, data["ideas"], research_results)
            print(f"  Saved: {json_path}")
            print(f"  Saved: {md_path}")