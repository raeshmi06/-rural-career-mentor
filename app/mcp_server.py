# Rural Career Mentor — mcp_server.py
# MCP Server exposing career guidance tools via stdio transport

from mcp.server.fastmcp import FastMCP

mcp = FastMCP("rural-career-mentor-tools")


@mcp.tool()
def get_rural_job_trends(sector: str, state: str = "general") -> dict:
    """Get in-demand jobs and employment trends in rural and semi-urban areas of India.

    Args:
        sector: Career sector to query (e.g., agriculture, healthcare, IT, education, handicrafts)
        state: Indian state or 'general' for all-India data

    Returns:
        Dictionary with trending jobs, growth outlook, and average salary range
    """
    trends_db = {
        "agriculture": {
            "trending_jobs": [
                "Precision Agriculture Technician",
                "Agricultural Drone Operator",
                "Organic Farming Consultant",
                "Agri-Input Sales Representative",
                "Farmer Producer Organization (FPO) Manager",
                "Soil Health Card Technician",
            ],
            "growth_outlook": "High — Government push via PM-KISAN, Digital Agriculture Mission",
            "salary_range_inr": "12,000–35,000/month",
            "key_employers": ["State Agriculture Depts", "FPOs", "Agri-startups", "ICAR", "KVKs"],
            "required_qualification": "10th–12th pass, with domain training (3–6 months)",
        },
        "healthcare": {
            "trending_jobs": [
                "Community Health Worker (ASHA)",
                "Ayushman Bharat Health Account (ABHA) Facilitator",
                "Rural Medical Assistant",
                "Pharmacy Assistant",
                "Health Data Entry Operator",
                "Telemedicine Support Coordinator",
            ],
            "growth_outlook": "Very High — Ayushman Bharat expansion, 1.5 lakh Health & Wellness Centres",
            "salary_range_inr": "10,000–28,000/month",
            "key_employers": ["PHCs", "CHCs", "NGOs", "Telemedicine platforms", "Govt hospitals"],
            "required_qualification": "10th pass for ASHA; 12th Science for allied health courses",
        },
        "IT": {
            "trending_jobs": [
                "Data Entry Operator (BPO/KPO)",
                "Common Service Centre (CSC) Operator",
                "IT Support Technician",
                "Mobile App Tester",
                "Social Media Manager for Local Businesses",
                "Freelance Web Designer",
            ],
            "growth_outlook": "Moderate-High — BPO expansion to Tier 2/3 cities, Digital India push",
            "salary_range_inr": "12,000–40,000/month",
            "key_employers": ["CSC SPV", "BPO companies", "Startups", "Freelance platforms"],
            "required_qualification": "10th–12th pass; basic computer skills; English literacy",
        },
        "education": {
            "trending_jobs": [
                "Government School Teacher (NTTF/TET qualified)",
                "Anganwadi Worker",
                "Digital Content Creator (EdTech)",
                "Vocational Trainer (NSDC affiliated)",
                "Tuition Centre Operator",
                "E-learning Facilitator",
            ],
            "growth_outlook": "Stable-High — NEP 2020 implementation, skill India expansion",
            "salary_range_inr": "8,000–45,000/month",
            "key_employers": ["State Govt schools", "Private schools", "NGOs", "NSDC", "EdTech cos"],
            "required_qualification": "D.El.Ed / B.Ed for formal teaching; 12th for others",
        },
        "handicrafts": {
            "trending_jobs": [
                "Artisan Entrepreneur (ODOP scheme)",
                "E-commerce Seller (Amazon Saheli, Flipkart Samarth)",
                "Textile & Weaving Trainer",
                "Craft Export Agent",
                "GI Tag Product Specialist",
            ],
            "growth_outlook": "Growing — One District One Product (ODOP), export promotion",
            "salary_range_inr": "8,000–50,000/month (variable)",
            "key_employers": ["Self-employed", "SHGs", "Craft clusters", "Export houses"],
            "required_qualification": "Skill-based; no formal degree required",
        },
    }

    sector_lower = sector.lower()
    for key in trends_db:
        if key in sector_lower or sector_lower in key:
            result = trends_db[key].copy()
            result["sector"] = key
            result["queried_state"] = state
            return result

    # Default: return all sectors summary
    return {
        "sector": sector,
        "message": "Sector not in database — returning top rural sectors",
        "top_sectors": list(trends_db.keys()),
        "tip": "Try querying: agriculture, healthcare, IT, education, or handicrafts",
    }


