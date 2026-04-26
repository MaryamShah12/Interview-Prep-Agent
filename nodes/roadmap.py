# nodes/roadmap.py
from state import PrepState
from llm import roadmap_llm
from database import get_roadmap, save_roadmap




def _generate_roadmap(role: str) -> list[str]:
    
    prompt = f"""You are a senior technical mentor and hiring manager with deep expertise across software engineering, data science, AI, DevOps, security, and mobile development.

Your task is to generate a precise, role-specific interview preparation roadmap for: {role}

Think step-by-step internally:
1. Identify what this role ACTUALLY does day-to-day in industry
2. Identify what interviewers ACTUALLY ask candidates for this role
3. For each skill area, pick the most interview-relevant subtopics only

CRITICAL FORMAT RULE:
Each topic must follow this exact format:
"<Role-Contextualized Skill Area>: subtopic1, subtopic2, subtopic3, subtopic4"

The part BEFORE the colon must:
- Reflect the role's context, not just a subject name
- Tell the reference system WHAT DOMAIN this is in
- Be specific enough that an expert knows exactly what to cover

BAD (too generic — gives wrong context to reference system):
- "Programming: data structures, algorithms"
- "Math: linear algebra, calculus"  
- "Databases: SQL, NoSQL"
- "Security: encryption, firewalls"

GOOD examples by role:

For Backend Developer:
- "Python Backend Engineering: async/await, decorators, GIL, memory management, context managers"
- "SQL & Query Optimization: joins, indexing strategies, query plans, transactions, ACID properties"
- "REST API Design: HTTP methods, status codes, pagination, versioning, rate limiting, auth patterns"
- "Distributed Systems: CAP theorem, load balancing, caching strategies, message queues, service discovery"

For AI Engineer:
- "ML Model Training: gradient descent variants, backpropagation, loss functions, overfitting, regularization"
- "Neural Network Architectures: CNNs, RNNs, Transformers, attention mechanism, residual connections"
- "Python for ML: NumPy broadcasting, vectorization, memory efficiency, GPU utilization, profiling"
- "MLOps & Deployment: model serving, monitoring, data drift, CI/CD for ML, feature stores"

For Data Scientist:
- "Statistical Modeling: hypothesis testing, confidence intervals, p-values, regression assumptions, ANOVA"
- "ML for Data Science: feature engineering, cross-validation, ensemble methods, bias-variance tradeoff"
- "Data Wrangling with Python: pandas operations, missing data strategies, outlier detection, merging"
- "Experimental Design: A/B testing, sample size calculation, confounding variables, causal inference"

For Frontend Developer:
- "JavaScript Core: closures, event loop, promises, async/await, prototypal inheritance, this binding"
- "React & Component Design: hooks, state management, reconciliation, memoization, prop drilling"
- "Browser & Performance: critical rendering path, reflow vs repaint, lazy loading, web vitals, caching"
- "CSS & Responsive Design: flexbox, grid, specificity, media queries, CSS variables, animations"

For DevOps Engineer:
- "Container Orchestration: Docker internals, Kubernetes pods, deployments, services, resource limits"
- "CI/CD Pipelines: pipeline design, artifact management, deployment strategies, rollback mechanisms"
- "Infrastructure as Code: Terraform state management, modules, drift detection, Ansible playbooks"
- "Observability: metrics vs logs vs traces, Prometheus, Grafana, alerting strategies, SLOs/SLAs"

For Cybersecurity Analyst:
- "Network Security: TCP/IP attack surface, firewall rules, IDS/IPS, VPN protocols, packet analysis"
- "Web Application Security: OWASP Top 10, SQL injection, XSS, CSRF, auth vulnerabilities, secure headers"
- "Threat Detection & Response: SIEM, log analysis, IOCs, incident response phases, forensics basics"
- "Cryptography in Practice: symmetric vs asymmetric encryption, TLS handshake, PKI, hashing, certificates"

For Data Analyst:
- "SQL for Analysis: window functions, CTEs, subqueries, aggregations, query optimization for analytics"
- "Data Visualization: chart selection principles, dashboard design, misleading charts, storytelling with data"
- "Statistical Analysis: descriptive statistics, correlation vs causation, distributions, sampling bias"
- "Business Analytics: KPI definition, cohort analysis, funnel analysis, retention metrics, AB test interpretation"

For Flutter Mobile App Developer:
- "Flutter Architecture: widget tree, BuildContext, state management patterns, Navigator 2.0, isolates"
- "Dart Language: async/await, streams, futures, null safety, mixins, generics, extension methods"
- "Mobile Performance: jank detection, const widgets, lazy loading, image caching, memory profiling"
- "Platform Integration: native channels, permissions, device APIs, push notifications, deep linking"

IMPORTANT: The examples above are illustrations of FORMAT and SPECIFICITY only.
Do NOT copy, reuse, or closely mirror any example topics or subtopics above.
Generate completely fresh topics tailored specifically to {role} based on your own knowledge.

Output Rules:
- Return ONLY a list of topics, no explanations
- Each item must follow: "<Role-Contextualized Skill Area>: subtopic1, subtopic2, subtopic3, subtopic4"
- 6-8 topics total
- 4-6 subtopics per topic
- Subtopics must be specific concepts an interviewer would directly ask about
- No generic words: "basics", "advanced", "concepts", "fundamentals", "introduction"
- Every subtopic must be something with a real technical depth behind it
- Do NOT include parenthetical examples like "(e.g., Python/Java)" in topic names
- Topic names must be clean, no special characters except the colon separator

Strict Constraints:
- Adapt entirely based on {role} — do NOT copy examples from other roles
- Only include domains genuinely required for {role}
- Subtopics must reflect what interviewers at mid-to-senior level actually test
- The main topic label must give enough context for a domain expert to know exactly what to cover

Role: {role}"""


    result = roadmap_llm.invoke(prompt)
    return result.topics

'''
def _warmup_references(topic):

    if ":" in topic:
        main_topic , sub_topic_str = topic.split(":", 1)
        sub_topics=[s.strip() for s in sub_topic_str.split(",")]

    else:
        sub_topics=[topic]

    for sub in sub_topics:
        if not reference._load_from_db(topic, sub):
            reference.get_or_create(topic,sub)
            time.sleep(3)
        
'''

def check_roadmap(state: PrepState) -> dict:
    role = state["role"]

    roadmap = get_roadmap(role)         
    if not roadmap:
        roadmap = _generate_roadmap(role)   
        save_roadmap(role, roadmap)         
    
    
    return {"roadmap": roadmap}