@mcp.tool()
def search_career_resources(domain: str, resource_type: str = "all") -> dict:
    """Search for free and low-cost training resources, scholarships, and programs for rural students.

    Args:
        domain: Career domain to search resources for (e.g., agriculture, IT, health)
        resource_type: Type of resource — 'course', 'scholarship', 'government_scheme', or 'all'

    Returns:
        Dictionary with curated resources including links and eligibility criteria
    """
    resources = {
        "government_schemes": [
            {
                "name": "PM Kaushal Vikas Yojana (PMKVY)",
                "url": "https://www.pmkvyofficial.org",
                "description": "Free skill training in 300+ job roles with placement support and Rs.8000 reward",
                "eligibility": "Indian youth 15–45 years, any education level",
                "duration": "2 weeks – 3 months",
            },
            {
                "name": "Deen Dayal Upadhyaya Grameen Kaushalya Yojana (DDU-GKY)",
                "url": "https://ddugky.gov.in",
                "description": "Rural youth skill development with guaranteed 70% placement",
                "eligibility": "Rural youth 15–35 years from SECC households",
                "duration": "3–12 months",
            },
            {
                "name": "National Scholarship Portal (NSP)",
                "url": "https://scholarships.gov.in",
                "description": "Central government scholarships for SC/ST/OBC and minority students",
                "eligibility": "Students from economically weaker sections",
                "amount": "Rs. 1,000–20,000/year",
            },
        ],
        "online_platforms": [
            {
                "name": "DIKSHA Portal",
                "url": "https://diksha.gov.in",
                "description": "Free government e-learning content in 36 Indian languages, NCERT aligned",
                "cost": "Free",
                "languages": "Hindi, English, and 34 regional languages",
            },
            {
                "name": "SWAYAM MOOCs",
                "url": "https://swayam.gov.in",
                "description": "Free online courses from IITs and central universities, with certificates",
                "cost": "Free (exam fee Rs.1000 for credit transfer)",
            },
            {
                "name": "Coursera Financial Aid",
                "url": "https://coursera.org/financial-aid",
                "description": "Apply for 100% financial aid on professional certificates from Google, IBM, Meta",
                "cost": "Free with financial aid",
            },
            {
                "name": "NSDC iSkill (formerly ASEEM)",
                "url": "https://www.nsdcindia.org",
                "description": "Job matching platform with free skill courses linked to employers",
                "cost": "Free",
            },
        ],
        "domain_specific": {
            "agriculture": [
                "eNAM (National Agriculture Market): enm.gov.in — digital mandi for farmers",
                "KVK (Krishi Vigyan Kendra): kvk.icar.gov.in — free farm training near you",
                "Agrisnet by NIC — agri extension services",
            ],
            "IT": [
                "NIELIT (O Level/A Level courses): nielit.gov.in",
                "Common Service Centre Academy: cscacademy.org",
                "Google Digital Unlocked: learndigital.withgoogle.com",
            ],
            "health": [
                "AIIMS eLearning: aiimslearn.edu.in",
                "Medscape Free CME: medscape.com",
                "NHM Rural Health Training: nhm.gov.in",
            ],
            "education": [
                "NCERT Textbooks Free: ncert.nic.in",
                "NIOS Open School: nios.ac.in — for 10th/12th without attending school",
                "Pratham Open School: prathamopenschool.org",
            ],
        },
    }

    if resource_type == "government_scheme":
        return {"domain": domain, "resources": resources["government_schemes"]}
    elif resource_type == "course":
        return {
            "domain": domain,
            "resources": resources["online_platforms"] + resources.get("domain_specific", {}).get(domain.lower(), []),
        }
    else:
        domain_lower = domain.lower()
        specific = []
        for key in resources["domain_specific"]:
            if key in domain_lower or domain_lower in key:
                specific = resources["domain_specific"][key]
                break
        return {
            "domain": domain,
            "government_schemes": resources["government_schemes"],
            "online_platforms": resources["online_platforms"],
            "domain_specific": specific,
        }


@mcp.tool()
def get_career_details(career_title: str) -> dict:
    """Get detailed information about a specific career path including qualifications, salary, and roadmap.

    Args:
        career_title: The specific job title or career path to get details for

    Returns:
        Dictionary with full career details, qualification path, and local demand
    """
    career_db = {
        "agricultural drone operator": {
            "title": "Agricultural Drone Operator",
            "sector": "Agriculture & Technology",
            "description": "Operate drones for crop monitoring, pesticide spraying, and field surveying",
            "qualification_path": [
                "1. Complete 10th standard (minimum)",
                "2. Get DGCA Remote Pilot Certificate (3-5 days training, ~Rs. 15,000)",
                "3. Learn agri-drone operation from manufacturer (often free with drone purchase)",
                "4. Register on Agri drone operator portal",
            ],
            "salary_range": "Rs. 18,000–45,000/month or Rs. 800–1200/acre as freelancer",
            "rural_demand": "High — PM DRONES scheme subsidizing drones for FPOs",
            "timeline_to_employment": "1–3 months",
            "growth_prospects": "Excellent — government target of 1 lakh drone pilots by 2030",
        },
        "common service centre operator": {
            "title": "Common Service Centre (CSC) Operator",
            "sector": "Digital Services / IT",
            "description": "Operate a CSC to provide government e-services, banking, insurance, education to rural citizens",
            "qualification_path": [
                "1. Complete 10th standard with basic computer knowledge",
                "2. Apply at csc.gov.in for Village Level Entrepreneur (VLE) ID",
                "3. Complete free CSC certification (online, 2–3 days)",
                "4. Set up kiosk with computer + internet (investment: Rs. 50,000–1 lakh)",
            ],
            "salary_range": "Rs. 10,000–30,000/month (commission-based)",
            "rural_demand": "Very High — 5.5 lakh CSCs across India, many vacancies in remote villages",
            "timeline_to_employment": "1–2 months",
            "growth_prospects": "Stable — expanding services including Aadhaar, banking, education",
        },
        "community health worker": {
            "title": "Community Health Worker (ASHA/CHW)",
            "sector": "Healthcare",
            "description": "Front-line health worker bridging community and health system in rural areas",
            "qualification_path": [
                "1. Complete 10th standard (8th pass for tribal areas)",
                "2. Be a resident woman of the village (age 25–45 preferred)",
                "3. Apply through local ANM/PHC for ASHA selection",
                "4. Complete 23-day foundational training (free, provided by government)",
            ],
            "salary_range": "Rs. 2,000–7,500/month (incentive-based) + state top-up",
            "rural_demand": "Very High — 1 lakh+ vacancies across rural India",
            "timeline_to_employment": "2–4 months",
            "growth_prospects": "Stable with government health expansion",
        },
        "vocational trainer": {
            "title": "Vocational Trainer (NSDC/ITI)",
            "sector": "Education & Skill Development",
            "description": "Train rural youth in vocational skills at ITIs, skill centres, or as independent trainer",
            "qualification_path": [
                "1. Complete 12th standard or ITI certificate in your trade",
                "2. Get Trade Instructor Certificate (1-year course from NIMI)",
                "3. Register on NAPS portal as trainer",
                "4. Apply to PMKVY training partners or ITIs",
            ],
            "salary_range": "Rs. 15,000–40,000/month",
            "rural_demand": "High — 15,000+ ITIs and skill centres across India",
            "timeline_to_employment": "6–12 months",
            "growth_prospects": "Good — Skill India Mission expansion",
        },
    }

    career_lower = career_title.lower()
    for key in career_db:
        if key in career_lower or any(word in career_lower for word in key.split()):
            return career_db[key]

    return {
        "title": career_title,
        "message": "Detailed information not available in local database",
        "suggestion": "Search on NCS portal (ncs.gov.in) or NSDC website for this specific career",
        "general_steps": [
            "1. Identify the minimum qualification required",
            "2. Look for PMKVY or DDU-GKY training in your area",
            "3. Register on NCS portal for job matching",
            "4. Connect with local KVK or skill centre",
        ],
    }


@mcp.tool()
def get_local_skill_centres(district: str, state: str) -> dict:
    """Find skill training centres and government offices near a rural student's location.

    Args:
        district: District name of the student
        state: State name of the student

    Returns:
        Dictionary with nearby training resources and contact points
    """
    return {
        "district": district,
        "state": state,
        "resources": [
            {
                "name": f"Krishi Vigyan Kendra (KVK) — {district}",
                "type": "Agricultural Training",
                "how_to_find": f"Visit kvk.icar.gov.in and search for {state} KVKs",
                "services": "Free farm training, soil testing, agri-tech demos",
            },
            {
                "name": f"ITI (Industrial Training Institute) — {district}",
                "type": "Vocational Training",
                "how_to_find": "Visit dget.nic.in for nearest ITI list",
                "services": "Trade certificates, 1–2 year programs, affordable fee",
            },
            {
                "name": f"Common Service Centre — {district}",
                "type": "Digital Literacy & Services",
                "how_to_find": "Visit services.csc.gov.in or ask at gram panchayat",
                "services": "Computer training, government scheme enrollment, banking",
            },
            {
                "name": f"PMKVY Skill Centre — {district}",
                "type": "Free Skill Training",
                "how_to_find": "Visit pmkvyofficial.org → Training Centre locator",
                "services": "Free 2-week to 3-month courses, placement support",
            },
            {
                "name": f"District Employment Exchange — {district}",
                "type": "Job Placement",
                "how_to_find": "Ask at district collectorate office",
                "services": "Job fair notifications, NCS portal registration assistance",
            },
        ],
        "tip": "Visit your nearest gram panchayat to get a referral letter — it helps with priority enrollment in government training programs.",
    }


if __name__ == "__main__":
    mcp.run()
